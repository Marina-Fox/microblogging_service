from typing import Union

from fastapi import APIRouter, Depends, Path
from sqlalchemy import delete, insert, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from ..db import get_session
from ..dependencies import api_key_verify
from ..models import User, follow_table
from ..schemes import APIError, APIResponseUser, APISuccess, UserResponse

router = APIRouter(
    prefix="/users", tags=["users"], dependencies=[Depends(api_key_verify)]
)


@router.get("/me", response_model=APIResponseUser)
async def get_self_user(
    user: User = Depends(api_key_verify), session: AsyncSession = Depends(get_session)
):
    """Получить информацию о своем профиле"""
    result = await session.execute(
        select(User)
        .options(selectinload(User.followers), selectinload(User.following))
        .where(User.id == user.id)
    )
    get_user = result.scalar_one()
    return APIResponseUser(user=UserResponse.model_validate(get_user.model_dump()))


@router.get("/{id_user}", response_model=APIResponseUser)
async def get_user(id_user: int, session: AsyncSession = Depends(get_session)):
    """Получить информацию о произвольном пользователе"""
    result = await session.execute(
        select(User)
        .options(selectinload(User.followers), selectinload(User.following))
        .where(User.id == id_user)
    )
    user = result.scalar_one_or_none()

    if not user:
        return APIError(error_type="NOT_FOUND", error_message="Такого пользователя нет")

    return APIResponseUser(user=UserResponse.model_validate(user.model_dump()))


@router.post("/{id_user}/follow", response_model=Union[APISuccess, APIError])
async def post_follow(
    id_user: int = Path(ge=1),
    user: User = Depends(api_key_verify),
    session: AsyncSession = Depends(get_session),
):
    """Подписаться на другого пользователя"""
    if id_user == user.id:
        return APIError(
            error_type="SELF_FOLLOW", error_message="Нельзя подписаться на себя"
        )

    followee = await session.get(User, id_user)
    if not followee:
        return APIError(error_type="NOT_FOUND", error_message="Такого пользователя нет")

    exists = await session.execute(
        select(follow_table).where(
            follow_table.c.follower_id == user.id, follow_table.c.followee_id == id_user
        )
    )
    if exists.scalar_one_or_none():
        return APIError(
            error_type="ALREADY_FOLLOWING",
            error_message="Вы уже подписаны на этого пользователя",
        )

    await session.execute(
        insert(follow_table).values(follower_id=user.id, followee_id=id_user)
    )

    await session.commit()

    return APISuccess()


@router.delete("/{id_user}/follow", response_model=Union[APISuccess, APIError])
async def delete_follow(
    id_user: int = Path(ge=1),
    user: User = Depends(api_key_verify),
    session: AsyncSession = Depends(get_session),
):
    """Отписаться от другого пользователя"""
    if id_user == user.id:
        return APIError(
            error_type="SELF_FOLLOW", error_message="Нельзя отписаться от себя"
        )

    followee = await session.get(User, id_user)
    if not followee:
        return APIError(error_type="NOT_FOUND", error_message="Такого пользователя нет")

    exists = await session.execute(
        select(follow_table).where(
            follow_table.c.follower_id == user.id, follow_table.c.followee_id == id_user
        )
    )
    if not exists.scalar_one_or_none():
        return APIError(
            error_type="NOT_FOLLOWING",
            error_message="Вы не подписаны на этого пользователя",
        )

    await session.execute(
        delete(follow_table).where(
            follow_table.c.follower_id == user.id, follow_table.c.followee_id == id_user
        )
    )

    await session.commit()

    return APISuccess()
