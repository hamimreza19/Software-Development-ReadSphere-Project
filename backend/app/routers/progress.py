from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas.reading_progress import ProgressCreate, ProgressUpdate
from app.services import progress_service
from app.dependencies import get_current_user
from app.models.user import User

router = APIRouter()


@router.get("/continue-reading")
def continue_reading(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return progress_service.get_continue_reading(db, current_user.id)


@router.get("/{book_id}")
def get_progress(book_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return progress_service.get_progress(db, current_user.id, book_id)


@router.post("")
def create_progress(data: ProgressCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return progress_service.create_or_update_progress(db, current_user.id, data)


@router.put("/{book_id}")
def update_progress(book_id: int, data: ProgressUpdate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return progress_service.update_progress(db, current_user.id, book_id, data)
