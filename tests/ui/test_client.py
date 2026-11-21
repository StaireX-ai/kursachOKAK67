from unittest.mock import Mock, patch
import httpx
import pytest
from django.test import RequestFactory
from recipes.client import call, upload_files
from recipes.api_error import APIError


def request():
    r = RequestFactory().get("/")
    r.session = {
        "access_token": "old",
        "refresh_token": "refresh",
        "api_version": "v2",
    }
    return r


def response(code, data=None, content=None):
    return httpx.Response(
        code,
        json=data,
        content=content,
        request=httpx.Request("GET", "http://localhost"),
    )


def test_client_refresh_and_retry():
    r = request()
    with patch("recipes.client.httpx.Client") as factory:
        client = factory.return_value.__enter__.return_value
        client.request.side_effect = [
            response(401, {"detail": "expired"}),
            response(200, {"ok": True}),
        ]
        client.post.return_value = response(
            200, {"access_token": "new", "refresh_token": "next"}
        )
        assert call(r, "GET", "/recipes") == {"ok": True}
        assert r.session["access_token"] == "new"


def test_client_failed_refresh():
    r = request()
    r.session["user"] = {"id": 1}
    with patch("recipes.client.httpx.Client") as factory:
        client = factory.return_value.__enter__.return_value
        client.request.return_value = response(401, {"detail": "expired"})
        client.post.return_value = response(401, {})
        with pytest.raises(APIError):
            call(r, "GET", "/recipes")
    assert "user" not in r.session


@pytest.mark.parametrize(
    "reply",
    [
        response(
            422, {"detail": [{"loc": ["body", "title"], "msg": "required"}]}
        ),
        response(500, content=b"bad"),
    ],
)
def test_error_messages(reply):
    r = request()
    with patch("recipes.client.httpx.Client") as factory:
        factory.return_value.__enter__.return_value.request.return_value = (
            reply
        )
        with pytest.raises(APIError):
            call(r, "GET", "/recipes")


def test_connection_failure():
    with patch("recipes.client.httpx.Client") as factory:
        factory.return_value.__enter__.return_value.request.side_effect = (
            httpx.ConnectError("offline")
        )
        with pytest.raises(APIError):
            call(request(), "GET", "/recipes")


def test_export_delete_and_upload():
    from django.core.files.uploadedfile import SimpleUploadedFile

    r = request()
    with patch("recipes.client.httpx.Client") as factory:
        client = factory.return_value.__enter__.return_value
        client.request.return_value = response(200, content=b"doc")
        assert call(r, "GET", "/recipes/1/export.docx") == b"doc"
        client.request.return_value = response(204)
        assert call(r, "DELETE", "/recipes/1") is None
    r = RequestFactory().post(
        "/", {"photos": SimpleUploadedFile("x.png", b"file")}
    )
    r.session = {}
    with patch("recipes.client.call", return_value={"url": "/media/x.jpg"}):
        assert upload_files(r, "photos") == ["/media/x.jpg"]


def test_media(web):
    with patch("recipes.views.httpx", create=True):
        pass
    with patch("httpx.get", return_value=response(200, content=b"image")):
        assert web.get("/media/image.jpg").content == b"image"
    with patch("httpx.get", side_effect=httpx.ConnectError("offline")):
        assert web.get("/media/image.jpg").status_code == 502
