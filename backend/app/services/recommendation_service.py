from sqlalchemy.orm import Session
from sqlalchemy import func
from app.models.reading_progress import ReadingProgress
from app.models.favorite import Favorite
from app.models.book import Book
from app.models.category import Category
from app.models.reading_history import ReadingHistory


def get_recommendations(db: Session, user_id: int):
    favorites = db.query(Favorite).filter(Favorite.user_id == user_id).all()
    fav_book_ids = [f.book_id for f in favorites]
    completed = db.query(ReadingProgress).filter(
        ReadingProgress.user_id == user_id, ReadingProgress.completed == True
    ).all()
    completed_book_ids = [p.book_id for p in completed]
    exclude_ids = list(set(fav_book_ids + completed_book_ids))
    category_ids = []
    if fav_book_ids:
        fav_books = db.query(Book).filter(Book.id.in_(fav_book_ids)).all()
        category_ids = list(set([b.category_id for b in fav_books]))
    recommendations = []
    if category_ids:
        rec_books = (
            db.query(Book)
            .filter(
                Book.status == "active",
                Book.category_id.in_(category_ids),
                ~Book.id.in_(exclude_ids) if exclude_ids else True,
            )
            .order_by(Book.rating.desc())
            .limit(10)
            .all()
        )
        recommendations.extend(rec_books)
    if len(recommendations) < 10:
        more_books = (
            db.query(Book)
            .filter(
                Book.status == "active",
                ~Book.id.in_(exclude_ids + [b.id for b in recommendations]) if (exclude_ids or recommendations) else True,
            )
            .order_by(func.random())
            .limit(10 - len(recommendations))
            .all()
        )
        recommendations.extend(more_books)
    result = []
    for book in recommendations[:10]:
        result.append({
            "id": book.id,
            "title": book.title,
            "author": book.author,
            "cover_image_url": book.cover_image_url,
            "rating": book.rating,
            "category_name": book.category.name if book.category else None,
        })
    return result


def get_random_book(db: Session):
    import random
    books = db.query(Book).filter(Book.status == "active").all()
    if not books:
        return None
    book = random.choice(books)
    return {
        "id": book.id,
        "title": book.title,
        "author": book.author,
        "cover_image_url": book.cover_image_url,
        "rating": book.rating,
    }
