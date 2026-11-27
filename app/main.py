import logging

"Единая v1; главный lifespan отвечает за подключение и Word-отчёт."
import asyncio
import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI, Depends
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.openapi.docs import get_swagger_ui_html
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.database import init_db, close_db
from app.db.session import get_session
from app.core.config import ROOT, MEDIA_ROOT, REPORT_DIR
from app.core.dependencies import admin_user
from app.core.app_error import AppError
from app.core.report_utils import generate_word_report
from app.api import errors
from app.api.middleware import install_middleware
from app.schemas.error_response import ErrorResponse
from app.api.v1 import (
    auth_router,
    reference_router,
    ingredient_router,
    recipe_router,
    review_router,
    story_router,
    media_router,
    export_router,
)
import app.models

logging.basicConfig(level=logging.INFO, format="%(message)s")


@asynccontextmanager
async def lifespan(application: FastAPI):
    """Выполняет операцию lifespan; ошибки передаёт вызывающему слою."""
    try:
        try:
            await init_db()
            await asyncio.to_thread(generate_word_report)
            yield
        finally:
            await close_db()
    except Exception:
        logging.getLogger(__name__).debug("Операция lifespan завершилась ошибкой")
        raise


app = FastAPI(
    title="Книга вкуса — API",
    version="1.0.0",
    docs_url=None,
    redoc_url=None,
    openapi_url="/api/v1/openapi.json",
    lifespan=lifespan,
    description="АРМ хранения рецептов. Одна версия v1. Даты/время — ISO 8601 с часовым поясом; количества — точные десятичные значения.",
)
for exception, handler in [
    (HTTPException, errors.http_error),
    (RequestValidationError, errors.validation_error),
    (AppError, errors.application_error),
    (SQLAlchemyError, errors.sql_error),
    (Exception, errors.unexpected_error),
]:
    app.add_exception_handler(exception, handler)
install_middleware(app)
responses = {
    code: {"model": ErrorResponse}
    for code in [400, 401, 403, 404, 405, 409, 413, 422, 429, 500, 503]
}
for module in [
    auth_router,
    reference_router,
    ingredient_router,
    recipe_router,
    review_router,
    story_router,
    media_router,
    export_router,
]:
    app.include_router(module.router, prefix="/api/v1", responses=responses)
MEDIA_ROOT.mkdir(parents=True, exist_ok=True)
app.mount("/media", StaticFiles(directory=MEDIA_ROOT), name="media")
app.mount("/dist", StaticFiles(directory=ROOT / "dist"), name="dist")


@app.get("/api/v1/docs", include_in_schema=False)
async def swagger():
    """Swagger работает без доступа к внешнему CDN."""
    try:
        return get_swagger_ui_html(
            openapi_url=app.openapi_url,
            title=app.title,
            swagger_js_url="/dist/swagger-ui-bundle.js",
            swagger_css_url="/dist/swagger-ui.css",
            swagger_favicon_url="/dist/favicon.svg",
        )
    except Exception:
        logging.getLogger(__name__).debug("Операция swagger завершилась ошибкой")
        raise


@app.get("/health", tags=["Состояние"], response_model=dict[str, str])
async def health(db: AsyncSession = Depends(get_session)):
    """Проверяет доступность HTTP и PostgreSQL."""
    try:
        await db.execute(text("SELECT 1"))
        return {"status": "ok", "database": "ok", "version": "v1"}
    except Exception:
        logging.getLogger(__name__).debug("Операция health завершилась ошибкой")
        raise


@app.get("/api/v1/reports/project.docx", tags=["Отчёты"], responses=responses)
async def report(user=Depends(admin_user)):
    """Пересоздаёт технический Word-отчёт и отдаёт администратору."""
    try:
        await asyncio.to_thread(generate_word_report)
        return FileResponse(
            REPORT_DIR / "word_report.docx",
            filename="word_report.docx",
            media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        )
    except Exception:
        logging.getLogger(__name__).debug("Операция report завершилась ошибкой")
        raise
