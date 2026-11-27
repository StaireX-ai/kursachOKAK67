import logging

"Единый HTTP-формат ошибок; SQL и входные пароли не отправляются клиенту."
import logging
from fastapi import HTTPException, Request
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from app.core.app_error import AppError

logger = logging.getLogger(__name__)
CODES = {
    400: "BAD_REQUEST",
    401: "UNAUTHORIZED",
    403: "FORBIDDEN",
    404: "NOT_FOUND",
    405: "METHOD_NOT_ALLOWED",
    409: "CONFLICT",
    413: "FILE_TOO_LARGE",
    422: "VALIDATION_ERROR",
    429: "RATE_LIMIT",
    500: "INTERNAL_ERROR",
    503: "UNAVAILABLE",
}


def database_error(exc: SQLAlchemyError) -> HTTPException:
    """Преобразует ошибку БД в безопасное сообщение."""
    try:
        if isinstance(exc, IntegrityError):
            return HTTPException(
                409, "Запись уже существует или используется другими данными"
            )
        logger.error("Ошибка обращения к PostgreSQL")
        return HTTPException(503, "База данных временно недоступна")
    except Exception:
        logging.getLogger(__name__).debug("Операция database_error завершилась ошибкой")
        raise


def error_response(
    request: Request, status: int, message: str, details=None, headers=None
):
    """Выполняет операцию error_response; ошибки передаёт вызывающему слою."""
    try:
        return JSONResponse(
            status_code=status,
            headers={
                "X-Request-ID": getattr(request.state, "request_id", ""),
                **(headers or {}),
            },
            content={
                "error": {
                    "code": CODES.get(status, "REQUEST_ERROR"),
                    "message": message,
                    "details": details or [],
                    "request_id": getattr(request.state, "request_id", ""),
                }
            },
        )
    except Exception:
        logging.getLogger(__name__).debug("Операция error_response завершилась ошибкой")
        raise


async def http_error(request: Request, exc: StarletteHTTPException):
    """Выполняет операцию http_error; ошибки передаёт вызывающему слою."""
    try:
        return error_response(
            request, exc.status_code, str(exc.detail), headers=exc.headers
        )
    except Exception:
        logging.getLogger(__name__).debug("Операция http_error завершилась ошибкой")
        raise


async def validation_error(request: Request, exc: RequestValidationError):
    """Выполняет операцию validation_error; ошибки передаёт вызывающему слою."""
    try:
        details = [
            {"field": ".".join(map(str, e["loc"])), "issue": e["type"]}
            for e in exc.errors()
        ]
        return error_response(request, 422, "Проверьте поля запроса", details)
    except Exception:
        logging.getLogger(__name__).debug(
            "Операция validation_error завершилась ошибкой"
        )
        raise


async def application_error(request: Request, exc: AppError):
    """Выполняет операцию application_error; ошибки передаёт вызывающему слою."""
    try:
        return error_response(request, exc.status_code, exc.message)
    except Exception:
        logging.getLogger(__name__).debug(
            "Операция application_error завершилась ошибкой"
        )
        raise


async def sql_error(request: Request, exc: SQLAlchemyError):
    """Выполняет операцию sql_error; ошибки передаёт вызывающему слою."""
    try:
        mapped = database_error(exc)
        return error_response(request, mapped.status_code, mapped.detail)
    except Exception:
        logging.getLogger(__name__).debug("Операция sql_error завершилась ошибкой")
        raise


async def unexpected_error(request: Request, exc: Exception):
    """Выполняет операцию unexpected_error; ошибки передаёт вызывающему слою."""
    try:
        logger.error(
            "Необработанная ошибка запроса %s",
            getattr(request.state, "request_id", ""),
        )
        return error_response(request, 500, "Внутренняя ошибка сервера")
    except Exception:
        logging.getLogger(__name__).debug(
            "Операция unexpected_error завершилась ошибкой"
        )
        raise
