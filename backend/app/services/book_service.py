from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import Optional
from app.models.book import Book
from app.models.category import Category
from app.models.favorite import Favorite
from app.models.bookmark import Bookmark
from app.models.reading_progress import ReadingProgress
from app.models.user import User
from app.schemas.book import BookCreate, BookUpdate
from app.utils.exceptions import NotFoundException, BadRequestException


def get_books(
    db: Session,
    page: int = 1,
    per_page: int = 12,
    search: Optional[str] = None,
    category: Optional[str] = None,
    author: Optional[str] = None,
    rating: Optional[float] = None,
    sort_by: str = "created_at",
    sort_order: str = "desc",
    user_id: Optional[int] = None,
):
    query = db.query(Book).filter(Book.status == "active")

    if search:
        query = query.filter(
            (Book.title.ilike(f"%{search}%")) | (Book.author.ilike(f"%{search}%"))
        )
    if category:
        cat = db.query(Category).filter(Category.name.ilike(f"%{category}%")).first()
        if cat:
            query = query.filter(Book.category_id == cat.id)
    if author:
        query = query.filter(Book.author.ilike(f"%{author}%"))
    if rating is not None:
        query = query.filter(Book.rating >= rating)

    total = query.count()

    sort_column = {
        "created_at": Book.created_at,
        "title": Book.title,
        "author": Book.author,
        "rating": Book.rating,
    }.get(sort_by, Book.created_at)

    if sort_order == "asc":
        query = query.order_by(sort_column.asc())
    else:
        query = query.order_by(sort_column.desc())

    books = query.offset((page - 1) * per_page).limit(per_page).all()

    from app.models.order_item import OrderItem
    from app.models.order import Order

    result = []
    for book in books:
        book_dict = {
            "id": book.id,
            "title": book.title,
            "author": book.author,
            "category_id": book.category_id,
            "category_name": book.category.name if book.category else None,
            "description": book.description,
            "cover_image_url": book.cover_image_url,
            "price": book.price if book.price else 0.0,
            "rating": book.rating,
            "total_pages": book.total_pages,
            "estimated_reading_time": book.estimated_reading_time,
            "status": book.status,
            "created_at": book.created_at,
            "is_favorited": False,
            "is_bookmarked": False,
            "is_purchased": False,
            "progress_percentage": 0.0,
        }
        if user_id:
            fav = db.query(Favorite).filter(Favorite.user_id == user_id, Favorite.book_id == book.id).first()
            bm = db.query(Bookmark).filter(Bookmark.user_id == user_id, Bookmark.book_id == book.id).first()
            prog = db.query(ReadingProgress).filter(ReadingProgress.user_id == user_id, ReadingProgress.book_id == book.id).first()
            purchased = db.query(OrderItem).join(Order).filter(
                Order.user_id == user_id,
                OrderItem.book_id == book.id,
                Order.status == "completed",
            ).first()
            if fav:
                book_dict["is_favorited"] = True
            if bm:
                book_dict["is_bookmarked"] = True
            if prog:
                book_dict["progress_percentage"] = prog.percentage_completed
            if purchased:
                book_dict["is_purchased"] = True
        result.append(book_dict)

    total_pages_count = (total + per_page - 1) // per_page if per_page > 0 else 0
    return {
        "items": result,
        "total": total,
        "page": page,
        "per_page": per_page,
        "total_pages": total_pages_count,
    }


def get_book_by_id(db: Session, book_id: int, user_id: Optional[int] = None) -> dict:
    from app.models.order_item import OrderItem
    from app.models.order import Order

    book = db.query(Book).filter(Book.id == book_id, Book.status == "active").first()
    if not book:
        raise NotFoundException("Book not found")
    book_dict = {
        "id": book.id,
        "title": book.title,
        "author": book.author,
        "category_id": book.category_id,
        "category_name": book.category.name if book.category else None,
        "description": book.description,
        "cover_image_url": book.cover_image_url,
        "content": book.content,
        "price": book.price if book.price else 0.0,
        "rating": book.rating,
        "total_pages": book.total_pages,
        "estimated_reading_time": book.estimated_reading_time,
        "status": book.status,
        "created_at": book.created_at,
        "updated_at": book.updated_at,
        "is_favorited": False,
        "is_bookmarked": False,
        "is_purchased": False,
        "progress_percentage": 0.0,
    }
    if user_id:
        fav = db.query(Favorite).filter(Favorite.user_id == user_id, Favorite.book_id == book.id).first()
        bm = db.query(Bookmark).filter(Bookmark.user_id == user_id, Bookmark.book_id == book.id).first()
        prog = db.query(ReadingProgress).filter(ReadingProgress.user_id == user_id, ReadingProgress.book_id == book.id).first()
        purchased = db.query(OrderItem).join(Order).filter(
            Order.user_id == user_id,
            OrderItem.book_id == book.id,
            Order.status == "completed",
        ).first()
        if fav:
            book_dict["is_favorited"] = True
        if bm:
            book_dict["is_bookmarked"] = True
        if prog:
            book_dict["progress_percentage"] = prog.percentage_completed
        if purchased:
            book_dict["is_purchased"] = True
    if book.content:
        import re
        chapter_pattern = r'(?:^|\n)((?:Chapter|অধ্যায়)\s+\d+[^\n]*)\n'
        chapters = []
        matches = list(re.finditer(chapter_pattern, book.content))
        for i, match in enumerate(matches):
            start_pos = match.start()
            end_pos = matches[i + 1].start() if i + 1 < len(matches) else len(book.content)
            chapters.append({
                "number": i + 1,
                "title": match.group(1).strip(),
                "start_char": start_pos,
                "page": start_pos // 2000 + 1
            })
        book_dict["chapters"] = chapters
    else:
        book_dict["chapters"] = []

    return book_dict


