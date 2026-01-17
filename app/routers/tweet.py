from fastapi import Request, APIRouter, Header, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from ..schemes.tweet import TweetCreate, TweetResponse
from ..models.tweet import Tweet
from ..dependencies import get_db_session, api_key_verify

router = APIRouter(
    prefix="/tweets",
    tags=["tweets"],
    dependencies=[Depends(api_key_verify)],
    # responses=pass
)


# @router.get("")
# async def get_all_tweets():
#     """Получить ленту с твитами"""
#     return {
#         "message": "Hello, World"
#     }

@router.post("", response_model=TweetResponse)
async def post_new_tweet(
    tweet: TweetCreate,
    session: AsyncSession = Depends(get_db_session)
):
    """Создать новый твит"""
    new_tweet = Tweet(**tweet.model_dump())
    session.add(new_tweet)
    await session.commit()
    await session.refresh(new_tweet)
    return TweetResponse(result=True, tweet_id=new_tweet.id)

# @router.delete("/{id_user}")
# async def delete_tweet(id_user: int):
#     """Удалить твит"""
#     pass

# @router.post("/{id_user}/likes", tags=["likes"])
# async def post_like(id_user: int):
#     """Поставить отметку 'Нравится'"""
#     pass

# @router.delete("/{id_user}/likes", tags=["likes"])
# async def delete_like(id_user: int):
#     """Убрать отметку 'Нравится'"""
#     pass
