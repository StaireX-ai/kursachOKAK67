"""Argon2 через passlib и JWT через python-jose, как в учебном стеке."""

from datetime import datetime, timedelta, timezone
from uuid import uuid4
from jose import jwt, JWTError
from passlib.context import CryptContext
from app.core.config import JWT_SECRET

hasher = CryptContext(schemes=["argon2"], deprecated="auto")


def hash_password(password: str) -> str:
    """Возвращает Argon2-хеш; вызывается из рабочего потока."""
    try:
        return hasher.hash(password)
    except Exception:
        raise


def verify_password(password: str, hashed: str) -> bool:
    """Сравнивает пароль с хешем без записи секрета в журнал."""
    try:
        return hasher.verify(password, hashed)
    except (ValueError, TypeError):
        return False


def create_token(user_id, kind="access", jti=None) -> str:
    """Выдаёт access на 30 минут или refresh на 7 суток."""
    try:
        now = datetime.now(timezone.utc)
        lifetime = timedelta(minutes=30) if kind == "access" else timedelta(days=7)
        return jwt.encode(
            {
                "sub": str(user_id),
                "type": kind,
                "iat": now,
                "exp": now + lifetime,
                "jti": jti or str(uuid4()),
            },
            JWT_SECRET,
            algorithm="HS256",
        )
    except Exception:
        raise


def decode_payload(token: str, kind="access") -> dict | None:
    """Проверяет подпись, обязательные поля, назначение и срок токена."""
    try:
        data = jwt.decode(
            token,
            JWT_SECRET,
            algorithms=["HS256"],
            options={
                "require_sub": True,
                "require_exp": True,
                "require_iat": True,
                "require_jti": True,
            },
        )
        if data.get("type") != kind:
            return None
        int(data["sub"])
        return data
    except (JWTError, ValueError, TypeError, KeyError):
        return None


def decode_token(token: str, kind="access") -> int | None:
    """Возвращает идентификатор автора действительного токена."""
    try:
        payload = decode_payload(token, kind)
        return int(payload["sub"]) if payload else None
    except (ValueError, TypeError, KeyError):
        return None
