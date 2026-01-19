import asyncio

from faker import Faker
from sqlalchemy import func, select
from werkzeug.security import generate_password_hash

from app.db.database import async_session_maker
from app.models import User

fake = Faker()


# async def add_test_user() -> None:
#     """Добавление пользователя для демонстрации работы"""
#     async with async_session_maker() as session:
#         result = await session.execute(select(User).where(User.name == "test"))

#         if result.scalar_one_or_none():
#             return

#         api_key = generate_password_hash("test")
#         user = User(
#             name="test",
#             api_key_hash=api_key
#         )
#         session.add(user)
#         await session.commit()
#         await session.refresh(user)


async def completion_table() -> None:
    """Добавление пользователей"""
    async with async_session_maker() as session:
        count = await session.execute(select(func.count(User.id)))

        if count.scalar_one() > 0:
            return

        users = [User(name="test", api_key_hash=generate_password_hash("test"))]

        for _ in range(9):
            user = User(
                name=fake.user_name(),
                api_key_hash=generate_password_hash(fake.password()),
            )
            users.append(user)

        session.add_all(users)
        await session.commit()

        for user in users:
            await session.refresh(user)


if __name__ == "__main__":
    asyncio.run(completion_table())
