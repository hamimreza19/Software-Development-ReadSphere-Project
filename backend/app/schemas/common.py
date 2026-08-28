from pydantic import BaseModel
from typing import Optional, List, Any
from datetime import datetime


class PaginationParams(BaseModel):
    page: int = 1
    per_page: int = 12
    search: Optional[str] = None
    category: Optional[str] = None
    author: Optional[str] = None
    rating: Optional[float] = None
    sort_by: Optional[str] = "created_at"
    sort_order: Optional[str] = "desc"


class PaginatedResponse(BaseModel):
    items: List[Any]
    total: int
    page: int
    per_page: int
    total_pages: int
