import logging
from typing import Annotated
from fastapi import Path
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession as Session
from app.db.session import get_session as get_db
from app.core.app_error import AppError
from app.controllers.export_controller import ExportController
from app.api.errors import database_error
from sqlalchemy.exc import SQLAlchemyError

router = APIRouter()


@router.get(
    "/recipes/{oid}/export.{kind}",
    tags=["Экспорт"],
    summary="Скачивает рецепт в Word или Excel",
)
async def export(
    oid: Annotated[int, Path(ge=1, le=2147483647)],
    kind: str,
    db: Session = Depends(get_db),
):
    """Скачивает рецепт в Word или Excel."""
    try:
        try:
            return await ExportController.export(oid, kind, db)
        except AppError as exc:
            raise HTTPException(exc.status_code, exc.message) from exc
        except SQLAlchemyError as exc:
            raise database_error(exc) from exc
    except Exception:
        logging.getLogger(__name__).debug("Операция export завершилась ошибкой")
        raise
