import logging
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession as Session
from app.models import User, Recipe, Story, StoryPhoto
from app.schemas import StoryWrite
from app.controllers.recipe_service import get, rows, record, valid_photo


class StoryController:
    """Операции: story."""

    @staticmethod
    async def stories(oid: int, db: Session):
        """Выводит истории приготовления зарегистрированных пользователей."""
        try:
            await get(db, Recipe, oid)
            return [
                dict(
                    record(s),
                    username=(await get(db, User, s.user_id)).username,
                    photos=[p.url for p in await rows(db, StoryPhoto, story_id=s.id)],
                )
                for s in await rows(db, Story, recipe_id=oid)
            ]
        except SQLAlchemyError:
            await db.rollback()
            logging.getLogger(__name__).error("Ошибка БД в stories")
            raise
        except Exception:
            logging.getLogger(__name__).debug("Операция stories завершилась ошибкой")
            raise

    @staticmethod
    async def add_story(oid: int, data: StoryWrite, db: Session, user):
        """Сохраняет историю приготовления и фотографии."""
        try:
            await get(db, Recipe, oid)
            for url in data.photos:
                valid_photo(url)
            obj = Story(recipe_id=oid, user_id=user.id, text=data.text)
            db.add(obj)
            await db.flush()
            for url in data.photos:
                db.add(StoryPhoto(story_id=obj.id, url=url))
            await db.commit()
            return dict(record(obj), photos=data.photos)
        except SQLAlchemyError:
            await db.rollback()
            logging.getLogger(__name__).error("Ошибка БД в add_story")
            raise
        except Exception:
            logging.getLogger(__name__).debug("Операция add_story завершилась ошибкой")
            raise
