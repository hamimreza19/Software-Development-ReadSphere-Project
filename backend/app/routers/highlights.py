from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import Optional
from app.database import get_db
from app.schemas.highlight import HighlightCreate
from app.services import highlight_service
from app.dependencies import get_current_user
from app.models.user import User

router = APIRouter()


@router.get("")
def list_highlights(
    book_id: Optional[int] = Query(None),
    page: Optional[int] = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return highlight_service.get_highlights(db, current_user.id, book_id, page)


@router.post("")
def add_highlight(
    data: HighlightCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return highlight_service.add_highlight(db, current_user.id, data)


@router.delete("/{highlight_id}")
def remove_highlight(
    highlight_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    highlight_service.delete_highlight(db, current_user.id, highlight_id)
    return {"message": "Highlight removed"}
