from sqlalchemy import Column, Integer, Boolean, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base


class ReadingHistory(Base):
    __tablename__ = "reading_history"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    book_id = Column(Integer, ForeignKey("books.id"), nullable=False)
    started_at = Column(DateTime, server_default=func.now(), nullable=False)
    last_read_at = Column(DateTime, server_default=func.now(), onupdate=func.now(), nullable=False)
    completed = Column(Boolean, default=False)

    user = relationship("User", back_populates="reading_history")
    book = relationship("Book", back_populates="reading_history")
