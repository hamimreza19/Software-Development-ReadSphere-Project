from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime, date


class NotificationResponse(BaseModel):
    id: int
    user_id: int
    title: str
    message: str
    type: str
    is_read: bool
    created_at: datetime

    class Config:
        from_attributes = True


class ReadingGoalCreate(BaseModel):
    goal_type: str
    target_books: int
    start_date: date
    end_date: date


class ReadingGoalResponse(BaseModel):
    id: int
    user_id: int
    goal_type: str
    target_books: int
    completed_books: int
    start_date: date
    end_date: date

    class Config:
        from_attributes = True


class AchievementResponse(BaseModel):
    id: int
    name: str
    description: str
    icon: Optional[str] = None
    earned_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class StatisticsResponse(BaseModel):
    total_books_read: int = 0
    total_pages_read: int = 0
    total_reading_time: int = 0
    total_reviews: int = 0
    average_rating: float = 0.0
    reading_streak: int = 0
    current_month_books: int = 0
    current_month_pages: int = 0


class ReadingStatisticsResponse(BaseModel):
    daily_stats: List[dict] = []
    weekly_stats: List[dict] = []
    monthly_stats: List[dict] = []
    genre_distribution: List[dict] = []


class LeaderboardResponse(BaseModel):
    user_id: int
    user_name: str
    books_read: int
    total_pages: int
    total_time: int
