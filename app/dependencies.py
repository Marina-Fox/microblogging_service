from typing import Any, AsyncGenerator
from fastapi import Depends, HTTPException
from fastapi.security import APIKeyHeader
from sqlalchemy.ext.asyncio import AsyncSession

from .db.database import get_session
from .core.config import settings

api_key_scheme = APIKeyHeader(name="api-key", auto_error=False)

async def api_key_verify(api_key: str = Depends(api_key_scheme)) -> str:
    """Проверка api_key из заголовка"""
    if api_key != settings.api_key:
        raise HTTPException(status_code=401, detail="Неверный API Key")
    return api_key


async def get_db_session(db_session: AsyncSession = Depends(get_session)) -> AsyncGenerator[AsyncSession, Any]:
    """Генератор сессий"""
    yield db_session
