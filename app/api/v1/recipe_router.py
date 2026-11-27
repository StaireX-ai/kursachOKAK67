import logging
from typing import Annotated
from fastapi import Path
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession as Session
from app.db.session import get_session as get_db
from app.schemas import RecipePatch, RecipeRead, RecipePage, RecipeWrite
from app.core.dependencies import admin_user
from app.core.app_error import AppError
from app.controllers.recipe_controller import RecipeController
from app.api.errors import database_error
from sqlalchemy.exc import SQLAlchemyError

router = APIRouter()


@router.get(
    "/recipes",
    tags=["Рецепты"],
    response_model=RecipePage,
    summary="Возвращает страницу рецептов каталога",
)
async def list_recipes(
    q: str = "",
    category_id: int | None = None,
    page: int = Query(1, ge=1),
    page_size: int = Query(12, ge=1, le=100),
    db: Session = Depends(get_db),
):
    """Возвращает страницу рецептов каталога."""
    try:
        try:
            return await RecipeController.list_recipes(
                q, category_id, page, page_size, db
            )
        except AppError as exc:
            raise HTTPException(exc.status_code, exc.message) from exc
        except SQLAlchemyError as exc:
            raise database_error(exc) from exc
    except Exception:
        logging.getLogger(__name__).debug("Операция list_recipes завершилась ошибкой")
        raise


@router.get(
    "/recipes/{oid}",
    tags=["Рецепты"],
    response_model=RecipeRead,
    summary="Возвращает состав, этапы и расчёт стоимости",
)
async def recipe_detail(
    oid: Annotated[int, Path(ge=1, le=2147483647)], db: Session = Depends(get_db)
):
    """Возвращает состав, этапы и расчёт стоимости."""
    try:
        try:
            return await RecipeController.recipe_detail(oid, db)
        except AppError as exc:
            raise HTTPException(exc.status_code, exc.message) from exc
        except SQLAlchemyError as exc:
            raise database_error(exc) from exc
    except Exception:
        logging.getLogger(__name__).debug("Операция recipe_detail завершилась ошибкой")
        raise


@router.post(
    "/recipes",
    status_code=201,
    tags=["Рецепты"],
    response_model=RecipeRead,
    summary="Создаёт рецепт с проверкой графа этапов",
)
async def create_recipe(
    data: RecipeWrite, db: Session = Depends(get_db), user=Depends(admin_user)
):
    """Создаёт рецепт с проверкой графа этапов."""
    try:
        try:
            return await RecipeController.create_recipe(data, db, user)
        except AppError as exc:
            raise HTTPException(exc.status_code, exc.message) from exc
        except SQLAlchemyError as exc:
            raise database_error(exc) from exc
    except Exception:
        logging.getLogger(__name__).debug("Операция create_recipe завершилась ошибкой")
        raise


@router.put(
    "/recipes/{oid}",
    tags=["Рецепты"],
    response_model=RecipeRead,
    summary="Полностью обновляет рецепт",
)
async def update_recipe(
    oid: Annotated[int, Path(ge=1, le=2147483647)],
    data: RecipeWrite,
    db: Session = Depends(get_db),
    user=Depends(admin_user),
):
    """Полностью обновляет рецепт."""
    try:
        try:
            return await RecipeController.update_recipe(oid, data, db, user)
        except AppError as exc:
            raise HTTPException(exc.status_code, exc.message) from exc
        except SQLAlchemyError as exc:
            raise database_error(exc) from exc
    except Exception:
        logging.getLogger(__name__).debug("Операция update_recipe завершилась ошибкой")
        raise


@router.patch(
    "/recipes/{oid}",
    tags=["Рецепты"],
    response_model=RecipeRead,
    summary="Частично обновляет поля рецепта с повторной валидацией",
)
async def patch_recipe(
    oid: Annotated[int, Path(ge=1, le=2147483647)],
    data: RecipePatch,
    db: Session = Depends(get_db),
    user=Depends(admin_user),
):
    """Частично обновляет поля рецепта с повторной валидацией."""
    try:
        try:
            return await RecipeController.patch_recipe(oid, data, db, user)
        except AppError as exc:
            raise HTTPException(exc.status_code, exc.message) from exc
        except SQLAlchemyError as exc:
            raise database_error(exc) from exc
    except Exception:
        logging.getLogger(__name__).debug("Операция patch_recipe завершилась ошибкой")
        raise


@router.delete(
    "/recipes/{oid}",
    status_code=204,
    tags=["Рецепты"],
    summary="Удаляет рецепт; метод доступен администратору",
)
async def delete_recipe(
    oid: Annotated[int, Path(ge=1, le=2147483647)],
    db: Session = Depends(get_db),
    user=Depends(admin_user),
):
    """Удаляет рецепт; метод доступен администратору."""
    try:
        try:
            return await RecipeController.delete_recipe(oid, db, user)
        except AppError as exc:
            raise HTTPException(exc.status_code, exc.message) from exc
        except SQLAlchemyError as exc:
            raise database_error(exc) from exc
    except Exception:
        logging.getLogger(__name__).debug("Операция delete_recipe завершилась ошибкой")
        raise
