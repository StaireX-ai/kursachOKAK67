"""Серверный HTTP-клиент Django для доступа к FastAPI."""

import httpx
from django.conf import settings
from recipes.api_error import APIError


def call(request, method, path, **kwargs):
    """Вызывает выбранную версию API и обновляет истёкший токен."""
    version = "v1"
    url = settings.API_BASE_URL + "/api/" + version + path
    headers = {}
    if request.session.get("access_token"):
        headers["Authorization"] = "Bearer " + request.session["access_token"]
    try:
        with httpx.Client(timeout=20) as client:
            response = client.request(method, url, headers=headers, **kwargs)
            if response.status_code == 401 and request.session.get("refresh_token"):
                refreshed = client.post(
                    settings.API_BASE_URL + "/api/" + version + "/auth/refresh",
                    json={"refresh_token": request.session["refresh_token"]},
                )
                if refreshed.status_code == 200:
                    tokens = refreshed.json()
                    request.session.update(tokens)
                    headers["Authorization"] = "Bearer " + tokens["access_token"]
                    response = client.request(method, url, headers=headers, **kwargs)
                else:
                    for key in ["access_token", "refresh_token", "user"]:
                        request.session.pop(key, None)
    except httpx.RequestError as exc:
        raise APIError("Сервис рецептов недоступен. Проверьте запуск API.") from exc
    if response.is_error:
        try:
            data = response.json()
            error = data.get("error", {})
            message = error.get("message", data.get("detail", "Ошибка запроса"))
            if error.get("details"):
                message += ": " + "; ".join(
                    item["field"] + " — " + item["issue"] for item in error["details"]
                )
            if isinstance(message, list):
                message = "; ".join(
                    str(e.get("loc", ["поле"])[-1]) + ": " + e.get("msg", "")
                    for e in message
                )
        except ValueError:
            message = "Сервис вернул некорректный ответ"
        raise APIError(str(message), response.status_code)
    if "/export." in path:
        return response.content
    return response.json() if response.status_code != 204 else None


def upload_files(request, name):
    """Передаёт выбранные изображения API и возвращает пути."""
    result = []
    for file in request.FILES.getlist(name):
        response = call(
            request,
            "POST",
            "/media",
            files={"file": (file.name, file, file.content_type)},
        )
        result.append(response["url"])
    return result
