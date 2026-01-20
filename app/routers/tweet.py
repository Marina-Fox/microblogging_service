from pathlib import Path
from typing import Union

from fastapi import APIRouter, Depends
from sqlalchemy import insert, select, update
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.media import Media

from ..core.config import settings
from ..db import get_session
from ..dependencies import api_key_verify
from ..models import Media, Tweet, User
from ..schemes import (
    APIError,
    APIResponseTweet,
    APISuccess,
    TweetCreate,
    TweetResponseGet,
    TweetResponsePost,
)

router = APIRouter(
    prefix="/tweets",
    tags=["tweets"],
    dependencies=[Depends(api_key_verify)],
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


@router.post("", response_model=Union[TweetResponsePost, APIError])
async def post_new_tweet(
    tweet: TweetCreate,
    user: User = Depends(api_key_verify),
    session: AsyncSession = Depends(get_session),
):
    """Создать новый твит"""
    if not tweet:
        return APIError(
            error_type="NOT_FOUND", error_message="Нельзя добавить пустой tweet"
        )

    result = await session.execute(
        insert(Tweet)
        .values(content=tweet.tweet_data, author_id=user.id)
        .returning(Tweet.id)
    )

    tweet_id = result.scalar_one()

    if tweet.tweet_media_ids:
        await session.execute(
            update(Media)
            .where(Media.id.in_(tweet.tweet_media_ids), Media.tweet_id.is_(None))
            .values(tweet_id=tweet_id)
        )

    await session.commit()

    return TweetResponsePost(tweet_id=tweet_id)


@router.delete("/{id_tweet}", response_model=Union[APISuccess, APIError])
async def delete_tweet(
    id_tweet: int,
    user: User = Depends(api_key_verify),
    session: AsyncSession = Depends(get_session),
):
    """Удалить твит"""
    if not id_tweet or id_tweet <= 0:
        return APIError(
            error_type="INVALID_ID",
            error_message="Не передан ID tweet, либо передано отрицательное число",
        )

    tweet = await session.get(Tweet, id_tweet)

    if not tweet:
        return APIError(
            error_type="NOT_FOUND", error_message="Tweet с таким ID не существует"
        )

    if tweet.author_id != user.id:
        return APIError(
            error_type="FORBIDDEN", error_message="Нельзя удалить чужой тtweet"
        )

    result = await session.execute(
        select(Media.file_path).where(Media.tweet_id == id_tweet)
    )
    media_files = result.scalars().all()
    upload_root = Path(settings.upload_folder).resolve()

    for file_path in media_files:
        full_path = upload_root / file_path
        if full_path.exists():
            full_path.unlink(missing_ok=True)

    await session.delete(tweet)
    await session.commit()
    return APISuccess


# @router.post("/{id_user}/likes", tags=["likes"])
# async def post_like(id_user: int):
#     """Поставить отметку 'Нравится'"""
#     pass

# @router.delete("/{id_user}/likes", tags=["likes"])
# async def delete_like(id_user: int):
#     """Убрать отметку 'Нравится'"""
#     pass
