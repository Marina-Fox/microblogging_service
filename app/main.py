# корень проекта, запуск приложения
from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse


from .routers import media, tweet, user


app = FastAPI()

app.include_router(tweet.router, prefix="/api")
app.include_router(user.router, prefix="/api")
app.include_router(media.router, prefix="/api")

templates = Jinja2Templates(directory="templates")

app.mount("/css", StaticFiles(directory="static/css"), name="css")
app.mount("/js", StaticFiles(directory="static/js"), name="js")

@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={}
    )
