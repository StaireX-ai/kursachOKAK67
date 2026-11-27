import os
import pytest
from httpx import AsyncClient, ASGITransport
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.pool import NullPool
from app.core.config import DATABASE_URL
from app.db.session import get_session
from app.main import app
from app.models import User
from app.core.security import hash_password


@pytest.fixture
async def db():
    assert DATABASE_URL.endswith(
        "_test"
    ), "Тесты допускаются только в отдельной базе *_test"
    engine = create_async_engine(DATABASE_URL, poolclass=NullPool)
    async with engine.connect() as connection:
        transaction = await connection.begin()
        session = AsyncSession(
            bind=connection,
            join_transaction_mode="create_savepoint",
            expire_on_commit=False,
        )
        yield session
        await session.close()
        await transaction.rollback()
    await engine.dispose()


@pytest.fixture
async def client(db):
    async def override():
        try:
            yield db
        except Exception:
            await db.rollback()
            raise

    app.dependency_overrides[get_session] = override
    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test"
    ) as client:
        yield client
    app.dependency_overrides.clear()


@pytest.fixture
async def admin(client, db):
    db.add(
        User(
            username="test_admin",
            email="admin@tests.example",
            role="admin",
            password_hash=hash_password("Password123!"),
        )
    )
    await db.commit()
    return {
        "Authorization": "Bearer "
        + (
            await client.post(
                "/api/v1/auth/login",
                json={"username": "test_admin", "password": "Password123!"},
            )
        ).json()["access_token"]
    }


@pytest.fixture
async def member(client):
    data = (
        await client.post(
            "/api/v1/auth/register",
            json={
                "username": "test_member",
                "email": "member@example.com",
                "last_name": "Иванов",
                "first_name": "Иван",
                "password": "Password123!",
            },
        )
    ).json()
    return {"Authorization": "Bearer " + data["access_token"]}


@pytest.fixture
async def catalog(client, admin):

    async def post(path, data):
        response = await client.post("/api/v1" + path, json=data, headers=admin)
        assert response.status_code == 201, response.text
        return response.json()

    gram = await post("/units", {"name": "Тест грамм", "symbol": "г"})
    spoon = await post("/units", {"name": "Тест ложка", "symbol": "лж"})
    category = await post("/categories", {"name": "Тест десерт"})
    flour = await post(
        "/ingredients", {"name": "Тест мука", "base_unit_id": gram["id"]}
    )
    await post(
        f"/ingredients/{flour['id']}/conversions",
        {"unit_id": spoon["id"], "factor": "25"},
    )
    await post(
        f"/ingredients/{flour['id']}/prices",
        {"amount": "100", "quantity": "1000", "unit_id": gram["id"]},
    )
    return dict(
        gram=gram["id"], spoon=spoon["id"], category=category["id"], flour=flour["id"]
    )


@pytest.fixture
def payload(catalog):
    c = catalog
    return {
        "title": "Тест пирог",
        "description": "Учебный рецепт",
        "servings": 2,
        "category_ids": [c["category"]],
        "ingredients": [
            {
                "ingredient_id": c["flour"],
                "quantity": "100",
                "unit_id": c["gram"],
                "optional": False,
            }
        ],
        "steps": [
            {
                "position": 1,
                "action": "Замесить",
                "duration_minutes": 10,
                "predecessors": [],
                "ingredients": [
                    {
                        "ingredient_id": c["flour"],
                        "quantity": "2",
                        "unit_id": c["spoon"],
                    }
                ],
                "photos": ["/media/test.jpg"],
            },
            {
                "position": 2,
                "action": "Выпекать",
                "duration_minutes": 20,
                "predecessors": [1],
                "ingredients": [
                    {
                        "ingredient_id": c["flour"],
                        "quantity": "50",
                        "unit_id": c["gram"],
                    }
                ],
                "photos": [],
            },
        ],
        "photos": ["/media/test.jpg"],
    }


@pytest.fixture
async def recipe(client, admin, payload):
    response = await client.post("/api/v1/recipes", json=payload, headers=admin)
    assert response.status_code == 201, response.text
    return response.json()
