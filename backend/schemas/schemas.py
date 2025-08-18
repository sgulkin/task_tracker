from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from database.models import TaskStatus

# User schemas
class UserBase(BaseModel):
    telegram_id: int
    name: str

class UserCreate(UserBase):
    pass

class UserResponse(UserBase):
    id: int

    class Config:
        from_attributes = True

# Category schemas
class CategoryBase(BaseModel):
    name: str

class CategoryCreate(CategoryBase):
    user_id: int

class CategoryResponse(CategoryBase):
    id: int
    user_id: int

    class Config:
        from_attributes = True

# Task schemas
class TaskBase(BaseModel):
    title: str
    description: Optional[str] = None
    due_date: datetime
    recurrence_rule: Optional[str] = None

class TaskCreate(TaskBase):
    user_id: int
    category_id: Optional[int] = None

class TaskUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    due_date: Optional[datetime] = None
    category_id: Optional[int] = None
    status: Optional[TaskStatus] = None
    recurrence_rule: Optional[str] = None

class TaskResponse(TaskBase):
    id: int
    user_id: int
    category_id: Optional[int] = None
    status: TaskStatus
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True

# PostponeLog schemas
class PostponeLogBase(BaseModel):
    postponed_until: datetime

class PostponeLogCreate(PostponeLogBase):
    task_id: int

class PostponeLogResponse(PostponeLogBase):
    id: int
    task_id: int
    created_at: datetime

    class Config:
        from_attributes = True
