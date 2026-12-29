import shutil

from fastapi import UploadFile, APIRouter, Depends

from tasks.tasks import process_pic
from users.dependencies import get_current_user
from users.models import Users

router = APIRouter(
    prefix="/images",
    tags=["Загрузка изображений"]
)

@router.post("/hotels")
async def add_image_hotel(name: int, file: UploadFile, user: Users = Depends(get_current_user)):
    im_path = f"static/images/{name}.webp"
    with open(im_path, "wb+") as file_object:
        shutil.copyfileobj(file.file, file_object)
    process_pic.delay(im_path)
