from sqlalchemy.orm import Session
from app.models.highlight import Highlight
from app.models.book import Book
from app.schemas.highlight import HighlightCreate
from app.utils.exceptions import NotFoundException


def get_highlights(db: Session, user_id: int, book_id: int = None, page: int = None):
    query = db.query(Highlight).filter(Highlight.user_id == user_id)
    if book_id is not None:
        query = query.filter(Highlight.book_id == book_id)
    if page is not None:
        query = query.filter(Highlight.page_number == page)
    highlights = query.order_by(Highlight.created_at.desc()).all()
    return [
        {
            "id": h.id,
            "user_id": h.user_id,
            "book_id": h.book_id,
            "page_number": h.page_number,
            "selected_text": h.selected_text,
            "created_at": h.created_at,
        }
        for h in highlights
    ]


def add_highlight(db: Session, user_id: int, data: HighlightCreate):
    book = db.query(Book).filter(Book.id == data.book_id).first()
    if not book:
        raise NotFoundException("Book not found")
    h = Highlight(user_id=user_id, book_id=data.book_id, page_number=data.page_number, selected_text=data.selected_text)
    db.add(h)
    db.commit()
    db.refresh(h)
    return {
        "id": h.id,
        "user_id": h.user_id,
        "book_id": h.book_id,
        "page_number": h.page_number,
        "selected_text": h.selected_text,
        "created_at": h.created_at,
    }


def delete_highlight(db: Session, user_id: int, highlight_id: int):
    h = db.query(Highlight).filter(Highlight.id == highlight_id, Highlight.user_id == user_id).first()
    if not h:
        raise NotFoundException("Highlight not found")
    db.delete(h)
    db.commit()
