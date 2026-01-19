from pydantic import BaseModel, Field
from typing import Optional, List

class UserFollow(BaseModel):
    id: int
    name: str

class UserResponse(BaseModel):
    """Схема отачи пользователя"""
    id: int
    name: str
    followers: List[UserFollow]
    following: List[UserFollow]

class APIResponse(BaseModel):
    result: bool
    user: UserResponse
