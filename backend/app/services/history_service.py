from sqlalchemy.orm import Session
from app.models.reading_history import ReadingHistory
from app.models.book import Book
from app.schemas.reading_history import HistoryCreate


def get_reading_history(db: Session, user_id: int):
    history = (
        db.query(ReadingHistory)
        .filter(ReadingHistory.user_id == user_id)
        .order_by(ReadingHistory.last_read_at.desc())
        .all()
    )
    result = []
    for h in history:
        book = db.query(Book).filter(Book.id == h.book_id).first()
        result.append({
            "id": h.id,
            "user_id": h.user_id,
            "book_id": h.book_id,
            "started_at": h.started_at,
            "last_read_at": h.last_read_at,
            "completed": h.completed,
            "book_title": book.title if book else "",
            "book_author": book.author if book else "",
            "book_cover": book.cover_image_url if book else "",
        })
    return result


def add_to_history(db: Session, user_id: int, data: HistoryCreate):
    existing = (
        db.query(ReadingHistory)
        .filter(ReadingHistory.user_id == user_id, ReadingHistory.book_id == data.book_id)
        .first()
    )
    if existing:
        from sqlalchemy import func
        from datetime import datetime
        existing.last_read_at = datetime.utcnow()
        db.commit()
        db.refresh(existing)
        return existing
    history = ReadingHistory(user_id=user_id, book_id=data.book_id)
    db.add(history)
    db.commit()
    db.refresh(history)
    return history
