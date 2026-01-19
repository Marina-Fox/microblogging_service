from typing import Any, AsyncGenerator

import pytest_asyncio
from faker import Faker
from fastapi import Header
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from werkzeug.security import generate_password_hash

from app.db import get_session
from app.dependencies import api_key_verify
from app.main import app
from app.models import Base, User

T_DATABASE_URL = "sqlite+aiosqlite:///:memory:"
fake = Faker()


@pytest_asyncio.fixture(scope="function")
async def engine_test():
    _engine = create_async_engine(T_DATABASE_URL, echo=True)
    async with _engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield _engine
    await _engine.dispose()


@pytest_asyncio.fixture(scope="function")
async def test_session(engine_test):
    _session = async_sessionmaker(engine_test, expire_on_commit=False)

    async def override_get_session() -> AsyncGenerator[AsyncSession, Any]:
        async with _session() as session:
            try:
                yield session
                await session.rollback()
            finally:
                await session.close()

    app.dependency_overrides[get_session] = override_get_session
    yield
    app.dependency_overrides.clear()


@pytest_asyncio.fixture(scope="function")
async def client(test_session):
    async with AsyncClient(transport=ASGITransport(app), base_url="http://test") as ac:
        yield ac


def create_api_key_mock(user: User):
    def mock_api_key_verify(header: str = Header(None)) -> User:
        return user

    return mock_api_key_verify


@pytest_asyncio.fixture(scope="function")
async def test_user(engine_test):
    """Добавление в тестовую БД пользователя с API Key 'test'"""
    session_maker = async_sessionmaker(engine_test, expire_on_commit=False)
    async with session_maker() as session:
        key = generate_password_hash("test")
        user = User(name="test", api_key_hash=key)
        session.add(user)
        await session.commit()

        mock_verify = create_api_key_mock(user)
        app.dependency_overrides[api_key_verify] = mock_verify

        yield user.id

        app.dependency_overrides.clear()
        await session.rollback()


@pytest_asyncio.fixture(scope="function")
async def test_users(engine_test):
    """Добавление нескольких пользователей для проверки взаимодействия"""
    session_maker = async_sessionmaker(engine_test, expire_on_commit=False)
    async with session_maker() as session:
        users = []

        for _ in range(5):
            user = User(
                name=fake.user_name(),
                api_key_hash=generate_password_hash(fake.password()),
            )
            users.append(user)

        session.add_all(users)
        await session.commit()

        yield users
        await session.rollback()
