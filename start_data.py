import asyncio
from sqlalchemy import select
from werkzeug.security import generate_password_hash

from app.models import User
from app.db.database import async_session_maker



async def completion_table() -> None:
    """Добавление пользователя для демонстрации работы"""
    async with async_session_maker() as session:
        result = await session.execute(select(User).where(User.name == "test"))

        if result.scalar_one_or_none():
            return

        api_key = generate_password_hash("test")
        user = User(
            name="test",
            api_key_hash=api_key
        )
        session.add(user)
        await session.commit()
        await session.refresh(user)

if __name__ == "__main__":
    asyncio.run(completion_table())
