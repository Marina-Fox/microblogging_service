from fastapi import Security, HTTPException, Depends
from fastapi.security import APIKeyHeader
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from werkzeug.security import check_password_hash

from ..db import get_session
from ..models import User

api_key_scheme = APIKeyHeader(name="api-key", auto_error=False)

async def api_key_verify(
        api_key: str = Security(api_key_scheme),
        session: AsyncSession = Depends(get_session)
        ) -> User:
    """Проверка api_key из заголовка"""
    if not api_key:
        raise HTTPException(status_code=401, detail="Отсутствует API Key")

    result = await session.execute(select(User))
    users = result.scalars().all()

    for user in users:
        if check_password_hash(user.api_key_hash, api_key):
            return user

    raise HTTPException(status_code=401, detail="Неверный API Key")
