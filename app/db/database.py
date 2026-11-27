import logging

"Асинхронный движок; схема создаётся миграциями Alembic."
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from sqlalchemy import text
from app.core.config import DATABASE_URL

engine = create_async_engine(DATABASE_URL, pool_pre_ping=True)
async_session = async_sessionmaker(engine, expire_on_commit=False)


async def init_db():
    """Проверяет доступность БД и наличие применённой схемы."""
    try:
        async with engine.connect() as connection:
            await connection.execute(
                text("SELECT first_name, last_name, patronymic FROM users LIMIT 1")
            )
            await connection.execute(text("SELECT id FROM auth_sessions LIMIT 1"))
    except Exception:
        logging.getLogger(__name__).debug("Операция init_db завершилась ошибкой")
        raise


async def close_db():
    """Закрывает пул соединений."""
    try:
        await engine.dispose()
    except Exception:
        logging.getLogger(__name__).debug("Операция close_db завершилась ошибкой")
        raise


def get_engine():
    """Возвращает движок для миграций."""
    try:
        return engine
    except Exception:
        logging.getLogger(__name__).debug("Операция get_engine завершилась ошибкой")
        raise
