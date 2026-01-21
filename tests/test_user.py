import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_get_users_me(client: AsyncClient, db_test_data):
    """Проверка получения своей страницы пользователя"""
    response = await client.get("/api/users/me", headers={"ai-key": "test"})
    assert response.status_code == 200

    data = response.json()
    assert data["user"]["name"] == "test"


@pytest.mark.asyncio
async def test_get_user(client: AsyncClient, db_test_data):
    """Проверка получения страницы пользователя test_3"""
    response = await client.get(f"/api/users/3", headers={"ai-key": "test"})
    assert response.status_code == 200

    data = response.json()
    assert data["result"]
    assert "user" in data
    assert data["user"]["name"] is not None


@pytest.mark.asyncio
async def test_get_user_not_found(client: AsyncClient, db_test_data):
    """Проверка ошибки при получения страницы несуществующего пользователя"""
    response = await client.get(f"/api/users/100", headers={"ai-key": "test"})
    assert response.status_code == 200

    data = response.json()
    assert "error_type" in data


@pytest.mark.asyncio
async def test_post_follow_success(client: AsyncClient, db_test_data):
    """Проверка успешной подписки на пользователя test_3"""
    response = await client.post(f"/api/users/3/follow", headers={"ai-key": "test"})
    assert response.status_code == 200

    data = response.json()
    assert data["result"]


@pytest.mark.asyncio
async def test_post_follow_self(client: AsyncClient, db_test_data):
    """Проверка ошибки при подписки на самого себя"""
    response = await client.post(f"/api/users/1/follow", headers={"ai-key": "test"})
    assert response.status_code == 200

    data = response.json()
    assert "error_type" in data


@pytest.mark.asyncio
async def test_post_follow_not_found(client: AsyncClient, db_test_data):
    """Проверка ошибки при подписки на несуществующего пользователя"""
    response = await client.post(f"/api/users/100/follow", headers={"ai-key": "test"})
    assert response.status_code == 200

    data = response.json()
    assert "error_type" in data


@pytest.mark.asyncio
async def test_delete_follow_user_2(client: AsyncClient, db_test_data):
    """Проверка отподписки от пользователя, на которого уже подписан (user_2)"""
    response = await client.post(f"/api/users/2/follow", headers={"ai-key": "test"})
    assert response.status_code == 200

    data = response.json()
    assert data["result"]
