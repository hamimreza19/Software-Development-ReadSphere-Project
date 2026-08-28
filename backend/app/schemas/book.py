from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class BookCreate(BaseModel):
    title: str
    author: str
    category_id: int
    description: Optional[str] = None
    cover_image_url: Optional[str] = None
    content: str
    price: float = 0.0
    total_pages: int
    estimated_reading_time: Optional[int] = None


class BookUpdate(BaseModel):
    title: Optional[str] = None
    author: Optional[str] = None
    category_id: Optional[int] = None
    description: Optional[str] = None
    cover_image_url: Optional[str] = None
    content: Optional[str] = None
    price: Optional[float] = None
    total_pages: Optional[int] = None
    estimated_reading_time: Optional[int] = None
    status: Optional[str] = None


class BookResponse(BaseModel):
    id: int
    title: str
    author: str
    category_id: int
    category_name: Optional[str] = None
    description: Optional[str] = None
    cover_image_url: Optional[str] = None
    content: Optional[str] = None
    price: float = 0.0
    rating: float
    total_pages: int
    estimated_reading_time: Optional[int] = None
    status: str
    created_at: datetime
    updated_at: datetime
    is_favorited: Optional[bool] = False
    is_bookmarked: Optional[bool] = False
    is_purchased: Optional[bool] = False
    progress_percentage: Optional[float] = 0.0

    class Config:
        from_attributes = True


class BookListResponse(BaseModel):
    id: int
    title: str
    author: str
    category_id: int
    category_name: Optional[str] = None
    description: Optional[str] = None
    cover_image_url: Optional[str] = None
    price: float = 0.0
    rating: float
    total_pages: int
    estimated_reading_time: Optional[int] = None
    status: str
    created_at: datetime
    is_favorited: Optional[bool] = False
    is_bookmarked: Optional[bool] = False
    is_purchased: Optional[bool] = False
    progress_percentage: Optional[float] = 0.0

    class Config:
        from_attributes = True


class BookImportItem(BaseModel):
    title: str
    author: str
    category: str
    description: Optional[str] = None
    cover_image_url: Optional[str] = None
    content: str
    total_pages: int
    estimated_reading_time: Optional[int] = None


class BookImportRequest(BaseModel):
    books: list[BookImportItem]
