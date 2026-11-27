import logging
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession as Session
from app.models import User, Recipe, Review
from app.schemas import ReviewWrite, Moderation
from app.controllers.recipe_service import get, rows, record


class ReviewController:
    """Операции: review."""

    @staticmethod
    async def reviews(oid: int, db: Session):
        """Публикует только одобренные отзывы."""
        try:
            await get(db, Recipe, oid)
            return [
                dict(
                    record(r),
                    username=(await get(db, User, r.user_id)).username,
                )
                for r in await rows(db, Review, recipe_id=oid, status="approved")
            ]
        except SQLAlchemyError:
            await db.rollback()
            logging.getLogger(__name__).error("Ошибка БД в reviews")
            raise
        except Exception:
            logging.getLogger(__name__).debug("Операция reviews завершилась ошибкой")
            raise

    @staticmethod
    async def add_review(oid: int, data: ReviewWrite, db: Session, user):
        """Отправляет отзыв на предмодерацию."""
        try:
            await get(db, Recipe, oid)
            obj = Review(
                recipe_id=oid, user_id=user.id, status="pending", **data.model_dump()
            )
            db.add(obj)
            await db.commit()
            return record(obj)
        except SQLAlchemyError:
            await db.rollback()
            logging.getLogger(__name__).error("Ошибка БД в add_review")
            raise
        except Exception:
            logging.getLogger(__name__).debug("Операция add_review завершилась ошибкой")
            raise

    @staticmethod
    async def moderation(db: Session, user):
        """Возвращает очередь отзывов для администратора."""
        try:
            return [
                dict(
                    record(r),
                    username=(await get(db, User, r.user_id)).username,
                    recipe_title=(await get(db, Recipe, r.recipe_id)).title,
                )
                for r in await rows(db, Review, status="pending")
            ]
        except SQLAlchemyError:
            await db.rollback()
            logging.getLogger(__name__).error("Ошибка БД в moderation")
            raise
        except Exception:
            logging.getLogger(__name__).debug("Операция moderation завершилась ошибкой")
            raise

    @staticmethod
    async def moderate(oid: int, data: Moderation, db: Session, user):
        """Одобряет или отклоняет отзыв."""
        try:
            obj = await get(db, Review, oid)
            obj.status = data.status
            await db.commit()
            return record(obj)
        except SQLAlchemyError:
            await db.rollback()
            logging.getLogger(__name__).error("Ошибка БД в moderate")
            raise
        except Exception:
            logging.getLogger(__name__).debug("Операция moderate завершилась ошибкой")
            raise
