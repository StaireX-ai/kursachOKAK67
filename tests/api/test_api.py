from datetime import datetime, timedelta, timezone
from decimal import Decimal
from io import BytesIO
import pytest
import jwt
from PIL import Image
from openpyxl import load_workbook
from docx import Document
from api.security import create_token, decode_token, verify_password
from api.settings import JWT_SECRET


def test_auth(client, member):
    assert client.get("/health").json() == {"status": "ok"}
    me = client.get("/api/v1/auth/me", headers=member)
    assert me.status_code == 200 and me.json()["role"] == "user"
    assert client.get("/api/v1/auth/me").status_code == 401
    assert (
        client.get(
            "/api/v1/auth/me", headers={"Authorization": "Bearer broken"}
        ).status_code
        == 401
    )
    pair = client.post(
        "/api/v2/auth/login",
        json={"username": "test_member", "password": "Password123!"},
    ).json()
    assert (
        client.post(
            "/api/v2/auth/refresh",
            json={"refresh_token": pair["refresh_token"]},
        ).status_code
        == 200
    )
    assert (
        client.post(
            "/api/v1/auth/refresh",
            json={"refresh_token": pair["access_token"]},
        ).status_code
        == 401
    )
    assert (
        client.post(
            "/api/v1/auth/login",
            json={"username": "test_member", "password": "wrongpass"},
        ).status_code
        == 401
    )
    assert (
        client.post(
            "/api/v1/auth/register",
            json={
                "username": "test_member",
                "email": "x@t.org",
                "password": "Password123!",
            },
        ).status_code
        == 409
    )
    assert (
        client.post(
            "/api/v1/auth/register",
            json={"username": "a", "email": "broken", "password": "123"},
        ).status_code
        == 422
    )
    assert (
        client.post(
            "/api/v1/categories", json={"name": "x"}, headers=member
        ).status_code
        == 403
    )


def test_token_edges():
    assert not verify_password("password", "notahash")
    assert decode_token(create_token(123, "refresh")) is None
    expired = jwt.encode(
        {
            "sub": "1",
            "exp": datetime.now(timezone.utc) - timedelta(seconds=1),
            "type": "access",
        },
        JWT_SECRET,
        algorithm="HS256",
    )
    assert decode_token(expired) is None
    assert decode_token(create_token("notint")) is None


def test_versions(client, admin, recipe):
    v1 = client.get("/api/v1/recipes").json()
    v2 = client.get("/api/v2/recipes?page=1&page_size=1").json()
    assert isinstance(v1, list) and v2["items"][0]["id"] == recipe["id"]
    assert v2["total"] >= 1
    assert client.get("/api/v2/recipes?page=0").status_code == 422
    assert client.get("/api/v1/recipes?q=несуществующий").json() == []
    assert client.get(
        "/api/v1/recipes?category_id=" + str(recipe["category_ids"][0])
    ).json()
    assert (
        client.get("/api/v1/recipes/" + str(recipe["id"])).json()
        == client.get("/api/v2/recipes/" + str(recipe["id"])).json()
    )
    for version in ["v1", "v2"]:
        schema = client.get(f"/api/{version}/openapi.json").json()
        assert ("delete" in schema["paths"]["/recipes/{oid}"]) == (
            version == "v2"
        )
        assert client.get(f"/api/{version}/docs").status_code == 200
    assert (
        client.delete(
            "/api/v1/recipes/" + str(recipe["id"]), headers=admin
        ).status_code
        == 405
    )
    assert (
        client.delete(
            "/api/v2/recipes/" + str(recipe["id"]), headers=admin
        ).status_code
        == 204
    )
    assert (
        client.get("/api/v1/recipes/" + str(recipe["id"])).status_code == 404
    )
    assert (
        client.delete(
            "/api/v2/recipes/" + str(recipe["id"]), headers=admin
        ).status_code
        == 404
    )


