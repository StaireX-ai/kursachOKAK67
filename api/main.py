"""Обе версии API с отдельными схемами OpenAPI."""

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy.exc import IntegrityError
from api.routes import router, v2_router
from api.settings import MEDIA_ROOT


def create_version(version):
    """Создаёт приложение выбранной версии."""
    instance = FastAPI(title="Книга вкуса — API " + version, version=version)
    if version == "v2":
        instance.include_router(v2_router)
    instance.include_router(router)
    if version == "v2":
        instance.router.routes = [
            r
            for r in instance.router.routes
            if not (
                getattr(r, "endpoint", None).__name__ == "recipes"
                if getattr(r, "endpoint", None)
                else False
            )
        ]

    @instance.exception_handler(IntegrityError)
    async def integrity_error(request: Request, exc: IntegrityError):
        """Скрывает детали SQL при нарушении целостности."""
        return JSONResponse(
            status_code=409,
            content={
                "detail": "Запись уже существует или используется другими данными"
            },
        )

    return instance


app = FastAPI(
    title="Книга вкуса",
    description="API v1 и v2 находятся по /api/v1/docs и /api/v2/docs",
)
app.mount("/api/v1", create_version("v1"))
app.mount("/api/v2", create_version("v2"))
MEDIA_ROOT.mkdir(parents=True, exist_ok=True)
app.mount("/media", StaticFiles(directory=MEDIA_ROOT), name="media")


@app.get("/health")
def health():
    """Проверяет доступность HTTP-сервера."""
    return {"status": "ok"}
