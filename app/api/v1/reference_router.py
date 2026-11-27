import logging
from typing import Annotated
from fastapi import Path
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession as Session
from app.db.session import get_session as get_db
from app.schemas import UnitWrite, CategoryRead, UnitRead, Named
from app.core.dependencies import admin_user
from app.core.app_error import AppError
from app.controllers.reference_controller import ReferenceController
from app.api.errors import database_error
from sqlalchemy.exc import SQLAlchemyError

router = APIRouter()


@router.get(
    "/units",
    tags=["Справочники"],
    response_model=list[UnitRead],
    summary="Выводит единицы измерения",
)
async def units(db: Session = Depends(get_db)):
    """Выводит единицы измерения."""
    try:
        try:
            return await ReferenceController.units(db)
        except AppError as exc:
            raise HTTPException(exc.status_code, exc.message) from exc
        except SQLAlchemyError as exc:
            raise database_error(exc) from exc
    except Exception:
        logging.getLogger(__name__).debug("Операция units завершилась ошибкой")
        raise


@router.post(
    "/units",
    status_code=201,
    tags=["Справочники"],
    response_model=UnitRead,
    summary="Добавляет единицу измерения",
)
async def add_unit(
    data: UnitWrite, db: Session = Depends(get_db), user=Depends(admin_user)
):
    """Добавляет единицу измерения."""
    try:
        try:
            return await ReferenceController.add_unit(data, db, user)
        except AppError as exc:
            raise HTTPException(exc.status_code, exc.message) from exc
        except SQLAlchemyError as exc:
            raise database_error(exc) from exc
    except Exception:
        logging.getLogger(__name__).debug("Операция add_unit завершилась ошибкой")
        raise


@router.get(
    "/categories",
    tags=["Справочники"],
    response_model=list[CategoryRead],
    summary="Выводит категории блюд",
)
async def categories(db: Session = Depends(get_db)):
    """Выводит категории блюд."""
    try:
        try:
            return await ReferenceController.categories(db)
        except AppError as exc:
            raise HTTPException(exc.status_code, exc.message) from exc
        except SQLAlchemyError as exc:
            raise database_error(exc) from exc
    except Exception:
        logging.getLogger(__name__).debug("Операция categories завершилась ошибкой")
        raise


@router.post(
    "/categories",
    status_code=201,
    tags=["Справочники"],
    response_model=CategoryRead,
    summary="Добавляет категорию",
)
async def add_category(
    data: Named, db: Session = Depends(get_db), user=Depends(admin_user)
):
    """Добавляет категорию."""
    try:
        try:
            return await ReferenceController.add_category(data, db, user)
        except AppError as exc:
            raise HTTPException(exc.status_code, exc.message) from exc
        except SQLAlchemyError as exc:
            raise database_error(exc) from exc
    except Exception:
        logging.getLogger(__name__).debug("Операция add_category завершилась ошибкой")
        raise


@router.patch(
    "/categories/{oid}",
    tags=["Справочники"],
    response_model=CategoryRead,
    summary="Переименовывает категорию",
)
async def edit_category(
    oid: Annotated[int, Path(ge=1, le=2147483647)],
    data: Named,
    db: Session = Depends(get_db),
    user=Depends(admin_user),
):
    """Переименовывает категорию."""
    try:
        try:
            return await ReferenceController.edit_category(oid, data, db, user)
        except AppError as exc:
            raise HTTPException(exc.status_code, exc.message) from exc
        except SQLAlchemyError as exc:
            raise database_error(exc) from exc
    except Exception:
        logging.getLogger(__name__).debug("Операция edit_category завершилась ошибкой")
        raise


@router.delete(
    "/categories/{oid}",
    status_code=204,
    tags=["Справочники"],
    summary="Удаляет категорию и её связи с рецептами",
)
async def delete_category(
    oid: Annotated[int, Path(ge=1, le=2147483647)],
    db: Session = Depends(get_db),
    user=Depends(admin_user),
):
    """Удаляет категорию и её связи с рецептами."""
    try:
        try:
            return await ReferenceController.delete_category(oid, db, user)
        except AppError as exc:
            raise HTTPException(exc.status_code, exc.message) from exc
        except SQLAlchemyError as exc:
            raise database_error(exc) from exc
    except Exception:
        logging.getLogger(__name__).debug(
            "Операция delete_category завершилась ошибкой"
        )
        raise
