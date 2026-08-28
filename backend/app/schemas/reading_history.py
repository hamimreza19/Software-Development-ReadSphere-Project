from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class HistoryCreate(BaseModel):
    book_id: int


class HistoryResponse(BaseModel):
    id: int
    user_id: int
    book_id: int
    started_at: datetime
    last_read_at: datetime
    completed: bool
    book_title: str = ""
    book_author: str = ""
    book_cover: str = ""

    class Config:
        from_attributes = True
