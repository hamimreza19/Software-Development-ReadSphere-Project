from sqlalchemy.orm import Session
from app.models.favorite import Favorite
from app.models.book import Book
from app.schemas.favorite import FavoriteCreate
from app.utils.exceptions import NotFoundException, ConflictException


def get_favorites(db: Session, user_id: int):
    favorites = db.query(Favorite).filter(Favorite.user_id == user_id).order_by(Favorite.created_at.desc()).all()
    result = []
    for fav in favorites:
        book = db.query(Book).filter(Book.id == fav.book_id).first()
        result.append({
            "id": fav.id,
            "user_id": fav.user_id,
            "book_id": fav.book_id,
            "created_at": fav.created_at,
            "book_title": book.title if book else "",
            "book_author": book.author if book else "",
            "book_cover": book.cover_image_url if book else "",
        })
    return result


def add_favorite(db: Session, user_id: int, data: FavoriteCreate):
    existing = db.query(Favorite).filter(
        Favorite.user_id == user_id, Favorite.book_id == data.book_id
    ).first()
    if existing:
        raise ConflictException("Already in favorites")
    book = db.query(Book).filter(Book.id == data.book_id).first()
    if not book:
        raise NotFoundException("Book not found")
    fav = Favorite(user_id=user_id, book_id=data.book_id)
    db.add(fav)
    db.commit()
    db.refresh(fav)
    from app.services.achievement_service import check_and_award_achievements
    check_and_award_achievements(db, user_id)
    return fav


def remove_favorite(db: Session, user_id: int, book_id: int) -> None:
    fav = db.query(Favorite).filter(Favorite.user_id == user_id, Favorite.book_id == book_id).first()
    if not fav:
        raise NotFoundException("Favorite not found")
    db.delete(fav)
    db.commit()
