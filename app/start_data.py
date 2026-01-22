from sqlalchemy import func, select
from werkzeug.security import generate_password_hash

from app.db.database import async_session_maker
from app.models import User


async def completion_table() -> None:
    """Добавление демонстрационных данных в БД"""
    async with async_session_maker() as session:
        count = await session.execute(select(func.count(User.id)))

        if count.scalar_one() > 0:
            return

        user_1 = User(name="test", api_key_hash=generate_password_hash("test"))
        user_2 = User(name="test_2", api_key_hash=generate_password_hash("test_2"))
        user_3 = User(name="test_3", api_key_hash=generate_password_hash("test_3"))
        users = [user_1, user_2, user_3]
        session.add_all(users)
        await session.commit()

        for user in users:
            await session.refresh(user)
