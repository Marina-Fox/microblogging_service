from fastapi import Depends, HTTPException, Security
from fastapi.security import APIKeyHeader
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..db import get_session
from ..models import User

api_key_scheme = APIKeyHeader(name="api-key", auto_error=False)


async def api_key_verify(
    api_key: str = Security(api_key_scheme),
    session: AsyncSession = Depends(get_session),
) -> User:
    """Проверка API Key из заголовка"""
    if not api_key:
        raise HTTPException(status_code=401, detail="Отсутствует API Key")

    result = await session.execute(select(User))
    users = result.scalars().all()

    for user in users:
        if user.verify_api_key(api_key):
            return user

    raise HTTPException(status_code=401, detail="Неверный API Key")
