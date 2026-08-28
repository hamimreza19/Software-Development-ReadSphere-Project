from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class ProgressCreate(BaseModel):
    book_id: int
    last_page_read: int
    percentage_completed: float = 0.0
    completed: bool = False


class ProgressUpdate(BaseModel):
    last_page_read: Optional[int] = None
    percentage_completed: Optional[float] = None
    completed: Optional[bool] = None


class ProgressResponse(BaseModel):
    id: int
    user_id: int
    book_id: int
    last_page_read: int
    percentage_completed: float
    completed: bool
    updated_at: datetime

    class Config:
        from_attributes = True
