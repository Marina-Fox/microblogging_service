from typing import List

from pydantic import BaseModel

from .response import APISuccess


class UserBase(BaseModel):
    """Базовая схема пользователя"""

    id: int
    name: str


class UserResponse(UserBase):
    """Схема отдачи пользователя"""

    followers: List[UserBase] = []
    following: List[UserBase] = []


class APIResponseUser(APISuccess):
    """Схема успешного ответа для получения пользователей"""

    user: UserResponse
