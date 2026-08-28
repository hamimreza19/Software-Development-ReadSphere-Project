from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas.bookmark import BookmarkCreate
from app.services import bookmark_service
from app.dependencies import get_current_user
from app.models.user import User

router = APIRouter()


@router.get("")
def list_bookmarks(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return bookmark_service.get_bookmarks(db, current_user.id)


@router.post("")
def add_bookmark(data: BookmarkCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return bookmark_service.add_bookmark(db, current_user.id, data)


@router.delete("/{book_id}")
def remove_bookmark(book_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    bookmark_service.remove_bookmark(db, current_user.id, book_id)
    return {"message": "Bookmark removed"}
