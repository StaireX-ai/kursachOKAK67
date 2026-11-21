import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session
from api.db import engine, get_db
from api.main import app
from api.models import User
from api.security import hash_password


@pytest.fixture
def db():
    with engine.connect() as connection:
        transaction = connection.begin()
        session = Session(
            bind=connection, join_transaction_mode="create_savepoint"
        )
        yield session
        session.close()
        transaction.rollback()


@pytest.fixture
def client(db):
    def override():
        try:
            yield db
        except Exception:
            db.rollback()
            raise

    app.dependency_overrides[get_db] = override
    for route in app.routes:
        if hasattr(route, "app") and hasattr(
            route.app, "dependency_overrides"
        ):
            route.app.dependency_overrides[get_db] = override
    with TestClient(app) as client:
        yield client
    for route in app.routes:
        if hasattr(route, "app") and hasattr(
            route.app, "dependency_overrides"
        ):
            route.app.dependency_overrides.clear()


@pytest.fixture
def admin(client, db):
    db.add(
        User(
            username="test_admin",
            email="admin@tests.example",
            role="admin",
            password_hash=hash_password("Password123!"),
        )
    )
    db.commit()
    return {
        "Authorization": "Bearer "
        + client.post(
            "/api/v1/auth/login",
            json={"username": "test_admin", "password": "Password123!"},
        ).json()["access_token"]
    }


@pytest.fixture
def member(client):
    data = client.post(
        "/api/v1/auth/register",
        json={
            "username": "test_member",
            "email": "member@tests.example",
            "password": "Password123!",
        },
    ).json()
    return {"Authorization": "Bearer " + data["access_token"]}


@pytest.fixture
def catalog(client, admin):
    def post(path, data):
        response = client.post("/api/v1" + path, json=data, headers=admin)
        assert response.status_code == 201, response.text
        return response.json()

    gram = post("/units", {"name": "Тест грамм", "symbol": "г"})
    spoon = post("/units", {"name": "Тест ложка", "symbol": "лж"})
    category = post("/categories", {"name": "Тест десерт"})
    flour = post(
        "/ingredients", {"name": "Тест мука", "base_unit_id": gram["id"]}
    )
    post(
        f"/ingredients/{flour['id']}/conversions",
        {"unit_id": spoon["id"], "factor": "25"},
    )
    post(
        f"/ingredients/{flour['id']}/prices",
        {"amount": "100", "quantity": "1000", "unit_id": gram["id"]},
    )
    return dict(
        gram=gram["id"],
        spoon=spoon["id"],
        category=category["id"],
        flour=flour["id"],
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
def recipe(client, admin, payload):
    response = client.post("/api/v1/recipes", json=payload, headers=admin)
    assert response.status_code == 201, response.text
    return response.json()