def test_calculations(client, admin, recipe, catalog):
    assert Decimal(recipe["estimated_cost"]) == 10
    assert Decimal(recipe["cooking_minutes"]) == 30
    assert (
        Decimal(recipe["steps"][1]["inherited_ingredients"][0]["quantity"])
        == 50
    )
    r = client.get(
        f"/api/v1/ingredients/{catalog['flour']}/convert",
        params={
            "quantity": 2,
            "from_unit_id": catalog["spoon"],
            "to_unit_id": catalog["gram"],
        },
    )
    assert Decimal(r.json()["quantity"]) == 50
    assert (
        client.get(
            f"/api/v1/ingredients/{catalog['flour']}/convert",
            params={
                "quantity": 0,
                "from_unit_id": catalog["spoon"],
                "to_unit_id": catalog["gram"],
            },
        ).status_code
        == 422
    )
    assert client.get("/api/v1/ingredients").json()[0]["conversions"]
    assert client.get("/api/v1/units").status_code == 200
    assert client.get("/api/v1/categories").status_code == 200
    p = f"/api/v1/ingredients/{catalog['flour']}/prices"
    assert len(client.get(p).json()) == 1
    assert (
        client.post(
            p,
            headers=admin,
            json={"amount": 200, "quantity": 1000, "unit_id": catalog["gram"]},
        ).status_code
        == 201
    )
    assert len(client.get(p).json()) == 2
    assert (
        Decimal(
            client.get("/api/v1/recipes/" + str(recipe["id"])).json()[
                "estimated_cost"
            ]
        )
        == 20
    )


def test_edit_recipe(client, admin, recipe, payload):
    path = "/api/v1/recipes/" + str(recipe["id"])
    payload["title"] = "Обновлённый пирог"
    assert (
        client.put(path, json=payload, headers=admin).json()["title"]
        == payload["title"]
    )
    assert (
        client.patch(path, json={"servings": 3}, headers=admin).json()[
            "servings"
        ]
        == 3
    )
    assert (
        client.patch(path, json={"servings": 0}, headers=admin).status_code
        == 422
    )
    assert (
        client.patch(path, json={"unknown": 1}, headers=admin).status_code
        == 422
    )


@pytest.mark.parametrize(
    "change",
    [
        "cycle",
        "unknown_parent",
        "duplicate_category",
        "duplicate_part",
        "too_much",
        "unknown_part",
        "photo",
        "duplicate_step_part",
    ],
)
def test_recipe_validation(client, admin, payload, change):
    if change == "cycle":
        payload["steps"][0]["predecessors"] = [2]
    if change == "unknown_parent":
        payload["steps"][0]["predecessors"] = [999]
    if change == "duplicate_category":
        payload["category_ids"] *= 2
    if change == "duplicate_part":
        payload["ingredients"] *= 2
    if change == "too_much":
        payload["steps"][0]["ingredients"][0]["quantity"] = 999
    if change == "unknown_part":
        payload["steps"][0]["ingredients"][0]["ingredient_id"] = 999
    if change == "photo":
        payload["photos"] = ["https://example.com/x.jpg"]
    if change == "duplicate_step_part":
        payload["steps"][0]["ingredients"] *= 2
    assert (
        client.post("/api/v1/recipes", json=payload, headers=admin).status_code
        == 422
    )


@pytest.mark.parametrize(
    "rating,expected",
    [
        (-1, 422),
        (0, 201),
        (1, 201),
        (9, 201),
        (10, 201),
        (11, 422),
        (1.5, 422),
        ("5", 422),
    ],
)
def test_rating_boundaries(client, member, recipe, rating, expected):
    response = client.post(
        f"/api/v1/recipes/{recipe['id']}/reviews",
        headers=member,
        json={"rating": rating, "text": "Хорошо"},
    )
    assert response.status_code == expected


def test_moderation_and_stories(client, admin, member, recipe):
    path = f"/api/v1/recipes/{recipe['id']}"
    review = client.post(
        path + "/reviews",
        headers=member,
        json={"rating": 10, "text": "Вкусно"},
    ).json()
    assert client.get(path + "/reviews").json() == []
    assert (
        client.get("/api/v1/moderation/reviews", headers=member).status_code
        == 403
    )
    assert (
        client.get("/api/v1/moderation/reviews", headers=admin).json()[0][
            "status"
        ]
        == "pending"
    )
    assert (
        client.post(
            f"/api/v1/reviews/{review['id']}/moderate",
            headers=admin,
            json={"status": "approved"},
        ).status_code
        == 200
    )
    assert len(client.get(path + "/reviews").json()) == 1
    client.post(
        f"/api/v1/reviews/{review['id']}/moderate",
        headers=admin,
        json={"status": "rejected"},
    )
    assert client.get(path + "/reviews").json() == []
    assert (
        client.post(path + "/stories", json={"text": "История"}).status_code
        == 401
    )
    assert (
        client.post(
            path + "/stories",
            headers=member,
            json={"text": "Готовил впервые", "photos": ["/media/test.jpg"]},
        ).status_code
        == 201
    )
    assert client.get(path + "/stories").json()[0]["photos"] == [
        "/media/test.jpg"
    ]


