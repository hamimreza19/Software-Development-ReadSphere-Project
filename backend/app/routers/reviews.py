from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas.review import ReviewCreate, ReviewUpdate
from app.services import review_service
from app.dependencies import get_current_user
from app.models.user import User

router = APIRouter()


@router.get("/books/{book_id}/reviews")
def get_reviews(book_id: int, db: Session = Depends(get_db)):
    return review_service.get_book_reviews(db, book_id)


@router.post("/books/{book_id}/reviews")
def create_review(book_id: int, data: ReviewCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return review_service.create_review(db, current_user.id, book_id, data)


@router.put("/reviews/{review_id}")
def update_review(review_id: int, data: ReviewUpdate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return review_service.update_review(db, current_user.id, review_id, data)


@router.delete("/reviews/{review_id}")
def delete_review(review_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    review_service.delete_review(db, current_user.id, review_id)
    return {"message": "Review deleted"}
