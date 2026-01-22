from typing import Union

from fastapi import APIRouter, Depends, Path
from sqlalchemy import delete, insert, select
from sqlalchemy.ext.asyncio import AsyncSession

from ..db import get_session
from ..dependencies import api_key_verify
from ..models import User, follow_table
from ..schemes import APIError, APISuccess

router = APIRouter(
    prefix="/users", tags=["follow"], dependencies=[Depends(api_key_verify)]
)


@router.delete("/{id_user}/follow", response_model=Union[APISuccess, APIError])
@router.post("/{id_user}/follow", response_model=Union[APISuccess, APIError])
async def post_delete_follow(
    id_user: int = Path(ge=1),
    user: User = Depends(api_key_verify),
    session: AsyncSession = Depends(get_session),
):
    """Подписаться/отписаться на/от другого пользователя"""
    if id_user == user.id:
        return APIError(
            error_type="SELF_FOLLOW", error_message="Нельзя подписаться на себя"
        )

    followee = await session.get(User, id_user)
    if not followee:
        return APIError(error_type="NOT_FOUND", error_message="Такого пользователя нет")

    result = await session.execute(
        select(follow_table).where(
            follow_table.c.follower_id == user.id, follow_table.c.followee_id == id_user
        )
    )
    exists = result.scalar_one_or_none()
    if exists:
        await session.execute(
            delete(follow_table).where(
                follow_table.c.follower_id == user.id,
                follow_table.c.followee_id == id_user,
            )
        )
    else:
        await session.execute(
            insert(follow_table).values(follower_id=user.id, followee_id=id_user)
        )

    await session.commit()

    return APISuccess()
