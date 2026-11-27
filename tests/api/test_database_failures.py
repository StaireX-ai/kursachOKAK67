"""Сбой PostgreSQL не должен превращаться в успех или раскрывать SQL."""

from unittest.mock import AsyncMock, Mock
from httpx import AsyncClient, ASGITransport
from sqlalchemy.exc import OperationalError, IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
import pytest
from app.main import app
from app.db.session import get_session
from app.core.dependencies import current_user, admin_user
from app.core.security import create_token
from app.models import User

RECIPE = {
    "title": "Рецепт",
    "servings": 1,
    "ingredients": [{"ingredient_id": 1, "quantity": 10, "unit_id": 1}],
    "steps": [{"position": 1, "action": "Смешать", "duration_minutes": 1}],
}
CASES = [
    ("GET", "/units", None),
    ("POST", "/units", {"name": "Грамм", "symbol": "г"}),
    ("GET", "/categories", None),
    ("POST", "/categories", {"name": "Суп"}),
    ("PATCH", "/categories/1", {"name": "Суп"}),
    ("DELETE", "/categories/1", None),
    ("GET", "/ingredients", None),
    ("POST", "/ingredients", {"name": "Мука", "base_unit_id": 1}),
    ("PUT", "/ingredients/1", {"name": "Мука", "base_unit_id": 1}),
    ("DELETE", "/ingredients/1", None),
    ("POST", "/ingredients/1/conversions", {"unit_id": 2, "factor": 25}),
    ("GET", "/ingredients/1/convert?from_unit_id=1&to_unit_id=2&quantity=1", None),
    ("GET", "/ingredients/1/prices", None),
    ("POST", "/ingredients/1/prices", {"unit_id": 1, "quantity": 100, "amount": 10}),
    ("GET", "/recipes", None),
    ("GET", "/recipes/1", None),
    ("POST", "/recipes", RECIPE),
    ("PUT", "/recipes/1", RECIPE),
    ("PATCH", "/recipes/1", {"title": "Новое"}),
    ("DELETE", "/recipes/1", None),
    ("GET", "/recipes/1/reviews", None),
    ("POST", "/recipes/1/reviews", {"text": "Текст", "rating": 5}),
    ("GET", "/moderation/reviews", None),
    ("POST", "/reviews/1/moderate", {"status": "approved"}),
    ("GET", "/recipes/1/stories", None),
    ("POST", "/recipes/1/stories", {"text": "История"}),
    ("GET", "/recipes/1/export.docx", None),
    (
        "POST",
        "/auth/register",
        {
            "username": "sample",
            "email": "s@example.com",
            "password": "Password123!",
            "last_name": "Иванов",
            "first_name": "Иван",
        },
    ),
    ("POST", "/auth/login", {"username": "sample", "password": "Password123!"}),
    ("POST", "/auth/refresh", {"refresh_token": create_token(1, "refresh")}),
    ("POST", "/auth/logout", {"refresh_token": create_token(1, "refresh")}),
]


@pytest.mark.parametrize(
    "kind,status", [("connection", 503), ("conflict", 409), ("unexpected", 500)]
)
@pytest.mark.parametrize("method,path,data", CASES)
async def test_failure_rolls_back_and_hides_details(method, path, data, kind, status):
    secret = "private_sql_details_password"
    exc = (
        OperationalError("SELECT secret", {}, Exception(secret))
        if kind == "connection"
        else (
            IntegrityError("INSERT secret", {}, Exception(secret))
            if kind == "conflict"
            else RuntimeError(secret)
        )
    )
    session = Mock(spec=AsyncSession)
    for name in [
        "get",
        "scalar",
        "scalars",
        "execute",
        "commit",
        "flush",
        "refresh",
        "delete",
    ]:
        setattr(session, name, AsyncMock(side_effect=exc))
    session.add = Mock(side_effect=exc)
    session.rollback = AsyncMock()

    async def database():
        try:
            yield session
        except Exception:
            await session.rollback()
            raise

    async def user():
        return User(
            id=1,
            username="admin",
            email="a@example.com",
            password_hash="hash",
            role="admin",
        )

    app.dependency_overrides.update(
        {get_session: database, current_user: user, admin_user: user}
    )
    try:
        async with AsyncClient(
            transport=ASGITransport(app=app, raise_app_exceptions=False),
            base_url="http://test",
        ) as client:
            response = await client.request(method, "/api/v1" + path, json=data)
        assert response.status_code == status, response.text
        assert secret not in response.text and "SELECT secret" not in response.text
        assert response.json()["error"]["request_id"]
        session.rollback.assert_awaited()
    finally:
        app.dependency_overrides.clear()
