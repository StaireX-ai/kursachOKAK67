import logging
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession as Session
from app.models import Unit, Category
from app.schemas import UnitWrite, Named
from app.controllers.recipe_service import get, rows, record


class ReferenceController:
    """Операции: reference."""

    @staticmethod
    async def units(db: Session):
        """Выводит единицы измерения."""
        try:
            return [record(u) for u in await rows(db, Unit)]
        except SQLAlchemyError:
            await db.rollback()
            logging.getLogger(__name__).error("Ошибка БД в units")
            raise
        except Exception:
            logging.getLogger(__name__).debug("Операция units завершилась ошибкой")
            raise

    @staticmethod
    async def add_unit(data: UnitWrite, db: Session, user):
        """Добавляет единицу измерения."""
        try:
            obj = Unit(**data.model_dump())
            db.add(obj)
            await db.commit()
            return record(obj)
        except SQLAlchemyError:
            await db.rollback()
            logging.getLogger(__name__).error("Ошибка БД в add_unit")
            raise
        except Exception:
            logging.getLogger(__name__).debug("Операция add_unit завершилась ошибкой")
            raise

    @staticmethod
    async def categories(db: Session):
        """Выводит категории блюд."""
        try:
            return [record(c) for c in await rows(db, Category)]
        except SQLAlchemyError:
            await db.rollback()
            logging.getLogger(__name__).error("Ошибка БД в categories")
            raise
        except Exception:
            logging.getLogger(__name__).debug("Операция categories завершилась ошибкой")
            raise

    @staticmethod
    async def add_category(data: Named, db: Session, user):
        """Добавляет категорию."""
        try:
            obj = Category(name=data.name)
            db.add(obj)
            await db.commit()
            return record(obj)
        except SQLAlchemyError:
            await db.rollback()
            logging.getLogger(__name__).error("Ошибка БД в add_category")
            raise
        except Exception:
            logging.getLogger(__name__).debug(
                "Операция add_category завершилась ошибкой"
            )
            raise

    @staticmethod
    async def edit_category(oid: int, data: Named, db: Session, user):
        """Переименовывает категорию."""
        try:
            obj = await get(db, Category, oid)
            obj.name = data.name
            await db.commit()
            return record(obj)
        except SQLAlchemyError:
            await db.rollback()
            logging.getLogger(__name__).error("Ошибка БД в edit_category")
            raise
        except Exception:
            logging.getLogger(__name__).debug(
                "Операция edit_category завершилась ошибкой"
            )
            raise

    @staticmethod
    async def delete_category(oid: int, db: Session, user):
        """Удаляет категорию и её связи с рецептами."""
        try:
            await db.delete(await get(db, Category, oid))
            await db.commit()
        except SQLAlchemyError:
            await db.rollback()
            logging.getLogger(__name__).error("Ошибка БД в delete_category")
            raise
        except Exception:
            logging.getLogger(__name__).debug(
                "Операция delete_category завершилась ошибкой"
            )
            raise
