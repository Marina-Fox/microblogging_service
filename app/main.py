# корень проекта, запуск приложения
from fastapi import FastAPI

from .routers import media, tweet, user

app = FastAPI()


@app.get("/")
async def index():
    return {"result": "true"}


app.include_router(tweet.router, prefix="/api")
app.include_router(user.router, prefix="/api")
app.include_router(media.router, prefix="/api")
