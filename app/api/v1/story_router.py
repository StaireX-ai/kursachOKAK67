import logging
from typing import Annotated
from fastapi import Path
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession as Session
from app.db.session import get_session as get_db
from app.schemas import StoryRead, StoryWrite
from app.core.dependencies import current_user
from app.core.app_error import AppError
from app.controllers.story_controller import StoryController
from app.api.errors import database_error
from sqlalchemy.exc import SQLAlchemyError

router = APIRouter()


@router.get(
    "/recipes/{oid}/stories",
    tags=["Истории"],
    response_model=list[StoryRead],
    summary="Выводит истории приготовления зарегистрированных пользователей",
)
async def stories(
    oid: Annotated[int, Path(ge=1, le=2147483647)], db: Session = Depends(get_db)
):
    """Выводит истории приготовления зарегистрированных пользователей."""
    try:
        try:
            return await StoryController.stories(oid, db)
        except AppError as exc:
            raise HTTPException(exc.status_code, exc.message) from exc
        except SQLAlchemyError as exc:
            raise database_error(exc) from exc
    except Exception:
        logging.getLogger(__name__).debug("Операция stories завершилась ошибкой")
        raise


@router.post(
    "/recipes/{oid}/stories",
    status_code=201,
    tags=["Истории"],
    response_model=StoryRead,
    summary="Сохраняет историю приготовления и фотографии",
)
async def add_story(
    oid: Annotated[int, Path(ge=1, le=2147483647)],
    data: StoryWrite,
    db: Session = Depends(get_db),
    user=Depends(current_user),
):
    """Сохраняет историю приготовления и фотографии."""
    try:
        try:
            return await StoryController.add_story(oid, data, db, user)
        except AppError as exc:
            raise HTTPException(exc.status_code, exc.message) from exc
        except SQLAlchemyError as exc:
            raise database_error(exc) from exc
    except Exception:
        logging.getLogger(__name__).debug("Операция add_story завершилась ошибкой")
        raise
