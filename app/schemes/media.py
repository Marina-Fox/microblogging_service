from typing import List

from pydantic import BaseModel

from .response import APISuccess


class APIResponseMedia(APISuccess):
    """Схема успешного ответа при загрузке файла"""

    media_id: int
