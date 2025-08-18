from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Enum
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import enum
from database.database import Base

class TaskStatus(enum.Enum):
    active = "active"
    completed = "completed"
    postponed = "postponed"
    overdue = "overdue"

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    telegram_id = Column(Integer, unique=True, index=True)
    name = Column(String, index=True)

    # Отношения
    categories = relationship("Category", back_populates="user")
    tasks = relationship("Task", back_populates="user")

class Category(Base):
    __tablename__ = "categories"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    name = Column(String, index=True)

    # Отношения
    user = relationship("User", back_populates="categories")
    tasks = relationship("Task", back_populates="category")

class Task(Base):
    __tablename__ = "tasks"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    category_id = Column(Integer, ForeignKey("categories.id"), nullable=True)
    title = Column(String, index=True)
    description = Column(Text, nullable=True)
    due_date = Column(DateTime)
    status = Column(Enum(TaskStatus), default=TaskStatus.active)
    recurrence_rule = Column(String, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Отношения
    user = relationship("User", back_populates="tasks")
    category = relationship("Category", back_populates="tasks")
    postpone_logs = relationship("PostponeLog", back_populates="task")

class PostponeLog(Base):
    __tablename__ = "postpone_logs"

    id = Column(Integer, primary_key=True, index=True)
    task_id = Column(Integer, ForeignKey("tasks.id"))
    postponed_until = Column(DateTime)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Отношения
    task = relationship("Task", back_populates="postpone_logs")
