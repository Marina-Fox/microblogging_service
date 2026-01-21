import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_get_tweets(client: AsyncClient):
    """Проверка получения ленты твитов (только тех авторов, на которых подписан - user_2)"""
    response = await client.get("/api/tweets", headers={"ai-key": "test"})
    assert response.status_code == 200

    data = response.json()
    tweets = data["tweets"]
    assert len(tweets) > 0

    author_ids = {tweet["author"]["id"] for tweet in tweets}
    assert author_ids == {2}
    assert 3 not in author_ids


@pytest.mark.asyncio
async def test_post_tweet_success(client: AsyncClient):
    """Проверка создания твита"""
    data = {"tweet_data": "Test success"}
    response = await client.post("/api/tweets", headers={"ai-key": "test"}, json=data)
    assert response.status_code == 200
    assert "tweet_id" in response.json()


@pytest.mark.asyncio
async def test_post_tweet_error(client: AsyncClient):
    """Проверка создания твита (нельзя отправить пустой)"""
    data = {"tweet_data": ""}
    response = await client.post("/api/tweets", headers={"ai-key": "test"}, json=data)
    assert response.status_code == 200
    assert "error_type" in response.json()


@pytest.mark.asyncio
async def test_delete_tweet_success(client: AsyncClient):
    """Проверка удаления своего твита"""
    response = await client.delete("/api/tweets/1", headers={"ai-key": "test"})
    assert response.status_code == 200

    data = response.json()
    assert data["result"]


@pytest.mark.asyncio
async def test_delete_tweet_error(client: AsyncClient):
    """Нельзя удалить чужой твит"""
    response = await client.delete("/api/tweets/2", headers={"ai-key": "test"})
    assert response.status_code == 200
    assert "error_type" in response.json()


@pytest.mark.asyncio
async def test_post_like_success(client: AsyncClient):
    """Проверка отметки 'Нравится'"""
    response = await client.post("/api/tweets/2/likes", headers={"ai-key": "test"})
    assert response.status_code == 200

    data = response.json()
    assert data["result"]


@pytest.mark.asyncio
async def test_post_like_error(client: AsyncClient):
    """Нельзя отметить несуществующий твит"""
    response = await client.post("/api/tweets/100/likes", headers={"ai-key": "test"})
    assert response.status_code == 200
    assert "error_type" in response.json()


@pytest.mark.asyncio
async def test_delete_like(client: AsyncClient):
    """Убрать отметку 'Нравится'"""
    response = await client.post("/api/tweets/1/likes", headers={"ai-key": "test"})
    assert response.status_code == 200

    data = response.json()
    assert data["result"]
