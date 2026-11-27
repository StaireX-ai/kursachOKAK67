import logging
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from app.schemas import MediaRead
from app.core.dependencies import current_user
from app.core.app_error import AppError
from app.controllers.media_controller import MediaController
from app.api.errors import database_error
from sqlalchemy.exc import SQLAlchemyError

router = APIRouter()


@router.post(
    "/media",
    status_code=201,
    tags=["Изображения"],
    response_model=MediaRead,
    summary="Проверяет и сохраняет JPEG, PNG или WebP до 5 МБ",
)
async def upload(file: UploadFile = File(...), user=Depends(current_user)):
    """Проверяет и сохраняет JPEG, PNG или WebP до 5 МБ."""
    try:
        try:
            return await MediaController.upload(file, user)
        except AppError as exc:
            raise HTTPException(exc.status_code, exc.message) from exc
        except SQLAlchemyError as exc:
            raise database_error(exc) from exc
    except Exception:
        logging.getLogger(__name__).debug("Операция upload завершилась ошибкой")
        raise
