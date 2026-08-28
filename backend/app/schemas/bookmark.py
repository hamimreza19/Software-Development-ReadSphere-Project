from pydantic import BaseModel
from datetime import datetime


class BookmarkCreate(BaseModel):
    book_id: int
    page_number: int


class BookmarkResponse(BaseModel):
    id: int
    user_id: int
    book_id: int
    page_number: int
    created_at: datetime
    book_title: str = ""
    book_author: str = ""
    book_cover: str = ""

    class Config:
        from_attributes = True
