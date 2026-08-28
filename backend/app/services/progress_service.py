from sqlalchemy.orm import Session
from app.models.reading_progress import ReadingProgress
from app.models.book import Book
from app.models.notification import Notification
from app.schemas.reading_progress import ProgressCreate, ProgressUpdate
from app.utils.exceptions import NotFoundException


def get_progress(db: Session, user_id: int, book_id: int):
    prog = db.query(ReadingProgress).filter(
        ReadingProgress.user_id == user_id, ReadingProgress.book_id == book_id
    ).first()
    if not prog:
        return None
    return {
        "id": prog.id,
        "user_id": prog.user_id,
        "book_id": prog.book_id,
        "last_page_read": prog.last_page_read,
        "percentage_completed": prog.percentage_completed,
        "completed": prog.completed,
        "updated_at": prog.updated_at,
    }


def create_or_update_progress(db: Session, user_id: int, data: ProgressCreate):
    prog = db.query(ReadingProgress).filter(
        ReadingProgress.user_id == user_id, ReadingProgress.book_id == data.book_id
    ).first()
    if prog:
        prog.last_page_read = data.last_page_read
        prog.percentage_completed = data.percentage_completed
        prog.completed = data.completed
    else:
        prog = ReadingProgress(
            user_id=user_id,
            book_id=data.book_id,
            last_page_read=data.last_page_read,
            percentage_completed=data.percentage_completed,
            completed=data.completed,
        )
        db.add(prog)
    db.commit()
    db.refresh(prog)
    if prog.completed:
        book = db.query(Book).filter(Book.id == prog.book_id).first()
        notif = Notification(
            user_id=user_id,
            title="Book Completed",
            message=f"You finished reading '{book.title}'! Congratulations!",
            type="achievement",
            is_read=False,
        )
        db.add(notif)
        db.commit()
        from app.services.achievement_service import check_and_award_achievements
        check_and_award_achievements(db, user_id)
    return {
        "id": prog.id,
        "user_id": prog.user_id,
        "book_id": prog.book_id,
        "last_page_read": prog.last_page_read,
        "percentage_completed": prog.percentage_completed,
        "completed": prog.completed,
        "updated_at": prog.updated_at,
    }


def update_progress(db: Session, user_id: int, book_id: int, data: ProgressUpdate):
    prog = db.query(ReadingProgress).filter(
        ReadingProgress.user_id == user_id, ReadingProgress.book_id == book_id
    ).first()
    if not prog:
        raise NotFoundException("Reading progress not found")
    if data.last_page_read is not None:
        prog.last_page_read = data.last_page_read
    if data.percentage_completed is not None:
        prog.percentage_completed = data.percentage_completed
    if data.completed is not None:
        prog.completed = data.completed
    db.commit()
    db.refresh(prog)
    if prog.completed:
        book = db.query(Book).filter(Book.id == prog.book_id).first()
        notif = Notification(
            user_id=user_id,
            title="Book Completed",
            message=f"You finished reading '{book.title}'! Congratulations!",
            type="achievement",
            is_read=False,
        )
        db.add(notif)
        db.commit()
        from app.services.achievement_service import check_and_award_achievements
        check_and_award_achievements(db, user_id)
    return {
        "id": prog.id,
        "user_id": prog.user_id,
        "book_id": prog.book_id,
        "last_page_read": prog.last_page_read,
        "percentage_completed": prog.percentage_completed,
        "completed": prog.completed,
        "updated_at": prog.updated_at,
    }


def get_continue_reading(db: Session, user_id: int):
    progress_list = (
        db.query(ReadingProgress)
        .filter(ReadingProgress.user_id == user_id, ReadingProgress.completed == False)
        .order_by(ReadingProgress.updated_at.desc())
        .limit(10)
        .all()
    )
    result = []
    for prog in progress_list:
        book = db.query(Book).filter(Book.id == prog.book_id).first()
        if book:
            result.append({
                "book_id": prog.book_id,
                "title": book.title,
                "author": book.author,
                "cover_image_url": book.cover_image_url,
                "last_page_read": prog.last_page_read,
                "percentage_completed": prog.percentage_completed,
            })
    return result
