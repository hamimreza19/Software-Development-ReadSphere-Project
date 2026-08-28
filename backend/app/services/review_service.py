from sqlalchemy.orm import Session
from sqlalchemy import func
from app.models.review import Review
from app.models.book import Book
from app.models.user import User
from app.schemas.review import ReviewCreate, ReviewUpdate
from app.utils.exceptions import NotFoundException, ConflictException, ForbiddenException


def get_book_reviews(db: Session, book_id: int):
    reviews = db.query(Review).filter(Review.book_id == book_id).order_by(Review.created_at.desc()).all()
    result = []
    for rev in reviews:
        user = db.query(User).filter(User.id == rev.user_id).first()
        result.append({
            "id": rev.id,
            "user_id": rev.user_id,
            "book_id": rev.book_id,
            "rating": rev.rating,
            "review_text": rev.review_text,
            "created_at": rev.created_at,
            "updated_at": rev.updated_at,
            "user_name": user.name if user else "",
        })
    return result


def create_review(db: Session, user_id: int, book_id: int, data: ReviewCreate):
    book = db.query(Book).filter(Book.id == book_id).first()
    if not book:
        raise NotFoundException("Book not found")
    existing = db.query(Review).filter(Review.user_id == user_id, Review.book_id == book_id).first()
    if existing:
        raise ConflictException("You already reviewed this book")
    review = Review(user_id=user_id, book_id=book_id, rating=data.rating, review_text=data.review_text)
    db.add(review)
    db.commit()
    db.refresh(review)
    avg_rating = db.query(func.avg(Review.rating)).filter(Review.book_id == book_id).scalar()
    book.rating = round(float(avg_rating), 2) if avg_rating else 0.0
    db.commit()
    from app.services.achievement_service import check_and_award_achievements
    check_and_award_achievements(db, user_id)
    user = db.query(User).filter(User.id == user_id).first()
    return {
        "id": review.id,
        "user_id": review.user_id,
        "book_id": review.book_id,
        "rating": review.rating,
        "review_text": review.review_text,
        "created_at": review.created_at,
        "updated_at": review.updated_at,
        "user_name": user.name if user else "",
    }


def update_review(db: Session, user_id: int, review_id: int, data: ReviewUpdate):
    review = db.query(Review).filter(Review.id == review_id).first()
    if not review:
        raise NotFoundException("Review not found")
    if review.user_id != user_id:
        raise ForbiddenException("You can only edit your own reviews")
    if data.rating is not None:
        review.rating = data.rating
    if data.review_text is not None:
        review.review_text = data.review_text
    db.commit()
    db.refresh(review)
    avg_rating = db.query(func.avg(Review.rating)).filter(Review.book_id == review.book_id).scalar()
    book = db.query(Book).filter(Book.id == review.book_id).first()
    if book:
        book.rating = round(float(avg_rating), 2) if avg_rating else 0.0
        db.commit()
    user = db.query(User).filter(User.id == user_id).first()
    return {
        "id": review.id,
        "user_id": review.user_id,
        "book_id": review.book_id,
        "rating": review.rating,
        "review_text": review.review_text,
        "created_at": review.created_at,
        "updated_at": review.updated_at,
        "user_name": user.name if user else "",
    }


def delete_review(db: Session, user_id: int, review_id: int) -> None:
    review = db.query(Review).filter(Review.id == review_id).first()
    if not review:
        raise NotFoundException("Review not found")
    if review.user_id != user_id:
        raise ForbiddenException("You can only delete your own reviews")
    book_id = review.book_id
    db.delete(review)
    db.commit()
    avg_rating = db.query(func.avg(Review.rating)).filter(Review.book_id == book_id).scalar()
    book = db.query(Book).filter(Book.id == book_id).first()
    if book:
        book.rating = round(float(avg_rating), 2) if avg_rating else 0.0
        db.commit()
