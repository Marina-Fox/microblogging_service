from typing import Literal

from pydantic import BaseModel


class APIError(BaseModel):
    """Схема ответа с ошибкой"""

    result: Literal[False] = False
    error_type: str
    error_message: str


class APISuccess(BaseModel):
    """Базовая схема удачного ответа"""

    result: Literal[True] = True
