import logging
from io import BytesIO
from uuid import uuid4
from PIL import Image, UnidentifiedImageError
from app.core.config import MEDIA_ROOT
from app.core.app_error import AppError


def save_image(raw: bytes) -> dict:
    """Проверяет формат и размеры; сохраняет очищенный JPEG в рабочем потоке."""
    try:
        try:
            with Image.open(BytesIO(raw)) as image:
                if (
                    image.format not in ["JPEG", "PNG", "WEBP"]
                    or image.width * image.height > 25000000
                ):
                    raise ValueError("Недопустимый формат или размер")
                image.verify()
            with Image.open(BytesIO(raw)) as image:
                filename = uuid4().hex + ".jpg"
                MEDIA_ROOT.mkdir(parents=True, exist_ok=True)
                image.convert("RGB").save(MEDIA_ROOT / filename, "JPEG", quality=90)
            return {"url": "/media/" + filename}
        except (
            UnidentifiedImageError,
            ValueError,
            OSError,
            Image.DecompressionBombError,
        ) as exc:
            raise AppError(422, "Некорректное изображение") from exc
    except Exception:
        logging.getLogger(__name__).debug("Операция save_image завершилась ошибкой")
        raise
