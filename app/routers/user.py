from typing import Union

from fastapi import APIRouter, Depends, Path
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from ..db import get_session
from ..dependencies import api_key_verify
from ..models import User
from ..schemes import APIError, APIResponseUser, UserResponse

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


@router.get("/{id_user}", response_model=Union[APIResponseUser, APIError])
async def get_user(
    id_user: int = Path(ge=1), session: AsyncSession = Depends(get_session)
):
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
