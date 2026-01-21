from typing import Union

from fastapi import APIRouter, Depends, Path
from sqlalchemy import delete, insert, select
from sqlalchemy.ext.asyncio import AsyncSession

from ..db import get_session
from ..dependencies import api_key_verify
from ..models import Tweet, User, like_table
from ..schemes import APIError, APISuccess

router = APIRouter(
    prefix="/tweets",
    tags=["likes"],
    dependencies=[Depends(api_key_verify)],
)


@router.delete("/{id_tweet}/likes", response_model=Union[APISuccess, APIError])
@router.post("/{id_tweet}/likes", response_model=Union[APISuccess, APIError])
async def post_delete_like(
    id_tweet: int = Path(ge=1),
    user: User = Depends(api_key_verify),
    session: AsyncSession = Depends(get_session),
):
    """Поставить/удалить отметку 'Нравится'"""
    tweet = await session.get(Tweet, id_tweet)

    if not tweet:
        return APIError(
            error_type="NOT_FOUND", error_message="Tweet с таким ID не существует"
        )

    result = await session.execute(
        select(like_table).where(
            like_table.c.user_id == user.id, like_table.c.tweet_id == id_tweet
        )
    )
    exists = result.scalar_one_or_none()
    if exists:
        await session.execute(
            delete(like_table).where(
                like_table.c.user_id == user.id, like_table.c.tweet_id == id_tweet
            )
        )

    else:
        await session.execute(
            insert(like_table).values(user_id=user.id, tweet_id=id_tweet)
        )

    await session.commit()

    return APISuccess()
