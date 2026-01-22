from pathlib import Path as path_file
from typing import Union

from fastapi import APIRouter, Depends, Path
from sqlalchemy import desc, func, insert, select, update
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.media import Media

from ..core import settings
from ..db import get_session
from ..dependencies import api_key_verify
from ..models import Media, Tweet, User, follow_table, like_table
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
async def get_all_tweets(
    user: User = Depends(api_key_verify), session: AsyncSession = Depends(get_session)
):
    """Получить ленту с твитами"""
    followee_res = await session.execute(
        select(follow_table.c.followee_id).where(follow_table.c.follower_id == user.id)
    )
    followee = followee_res.scalars().all()

    like_counts = (
        select(
            like_table.c.tweet_id,
            func.count(like_table.c.tweet_id).label("likes_count"),
        )
        .group_by(like_table.c.tweet_id)
        .subquery()
    )

    result = await session.execute(
        select(Tweet)
        .outerjoin(like_counts, like_counts.c.tweet_id == Tweet.id)
        .where(Tweet.author_id.in_(followee))
        .options(
            selectinload(Tweet.attachments),
            selectinload(Tweet.author),
            selectinload(Tweet.liking_users),
        )
        .order_by(desc(like_counts.c.likes_count), Tweet.id.desc())
        .limit(50)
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
    if not tweet.tweet_data or not tweet.tweet_data.strip():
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
    id_tweet: int = Path(ge=1),
    user: User = Depends(api_key_verify),
    session: AsyncSession = Depends(get_session),
):
    """Удалить твит"""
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
    upload_root = path_file(settings.upload_folder).resolve()

    for file_path in media_files:
        full_path = upload_root / file_path
        if full_path.exists():
            full_path.unlink(missing_ok=True)

    await session.delete(tweet)
    await session.commit()
    return APISuccess
