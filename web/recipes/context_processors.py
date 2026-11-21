"""Версия приложения для серверных шаблонов."""

from django.conf import settings


def api_version(request):
    """Возвращает выбранную в сессии или настройках версию."""
    return {
        "api_version": request.session.get(
            "api_version", settings.DEFAULT_API_VERSION
        )
    }
