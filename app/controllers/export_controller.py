import logging
from sqlalchemy.exc import SQLAlchemyError
from fastapi.responses import Response
from sqlalchemy.ext.asyncio import AsyncSession as Session
from app.models import Recipe
from app.controllers.recipe_service import get, recipe_info
from app.core.exports import export_recipe
from app.core.app_error import AppError
import asyncio


class ExportController:
    """Операции: export."""

    @staticmethod
    async def export(oid: int, kind: str, db: Session):
        """Скачивает рецепт в Word или Excel."""
        try:
            if kind not in ["docx", "xlsx"]:
                raise AppError(404, "Неизвестный формат")
            body = await asyncio.to_thread(
                export_recipe,
                await recipe_info(db, await get(db, Recipe, oid)),
                kind,
            )
            mime = "application/vnd.openxmlformats-officedocument." + (
                "wordprocessingml.document" if kind == "docx" else "spreadsheetml.sheet"
            )
            return Response(
                body,
                media_type=mime,
                headers={
                    "Content-Disposition": f'attachment; filename="recipe-{oid}.{kind}"'
                },
            )
        except SQLAlchemyError:
            await db.rollback()
            logging.getLogger(__name__).error("Ошибка БД в export")
            raise
        except Exception:
            logging.getLogger(__name__).debug("Операция export завершилась ошибкой")
            raise
