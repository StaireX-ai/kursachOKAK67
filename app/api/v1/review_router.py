import logging
from typing import Annotated
from fastapi import Path
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession as Session
from app.db.session import get_session as get_db
from app.schemas import ReviewWrite, Moderation, ReviewRead
from app.core.dependencies import current_user, admin_user
from app.core.app_error import AppError
from app.controllers.review_controller import ReviewController
from app.api.errors import database_error
from sqlalchemy.exc import SQLAlchemyError

router = APIRouter()


@router.get(
    "/recipes/{oid}/reviews",
    tags=["Отзывы"],
    response_model=list[ReviewRead],
    summary="Публикует только одобренные отзывы",
)
async def reviews(
    oid: Annotated[int, Path(ge=1, le=2147483647)], db: Session = Depends(get_db)
):
    """Публикует только одобренные отзывы."""
    try:
        try:
            return await ReviewController.reviews(oid, db)
        except AppError as exc:
            raise HTTPException(exc.status_code, exc.message) from exc
        except SQLAlchemyError as exc:
            raise database_error(exc) from exc
    except Exception:
        logging.getLogger(__name__).debug("Операция reviews завершилась ошибкой")
        raise


@router.post(
    "/recipes/{oid}/reviews",
    status_code=201,
    tags=["Отзывы"],
    response_model=ReviewRead,
    summary="Отправляет отзыв на предмодерацию",
)
async def add_review(
    oid: Annotated[int, Path(ge=1, le=2147483647)],
    data: ReviewWrite,
    db: Session = Depends(get_db),
    user=Depends(current_user),
):
    """Отправляет отзыв на предмодерацию."""
    try:
        try:
            return await ReviewController.add_review(oid, data, db, user)
        except AppError as exc:
            raise HTTPException(exc.status_code, exc.message) from exc
        except SQLAlchemyError as exc:
            raise database_error(exc) from exc
    except Exception:
        logging.getLogger(__name__).debug("Операция add_review завершилась ошибкой")
        raise


@router.get(
    "/moderation/reviews",
    tags=["Отзывы"],
    response_model=list[ReviewRead],
    summary="Возвращает очередь отзывов для администратора",
)
async def moderation(db: Session = Depends(get_db), user=Depends(admin_user)):
    """Возвращает очередь отзывов для администратора."""
    try:
        try:
            return await ReviewController.moderation(db, user)
        except AppError as exc:
            raise HTTPException(exc.status_code, exc.message) from exc
        except SQLAlchemyError as exc:
            raise database_error(exc) from exc
    except Exception:
        logging.getLogger(__name__).debug("Операция moderation завершилась ошибкой")
        raise


@router.post(
    "/reviews/{oid}/moderate",
    tags=["Отзывы"],
    response_model=ReviewRead,
    summary="Одобряет или отклоняет отзыв",
)
async def moderate(
    oid: Annotated[int, Path(ge=1, le=2147483647)],
    data: Moderation,
    db: Session = Depends(get_db),
    user=Depends(admin_user),
):
    """Одобряет или отклоняет отзыв."""
    try:
        try:
            return await ReviewController.moderate(oid, data, db, user)
        except AppError as exc:
            raise HTTPException(exc.status_code, exc.message) from exc
        except SQLAlchemyError as exc:
            raise database_error(exc) from exc
    except Exception:
        logging.getLogger(__name__).debug("Операция moderate завершилась ошибкой")
        raise
