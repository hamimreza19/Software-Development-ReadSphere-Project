from pydantic import BaseModel
from datetime import datetime


class HighlightCreate(BaseModel):
    book_id: int
    page_number: int
    selected_text: str


class HighlightResponse(BaseModel):
    id: int
    user_id: int
    book_id: int
    page_number: int
    selected_text: str
    created_at: datetime

    class Config:
        from_attributes = True
