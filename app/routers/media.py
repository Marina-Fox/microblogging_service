from fastapi import Request, APIRouter


router = APIRouter(
    prefix="/medias",
    tags=["medias"]
    # dependencies=pass,
    # responses=pass
)


@router.post("")
async def post_medias_tweet():
    """Загрузить файлы из твита"""
    pass
