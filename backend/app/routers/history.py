from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas.reading_history import HistoryCreate
from app.services import history_service
from app.dependencies import get_current_user
from app.models.user import User

router = APIRouter()


@router.get("")
def list_history(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return history_service.get_reading_history(db, current_user.id)


@router.post("")
def add_history(data: HistoryCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return history_service.add_to_history(db, current_user.id, data)
