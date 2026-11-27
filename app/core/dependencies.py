import logging
from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.session import get_session
from app.models import User
from app.core.security import decode_payload

bearer = HTTPBearer(auto_error=False)


async def current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer),
    db: AsyncSession = Depends(get_session),
):
    """Получает автора запроса по действительному access-токену."""
    try:
        payload = decode_payload(credentials.credentials) if credentials else None
        user = await db.get(User, int(payload["sub"])) if payload else None
        if user is None:
            raise HTTPException(
                401, "Необходим вход", headers={"WWW-Authenticate": "Bearer"}
            )
        return user
    except Exception:
        logging.getLogger(__name__).debug("Операция current_user завершилась ошибкой")
        raise


async def admin_user(user: User = Depends(current_user)):
    """Проверяет административную роль."""
    try:
        if user.role != "admin":
            raise HTTPException(403, "Требуются права администратора")
        return user
    except Exception:
        logging.getLogger(__name__).debug("Операция admin_user завершилась ошибкой")
        raise
