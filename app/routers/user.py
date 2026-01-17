from typing import Dict
from fastapi import APIRouter


router = APIRouter(
    prefix="/users",
    tags=["users"],
    # dependencies=pass,    # зависимости, которые нужны при каждом обращении
    # responses=pass      # общие ответы
)


@router.post("/{id_user}/follow")
async def post_follow(id_user: int):
    """Подписаться на другого пользователя"""
    pass

@router.delete("/{id_user}/follow")
async def delete_follow(id_user: int):
    """Отписаться от другого пользователя"""
    pass

@router.get("/me")
async def get_self_user():
    """Получить информацию о своем профиле"""
    pass

@router.get("/{id_user}")
async def get_user(id_user: int):
    """Получить информацию о произвольном пользователе"""
    pass
