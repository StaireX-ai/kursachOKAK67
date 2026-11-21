"""Представления серверного веб-приложения."""

import json
from functools import wraps
from django.contrib import messages
from django.http import HttpResponse, HttpResponseForbidden
from django.shortcuts import render, redirect
from django.views.decorators.http import require_POST
from recipes.client import call, upload_files
from recipes.api_error import APIError


def page_errors(view):
    """Показывает ошибки API без технической трассировки."""

    @wraps(view)
    def wrapped(request, *args, **kwargs):
        try:
            return view(request, *args, **kwargs)
        except (APIError, ValueError, KeyError) as exc:
            status = exc.status if isinstance(exc, APIError) else 400
            return render(
                request,
                "recipes/error.html",
                {"error": str(exc)},
                status=status,
            )

    return wrapped


def admin_only(view):
    """Ограничивает административные формы."""

    @wraps(view)
    def wrapped(request, *args, **kwargs):
        if request.session.get("user", {}).get("role") != "admin":
            return HttpResponseForbidden("Требуется вход администратора")
        return view(request, *args, **kwargs)

    return wrapped


@page_errors
def catalog(request):
    """Выводит каталог, поиск и фильтр категорий."""
    params = {
        k: v
        for k, v in request.GET.items()
        if k in ["q", "category_id", "page"] and v
    }
    data = call(request, "GET", "/recipes", params=params)
    items = data if isinstance(data, list) else data["items"]
    page = int(request.GET.get("page", 1))
    return render(
        request,
        "recipes/catalog.html",
        {
            "items": items,
            "categories": call(request, "GET", "/categories"),
            "next_page": (
                page + 1
                if isinstance(data, dict)
                and page * data["page_size"] < data["total"]
                else None
            ),
            "previous_page": page - 1 if page > 1 else None,
        },
    )


@page_errors
def detail(request, oid):
    """Показывает рецепт, отзывы и истории приготовления."""
    if request.method == "POST":
        if request.POST.get("action") == "review":
            call(
                request,
                "POST",
                f"/recipes/{oid}/reviews",
                json={
                    "text": request.POST.get("text", ""),
                    "rating": int(request.POST.get("rating", "0")),
                },
            )
            messages.success(
                request, "Отзыв отправлен на проверку администратору."
            )
        else:
            call(
                request,
                "POST",
                f"/recipes/{oid}/stories",
                json={
                    "text": request.POST.get("text", ""),
                    "photos": upload_files(request, "photos"),
                },
            )
            messages.success(request, "История приготовления опубликована.")
        return redirect("detail", oid=oid)
    return render(
        request,
        "recipes/detail.html",
        {
            "recipe": call(request, "GET", f"/recipes/{oid}"),
            "reviews": call(request, "GET", f"/recipes/{oid}/reviews"),
            "stories": call(request, "GET", f"/recipes/{oid}/stories"),
        },
    )


@page_errors
def login(request):
    """Выполняет вход через API и сохраняет токены в сессии."""
    if request.method == "POST":
        tokens = call(
            request,
            "POST",
            "/auth/login",
            json={
                k: request.POST.get(k, "") for k in ["username", "password"]
            },
        )
        request.session.cycle_key()
        request.session.update(tokens)
        return redirect("catalog")
    return render(request, "recipes/auth.html", {"title": "Вход"})


@page_errors
def register(request):
    """Регистрирует пользователя через API."""
    if request.method == "POST":
        if request.POST.get("password") != request.POST.get("confirm"):
            raise ValueError("Пароли не совпадают")
        tokens = call(
            request,
            "POST",
            "/auth/register",
            json={
                k: request.POST.get(k, "")
                for k in ["username", "email", "password"]
            },
        )
        request.session.cycle_key()
        request.session.update(tokens)
        return redirect("catalog")
    return render(
        request,
        "recipes/auth.html",
        {"title": "Регистрация", "registration": True},
    )


@require_POST
def logout(request):
    """Завершает локальную сессию."""
    request.session.flush()
    return redirect("catalog")


@require_POST
def version(request):
    """Переключает интерфейс между рабочими версиями API."""
    selected = request.POST.get("version", "v2")
    if selected not in ["v1", "v2"]:
        return HttpResponse("Неизвестная версия", status=400)
    request.session["api_version"] = selected
    return redirect("catalog")


