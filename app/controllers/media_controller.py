import logging
from sqlalchemy.exc import SQLAlchemyError
from fastapi import UploadFile
from app.core.app_error import AppError
import asyncio
from app.core.images import save_image


class MediaController:
    """Загрузка и проверка изображений."""

    @staticmethod
    async def upload(file: UploadFile, user):
        """Выполняет операцию upload; ошибки передаёт вызывающему слою."""
        try:
            raw = await file.read(5 * 1024 * 1024 + 1)
            if len(raw) > 5 * 1024 * 1024:
                raise AppError(413, "Файл больше 5 МБ")
            return await asyncio.to_thread(save_image, raw)
        except Exception:
            logging.getLogger(__name__).debug("Операция upload завершилась ошибкой")
            raise
