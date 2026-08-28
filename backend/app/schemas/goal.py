from pydantic import BaseModel
from typing import Optional
from datetime import date


class GoalCreate(BaseModel):
    goal_type: str  # "monthly" or "yearly"
    target_books: int


class GoalUpdate(BaseModel):
    target_books: int


class GoalResponse(BaseModel):
    id: int
    user_id: int
    goal_type: str
    target_books: int
    completed_books: int
    start_date: date
    end_date: date

    class Config:
        from_attributes = True
