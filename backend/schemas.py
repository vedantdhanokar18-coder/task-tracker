from pydantic import BaseModel, EmailStr, Field
from datetime import date
from typing import Optional
from .models import Priority

class Credentials(BaseModel):
    email: EmailStr
    password: str = Field(min_length=6, max_length=100)
class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
class ListCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
class ListOut(BaseModel):
    id: int
    name: str
    class Config: from_attributes = True
class TaskCreate(BaseModel):
    title: str = Field(min_length=1, max_length=250)
    priority: Priority = Priority.medium
    due_date: Optional[date] = None
class TaskUpdate(BaseModel):
    title: Optional[str] = Field(default=None, min_length=1, max_length=250)
    done: Optional[bool] = None
    priority: Optional[Priority] = None
    due_date: Optional[date] = None
class TaskOut(BaseModel):
    id: int
    title: str
    done: bool
    priority: Priority
    due_date: Optional[date]
    list_id: int
    class Config: from_attributes = True
