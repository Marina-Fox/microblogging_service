FROM python:3.12-slim

WORKDIR /project

RUN pip install --no-cache-dir --upgrade pip "poetry==2.2.1" &&\
    poetry config virtualenvs.create false --local

COPY pyproject.toml poetry.lock ./
RUN poetry install --without dev --no-root

COPY app/ ./app/
COPY . .

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "5000", "--workers", "2"]
