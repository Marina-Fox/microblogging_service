from typing import Literal

from pydantic import BaseModel


class APIError(BaseModel):
    result: Literal[False] = False
    error_type: str
    error_message: str


class APISuccess(BaseModel):
    result: Literal[True] = True
