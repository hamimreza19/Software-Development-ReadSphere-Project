from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from pydantic import BaseModel
from app.database import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.schemas.cart import CartAddRequest, CartUpdateRequest
from app.services import cart_service

router = APIRouter()


class CheckoutRequest(BaseModel):
    payment_method: str = "card"


@router.get("")
def get_cart(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return cart_service.get_cart_items(db, current_user.id)


@router.get("/count")
def get_cart_count(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return {"count": cart_service.get_cart_count(db, current_user.id)}


@router.post("/add")
def add_to_cart(
    data: CartAddRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return cart_service.add_to_cart(db, current_user.id, data.book_id, data.quantity)


@router.put("/{item_id}")
def update_cart_item(
    item_id: int,
    data: CartUpdateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return cart_service.update_cart_item(db, current_user.id, item_id, data.quantity)


@router.delete("/{item_id}")
def remove_from_cart(
    item_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return cart_service.remove_from_cart(db, current_user.id, item_id)


@router.delete("")
def clear_cart(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    cart_service.clear_cart(db, current_user.id)
    return {"message": "Cart cleared"}


@router.post("/checkout")
def checkout(
    data: CheckoutRequest = CheckoutRequest(),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return cart_service.checkout(db, current_user.id, data.payment_method)
