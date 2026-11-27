import logging
from collections.abc import AsyncGenerator
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.database import async_session


async def get_session() -> AsyncGenerator[AsyncSession, None]:
    """Выдаёт сессию запроса; при ошибке откатывает транзакцию."""
    try:
        async with async_session() as session:
            try:
                yield session
            except Exception:
                await session.rollback()
                raise
    except Exception:
        logging.getLogger(__name__).debug("Операция get_session завершилась ошибкой")
        raise
