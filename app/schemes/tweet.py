from typing import List, Optional

from pydantic import BaseModel, Field

from .response import APISuccess
from .user import UserBase


class TweetCreate(BaseModel):
    """
    Схема создания нового твита:
    - tweet_data: str; текст твита (обязательный)
    - tweet_media_ids: Array[int]; массив ID загруженных изображений (опционально)
    """

    tweet_data: str = Field(..., title="Текст твита")
    tweet_media_ids: Optional[List[int]] = Field(
        default=[], title="Массив ID загруженных изображений"
    )


class TweetResponsePost(APISuccess):
    """Схема ответа при создании нового твита"""

    tweet_id: int


class TweetResponseGet(BaseModel):
    """Схема отдачи твита"""

    id: int
    content: str
    attachments: List[str] = []
    author: UserBase
    likes: List[UserBase] = []


class APIResponseTweet(APISuccess):
    """Схема успешного ответа для получения твитов"""

    tweets: List[TweetResponseGet]
