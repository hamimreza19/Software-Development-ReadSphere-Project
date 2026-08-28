from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime


class CartAddRequest(BaseModel):
    book_id: int
    quantity: int = 1


class CartUpdateRequest(BaseModel):
    quantity: int


class CartItemResponse(BaseModel):
    id: int
    book_id: int
    book_title: str = ""
    book_author: str = ""
    book_cover: Optional[str] = None
    book_price: float = 0.0
    quantity: int = 1
    subtotal: float = 0.0
    created_at: datetime

    class Config:
        from_attributes = True


class CartResponse(BaseModel):
    items: List[CartItemResponse] = []
    total_items: int = 0
    total_price: float = 0.0


class CheckoutRequest(BaseModel):
    payment_method: str = "card"


class OrderItemResponse(BaseModel):
    id: int
    book_id: int
    book_title: str = ""
    book_author: str = ""
    book_cover: Optional[str] = None
    price: float = 0.0
    quantity: int = 1

    class Config:
        from_attributes = True


class OrderResponse(BaseModel):
    id: int
    total_price: float
    status: str
    payment_method: str
    items: List[OrderItemResponse] = []
    item_count: int = 0
    created_at: datetime

    class Config:
        from_attributes = True


class OrderListResponse(BaseModel):
    id: int
    total_price: float
    status: str
    payment_method: str
    item_count: int = 0
    created_at: datetime

    class Config:
        from_attributes = True
