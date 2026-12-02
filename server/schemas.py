from datetime import date, datetime
from typing import Literal, Optional

from pydantic import BaseModel, EmailStr, Field

Role = Literal["admin", "secretary", "user"]


# ---------- Users ----------
class UserCreate(BaseModel):
    """Used by POST /register - no role here, registration always gives the 'user' role."""
    name: str
    email: EmailStr
    userName: str
    password: str = Field(min_length=6)


class AdminUserCreate(UserCreate):
    """Used by POST /users (admin only) - can choose a role."""
    role: Role = "user"
    is_active: bool = True

class RoleUpdate(BaseModel):
    role: Role

class UserResponse(BaseModel):
    id: int
    name: str
    email: EmailStr
    userName: Optional[str] = None
    role: str

    class Config:
        from_attributes = True


class UserOut(BaseModel):
    id: int
    name: str
    email: EmailStr
    role: str
    is_active: bool
    created_at: datetime
    userName: Optional[str] = None

    class Config:
        from_attributes = True


# ---------- Auth ----------
class UserLogin(BaseModel):
    email: EmailStr
    password: str


class Token(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class RefreshRequest(BaseModel):
    refresh_token: str


class AccessToken(BaseModel):
    access_token: str
    token_type: str = "bearer"


# ---------- Projects ----------
class ProjectCreate(BaseModel):
    name: str
    description: Optional[str] = None
    owner_id: Optional[int] = None  # only an admin may set this


class ProjectOut(BaseModel):
    id: int
    name: str
    description: Optional[str] = None
    created_at: datetime
    owner_id: Optional[int] = None

    class Config:
        from_attributes = True


# ---------- Tasks ----------
class TaskCreate(BaseModel):
    title: str
    description: Optional[str] = None
    status: Optional[str] = "todo"
    priority: Optional[str] = "low"
    user_id: Optional[int] = None  # only an admin may set this
    project_id: Optional[int] = None
    due_date: date
    estimated_hours: int


class TaskUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    status: Optional[str] = None
    priority: Optional[str] = None
    user_id: Optional[int] = None
    project_id: Optional[int] = None
    due_date: Optional[date] = None
    estimated_hours: Optional[int] = None


class TaskOut(BaseModel):
    id: int
    title: str
    description: Optional[str] = None
    status: str
    priority: str
    user_id: Optional[int] = None
    project_id: Optional[int] = None
    created_at: datetime
    due_date: Optional[date] = None
    estimated_hours: Optional[int] = None

    class Config:
        from_attributes = True


# ---------- Comments ----------
class CommentCreate(BaseModel):
    content: str
    task_id: int


class CommentOut(BaseModel):
    id: int
    content: str
    task_id: int
    user_id: int
    created_at: datetime

    class Config:
        from_attributes = True