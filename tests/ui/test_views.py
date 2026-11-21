import pytest
from recipes.api_error import APIError


@pytest.mark.parametrize(
    "url", ["/", "/login/", "/register/", "/recipes/1/", "/converter/"]
)
def test_public_pages(web, api, url):
    response = web.get(url)
    assert response.status_code == 200
    assert b"<!doctype html>" in response.content


@pytest.mark.parametrize(
    "url",
    ["/recipes/new/", "/recipes/1/edit/", "/moderation/", "/references/"],
)
def test_admin_pages(administrator, api, url):
    assert administrator.get(url).status_code == 200


def test_permissions(web, api):
    assert web.get("/references/").status_code == 403
    assert web.get("/logout/").status_code == 405
    assert web.post("/version/", {"version": "bad"}).status_code == 400
    assert web.post("/version/", {"version": "v1"}).status_code == 302
    assert web.session["api_version"] == "v1"


def test_auth(web, api):
    assert (
        web.post(
            "/login/", {"username": "reader", "password": "password"}
        ).status_code
        == 302
    )
    assert web.session["user"]["username"] == "reader"
    assert web.post("/logout/").status_code == 302
    assert not web.session.get("user")
    assert (
        web.post(
            "/register/",
            {
                "username": "reader",
                "password": "password",
                "confirm": "other",
                "email": "x@e.org",
            },
        ).status_code
        == 400
    )
    assert (
        web.post(
            "/register/",
            {
                "username": "reader",
                "password": "password",
                "confirm": "password",
                "email": "x@e.org",
            },
        ).status_code
        == 302
    )


def test_api_errors(web, api):
    api.side_effect = APIError("Нет доступа", 403)
    response = web.get("/")
    assert (
        response.status_code == 403
        and "Нет доступа" in response.content.decode()
    )


def test_lists_and_feedback(administrator, api):
    assert (
        administrator.post(
            "/recipes/1/", {"action": "review", "text": "Хорошо", "rating": 10}
        ).status_code
        == 302
    )
    assert (
        administrator.post(
            "/recipes/1/", {"action": "story", "text": "Получилось"}
        ).status_code
        == 302
    )
    assert (
        administrator.post(
            "/moderation/", {"id": 1, "status": "approved"}
        ).status_code
        == 302
    )
    assert administrator.post("/recipes/1/delete/").status_code == 302
    assert (
        administrator.post(
            "/converter/",
            {
                "ingredient_id": 1,
                "quantity": 2,
                "from_unit_id": 1,
                "to_unit_id": 2,
            },
        ).status_code
        == 200
    )
    assert administrator.get("/recipes/1/export/docx/").content == b"file"


@pytest.mark.parametrize(
    "data",
    [
        {"action": "unit", "name": "Грамм", "symbol": "г"},
        {"action": "category", "name": "Суп"},
        {"action": "category", "id": 1, "name": "Суп"},
        {"action": "delete_category", "id": 1},
        {"action": "delete_ingredient", "id": 1},
        {"action": "ingredient", "name": "Мука", "unit_id": 1},
        {"action": "ingredient", "id": 1, "name": "Мука", "unit_id": 1},
        {"action": "conversion", "id": 1, "unit_id": 2, "factor": 25},
        {
            "action": "price",
            "id": 1,
            "unit_id": 1,
            "amount": 100,
            "quantity": 1000,
        },
    ],
)
def test_reference_forms(administrator, api, data):
    assert administrator.post("/references/", data).status_code == 302


def test_unknown_action(administrator, api):
    assert (
        administrator.post("/references/", {"action": "unknown"}).status_code
        == 400
    )


def test_recipe_form(administrator, api):
    data = {
        "title": "Блины",
        "description": "Тесто",
        "servings": 2,
        "categories": [1],
        "part_count": 2,
        "p0_ingredient": 1,
        "p0_quantity": 100,
        "p0_unit": 1,
        "p0_optional": "on",
        "step_count": 2,
        "s0_position": 1,
        "s0_action": "Замесить",
        "s0_duration": 5,
        "s0_parents": "",
        "s0_amount_0": 100,
        "clear_photos": "on",
    }
    assert administrator.post("/recipes/new/", data).status_code == 302
    assert administrator.post("/recipes/1/edit/", data).status_code == 302
    sent = next(
        c.kwargs["json"] for c in api.call_args_list if c.args[1] == "PUT"
    )
    assert sent["ingredients"][0]["quantity"] == "100"
    assert sent["steps"][0]["ingredients"][0]["quantity"] == "100"


def test_catalog_v1(web, api):
    api.side_effect = lambda r, m, p, **kw: []
    assert web.get("/?q=блины&page=2").status_code == 200


def test_csrf(settings, api):
    from django.test import Client

    settings.SESSION_ENGINE = "django.contrib.sessions.backends.signed_cookies"
    assert (
        Client(enforce_csrf_checks=True)
        .post("/login/", {"username": "reader"})
        .status_code
        == 403
    )


def test_empty_ingredient_row_preserves_step_allocation(administrator, api):
    data = {
        "title": "Рецепт",
        "servings": 2,
        "part_count": 2,
        "p0_ingredient": "",
        "p1_ingredient": 1,
        "p1_quantity": 100,
        "p1_unit": 1,
        "step_count": 1,
        "s0_position": 1,
        "s0_action": "Смешать",
        "s0_duration": 5,
        "s0_amount_1": 100,
    }
    assert administrator.post("/recipes/new/", data).status_code == 302
    sent = next(
        c.kwargs["json"] for c in api.call_args_list if c.args[1] == "POST"
    )
    assert sent["steps"][0]["ingredients"][0]["quantity"] == "100"


def test_initial_v1_hides_delete(administrator, api, settings):
    settings.DEFAULT_API_VERSION = "v1"
    html = administrator.get("/recipes/1/").content.decode()
    assert "/recipes/1/delete/" not in html
    settings.DEFAULT_API_VERSION = "v2"
    html = administrator.get("/recipes/1/").content.decode()
    assert "/recipes/1/delete/" in html
