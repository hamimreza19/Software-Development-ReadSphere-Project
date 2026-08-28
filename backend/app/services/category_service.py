from sqlalchemy.orm import Session
from sqlalchemy import func
from app.models.category import Category
from app.models.book import Book
from app.schemas.category import CategoryCreate, CategoryUpdate
from app.utils.exceptions import NotFoundException, ConflictException


def get_categories(db: Session):
    categories = db.query(Category).all()
    result = []
    for cat in categories:
        book_count = db.query(Book).filter(Book.category_id == cat.id, Book.status == "active").count()
        result.append({
            "id": cat.id,
            "name": cat.name,
            "description": cat.description,
            "book_count": book_count,
            "created_at": cat.created_at,
        })
    return result


def get_category_by_id(db: Session, category_id: int) -> Category:
    cat = db.query(Category).filter(Category.id == category_id).first()
    if not cat:
        raise NotFoundException("Category not found")
    return cat


def create_category(db: Session, data: CategoryCreate) -> Category:
    existing = db.query(Category).filter(Category.name == data.name).first()
    if existing:
        raise ConflictException("Category already exists")
    cat = Category(**data.model_dump())
    db.add(cat)
    db.commit()
    db.refresh(cat)
    return cat


def update_category(db: Session, category_id: int, data: CategoryUpdate) -> Category:
    cat = db.query(Category).filter(Category.id == category_id).first()
    if not cat:
        raise NotFoundException("Category not found")
    if data.name and data.name != cat.name:
        existing = db.query(Category).filter(Category.name == data.name, Category.id != category_id).first()
        if existing:
            raise ConflictException("Category name already exists")
    if data.name is not None:
        cat.name = data.name
    if data.description is not None:
        cat.description = data.description
    db.commit()
    db.refresh(cat)
    return cat


def delete_category(db: Session, category_id: int) -> None:
    cat = db.query(Category).filter(Category.id == category_id).first()
    if not cat:
        raise NotFoundException("Category not found")
    book_count = db.query(Book).filter(Book.category_id == category_id, Book.status == "active").count()
    if book_count > 0:
        from app.utils.exceptions import BadRequestException
        raise BadRequestException("Cannot delete category with active books")
    db.delete(cat)
    db.commit()
