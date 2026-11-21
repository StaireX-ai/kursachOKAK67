"""Хеширование паролей и токены с ограниченным сроком действия."""

from datetime import datetime, timedelta, timezone
import jwt
from argon2 import PasswordHasher
from argon2.exceptions import VerificationError, InvalidHashError
from api.settings import JWT_SECRET

hasher = PasswordHasher()


def hash_password(password):
    """Создаёт хеш Argon2."""
    return hasher.hash(password)


def verify_password(password, hashed):
    """Проверяет пароль без раскрытия сохранённого хеша."""
    try:
        return hasher.verify(hashed, password)
    except (VerificationError, InvalidHashError):
        return False


def create_token(user_id, kind="access"):
    """Выдаёт access на 30 минут или refresh на 7 суток."""
    now = datetime.now(timezone.utc)
    lifetime = timedelta(minutes=30) if kind == "access" else timedelta(days=7)
    return jwt.encode(
        {"sub": str(user_id), "type": kind, "iat": now, "exp": now + lifetime},
        JWT_SECRET,
        algorithm="HS256",
    )


def decode_token(token, kind="access"):
    """Проверяет подпись, срок и назначение токена."""
    try:
        data = jwt.decode(
            token,
            JWT_SECRET,
            algorithms=["HS256"],
            options={"require": ["sub", "exp", "type"]},
        )
        if data["type"] != kind:
            return None
        return int(data["sub"])
    except (jwt.InvalidTokenError, ValueError, TypeError):
        return None
