from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from ..db import get_session
from ..dependencies import api_key_verify
from ..schemes import APIResponseTweet, TweetResponseGet

# from ..schemes.tweet import TweetCreate, TweetResponse
from ..models.tweet import Tweet

router = APIRouter(
    prefix="/tweets",
    tags=["tweets"],
    dependencies=[Depends(api_key_verify)],
    # responses=pass
)


@router.get("", response_model=APIResponseTweet)
async def get_all_tweets(session: AsyncSession = Depends(get_session)):
    """Получить ленту с твитами"""
    result = await session.execute(
        select(Tweet).options(
            selectinload(Tweet.attachments),
            selectinload(Tweet.author),
            selectinload(Tweet.liking_users),
        )
    )
    tweets = result.scalars().all()
    tweet_scheme = [
        TweetResponseGet.model_validate(tweet.model_dump()) for tweet in tweets
    ]
    return APIResponseTweet(tweets=tweet_scheme)


# @router.post("", response_model=TweetResponse)
# async def post_new_tweet(
#     tweet: TweetCreate,
#     session: AsyncSession = Depends(get_session)
# ):
#     """Создать новый твит"""
#     new_tweet = Tweet(**tweet.model_dump())
#     session.add(new_tweet)
#     await session.commit()
#     await session.refresh(new_tweet)
#     return TweetResponse(result=True, tweet_id=new_tweet.id)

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
