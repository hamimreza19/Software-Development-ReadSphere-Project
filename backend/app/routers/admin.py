from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.database import get_db
from app.dependencies import get_current_user, require_admin
from app.models.user import User
from app.models.book import Book
from app.models.category import Category
from app.models.review import Review
from app.models.reading_progress import ReadingProgress
from app.models.reading_session import ReadingSession

router = APIRouter()


@router.get("/statistics")
def get_admin_stats(db: Session = Depends(get_db), current_user: User = Depends(require_admin)):
    total_users = db.query(User).count()
    total_books = db.query(Book).count()
    total_reviews = db.query(Review).count()
    total_categories = db.query(Category).count()
    total_readers = db.query(ReadingProgress).with_entities(ReadingProgress.user_id).distinct().count()
    popular_books = (
        db.query(Book.title, func.count(ReadingProgress.id).label("count"))
        .join(ReadingProgress, Book.id == ReadingProgress.book_id)
        .group_by(Book.id).order_by(func.count(ReadingProgress.id).desc()).limit(10).all()
    )
    recent_users = (
        db.query(User.id, User.name, User.email, User.role, User.created_at)
        .order_by(User.created_at.desc()).limit(10).all()
    )
    return {
        "total_users": total_users,
        "total_books": total_books,
        "total_reviews": total_reviews,
        "total_categories": total_categories,
        "total_readers": total_readers,
        "popular_books": [{"title": p.title, "count": p.count} for p in popular_books],
        "recent_users": [{"id": u.id, "name": u.name, "email": u.email, "role": u.role, "created_at": u.created_at.isoformat() if u.created_at else None} for u in recent_users],
    }


@router.get("/users")
def get_all_users(
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    search: str = Query("", description="Search name or email"),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin),
):
    query = db.query(User)
    if search:
        query = query.filter(
            (User.name.ilike(f"%{search}%")) | (User.email.ilike(f"%{search}%"))
        )
    total = query.count()
    users = query.order_by(User.created_at.desc()).offset((page - 1) * per_page).limit(per_page).all()
    return {
        "users": [
            {"id": u.id, "name": u.name, "email": u.email, "role": u.role, "is_active": u.is_active, "created_at": u.created_at.isoformat() if u.created_at else None}
            for u in users
        ],
        "total": total,
        "page": page,
        "per_page": per_page,
        "total_pages": (total + per_page - 1) // per_page,
    }


@router.put("/users/{user_id}/role")
def change_user_role(user_id: int, role: str = Query(...), db: Session = Depends(get_db), current_user: User = Depends(require_admin)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        return {"error": "User not found"}
    if role not in ("reader", "admin", "super_admin"):
        return {"error": "Invalid role"}
    user.role = role
    db.commit()
    return {"message": f"User role changed to {role}"}


@router.put("/users/{user_id}/toggle-active")
def toggle_user_active(user_id: int, db: Session = Depends(get_db), current_user: User = Depends(require_admin)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        return {"error": "User not found"}
    user.is_active = not user.is_active
    db.commit()
    return {"message": f"User {'activated' if user.is_active else 'deactivated'}", "is_active": user.is_active}


@router.delete("/users/{user_id}")
def delete_user(user_id: int, db: Session = Depends(get_db), current_user: User = Depends(require_admin)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        return {"error": "User not found"}
    if user.id == current_user.id:
        return {"error": "Cannot delete yourself"}
    db.delete(user)
    db.commit()
    return {"message": "User deleted"}


@router.get("/books")
def get_all_books_admin(
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    search: str = Query(""),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin),
):
    query = db.query(Book)
    if search:
        query = query.filter(
            (Book.title.ilike(f"%{search}%")) | (Book.author.ilike(f"%{search}%"))
        )
    total = query.count()
    books = query.order_by(Book.created_at.desc()).offset((page - 1) * per_page).limit(per_page).all()
    return {
        "books": [
            {"id": b.id, "title": b.title, "author": b.author, "rating": b.rating, "total_pages": b.total_pages, "status": b.status}
            for b in books
        ],
        "total": total,
        "page": page,
        "per_page": per_page,
        "total_pages": (total + per_page - 1) // per_page,
    }


@router.delete("/books/{book_id}")
def delete_book(book_id: int, db: Session = Depends(get_db), current_user: User = Depends(require_admin)):
    book = db.query(Book).filter(Book.id == book_id).first()
    if not book:
        return {"error": "Book not found"}
    db.delete(book)
    db.commit()
    return {"message": "Book deleted"}


@router.get("/analytics")
def get_analytics(db: Session = Depends(get_db), current_user: User = Depends(require_admin)):
    total_sessions = db.query(ReadingSession).count()
    total_reading_time = db.query(func.coalesce(func.sum(ReadingSession.duration_seconds), 0)).scalar()
    books_completed = db.query(ReadingProgress).filter(ReadingProgress.completed == True).count()
    avg_rating = db.query(func.coalesce(func.avg(Review.rating), 0)).scalar()
    daily_active = (
        db.query(func.date(ReadingSession.started_at), func.count(func.distinct(ReadingSession.user_id)))
        .group_by(func.date(ReadingSession.started_at))
        .order_by(func.date(ReadingSession.started_at).desc()).limit(7).all()
    )
    return {
        "total_sessions": total_sessions,
        "total_reading_time": total_reading_time,
        "books_completed": books_completed,
        "average_rating": round(float(avg_rating), 2),
        "daily_active_users": [{"date": str(d.date) if d.date else None, "users": d[1]} for d in daily_active],
    }
