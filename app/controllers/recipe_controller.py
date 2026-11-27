import logging
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession as Session
from app.models import Recipe, RecipeCategory
from app.schemas import Portion, RecipePatch, StepWrite, RecipeWrite
from app.controllers.recipe_service import get, write_recipe, recipe_info
from app.core.app_error import AppError


def recipe_query(q, category_id):
    """Выполняет операцию recipe_query; ошибки передаёт вызывающему слою."""
    try:
        query = select(Recipe).order_by(Recipe.id)
        if q:
            query = query.where(Recipe.title.ilike("%" + q + "%"))
        if category_id:
            query = query.join(RecipeCategory).where(
                RecipeCategory.category_id == category_id
            )
        return query
    except Exception:
        logging.getLogger(__name__).debug("Операция recipe_query завершилась ошибкой")
        raise


class RecipeController:
    """Операции: recipe."""

    @staticmethod
    async def list_recipes(
        q: str, category_id: int | None, page: int, page_size: int, db: Session
    ):
        """Возвращает страницу; LIMIT/OFFSET выполняются PostgreSQL."""
        try:
            from fastapi_pagination import Params
            from fastapi_pagination.ext.sqlalchemy import apaginate

            found = await apaginate(
                db,
                recipe_query(q, category_id),
                params=Params(page=page, size=page_size),
            )
            return {
                "items": [await recipe_info(db, item) for item in found.items],
                "total": found.total,
                "page": page,
                "page_size": page_size,
                "pages": found.pages,
            }
        except SQLAlchemyError:
            await db.rollback()
            logging.getLogger(__name__).error("Ошибка БД в list_recipes")
            raise
        except Exception:
            logging.getLogger(__name__).debug(
                "Операция list_recipes завершилась ошибкой"
            )
            raise

    @staticmethod
    async def recipe_detail(oid: int, db: Session):
        """Возвращает состав, этапы и расчёт стоимости."""
        try:
            return await recipe_info(db, await get(db, Recipe, oid))
        except SQLAlchemyError:
            await db.rollback()
            logging.getLogger(__name__).error("Ошибка БД в recipe_detail")
            raise
        except Exception:
            logging.getLogger(__name__).debug(
                "Операция recipe_detail завершилась ошибкой"
            )
            raise

    @staticmethod
    async def create_recipe(data: RecipeWrite, db: Session, user):
        """Создаёт рецепт с проверкой графа этапов."""
        try:
            return await recipe_info(db, await write_recipe(db, data))
        except SQLAlchemyError:
            await db.rollback()
            logging.getLogger(__name__).error("Ошибка БД в create_recipe")
            raise
        except Exception:
            logging.getLogger(__name__).debug(
                "Операция create_recipe завершилась ошибкой"
            )
            raise

    @staticmethod
    async def update_recipe(oid: int, data: RecipeWrite, db: Session, user):
        """Полностью обновляет рецепт."""
        try:
            return await recipe_info(
                db, await write_recipe(db, data, await get(db, Recipe, oid))
            )
        except SQLAlchemyError:
            await db.rollback()
            logging.getLogger(__name__).error("Ошибка БД в update_recipe")
            raise
        except Exception:
            logging.getLogger(__name__).debug(
                "Операция update_recipe завершилась ошибкой"
            )
            raise

    @staticmethod
    async def patch_recipe(oid: int, data: RecipePatch, db: Session, user):
        """Частично обновляет поля рецепта с повторной валидацией."""
        try:
            from pydantic import ValidationError

            obj = await get(db, Recipe, oid)
            current = await recipe_info(db, obj)
            clean = {k: current[k] for k in RecipeWrite.model_fields}
            clean["ingredients"] = [
                {k: p[k] for k in Portion.model_fields} for p in current["ingredients"]
            ]
            clean["steps"] = [
                {k: s[k] for k in StepWrite.model_fields} for s in current["steps"]
            ]
            for step in clean["steps"]:
                step["ingredients"] = [
                    {k: p[k] for k in ["ingredient_id", "quantity", "unit_id"]}
                    for p in step["ingredients"]
                ]
            clean.update(data.model_dump(exclude_unset=True))
            try:
                payload = RecipeWrite.model_validate(clean)
            except ValidationError:
                raise AppError(422, "Некорректные поля рецепта")
            return await recipe_info(db, await write_recipe(db, payload, obj))
        except SQLAlchemyError:
            await db.rollback()
            logging.getLogger(__name__).error("Ошибка БД в patch_recipe")
            raise
        except Exception:
            logging.getLogger(__name__).debug(
                "Операция patch_recipe завершилась ошибкой"
            )
            raise

    @staticmethod
    async def delete_recipe(oid: int, db: Session, user):
        """Удаляет рецепт; метод доступен администратору."""
        try:
            await db.delete(await get(db, Recipe, oid))
            await db.commit()
        except SQLAlchemyError:
            await db.rollback()
            logging.getLogger(__name__).error("Ошибка БД в delete_recipe")
            raise
        except Exception:
            logging.getLogger(__name__).debug(
                "Операция delete_recipe завершилась ошибкой"
            )
            raise
