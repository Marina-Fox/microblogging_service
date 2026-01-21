from typing import List

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    postgres_user: str = Field(default="", alias="POSTGRES_USER")
    postgres_password: str = Field(default="", alias="POSTGRES_PASSWORD")
    postgres_db: str = Field(default="", alias="POSTGRES_DB")
    database_url_local: str = Field(default="", alias="DATABASE_URL_LOCAL")
    database_url: str = Field(default="", alias="DATABASE_URL")
    upload_folder: str = Field(default="upload/", alias="UPLOAD_FOLDER")
    allowed_extensions: List[str] = Field(
        default_factory=lambda: ["txt", "pdf", "png", "jpg", "jpeg", "gif"],
        alias="ALLOWED_EXTENSIONS",
    )


settings = Settings()