def create_book(db: Session, data: BookCreate) -> Book:
    cat = db.query(Category).filter(Category.id == data.category_id).first()
    if not cat:
        raise NotFoundException("Category not found")
    if data.estimated_reading_time is None:
        data.estimated_reading_time = max(1, data.total_pages // 2)
    book = Book(**data.model_dump())
    db.add(book)
    db.commit()
    db.refresh(book)
    return book


def update_book(db: Session, book_id: int, data: BookUpdate) -> Book:
    book = db.query(Book).filter(Book.id == book_id).first()
    if not book:
        raise NotFoundException("Book not found")
    update_data = data.model_dump(exclude_unset=True)
    if "category_id" in update_data:
        cat = db.query(Category).filter(Category.id == update_data["category_id"]).first()
        if not cat:
            raise NotFoundException("Category not found")
    for key, value in update_data.items():
        setattr(book, key, value)
    db.commit()
    db.refresh(book)
    return book


def delete_book(db: Session, book_id: int) -> None:
    book = db.query(Book).filter(Book.id == book_id).first()
    if not book:
        raise NotFoundException("Book not found")
    book.status = "deleted"
    db.commit()


def search_books(db: Session, q: str, user_id: Optional[int] = None):
    query = db.query(Book).filter(
        Book.status == "active",
        (Book.title.ilike(f"%{q}%")) | (Book.author.ilike(f"%{q}%")) | (Book.description.ilike(f"%{q}%")),
    ).limit(20).all()
    result = []
    for book in query:
        book_dict = {
            "id": book.id,
            "title": book.title,
            "author": book.author,
            "category_name": book.category.name if book.category else None,
            "cover_image_url": book.cover_image_url,
            "price": book.price if book.price else 0.0,
            "rating": book.rating,
        }
        result.append(book_dict)
    return result


def get_featured_book(db: Session) -> dict:
    book = db.query(Book).filter(Book.status == "active").order_by(Book.rating.desc()).first()
    if not book:
        return None
    return {
        "id": book.id,
        "title": book.title,
        "author": book.author,
        "description": book.description,
        "cover_image_url": book.cover_image_url,
        "rating": book.rating,
        "category_name": book.category.name if book.category else None,
    }


def get_trending_books(db: Session, limit: int = 10):
    from app.models.reading_history import ReadingHistory
    from sqlalchemy import func as sqlfunc
    results = (
        db.query(Book, sqlfunc.count(ReadingHistory.id).label("read_count"))
        .join(ReadingHistory, ReadingHistory.book_id == Book.id)
        .filter(Book.status == "active")
        .group_by(Book.id)
        .order_by(sqlfunc.count(ReadingHistory.id).desc())
        .limit(limit)
        .all()
    )
    return [
        {
            "id": r[0].id,
            "title": r[0].title,
            "author": r[0].author,
            "cover_image_url": r[0].cover_image_url,
            "rating": r[0].rating,
            "read_count": r[1],
        }
        for r in results
    ]


def get_new_arrivals(db: Session, limit: int = 10):
    books = db.query(Book).filter(Book.status == "active").order_by(Book.created_at.desc()).limit(limit).all()
    return [
        {
            "id": b.id,
            "title": b.title,
            "author": b.author,
            "cover_image_url": b.cover_image_url,
            "rating": b.rating,
        }
        for b in books
    ]


def get_top_rated_books(db: Session, limit: int = 10):
    books = db.query(Book).filter(Book.status == "active").order_by(Book.rating.desc()).limit(limit).all()
    return [
        {
            "id": b.id,
            "title": b.title,
            "author": b.author,
            "cover_image_url": b.cover_image_url,
            "rating": b.rating,
        }
        for b in books
    ]
