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


@pytest.mark.asyncio
async def test_post_follow_success(client: AsyncClient, test_user, test_users):
    """Проверка успешной подписки на другого пользователя"""
    user_id = test_users[2].id
    response = await client.post(
        f"/api/users/{user_id}/follow", headers={"ai-key": "test"}
    )
    assert response.status_code == 200
    assert response.json() == {"result": True}


@pytest.mark.asyncio
async def test_post_follow_self(client: AsyncClient, test_user):
    """Проверка ошибки при подписки на самого себя"""
    user_id = test_user.id
    response = await client.post(
        f"/api/users/{user_id}/follow", headers={"ai-key": "test"}
    )
    assert response.status_code == 200

    data = response.json()
    assert "error_type" in data


@pytest.mark.asyncio
async def test_post_follow_not_found(client: AsyncClient, test_user, test_users):
    """Проверка ошибки при подписки на несуществующего пользователя"""
    response = await client.post(f"/api/users/100/follow", headers={"ai-key": "test"})
    assert response.status_code == 200

    data = response.json()
    assert "error_type" in data


# @pytest.mark.asyncio
# async def test_post_follow_self(client: AsyncClient, test_user):
#     """Проверка ошибки при подписки на пользователя, на которого уже подписан"""
#     user_id = test_user.id
#     response = await client.post(f"/api/users/{user_id}/follow", headers={"ai-key": "test"})
#     assert response.status_code == 200

#     data = response.json()
#     assert "error_type" in data
