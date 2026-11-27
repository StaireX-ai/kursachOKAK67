import logging
from sqlalchemy.exc import SQLAlchemyError
from decimal import Decimal
from sqlalchemy.ext.asyncio import AsyncSession as Session
from app.models import Conversion, Unit, Ingredient, IngredientPrice
from app.schemas import IngredientWrite, PriceWrite, ConversionWrite
from app.controllers.recipe_service import (
    get,
    rows,
    record,
    factor,
    ingredient_info,
    valid_photo,
)
from app.core.calculations import convert_amount
from app.core.app_error import AppError


class IngredientController:
    """Операции: ingredient."""

    @staticmethod
    async def ingredients(db: Session):
        """Выводит ингредиенты, единицы и цены."""
        try:
            return [await ingredient_info(db, i) for i in await rows(db, Ingredient)]
        except SQLAlchemyError:
            await db.rollback()
            logging.getLogger(__name__).error("Ошибка БД в ingredients")
            raise
        except Exception:
            logging.getLogger(__name__).debug(
                "Операция ingredients завершилась ошибкой"
            )
            raise

    @staticmethod
    async def add_ingredient(data: IngredientWrite, db: Session, user):
        """Добавляет ингредиент."""
        try:
            await get(db, Unit, data.base_unit_id)
            if data.image_url:
                valid_photo(data.image_url)
            obj = Ingredient(**data.model_dump())
            db.add(obj)
            await db.commit()
            return await ingredient_info(db, obj)
        except SQLAlchemyError:
            await db.rollback()
            logging.getLogger(__name__).error("Ошибка БД в add_ingredient")
            raise
        except Exception:
            logging.getLogger(__name__).debug(
                "Операция add_ingredient завершилась ошибкой"
            )
            raise

    @staticmethod
    async def edit_ingredient(oid: int, data: IngredientWrite, db: Session, user):
        """Изменяет название и изображение, сохраняя основную единицу."""
        try:
            obj = await get(db, Ingredient, oid)
            if obj.base_unit_id != data.base_unit_id:
                raise AppError(
                    422,
                    "Основную единицу существующего ингредиента менять нельзя",
                )
            if data.image_url:
                valid_photo(data.image_url)
            obj.name = data.name
            obj.image_url = data.image_url
            await db.commit()
            return await ingredient_info(db, obj)
        except SQLAlchemyError:
            await db.rollback()
            logging.getLogger(__name__).error("Ошибка БД в edit_ingredient")
            raise
        except Exception:
            logging.getLogger(__name__).debug(
                "Операция edit_ingredient завершилась ошибкой"
            )
            raise

    @staticmethod
    async def delete_ingredient(oid: int, db: Session, user):
        """Удаляет неиспользуемый ингредиент."""
        try:
            await db.delete(await get(db, Ingredient, oid))
            await db.commit()
        except SQLAlchemyError:
            await db.rollback()
            logging.getLogger(__name__).error("Ошибка БД в delete_ingredient")
            raise
        except Exception:
            logging.getLogger(__name__).debug(
                "Операция delete_ingredient завершилась ошибкой"
            )
            raise

    @staticmethod
    async def add_conversion(oid: int, data: ConversionWrite, db: Session, user):
        """Задаёт неизменяемый коэффициент перевода единицы."""
        try:
            ingredient = await get(db, Ingredient, oid)
            await get(db, Unit, data.unit_id)
            if ingredient.base_unit_id == data.unit_id:
                raise AppError(422, "Основная единица уже имеет коэффициент 1")
            obj = Conversion(ingredient_id=oid, **data.model_dump())
            db.add(obj)
            await db.commit()
            return record(obj)
        except SQLAlchemyError:
            await db.rollback()
            logging.getLogger(__name__).error("Ошибка БД в add_conversion")
            raise
        except Exception:
            logging.getLogger(__name__).debug(
                "Операция add_conversion завершилась ошибкой"
            )
            raise

    @staticmethod
    async def convert(
        oid: int,
        from_unit_id: int,
        to_unit_id: int,
        quantity: Decimal,
        db: Session,
    ):
        """Переводит количество в другую единицу."""
        try:
            return {
                "quantity": convert_amount(
                    quantity,
                    await factor(db, oid, from_unit_id),
                    await factor(db, oid, to_unit_id),
                ),
                "unit_id": to_unit_id,
            }
        except SQLAlchemyError:
            await db.rollback()
            logging.getLogger(__name__).error("Ошибка БД в convert")
            raise
        except Exception:
            logging.getLogger(__name__).debug("Операция convert завершилась ошибкой")
            raise

    @staticmethod
    async def prices(oid: int, db: Session):
        """Возвращает полную историю цен."""
        try:
            await get(db, Ingredient, oid)
            return [
                record(p) for p in await rows(db, IngredientPrice, ingredient_id=oid)
            ]
        except SQLAlchemyError:
            await db.rollback()
            logging.getLogger(__name__).error("Ошибка БД в prices")
            raise
        except Exception:
            logging.getLogger(__name__).debug("Операция prices завершилась ошибкой")
            raise

    @staticmethod
    async def add_price(oid: int, data: PriceWrite, db: Session, user):
        """Дописывает цену без изменения исторических записей."""
        try:
            await factor(db, oid, data.unit_id)
            values = data.model_dump(exclude_none=True)
            if data.effective_at and data.effective_at.tzinfo is None:
                raise AppError(422, "Дата цены должна содержать часовой пояс")
            obj = IngredientPrice(ingredient_id=oid, **values)
            db.add(obj)
            await db.commit()
            return record(obj)
        except SQLAlchemyError:
            await db.rollback()
            logging.getLogger(__name__).error("Ошибка БД в add_price")
            raise
        except Exception:
            logging.getLogger(__name__).debug("Операция add_price завершилась ошибкой")
            raise
