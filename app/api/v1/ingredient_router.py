import logging
from decimal import Decimal
from typing import Annotated
from fastapi import Path
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession as Session
from app.db.session import get_session as get_db
from app.schemas import (
    PriceRead,
    IngredientRead,
    IngredientWrite,
    QuantityRead,
    PriceWrite,
    ConversionRead,
    ConversionWrite,
)
from app.core.dependencies import admin_user
from app.core.app_error import AppError
from app.controllers.ingredient_controller import IngredientController
from app.api.errors import database_error
from sqlalchemy.exc import SQLAlchemyError

router = APIRouter()


@router.get(
    "/ingredients",
    tags=["Ингредиенты"],
    response_model=list[IngredientRead],
    summary="Выводит ингредиенты, единицы и цены",
)
async def ingredients(db: Session = Depends(get_db)):
    """Выводит ингредиенты, единицы и цены."""
    try:
        try:
            return await IngredientController.ingredients(db)
        except AppError as exc:
            raise HTTPException(exc.status_code, exc.message) from exc
        except SQLAlchemyError as exc:
            raise database_error(exc) from exc
    except Exception:
        logging.getLogger(__name__).debug("Операция ingredients завершилась ошибкой")
        raise


@router.post(
    "/ingredients",
    status_code=201,
    tags=["Ингредиенты"],
    response_model=IngredientRead,
    summary="Добавляет ингредиент",
)
async def add_ingredient(
    data: IngredientWrite, db: Session = Depends(get_db), user=Depends(admin_user)
):
    """Добавляет ингредиент."""
    try:
        try:
            return await IngredientController.add_ingredient(data, db, user)
        except AppError as exc:
            raise HTTPException(exc.status_code, exc.message) from exc
        except SQLAlchemyError as exc:
            raise database_error(exc) from exc
    except Exception:
        logging.getLogger(__name__).debug("Операция add_ingredient завершилась ошибкой")
        raise


@router.put(
    "/ingredients/{oid}",
    tags=["Ингредиенты"],
    response_model=IngredientRead,
    summary="Изменяет название и изображение, сохраняя основную единицу",
)
async def edit_ingredient(
    oid: Annotated[int, Path(ge=1, le=2147483647)],
    data: IngredientWrite,
    db: Session = Depends(get_db),
    user=Depends(admin_user),
):
    """Изменяет название и изображение, сохраняя основную единицу."""
    try:
        try:
            return await IngredientController.edit_ingredient(oid, data, db, user)
        except AppError as exc:
            raise HTTPException(exc.status_code, exc.message) from exc
        except SQLAlchemyError as exc:
            raise database_error(exc) from exc
    except Exception:
        logging.getLogger(__name__).debug(
            "Операция edit_ingredient завершилась ошибкой"
        )
        raise


@router.delete(
    "/ingredients/{oid}",
    status_code=204,
    tags=["Ингредиенты"],
    summary="Удаляет неиспользуемый ингредиент",
)
async def delete_ingredient(
    oid: Annotated[int, Path(ge=1, le=2147483647)],
    db: Session = Depends(get_db),
    user=Depends(admin_user),
):
    """Удаляет неиспользуемый ингредиент."""
    try:
        try:
            return await IngredientController.delete_ingredient(oid, db, user)
        except AppError as exc:
            raise HTTPException(exc.status_code, exc.message) from exc
        except SQLAlchemyError as exc:
            raise database_error(exc) from exc
    except Exception:
        logging.getLogger(__name__).debug(
            "Операция delete_ingredient завершилась ошибкой"
        )
        raise


@router.post(
    "/ingredients/{oid}/conversions",
    status_code=201,
    tags=["Ингредиенты"],
    response_model=ConversionRead,
    summary="Задаёт неизменяемый коэффициент перевода единицы",
)
async def add_conversion(
    oid: Annotated[int, Path(ge=1, le=2147483647)],
    data: ConversionWrite,
    db: Session = Depends(get_db),
    user=Depends(admin_user),
):
    """Задаёт неизменяемый коэффициент перевода единицы."""
    try:
        try:
            return await IngredientController.add_conversion(oid, data, db, user)
        except AppError as exc:
            raise HTTPException(exc.status_code, exc.message) from exc
        except SQLAlchemyError as exc:
            raise database_error(exc) from exc
    except Exception:
        logging.getLogger(__name__).debug("Операция add_conversion завершилась ошибкой")
        raise


@router.get(
    "/ingredients/{oid}/convert",
    tags=["Ингредиенты"],
    response_model=QuantityRead,
    summary="Переводит количество в другую единицу",
)
async def convert(
    oid: Annotated[int, Path(ge=1, le=2147483647)],
    from_unit_id: int,
    to_unit_id: int,
    quantity: Decimal = Query(gt=0),
    db: Session = Depends(get_db),
):
    """Переводит количество в другую единицу."""
    try:
        try:
            return await IngredientController.convert(
                oid, from_unit_id, to_unit_id, quantity, db
            )
        except AppError as exc:
            raise HTTPException(exc.status_code, exc.message) from exc
        except SQLAlchemyError as exc:
            raise database_error(exc) from exc
    except Exception:
        logging.getLogger(__name__).debug("Операция convert завершилась ошибкой")
        raise


@router.get(
    "/ingredients/{oid}/prices",
    tags=["Ингредиенты"],
    response_model=list[PriceRead],
    summary="Возвращает полную историю цен",
)
async def prices(
    oid: Annotated[int, Path(ge=1, le=2147483647)], db: Session = Depends(get_db)
):
    """Возвращает полную историю цен."""
    try:
        try:
            return await IngredientController.prices(oid, db)
        except AppError as exc:
            raise HTTPException(exc.status_code, exc.message) from exc
        except SQLAlchemyError as exc:
            raise database_error(exc) from exc
    except Exception:
        logging.getLogger(__name__).debug("Операция prices завершилась ошибкой")
        raise


@router.post(
    "/ingredients/{oid}/prices",
    status_code=201,
    tags=["Ингредиенты"],
    response_model=PriceRead,
    summary="Дописывает цену без изменения исторических записей",
)
async def add_price(
    oid: Annotated[int, Path(ge=1, le=2147483647)],
    data: PriceWrite,
    db: Session = Depends(get_db),
    user=Depends(admin_user),
):
    """Дописывает цену без изменения исторических записей."""
    try:
        try:
            return await IngredientController.add_price(oid, data, db, user)
        except AppError as exc:
            raise HTTPException(exc.status_code, exc.message) from exc
        except SQLAlchemyError as exc:
            raise database_error(exc) from exc
    except Exception:
        logging.getLogger(__name__).debug("Операция add_price завершилась ошибкой")
        raise
