import logging
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession as Session
from app.db.session import get_session as get_db
from app.models import User
from app.schemas import Credentials, UserRead, TokenPair, Refresh, Registration
from app.core.dependencies import current_user
from app.core.app_error import AppError
from app.controllers.auth_controller import AuthController
from app.api.errors import database_error
from sqlalchemy.exc import SQLAlchemyError

router = APIRouter()


@router.post(
    "/auth/register",
    status_code=201,
    tags=["Авторизация"],
    response_model=TokenPair,
    summary="Регистрирует пользователя без административных прав",
)
async def register(data: Registration, db: Session = Depends(get_db)):
    """Регистрирует пользователя без административных прав."""
    try:
        try:
            return await AuthController.register(data, db)
        except AppError as exc:
            raise HTTPException(exc.status_code, exc.message) from exc
        except SQLAlchemyError as exc:
            raise database_error(exc) from exc
    except Exception:
        logging.getLogger(__name__).debug("Операция register завершилась ошибкой")
        raise


@router.post(
    "/auth/login",
    tags=["Авторизация"],
    response_model=TokenPair,
    summary="Выдаёт токены после проверки пароля",
)
async def login(data: Credentials, db: Session = Depends(get_db)):
    """Выдаёт токены после проверки пароля."""
    try:
        try:
            return await AuthController.login(data, db)
        except AppError as exc:
            raise HTTPException(exc.status_code, exc.message) from exc
        except SQLAlchemyError as exc:
            raise database_error(exc) from exc
    except Exception:
        logging.getLogger(__name__).debug("Операция login завершилась ошибкой")
        raise


@router.post(
    "/auth/refresh",
    tags=["Авторизация"],
    response_model=TokenPair,
    summary="Обновляет токены по действительному refresh-токену",
)
async def refresh(data: Refresh, db: Session = Depends(get_db)):
    """Обновляет токены по действительному refresh-токену."""
    try:
        try:
            return await AuthController.refresh(data, db)
        except AppError as exc:
            raise HTTPException(exc.status_code, exc.message) from exc
        except SQLAlchemyError as exc:
            raise database_error(exc) from exc
    except Exception:
        logging.getLogger(__name__).debug("Операция refresh завершилась ошибкой")
        raise


@router.get(
    "/auth/me",
    tags=["Авторизация"],
    response_model=UserRead,
    summary="Возвращает текущую учётную запись",
)
async def me(user: User = Depends(current_user)):
    """Возвращает текущую учётную запись."""
    try:
        try:
            return await AuthController.me(user)
        except AppError as exc:
            raise HTTPException(exc.status_code, exc.message) from exc
        except SQLAlchemyError as exc:
            raise database_error(exc) from exc
    except Exception:
        logging.getLogger(__name__).debug("Операция me завершилась ошибкой")
        raise


@router.post(
    "/auth/logout",
    status_code=204,
    summary="Отозвать refresh-токен",
    tags=["Авторизация"],
)
async def logout(data: Refresh, db: Session = Depends(get_db)):
    """Выполняет операцию logout; ошибки передаёт вызывающему слою."""
    try:
        try:
            await AuthController.logout(data, db)
        except AppError as exc:
            raise HTTPException(exc.status_code, exc.message) from exc
        except SQLAlchemyError as exc:
            raise database_error(exc) from exc
    except Exception:
        logging.getLogger(__name__).debug("Операция logout завершилась ошибкой")
        raise