@page_errors
@admin_only
def editor(request, oid=None):
    """Создаёт или редактирует состав и этапы рецепта."""
    current = call(request, "GET", f"/recipes/{oid}") if oid else {}
    ingredients = call(request, "GET", "/ingredients")
    units = call(request, "GET", "/units")
    categories = call(request, "GET", "/categories")
    if request.method == "POST":
        parts, steps, part_indices = [], [], []
        count = min(int(request.POST.get("part_count", "0")), 100)
        for i in range(count):
            prefix = f"p{i}_"
            if not request.POST.get(prefix + "ingredient"):
                continue
            part_indices.append(i)
            parts.append(
                {
                    "ingredient_id": int(request.POST[prefix + "ingredient"]),
                    "quantity": request.POST[prefix + "quantity"],
                    "unit_id": int(request.POST[prefix + "unit"]),
                    "optional": request.POST.get(prefix + "optional") == "on",
                }
            )
        count = min(int(request.POST.get("step_count", "0")), 100)
        for i in range(count):
            prefix = f"s{i}_"
            if not request.POST.get(prefix + "action"):
                continue
            position = int(request.POST[prefix + "position"])
            allocations = []
            for p, part in enumerate(parts):
                value = request.POST.get(
                    prefix + f"amount_{part_indices[p]}", ""
                ).strip()
                if value:
                    allocations.append(dict(part, quantity=value))
            old = next(
                (
                    s
                    for s in current.get("steps", [])
                    if s["position"] == position
                ),
                {},
            )
            photos = (
                []
                if request.POST.get(prefix + "clear_photos")
                else old.get("photos", [])
            )
            photos += upload_files(request, prefix + "photos")
            steps.append(
                {
                    "position": position,
                    "action": request.POST[prefix + "action"],
                    "duration_minutes": request.POST[prefix + "duration"],
                    "predecessors": [
                        int(v.strip())
                        for v in request.POST.get(
                            prefix + "parents", ""
                        ).split(",")
                        if v.strip()
                    ],
                    "ingredients": allocations,
                    "photos": photos,
                }
            )
        photos = (
            []
            if request.POST.get("clear_photos")
            else current.get("photos", [])
        )
        photos += upload_files(request, "photos")
        payload = {
            "title": request.POST.get("title", ""),
            "description": request.POST.get("description", ""),
            "servings": int(request.POST.get("servings", "1")),
            "category_ids": [
                int(v) for v in request.POST.getlist("categories")
            ],
            "ingredients": parts,
            "steps": steps,
            "photos": photos,
        }
        saved = call(
            request,
            "PUT" if oid else "POST",
            f"/recipes/{oid}" if oid else "/recipes",
            json=payload,
        )
        return redirect("detail", oid=saved["id"])
    return render(
        request,
        "recipes/editor.html",
        {
            "recipe": current,
            "ingredients": ingredients,
            "units": units,
            "categories": categories,
            "editor_data": {
                "recipe": current,
                "ingredients": ingredients,
                "units": units,
            },
        },
    )


@require_POST
@page_errors
@admin_only
def delete_recipe(request, oid):
    """Удаляет рецепт через расширенную версию API."""
    call(request, "DELETE", f"/recipes/{oid}")
    messages.success(request, "Рецепт удалён.")
    return redirect("catalog")


@page_errors
@admin_only
def moderation(request):
    """Показывает очередь отзывов и решения администратора."""
    if request.method == "POST":
        call(
            request,
            "POST",
            f"/reviews/{int(request.POST['id'])}/moderate",
            json={"status": request.POST["status"]},
        )
        return redirect("moderation")
    return render(
        request,
        "recipes/moderation.html",
        {"reviews": call(request, "GET", "/moderation/reviews")},
    )


@page_errors
@admin_only
def references(request):
    """Управляет единицами, категориями, ингредиентами и ценами."""
    if request.method == "POST":
        action = request.POST["action"]
        oid = request.POST.get("id", "")
        if action == "unit":
            call(
                request,
                "POST",
                "/units",
                json={
                    "name": request.POST["name"],
                    "symbol": request.POST["symbol"],
                },
            )
        elif action == "category":
            call(
                request,
                "PATCH" if oid else "POST",
                f"/categories/{oid}" if oid else "/categories",
                json={"name": request.POST["name"]},
            )
        elif action in ["delete_category", "delete_ingredient"]:
            resource = (
                "categories" if action == "delete_category" else "ingredients"
            )
            call(request, "DELETE", f"/{resource}/{int(oid)}")
        elif action == "ingredient":
            urls = upload_files(request, "image")
            call(
                request,
                "PUT" if oid else "POST",
                f"/ingredients/{oid}" if oid else "/ingredients",
                json={
                    "name": request.POST["name"],
                    "base_unit_id": int(request.POST["unit_id"]),
                    "image_url": (
                        urls[0]
                        if urls
                        else request.POST.get("image_url") or None
                    ),
                },
            )
        elif action == "conversion":
            call(
                request,
                "POST",
                f"/ingredients/{int(oid)}/conversions",
                json={
                    "unit_id": int(request.POST["unit_id"]),
                    "factor": request.POST["factor"],
                },
            )
        elif action == "price":
            call(
                request,
                "POST",
                f"/ingredients/{int(oid)}/prices",
                json={
                    "unit_id": int(request.POST["unit_id"]),
                    "amount": request.POST["amount"],
                    "quantity": request.POST["quantity"],
                },
            )
        else:
            raise ValueError("Неизвестная операция")
        return redirect("references")
    return render(
        request,
        "recipes/references.html",
        {
            "ingredients": call(request, "GET", "/ingredients"),
            "units": call(request, "GET", "/units"),
            "categories": call(request, "GET", "/categories"),
        },
    )


@page_errors
def converter(request):
    """Пересчитывает количество продукта между единицами."""
    result = None
    if request.method == "POST":
        result = call(
            request,
            "GET",
            f"/ingredients/{int(request.POST['ingredient_id'])}/convert",
            params={
                k: request.POST[k]
                for k in ["quantity", "from_unit_id", "to_unit_id"]
            },
        )
    return render(
        request,
        "recipes/converter.html",
        {
            "result": result,
            "ingredients": call(request, "GET", "/ingredients"),
            "units": call(request, "GET", "/units"),
        },
    )


@page_errors
def export(request, oid, kind):
    """Передаёт пользователю файл, созданный API."""
    body = call(request, "GET", f"/recipes/{oid}/export.{kind}")
    response = HttpResponse(body, content_type="application/octet-stream")
    response["Content-Disposition"] = (
        f'attachment; filename="recipe-{oid}.{kind}"'
    )
    return response


@page_errors
def media(request, name):
    """Проксирует изображения API через тот же веб-сервер."""
    import httpx
    from django.conf import settings

    if ".." in name:
        return HttpResponse(status=404)
    try:
        result = httpx.get(
            settings.API_BASE_URL + "/media/" + name, timeout=10
        )
    except httpx.RequestError:
        return HttpResponse(status=502)
    return HttpResponse(
        result.content,
        status=result.status_code,
        content_type=result.headers.get("content-type", "image/jpeg"),
    )
