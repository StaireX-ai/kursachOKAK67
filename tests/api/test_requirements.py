import asyncio
import inspect
from pathlib import Path
from time import perf_counter
import pytest
import schemathesis
from sqlalchemy import text
from fastapi.routing import APIRoute
from docx import Document
from app.main import app
from app.models import User
from app.core import report_utils
from app.schemas.error_response import ErrorResponse


async def test_single_v1_contract_and_crud(client, admin, member, recipe):
    schema = schemathesis.openapi.from_dict(app.openapi())
    response = await client.get("/api/v1/recipes?page=1&page_size=1")
    schema["/api/v1/recipes"]["GET"].validate_response(response)
    assert response.json()["total"] == 1 and response.json()["pages"] == 1
    for path in ["/api/v1/recipes?page=0", "/api/v1/recipes/-1", "/api/v2/recipes"]:
        result = await client.get(path)
        assert result.status_code in [404, 422]
        ErrorResponse.model_validate(result.json())
        assert result.json()["error"]["request_id"] == result.headers["X-Request-ID"]
    path = f"/api/v1/recipes/{recipe['id']}"
    assert (await client.delete(path)).status_code == 401
    assert (await client.delete(path, headers=member)).status_code == 403
    assert (await client.delete(path, headers=admin)).status_code == 204
    assert (await client.get(path)).status_code == 404
    assert all(
        inspect.iscoroutinefunction(route.endpoint)
        for route in app.routes
        if isinstance(route, APIRoute)
    )
    assert all("/v2" not in path for path in app.openapi()["paths"])


@pytest.mark.parametrize(
    "change",
    [
        {"password": "12345678"},
        {"password": "abcdefgh!"},
        {"password": "Abcdef123"},
        {"email": "wrong"},
        {"last_name": "123"},
        {"first_name": " "},
        {"role": "admin"},
    ],
)
async def test_registration_rules(client, change):
    data = {
        "username": "new_user",
        "email": "new@example.com",
        "password": "Password123!",
        "last_name": "Иванов",
        "first_name": "Иван",
        "patronymic": "Иванович",
    }
    data.update(change)
    result = await client.post("/api/v1/auth/register", json=data)
    assert result.status_code == 422
    assert "Password123!" not in result.text
    ErrorResponse.model_validate(result.json())


async def test_full_name_refresh_rotation_logout(client, member):
    profile = (await client.get("/api/v1/auth/me", headers=member)).json()
    assert profile["full_name"] == "Иванов Иван"
    assert "password_hash" not in profile
    assert (
        User(
            last_name="Иванов", first_name="Иван", patronymic="Иванович"
        ).get_full_name()
        == "Иванов Иван Иванович"
    )
    pair = (
        await client.post(
            "/api/v1/auth/login",
            json={"username": "test_member", "password": "Password123!"},
        )
    ).json()
    refreshed = await client.post(
        "/api/v1/auth/refresh", json={"refresh_token": pair["refresh_token"]}
    )
    assert refreshed.status_code == 200
    assert (
        await client.post(
            "/api/v1/auth/refresh", json={"refresh_token": pair["refresh_token"]}
        )
    ).status_code == 401
    refresh = refreshed.json()["refresh_token"]
    assert (
        await client.post("/api/v1/auth/logout", json={"refresh_token": refresh})
    ).status_code == 204
    assert (
        await client.post("/api/v1/auth/refresh", json={"refresh_token": refresh})
    ).status_code == 401


async def test_idempotency(client, admin):
    headers = admin | {"Idempotency-Key": "test-category"}
    first = await client.post(
        "/api/v1/categories", json={"name": "Идемпотентность"}, headers=headers
    )
    second = await client.post(
        "/api/v1/categories", json={"name": "Идемпотентность"}, headers=headers
    )
    assert first.status_code == second.status_code == 201
    assert first.json() == second.json()
    assert second.headers["X-Idempotent-Replay"] == "true"
    different = await client.post(
        "/api/v1/categories", json={"name": "Другое"}, headers=headers
    )
    assert different.status_code == 409
    assert (
        await client.post("/api/v1/auth/login", json={}, headers=headers)
    ).status_code == 400


async def test_database_does_not_block_event_loop(db):
    assert db.bind.dialect.driver == "asyncpg"
    beats = []

    async def heartbeat():
        for _ in range(10):
            await asyncio.sleep(0.01)
            beats.append(perf_counter())

    start = perf_counter()
    await asyncio.gather(db.execute(text("SELECT pg_sleep(0.2)")), heartbeat())
    assert len(beats) == 10
    assert beats[4] - start < 0.2


async def test_report_and_offline_docs(client, admin, tmp_path, monkeypatch):
    monkeypatch.setattr(report_utils, "REPORT_DIR", tmp_path)
    import app.main

    monkeypatch.setattr(app.main, "REPORT_DIR", tmp_path)
    assert (await client.get("/api/v1/reports/project.docx")).status_code == 401
    response = await client.get("/api/v1/reports/project.docx", headers=admin)
    assert response.status_code == 200
    assert (tmp_path / "word_report.docx").exists()
    from io import BytesIO

    assert "API v1" in Document(BytesIO(response.content)).paragraphs[0].text
    docs = await client.get("/api/v1/docs")
    assert "/dist/swagger-ui-bundle.js" in docs.text
    assert "cdn.jsdelivr" not in docs.text
    assert (await client.get("/dist/swagger-ui-bundle.js")).status_code == 200


async def test_rate_limit(monkeypatch):
    from fastapi import FastAPI
    from httpx import AsyncClient, ASGITransport
    import app.api.middleware as middleware

    monkeypatch.setattr(middleware, "RATE_LIMIT", 2)
    mini = FastAPI()
    middleware.install_middleware(mini)

    @mini.get("/api/test")
    async def endpoint():
        return {"ok": True}

    async with AsyncClient(
        transport=ASGITransport(app=mini), base_url="http://test"
    ) as client:
        assert (await client.get("/api/test")).status_code == 200
        assert (await client.get("/api/test")).status_code == 200
        reply = await client.get("/api/test")
        assert reply.status_code == 429 and reply.headers["Retry-After"] == "60"
        ErrorResponse.model_validate(reply.json())


async def test_password_spaces_are_not_silently_removed(client, member):
    response = await client.post(
        "/api/v1/auth/login",
        json={"username": "test_member", "password": " Password123! "},
    )
    assert response.status_code == 401


async def test_invalid_update_keeps_original_recipe(client, admin, recipe, payload):
    path = "/api/v1/recipes/" + str(recipe["id"])
    before = (await client.get(path)).json()
    payload["steps"][0]["predecessors"] = [2]
    assert (await client.put(path, json=payload, headers=admin)).status_code == 422
    assert (await client.get(path)).json() == before


async def test_middleware_error_has_request_id_header(client):
    response = await client.get(
        "/api/v1/recipes", headers={"Idempotency-Key": "invalid-get"}
    )
    assert response.status_code == 400
    assert response.headers["X-Request-ID"] == response.json()["error"]["request_id"]
