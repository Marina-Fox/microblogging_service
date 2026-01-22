from .response import APISuccess


class APIResponseMedia(APISuccess):
    """Схема успешного ответа при загрузке файла"""

    media_id: int
