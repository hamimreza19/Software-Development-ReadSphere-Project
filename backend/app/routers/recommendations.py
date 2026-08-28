from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.services import recommendation_service
from app.dependencies import get_current_user
from app.models.user import User

router = APIRouter()


@router.get("")
def get_recommendations(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return recommendation_service.get_recommendations(db, current_user.id)


@router.get("/random")
def get_random_book(db: Session = Depends(get_db)):
    return recommendation_service.get_random_book(db)
