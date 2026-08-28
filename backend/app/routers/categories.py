from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas.category import CategoryCreate, CategoryUpdate
from app.services import category_service
from app.dependencies import get_current_user, require_admin
from app.models.user import User

router = APIRouter()


@router.get("")
def list_categories(db: Session = Depends(get_db)):
    return category_service.get_categories(db)


@router.post("")
def create_category(data: CategoryCreate, db: Session = Depends(get_db), current_user: User = Depends(require_admin)):
    return category_service.create_category(db, data)


@router.put("/{category_id}")
def update_category(category_id: int, data: CategoryUpdate, db: Session = Depends(get_db), current_user: User = Depends(require_admin)):
    return category_service.update_category(db, category_id, data)


@router.delete("/{category_id}")
def delete_category(category_id: int, db: Session = Depends(get_db), current_user: User = Depends(require_admin)):
    category_service.delete_category(db, category_id)
    return {"message": "Category deleted successfully"}
