from contextlib import asynccontextmanager

from fastapi import FastAPI

from .routers import follow, like, media, tweet, user
from .start_data import completion_table


@asynccontextmanager
async def lifespan(app: FastAPI):
    await completion_table()
    yield


app = FastAPI(lifespan=lifespan)


app.include_router(tweet.router, prefix="/api")
app.include_router(like.router, prefix="/api")
app.include_router(user.router, prefix="/api")
app.include_router(follow.router, prefix="/api")
app.include_router(media.router, prefix="/api")
