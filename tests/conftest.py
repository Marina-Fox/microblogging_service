import shutil
from pathlib import Path
from typing import Any, AsyncGenerator

import pytest
import pytest_asyncio
from faker import Faker
from fastapi import Header
from httpx import ASGITransport, AsyncClient
from sqlalchemy import insert, text
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from werkzeug.security import generate_password_hash

from app.db import get_session
from app.dependencies import api_key_verify
from app.main import app
from app.models import Base, Media, Tweet, User, follow_table, like_table

T_DATABASE_URL = "sqlite+aiosqlite:///:memory:"
fake = Faker()


@pytest_asyncio.fixture(scope="function")
async def mock_upload_folder(monkeypatch: pytest.MonkeyPatch, tmp_path: Path):
    """Сохранение файлов во временную папку и ее очистка"""
    test_upload_dir = tmp_path / "test_upl"
    test_upload_dir.mkdir()

    monkeypatch.setattr("app.core.config.settings.upload_folder", str(test_upload_dir))

    yield test_upload_dir

    shutil.rmtree(test_upload_dir, ignore_errors=True)


def create_api_key_mock(user: User):
    """Мок для ключей"""

    async def mock_api_key_verify(header: str = Header(None)) -> User:
        return user

    return mock_api_key_verify


@pytest_asyncio.fixture(scope="function")
async def engine_test():
    """Создание тестовой БД с таблицами"""
    _engine = create_async_engine(T_DATABASE_URL, echo=False)
    async with _engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield _engine
    await _engine.dispose()


@pytest_asyncio.fixture(scope="function")
async def test_session(engine_test):
    """Создание тестовой сессии с тестовыми данными"""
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
async def db_test_data(engine_test):
    """Наполнение тестовой БД данными"""
    session_maker = async_sessionmaker(engine_test, expire_on_commit=False)
    async with session_maker() as session:
        user_1 = User(name="test", api_key_hash=generate_password_hash("test"))
        user_2 = User(name="test_2", api_key_hash=generate_password_hash("test_2"))
        user_3 = User(name="test_3", api_key_hash=generate_password_hash("test_3"))
        session.add_all([user_1, user_2, user_3])
        await session.flush()

        tweet_1 = Tweet(content="Test 1", author_id=user_1.id)
        tweet_2 = Tweet(content="Test 2", author_id=user_2.id)
        session.add_all([tweet_1, tweet_2])
        await session.flush()

        media_1 = Media(
            tweet_id=tweet_1.id,
            file_name="test_image.jpg",
            file_path="media/test/test_image.jpg",
        )
        session.add(media_1)
        await session.flush()

        await session.execute(
            insert(follow_table).values(follower_id=user_1.id, followee_id=user_2.id)
        )
        await session.execute(
            insert(follow_table).values(follower_id=user_3.id, followee_id=user_1.id)
        )

        await session.execute(
            insert(like_table).values(user_id=user_1.id, tweet_id=tweet_1.id)
        )

        await session.commit()

        mock_verify = create_api_key_mock(user_1)
        app.dependency_overrides[api_key_verify] = mock_verify

        yield user_1
        app.dependency_overrides.clear()
        await session.rollback()


@pytest_asyncio.fixture(scope="function")
async def client(test_session, mock_upload_folder, db_test_data):
    """"""
    async with AsyncClient(transport=ASGITransport(app), base_url="http://test") as ac:
        yield ac
