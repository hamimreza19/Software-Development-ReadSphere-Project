from sqlalchemy.orm import Session
from sqlalchemy import func
from app.models.cart_item import CartItem
from app.models.book import Book
from app.models.order import Order
from app.models.order_item import OrderItem
from app.utils.exceptions import NotFoundException, BadRequestException, ConflictException


def get_cart_items(db: Session, user_id: int):
    items = db.query(CartItem).filter(CartItem.user_id == user_id).all()
    result = []
    total_price = 0.0
    for item in items:
        book = db.query(Book).filter(Book.id == item.book_id).first()
        if not book:
            continue
        subtotal = book.price * item.quantity
        total_price += subtotal
        result.append({
            "id": item.id,
            "book_id": item.book_id,
            "book_title": book.title,
            "book_author": book.author,
            "book_cover": book.cover_image_url,
            "book_price": book.price,
            "quantity": item.quantity,
            "subtotal": round(subtotal, 2),
            "created_at": item.created_at,
        })
    return {"items": result, "total_items": len(result), "total_price": round(total_price, 2)}


def add_to_cart(db: Session, user_id: int, book_id: int, quantity: int = 1):
    book = db.query(Book).filter(Book.id == book_id, Book.status == "active").first()
    if not book:
        raise NotFoundException("Book not found")
    if book.price <= 0:
        raise BadRequestException("This book is free and does not need to be purchased")

    existing = db.query(CartItem).filter(
        CartItem.user_id == user_id, CartItem.book_id == book_id
    ).first()
    if existing:
        existing.quantity += quantity
    else:
        item = CartItem(user_id=user_id, book_id=book_id, quantity=quantity)
        db.add(item)
    db.commit()
    return get_cart_items(db, user_id)


def update_cart_item(db: Session, user_id: int, item_id: int, quantity: int):
    item = db.query(CartItem).filter(
        CartItem.id == item_id, CartItem.user_id == user_id
    ).first()
    if not item:
        raise NotFoundException("Cart item not found")
    if quantity <= 0:
        db.delete(item)
    else:
        item.quantity = quantity
    db.commit()
    return get_cart_items(db, user_id)


def remove_from_cart(db: Session, user_id: int, item_id: int):
    item = db.query(CartItem).filter(
        CartItem.id == item_id, CartItem.user_id == user_id
    ).first()
    if not item:
        raise NotFoundException("Cart item not found")
    db.delete(item)
    db.commit()
    return get_cart_items(db, user_id)


def clear_cart(db: Session, user_id: int):
    db.query(CartItem).filter(CartItem.user_id == user_id).delete()
    db.commit()


def checkout(db: Session, user_id: int, payment_method: str = "card"):
    cart = get_cart_items(db, user_id)
    if not cart["items"]:
        raise BadRequestException("Cart is empty")

    order = Order(
        user_id=user_id,
        total_price=cart["total_price"],
        status="completed",
        payment_method=payment_method,
    )
    db.add(order)
    db.flush()

    for item in cart["items"]:
        order_item = OrderItem(
            order_id=order.id,
            book_id=item["book_id"],
            price=item["book_price"],
            quantity=item["quantity"],
        )
        db.add(order_item)

    clear_cart(db, user_id)
    db.commit()
    return get_order_detail(db, user_id, order.id)


def get_user_orders(db: Session, user_id: int):
    orders = db.query(Order).filter(Order.user_id == user_id).order_by(Order.created_at.desc()).all()
    result = []
    for order in orders:
        item_count = db.query(func.count(OrderItem.id)).filter(OrderItem.order_id == order.id).scalar() or 0
        result.append({
            "id": order.id,
            "total_price": order.total_price,
            "status": order.status,
            "payment_method": order.payment_method,
            "item_count": item_count,
            "created_at": order.created_at,
        })
    return result


def get_order_detail(db: Session, user_id: int, order_id: int):
    order = db.query(Order).filter(
        Order.id == order_id, Order.user_id == user_id
    ).first()
    if not order:
        raise NotFoundException("Order not found")

    items = db.query(OrderItem).filter(OrderItem.order_id == order.id).all()
    order_items = []
    for item in items:
        book = db.query(Book).filter(Book.id == item.book_id).first()
        order_items.append({
            "id": item.id,
            "book_id": item.book_id,
            "book_title": book.title if book else "Unknown",
            "book_author": book.author if book else "",
            "book_cover": book.cover_image_url if book else None,
            "price": item.price,
            "quantity": item.quantity,
        })

    return {
        "id": order.id,
        "total_price": order.total_price,
        "status": order.status,
        "payment_method": order.payment_method,
        "items": order_items,
        "item_count": len(order_items),
        "created_at": order.created_at,
    }


def is_book_purchased(db: Session, user_id: int, book_id: int) -> bool:
    return db.query(OrderItem).join(Order).filter(
        Order.user_id == user_id,
        OrderItem.book_id == book_id,
        Order.status == "completed",
    ).first() is not None


def get_cart_count(db: Session, user_id: int) -> int:
    return db.query(func.count(CartItem.id)).filter(CartItem.user_id == user_id).scalar() or 0


def get_all_orders_admin(db: Session):
    orders = db.query(Order).order_by(Order.created_at.desc()).all()
    result = []
    for order in orders:
        item_count = db.query(func.count(OrderItem.id)).filter(OrderItem.order_id == order.id).scalar() or 0
        result.append({
            "id": order.id,
            "user_id": order.user_id,
            "total_price": order.total_price,
            "status": order.status,
            "payment_method": order.payment_method,
            "item_count": item_count,
            "created_at": order.created_at,
        })
    return result
