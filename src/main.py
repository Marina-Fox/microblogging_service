# корень проекта, запуск приложения
import os
from pathlib import Path
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates


# BASE_DIR = Path(__file__).parent.parent

app = FastAPI()

templates = Jinja2Templates(directory="templates")

app.mount("/css", StaticFiles(directory="static/css"), name="css")
app.mount("/js", StaticFiles(directory="static/js"), name="js")


from .routes import router

app.include_router(router)
