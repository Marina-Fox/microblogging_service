from pathlib import Path
from typing import Union

import aiofiles
from fastapi import APIRouter, Depends, File, UploadFile
from sqlalchemy import insert
from sqlalchemy.ext.asyncio import AsyncSession
from werkzeug.utils import secure_filename

from ..core.config import settings
from ..db import get_session
from ..dependencies import api_key_verify
from ..models import Media, User
from ..schemes import APIError, APIResponseMedia

router = APIRouter(
    prefix="/medias", tags=["medias"], dependencies=[Depends(api_key_verify)]
)


def allowed_file(filename: str) -> bool:
    return (
        "." in filename
        and filename.rsplit(".", 1)[1].lower() in settings.allowed_extensions
    )


@router.post("", response_model=Union[APIResponseMedia, APIError])
async def post_medias_tweet(
    tweet_id: int,
    file: UploadFile = File(...),
    user: User = Depends(api_key_verify),
    session: AsyncSession = Depends(get_session),
):
    """Загрузить файл из твита"""
    if not file.filename:
        return APIError(error_type="NO_FILENAME", error_message="Файл без имени")

    if not allowed_file(file.filename):
        return APIError(
            error_type="INVALID_EXTENSION", error_message="Неразрешенный тип файла"
        )

    filename = secure_filename(file.filename)
    upload_root = Path(settings.upload_folder).resolve()
    dir_path = upload_root / f"media/{user.name}/{tweet_id}"
    dir_path.mkdir(parents=True, exist_ok=True)

    full_path = dir_path / filename
    relative_path = f"media/{user.name}/{tweet_id}/{filename}"

    content = await file.read()
    async with aiofiles.open(full_path, "wb") as f:
        await f.write(content)

    result = await session.execute(
        insert(Media)
        .values(tweet_id=tweet_id, file_name=file.filename, file_path=relative_path)
        .returning(Media.id)
    )
    await session.commit()
    media_id = result.scalar_one()

    return APIResponseMedia(media_id=media_id)
