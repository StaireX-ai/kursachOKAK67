import logging
from sqlalchemy.exc import SQLAlchemyError
import asyncio
from datetime import datetime, timedelta, timezone
from uuid import uuid4
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models import User, AuthSession
from app.schemas import Registration, Credentials, Refresh
from app.core.security import (
    hash_password,
    verify_password,
    create_token,
    decode_payload,
)
from app.core.app_error import AppError


def identity(user: User) -> dict:
    """Возвращает публичные поля профиля без хеша пароля."""
    try:
        return {
            key: getattr(user, key)
            for key in [
                "id",
                "username",
                "email",
                "role",
                "last_name",
                "first_name",
                "patronymic",
            ]
        } | {"full_name": user.get_full_name()}
    except Exception:
        logging.getLogger(__name__).debug("Операция identity завершилась ошибкой")
        raise


async def token_pair(user: User, db: AsyncSession) -> dict:
    """Создаёт новый refresh-сеанс; фиксацию выполняет вызывающий метод."""
    try:
        sid = str(uuid4())
        db.add(
            AuthSession(
                id=sid,
                user_id=user.id,
                expires_at=datetime.now(timezone.utc) + timedelta(days=7),
            )
        )
        return {
            "access_token": create_token(user.id),
            "refresh_token": create_token(user.id, "refresh", sid),
            "token_type": "bearer",
            "user": identity(user),
        }
    except SQLAlchemyError:
        await db.rollback()
        logging.getLogger(__name__).error("Ошибка БД в token_pair")
        raise
    except Exception:
        logging.getLogger(__name__).debug("Операция token_pair завершилась ошибкой")
        raise


class AuthController:
    """Регистрация, вход, ротация и отзыв refresh-токенов."""

    @staticmethod
    async def register(data: Registration, db: AsyncSession):
        """Выполняет операцию register; ошибки передаёт вызывающему слою."""
        try:
            if await db.scalar(
                select(User).where(
                    (User.username == data.username) | (User.email == str(data.email))
                )
            ):
                raise AppError(409, "Логин или email уже занят")
            values = data.model_dump(exclude={"password"})
            user = User(
                **values,
                password_hash=await asyncio.to_thread(hash_password, data.password),
                role="user"
            )
            db.add(user)
            await db.flush()
            pair = await token_pair(user, db)
            await db.commit()
            return pair
        except SQLAlchemyError:
            await db.rollback()
            logging.getLogger(__name__).error("Ошибка БД в register")
            raise
        except Exception:
            logging.getLogger(__name__).debug("Операция register завершилась ошибкой")
            raise

    @staticmethod
    async def login(data: Credentials, db: AsyncSession):
        """Выполняет операцию login; ошибки передаёт вызывающему слою."""
        try:
            user = await db.scalar(select(User).where(User.username == data.username))
            if not user or not await asyncio.to_thread(
                verify_password, data.password, user.password_hash
            ):
                raise AppError(401, "Неверный логин или пароль")
            pair = await token_pair(user, db)
            await db.commit()
            return pair
        except SQLAlchemyError:
            await db.rollback()
            logging.getLogger(__name__).error("Ошибка БД в login")
            raise
        except Exception:
            logging.getLogger(__name__).debug("Операция login завершилась ошибкой")
            raise

    @staticmethod
    async def refresh(data: Refresh, db: AsyncSession):
        """Выполняет операцию refresh; ошибки передаёт вызывающему слою."""
        try:
            payload = decode_payload(data.refresh_token, "refresh")
            if not payload:
                raise AppError(401, "Недействительный refresh-токен")
            session = await db.scalar(
                select(AuthSession)
                .where(AuthSession.id == payload["jti"])
                .with_for_update()
            )
            if (
                not session
                or session.revoked
                or session.expires_at <= datetime.now(timezone.utc)
                or (session.user_id != int(payload["sub"]))
            ):
                raise AppError(401, "Refresh-токен отозван или истёк")
            user = await db.get(User, session.user_id)
            if not user:
                raise AppError(401, "Пользователь не найден")
            session.revoked = True
            pair = await token_pair(user, db)
            await db.commit()
            return pair
        except SQLAlchemyError:
            await db.rollback()
            logging.getLogger(__name__).error("Ошибка БД в refresh")
            raise
        except Exception:
            logging.getLogger(__name__).debug("Операция refresh завершилась ошибкой")
            raise

    @staticmethod
    async def me(user: User):
        """Выполняет операцию me; ошибки передаёт вызывающему слою."""
        try:
            return identity(user)
        except Exception:
            logging.getLogger(__name__).debug("Операция me завершилась ошибкой")
            raise

    @staticmethod
    async def logout(data: Refresh, db: AsyncSession):
        """Выполняет операцию logout; ошибки передаёт вызывающему слою."""
        try:
            payload = decode_payload(data.refresh_token, "refresh")
            if not payload:
                raise AppError(401, "Недействительный refresh-токен")
            session = await db.get(AuthSession, payload["jti"])
            if session and session.user_id == int(payload["sub"]):
                session.revoked = True
                await db.commit()
        except SQLAlchemyError:
            await db.rollback()
            logging.getLogger(__name__).error("Ошибка БД в logout")
            raise
        except Exception:
            logging.getLogger(__name__).debug("Операция logout завершилась ошибкой")
            raise
