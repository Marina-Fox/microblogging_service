# общие routers для всех приложений проекта
from typing import Dict
from fastapi import Request, APIRouter
from fastapi.responses import HTMLResponse

from .main import templates

router = APIRouter()

@router.get("/", response_class=HTMLResponse)
async def index(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={}
    )

@router.get("/api/tweets")
async def get_all_tweets() -> Dict:
    """Получить ленту с твитами"""
    return {
        "message": "Hello, World"
    }

@router.post("/api/tweets")
async def new_tweet():
    """Создать новый твит"""
    return {
        "result": "true",
        "tweet_id": "int"
    }