import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_post_media_success(client: AsyncClient, test_user):
    """Проверка успешного добавления изображения"""
    response = await client.post(
        "api/medias?tweet_id=1",
        headers={"ai-key": "test"},
        files={"file": ("test.jpg", b"fake image data", "image/jpeg")},
    )
    assert response.status_code == 200
    assert "media_id" in response.json()
