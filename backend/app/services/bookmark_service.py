from sqlalchemy.orm import Session
from app.models.bookmark import Bookmark
from app.models.book import Book
from app.schemas.bookmark import BookmarkCreate
from app.utils.exceptions import NotFoundException, ConflictException


def get_bookmarks(db: Session, user_id: int):
    bookmarks = db.query(Bookmark).filter(Bookmark.user_id == user_id).order_by(Bookmark.created_at.desc()).all()
    result = []
    for bm in bookmarks:
        book = db.query(Book).filter(Book.id == bm.book_id).first()
        result.append({
            "id": bm.id,
            "user_id": bm.user_id,
            "book_id": bm.book_id,
            "page_number": bm.page_number,
            "created_at": bm.created_at,
            "book_title": book.title if book else "",
            "book_author": book.author if book else "",
            "book_cover": book.cover_image_url if book else "",
        })
    return result


def add_bookmark(db: Session, user_id: int, data: BookmarkCreate):
    existing = db.query(Bookmark).filter(
        Bookmark.user_id == user_id, Bookmark.book_id == data.book_id, Bookmark.page_number == data.page_number
    ).first()
    if existing:
        raise ConflictException("Bookmark already exists")
    book = db.query(Book).filter(Book.id == data.book_id).first()
    if not book:
        raise NotFoundException("Book not found")
    bm = Bookmark(user_id=user_id, book_id=data.book_id, page_number=data.page_number)
    db.add(bm)
    db.commit()
    db.refresh(bm)
    return bm


def remove_bookmark(db: Session, user_id: int, book_id: int) -> None:
    bm = db.query(Bookmark).filter(Bookmark.user_id == user_id, Bookmark.book_id == book_id).first()
    if not bm:
        raise NotFoundException("Bookmark not found")
    db.delete(bm)
    db.commit()
