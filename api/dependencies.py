"""Зависимости аутентификации и проверки полномочий."""

from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from api.db import get_db
from api.models import User
from api.security import decode_token

bearer = HTTPBearer(auto_error=False)


def current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer),
    db: Session = Depends(get_db),
):
    """Находит пользователя по действительному access-токену."""
    user_id = decode_token(credentials.credentials) if credentials else None
    user = db.get(User, user_id) if user_id else None
    if user is None:
        raise HTTPException(
            401, "Необходим вход", headers={"WWW-Authenticate": "Bearer"}
        )
    return user


def admin_user(user: User = Depends(current_user)):
    """Разрешает операцию администратору."""
    if user.role != "admin":
        raise HTTPException(403, "Требуются права администратора")
    return user
