from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class ReviewCreate(BaseModel):
    rating: int
    review_text: Optional[str] = None


class ReviewUpdate(BaseModel):
    rating: Optional[int] = None
    review_text: Optional[str] = None


class ReviewResponse(BaseModel):
    id: int
    user_id: int
    book_id: int
    rating: int
    review_text: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    user_name: str = ""

    class Config:
        from_attributes = True
