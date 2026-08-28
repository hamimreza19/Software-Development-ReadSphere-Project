from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas.favorite import FavoriteCreate
from app.services import favorite_service
from app.dependencies import get_current_user
from app.models.user import User

router = APIRouter()


@router.get("")
def list_favorites(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return favorite_service.get_favorites(db, current_user.id)


@router.post("")
def add_favorite(data: FavoriteCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return favorite_service.add_favorite(db, current_user.id, data)


@router.delete("/{book_id}")
def remove_favorite(book_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    favorite_service.remove_favorite(db, current_user.id, book_id)
    return {"message": "Favorite removed"}