def test_exports_and_media(client, member, recipe, tmp_path, monkeypatch):
    import api.routes

    monkeypatch.setattr(api.routes, "MEDIA_ROOT", tmp_path)
    path = f"/api/v1/recipes/{recipe['id']}"
    doc = client.get(path + "/export.docx")
    sheet = client.get(path + "/export.xlsx")
    assert doc.status_code == 200 and sheet.status_code == 200
    assert Document(BytesIO(doc.content)).paragraphs[0].text == recipe["title"]
    assert (
        load_workbook(BytesIO(sheet.content)).active["B1"].value
        == recipe["title"]
    )
    assert client.get(path + "/export.csv").status_code == 404
    stream = BytesIO()
    Image.new("RGB", (20, 20), "red").save(stream, "PNG")
    response = client.post(
        "/api/v1/media",
        headers=member,
        files={"file": ("x.png", stream.getvalue(), "image/png")},
    )
    assert (
        response.status_code == 201 and len(list(tmp_path.glob("*.jpg"))) == 1
    )
    assert (
        client.post(
            "/api/v1/media",
            headers=member,
            files={"file": ("x.png", b"notimage")},
        ).status_code
        == 422
    )
    assert (
        client.post(
            "/api/v1/media",
            headers=member,
            files={"file": ("x.png", b"a" * (5 * 1024 * 1024 + 1))},
        ).status_code
        == 413
    )


def test_reference_changes(client, admin, catalog):
    category = "/api/v1/categories/" + str(catalog["category"])
    assert (
        client.patch(category, headers=admin, json={"name": "Новое"}).json()[
            "name"
        ]
        == "Новое"
    )
    assert client.delete(category, headers=admin).status_code == 204
    path = "/api/v1/ingredients/" + str(catalog["flour"])
    assert (
        client.put(
            path,
            headers=admin,
            json={
                "name": "Мука новая",
                "base_unit_id": catalog["gram"],
                "image_url": "/media/test.jpg",
            },
        ).status_code
        == 200
    )
    assert (
        client.put(
            path,
            headers=admin,
            json={"name": "Мука", "base_unit_id": catalog["spoon"]},
        ).status_code
        == 422
    )
    assert (
        client.post(
            path + "/conversions",
            headers=admin,
            json={"unit_id": catalog["gram"], "factor": 1},
        ).status_code
        == 422
    )
    assert (
        client.post(
            path + "/conversions",
            headers=admin,
            json={"unit_id": catalog["spoon"], "factor": 25},
        ).status_code
        == 409
    )
    assert (
        client.post(
            path + "/prices",
            headers=admin,
            json={
                "unit_id": catalog["gram"],
                "amount": 10,
                "quantity": 1,
                "effective_at": "2026-01-01T00:00:00",
            },
        ).status_code
        == 422
    )
    assert client.delete(path, headers=admin).status_code == 204


def test_missing_price_and_conversion(client, admin, payload, catalog):
    other = client.post(
        "/api/v1/ingredients",
        headers=admin,
        json={"name": "Без цены", "base_unit_id": catalog["gram"]},
    ).json()
    payload["ingredients"].append(
        {
            "ingredient_id": other["id"],
            "quantity": 1,
            "unit_id": catalog["gram"],
            "optional": True,
        }
    )
    recipe = client.post("/api/v1/recipes", headers=admin, json=payload).json()
    assert recipe["cost_complete"] is False and recipe["missing_prices"] == [
        "Без цены"
    ]
    assert (
        client.get(
            f"/api/v1/ingredients/{other['id']}/convert",
            params={
                "quantity": 1,
                "from_unit_id": catalog["gram"],
                "to_unit_id": catalog["spoon"],
            },
        ).status_code
        == 422
    )
    assert (
        client.delete(
            "/api/v1/ingredients/" + str(catalog["flour"]), headers=admin
        ).status_code
        == 409
    )
