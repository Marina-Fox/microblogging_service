from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession

# from ..schemes.tweet import TweetCreate, TweetResponse
from ..models import User
from ..dependencies import api_key_verify
from ..db import get_session
from ..schemes import APIResponse, UserResponse

router = APIRouter(
    prefix="/users",
    tags=["users"],
    dependencies=[Depends(api_key_verify)],
    # responses=pass      # общие ответы
)


@router.get("/me", response_model=APIResponse)
async def get_self_user(
    user: User=Depends(api_key_verify),
    session: AsyncSession = Depends(get_session)
):
    """Получить информацию о своем профиле"""
    result = await session.execute(select(User).options(
        selectinload(User.followers),
        selectinload(User.following)
    ).where(User.id==user.id))
    user = result.scalar_one()
    return {
        "result": True,
        "user": user
    }


# @router.post("/{id_user}/follow")
# async def post_follow(id_user: int):
#     """Подписаться на другого пользователя"""
#     pass

# @router.delete("/{id_user}/follow")
# async def delete_follow(id_user: int):
#     """Отписаться от другого пользователя"""
#     pass



# @router.get("/{id_user}")
# async def get_user(id_user: int):
#     """Получить информацию о произвольном пользователе"""
#     pass
