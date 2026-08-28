from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import date, datetime
from calendar import monthrange
import calendar

from app.database import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.models.reading_goal import ReadingGoal
from app.models.reading_progress import ReadingProgress
from app.schemas.goal import GoalCreate, GoalUpdate, GoalResponse

router = APIRouter()


def _get_month_range(d: date):
    start = d.replace(day=1)
    last_day = calendar.monthrange(d.year, d.month)[1]
    end = d.replace(day=last_day)
    return start, end


def _get_year_range(d: date):
    return date(d.year, 1, 1), date(d.year, 12, 31)


def _count_completed_books(db: Session, user_id: int, start: date, end: date) -> int:
    return db.query(ReadingProgress).filter(
        ReadingProgress.user_id == user_id,
        ReadingProgress.completed == True,
        ReadingProgress.updated_at >= datetime.combine(start, datetime.min.time()),
        ReadingProgress.updated_at <= datetime.combine(end, datetime.max.time()),
    ).count()


@router.get("", response_model=list[GoalResponse])
def get_goals(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    today = date.today()
    goals = db.query(ReadingGoal).filter(
        ReadingGoal.user_id == current_user.id,
        ReadingGoal.end_date >= today,
    ).all()
    result = []
    for g in goals:
        g.completed_books = _count_completed_books(db, current_user.id, g.start_date, g.end_date)
        db.commit()
        result.append(g)
    return result


@router.post("", response_model=GoalResponse)
def create_or_update_goal(data: GoalCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    today = date.today()

    if data.goal_type == "monthly":
        start, end = _get_month_range(today)
    elif data.goal_type == "yearly":
        start, end = _get_year_range(today)
    else:
        raise HTTPException(status_code=400, detail="goal_type must be 'monthly' or 'yearly'")

    existing = db.query(ReadingGoal).filter(
        ReadingGoal.user_id == current_user.id,
        ReadingGoal.goal_type == data.goal_type,
        ReadingGoal.end_date >= today,
    ).first()

    if existing:
        existing.target_books = data.target_books
        existing.completed_books = _count_completed_books(db, current_user.id, existing.start_date, existing.end_date)
        db.commit()
        db.refresh(existing)
        return existing

    goal = ReadingGoal(
        user_id=current_user.id,
        goal_type=data.goal_type,
        target_books=data.target_books,
        completed_books=_count_completed_books(db, current_user.id, start, end),
        start_date=start,
        end_date=end,
    )
    db.add(goal)
    db.commit()
    db.refresh(goal)
    return goal


@router.put("/{goal_id}", response_model=GoalResponse)
def update_goal(goal_id: int, data: GoalUpdate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    goal = db.query(ReadingGoal).filter(
        ReadingGoal.id == goal_id,
        ReadingGoal.user_id == current_user.id,
    ).first()
    if not goal:
        raise HTTPException(status_code=404, detail="Goal not found")
    goal.target_books = data.target_books
    goal.completed_books = _count_completed_books(db, current_user.id, goal.start_date, goal.end_date)
    db.commit()
    db.refresh(goal)
    return goal
