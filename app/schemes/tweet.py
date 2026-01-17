from pydantic import BaseModel, Field
from typing import Optional, List

class TweetCreate(BaseModel):
    """
    Схема создания нового твита:
    - tweet_data: str; текст твита (обязательный)
    - tweet_media_ids: Array[int]; массив ID загруженных изображений (опционально)
    """
    tweet_data: str = Field(..., title="Текст твита")
    tweet_media_ids: Optional[List[int]] = Field(default=[], title="Массив ID загруженных изображений")


class TweetResponse(BaseModel):
    """
    Схема ответа при создании нового твита:
    - result: bool; результат создания
    - tweet_id: int; ID созданного твита
    """
    result: bool
    tweet_id: int
