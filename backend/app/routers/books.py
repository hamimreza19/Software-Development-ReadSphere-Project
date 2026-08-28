from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import Optional
from app.database import get_db
from app.schemas.book import BookCreate, BookUpdate, BookResponse
from app.services import book_service
from app.dependencies import get_current_user, get_optional_user, require_admin
from app.models.user import User

router = APIRouter()


@router.get("")
def list_books(
    page: int = Query(1, ge=1),
    per_page: int = Query(12, ge=1, le=50),
    search: Optional[str] = None,
    category: Optional[str] = None,
    author: Optional[str] = None,
    rating: Optional[float] = None,
    sort_by: str = "created_at",
    sort_order: str = "desc",
    db: Session = Depends(get_db),
    current_user: User = Depends(get_optional_user),
):
    user_id = current_user.id if current_user else None
    return book_service.get_books(db, page, per_page, search, category, author, rating, sort_by, sort_order, user_id)


@router.get("/search")
def search_books(q: str = "", db: Session = Depends(get_db), current_user: User = Depends(get_optional_user)):
    user_id = current_user.id if current_user else None
    return book_service.search_books(db, q, user_id)


@router.get("/featured")
def featured_book(db: Session = Depends(get_db)):
    return book_service.get_featured_book(db)


@router.get("/trending")
def trending_books(db: Session = Depends(get_db), limit: int = 10):
    return book_service.get_trending_books(db, limit)


@router.get("/new-arrivals")
def new_arrivals(db: Session = Depends(get_db), limit: int = 10):
    return book_service.get_new_arrivals(db, limit)


@router.get("/top-rated")
def top_rated(db: Session = Depends(get_db), limit: int = 10):
    return book_service.get_top_rated_books(db, limit)


@router.get("/{book_id}")
def get_book(book_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_optional_user)):
    user_id = current_user.id if current_user else None
    return book_service.get_book_by_id(db, book_id, user_id)


@router.post("")
def create_book(data: BookCreate, db: Session = Depends(get_db), current_user: User = Depends(require_admin)):
    return book_service.create_book(db, data)


@router.put("/{book_id}")
def update_book(book_id: int, data: BookUpdate, db: Session = Depends(get_db), current_user: User = Depends(require_admin)):
    return book_service.update_book(db, book_id, data)


@router.delete("/{book_id}")
def delete_book(book_id: int, db: Session = Depends(get_db), current_user: User = Depends(require_admin)):
    book_service.delete_book(db, book_id)
    return {"message": "Book deleted successfully"}
