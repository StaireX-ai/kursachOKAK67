import os

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
import django

django.setup()
import pytest
from django.test import Client


@pytest.fixture
def web(settings):
    settings.SESSION_ENGINE = "django.contrib.sessions.backends.signed_cookies"
    return Client()


@pytest.fixture
def administrator(web):
    session = web.session
    session["user"] = {"id": 1, "username": "admin", "role": "admin"}
    session["access_token"] = "access"
    session["refresh_token"] = "refresh"
    session.save()
    web.cookies["sessionid"] = session.session_key
    return web


@pytest.fixture
def api(monkeypatch):
    from unittest.mock import Mock

    recipe = {
        "id": 1,
        "title": "Блины",
        "description": "Домашние",
        "servings": 2,
        "categories": [],
        "category_ids": [],
        "ingredients": [],
        "steps": [],
        "photos": [],
        "cooking_minutes": "10",
        "estimated_cost": "20",
        "mandatory_cost": "20",
        "cost_complete": True,
    }

    def respond(request, method, path, **kwargs):
        if path == "/recipes" and method == "GET":
            return {"items": [recipe], "total": 14, "page": 1, "page_size": 12}
        if path in ["/auth/login", "/auth/register"]:
            return {
                "access_token": "a",
                "refresh_token": "r",
                "user": {"username": "reader", "role": "user"},
            }
        if "/export." in path:
            return b"file"
        if path in ["/ingredients", "/units", "/categories"]:
            return [
                {
                    "id": 1,
                    "name": "Тест",
                    "symbol": "г",
                    "base_unit_id": 1,
                    "unit_name": "г",
                    "prices": [],
                    "conversions": [],
                }
            ]
        if path.endswith("/convert"):
            return {"quantity": "50", "unit_id": 1}
        if path.endswith("/reviews") or path.endswith("/stories"):
            return []
        if path.startswith("/recipes"):
            return recipe
        return {"id": 1}

    mock = Mock(side_effect=respond)
    monkeypatch.setattr("recipes.views.call", mock)
    return mock
