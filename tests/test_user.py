import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_get_users_me(client: AsyncClient, test_user):
    """Проверка получения своей страницы пользователя"""
    response = await client.get("/api/users/me", headers={"ai-key": "test"})
    assert response.status_code == 200
    data = response.json()
    assert data["user"]["name"] == "test"


@pytest.mark.asyncio
async def test_get_user(client: AsyncClient, test_user, test_users):
    """Проверка получения страницы любого пользователя"""
    user_id = test_users[2].id
    response = await client.get(f"/api/users/{user_id}", headers={"ai-key": "test"})
    assert response.status_code == 200

    data = response.json()
    assert data["result"]
    assert "user" in data
    assert data["user"]["name"] is not None
