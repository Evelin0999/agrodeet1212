# app/schemas.py
from pydantic import BaseModel, EmailStr
from typing import Optional, List
from datetime import datetime

# user schemas
class UserCreate(BaseModel):
    username: str
    email: EmailStr
    password: str

class UserOut(BaseModel):
    id: int
    username: str
    email: EmailStr
    bio: Optional[str] = None
    role: str
    is_active: bool
    created_at: datetime

    class Config:
        orm_mode = True

class UserUpdate(BaseModel):
    bio: Optional[str] = None
    username: Optional[str] = None

# auth
class Token(BaseModel):
    access_token: str
    token_type: str

# post schemas
class PostImageOut(BaseModel):
    id: int
    path: str
    class Config:
        orm_mode = True

class PostCreate(BaseModel):
    content: str

class PostUpdate(BaseModel):
    content: Optional[str] = None
    is_active: Optional[bool] = None

class PostOut(BaseModel):
    id: int
    content: str
    owner_id: int
    is_active: bool
    created_at: datetime
    images: List[PostImageOut] = []

    class Config:
        orm_mode = True

# comment schemas
class CommentCreate(BaseModel):
    content: str

class CommentOut(BaseModel):
    id: int
    content: str
    author_id: int
    post_id: int
    created_at: datetime
    class Config:
        orm_mode = True

# report schemas
class ReportCreate(BaseModel):
    reported_user_id: int
    reason: str
    details: Optional[str] = None

class ReportOut(BaseModel):
    id: int
    reporter_id: Optional[int]
    reported_user_id: int
    reason: str
    details: Optional[str]
    resolved: bool
    created_at: datetime
    class Config:
        orm_mode = True
