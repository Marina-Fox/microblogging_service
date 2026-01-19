from typing import List

from pydantic import BaseModel

from .error import APISuccess


class UserFollow(BaseModel):
    """Схема подписчиков"""

    id: int
    name: str


class UserResponse(BaseModel):
    """Схема отдачи пользователя"""

    id: int
    name: str
    followers: List[UserFollow] = []
    following: List[UserFollow] = []


class APIResponseUser(APISuccess):
    """Схема успешного ответа для получения пользователей"""

    user: UserResponse
