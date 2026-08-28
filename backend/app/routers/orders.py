from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.services import cart_service

router = APIRouter()


@router.get("")
def get_orders(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return cart_service.get_user_orders(db, current_user.id)


@router.get("/check/{book_id}")
def check_purchased(
    book_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return {"purchased": cart_service.is_book_purchased(db, current_user.id, book_id)}


@router.get("/{order_id}")
def get_order(order_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return cart_service.get_order_detail(db, user_id=current_user.id, order_id=order_id)
