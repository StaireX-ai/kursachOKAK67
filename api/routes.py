"""Общие маршруты двух совместимых версий API."""

from datetime import datetime, timezone
from decimal import Decimal
from io import BytesIO
from uuid import uuid4
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Query
from fastapi.responses import Response
from PIL import Image, UnidentifiedImageError
from sqlalchemy import select
from sqlalchemy.orm import Session
from api.db import get_db
from api.models import *
from api.schemas import *
from api.dependencies import current_user, admin_user
from api.security import (
    hash_password,
    verify_password,
    create_token,
    decode_token,
)
from api.settings import MEDIA_ROOT
from api.services import (
    get,
    rows,
    record,
    factor,
    ingredient_info,
    write_recipe,
    recipe_info,
    valid_photo,
)
from api.domain import convert_amount
from api.exports import export_recipe

router = APIRouter()
v2_router = APIRouter()


def identity(user):
    """Возвращает открытые поля пользователя."""
    return {
        "id": user.id,
        "username": user.username,
        "email": user.email,
        "role": user.role,
    }


def token_pair(user):
    """Формирует ответ регистрации, входа и обновления."""
    return {
        "access_token": create_token(user.id),
        "refresh_token": create_token(user.id, "refresh"),
        "token_type": "bearer",
        "user": identity(user),
    }


@router.post("/auth/register", status_code=201, tags=["Вход"])
def register(data: Registration, db: Session = Depends(get_db)):
    """Регистрирует пользователя без административных прав."""
    if db.scalar(
        select(User).where(
            (User.username == data.username) | (User.email == data.email)
        )
    ):
        raise HTTPException(409, "Логин или email уже занят")
    user = User(
        username=data.username,
        email=data.email,
        password_hash=hash_password(data.password),
        role="user",
    )
    db.add(user)
    db.commit()
    return token_pair(user)


@router.post("/auth/login", tags=["Вход"])
def login(data: Credentials, db: Session = Depends(get_db)):
    """Выдаёт токены после проверки пароля."""
    user = db.scalar(select(User).where(User.username == data.username))
    if not user or not verify_password(data.password, user.password_hash):
        raise HTTPException(401, "Неверный логин или пароль")
    return token_pair(user)


@router.post("/auth/refresh", tags=["Вход"])
def refresh(data: Refresh, db: Session = Depends(get_db)):
    """Обновляет токены по действительному refresh-токену."""
    uid = decode_token(data.refresh_token, "refresh")
    user = db.get(User, uid) if uid else None
    if not user:
        raise HTTPException(401, "Недействительный refresh-токен")
    return token_pair(user)


@router.get("/auth/me", tags=["Вход"])
def me(user: User = Depends(current_user)):
    """Возвращает текущую учётную запись."""
    return identity(user)


@router.get("/units", tags=["Справочники"])
def units(db: Session = Depends(get_db)):
    """Выводит единицы измерения."""
    return [record(u) for u in rows(db, Unit)]


@router.post("/units", status_code=201, tags=["Справочники"])
def add_unit(
    data: UnitWrite, db: Session = Depends(get_db), user=Depends(admin_user)
):
    """Добавляет единицу измерения."""
    obj = Unit(**data.model_dump())
    db.add(obj)
    db.commit()
    return record(obj)


@router.get("/categories", tags=["Справочники"])
def categories(db: Session = Depends(get_db)):
    """Выводит категории блюд."""
    return [record(c) for c in rows(db, Category)]


@router.post("/categories", status_code=201, tags=["Справочники"])
def add_category(
    data: Named, db: Session = Depends(get_db), user=Depends(admin_user)
):
    """Добавляет категорию."""
    obj = Category(name=data.name)
    db.add(obj)
    db.commit()
    return record(obj)


@router.patch("/categories/{oid}", tags=["Справочники"])
def edit_category(
    oid: int,
    data: Named,
    db: Session = Depends(get_db),
    user=Depends(admin_user),
):
    """Переименовывает категорию."""
    obj = get(db, Category, oid)
    obj.name = data.name
    db.commit()
    return record(obj)


@router.delete("/categories/{oid}", status_code=204, tags=["Справочники"])
def delete_category(
    oid: int, db: Session = Depends(get_db), user=Depends(admin_user)
):
    """Удаляет категорию и её связи с рецептами."""
    db.delete(get(db, Category, oid))
    db.commit()


@router.get("/ingredients", tags=["Ингредиенты"])
def ingredients(db: Session = Depends(get_db)):
    """Выводит ингредиенты, единицы и цены."""
    return [ingredient_info(db, i) for i in rows(db, Ingredient)]


@router.post("/ingredients", status_code=201, tags=["Ингредиенты"])
def add_ingredient(
    data: IngredientWrite,
    db: Session = Depends(get_db),
    user=Depends(admin_user),
):
    """Добавляет ингредиент."""
    get(db, Unit, data.base_unit_id)
    if data.image_url:
        valid_photo(data.image_url)
    obj = Ingredient(**data.model_dump())
    db.add(obj)
    db.commit()
    return ingredient_info(db, obj)


@router.put("/ingredients/{oid}", tags=["Ингредиенты"])
def edit_ingredient(
    oid: int,
    data: IngredientWrite,
    db: Session = Depends(get_db),
    user=Depends(admin_user),
):
    """Изменяет название и изображение, сохраняя основную единицу."""
    obj = get(db, Ingredient, oid)
    if obj.base_unit_id != data.base_unit_id:
        raise HTTPException(
            422, "Основную единицу существующего ингредиента менять нельзя"
        )
    if data.image_url:
        valid_photo(data.image_url)
    obj.name = data.name
    obj.image_url = data.image_url
    db.commit()
    return ingredient_info(db, obj)


@router.delete("/ingredients/{oid}", status_code=204, tags=["Ингредиенты"])
def delete_ingredient(
    oid: int, db: Session = Depends(get_db), user=Depends(admin_user)
):
    """Удаляет неиспользуемый ингредиент."""
    db.delete(get(db, Ingredient, oid))
    db.commit()


@router.post(
    "/ingredients/{oid}/conversions", status_code=201, tags=["Ингредиенты"]
)
def add_conversion(
    oid: int,
    data: ConversionWrite,
    db: Session = Depends(get_db),
    user=Depends(admin_user),
):
    """Задаёт неизменяемый коэффициент перевода единицы."""
    ingredient = get(db, Ingredient, oid)
    get(db, Unit, data.unit_id)
    if ingredient.base_unit_id == data.unit_id:
        raise HTTPException(422, "Основная единица уже имеет коэффициент 1")
    obj = Conversion(ingredient_id=oid, **data.model_dump())
    db.add(obj)
    db.commit()
    return record(obj)


@router.get("/ingredients/{oid}/convert", tags=["Ингредиенты"])
def convert(
    oid: int,
    from_unit_id: int,
    to_unit_id: int,
    quantity: Decimal = Query(gt=0),
    db: Session = Depends(get_db),
):
    """Переводит количество в другую единицу."""
    return {
        "quantity": convert_amount(
            quantity,
            factor(db, oid, from_unit_id),
            factor(db, oid, to_unit_id),
        ),
        "unit_id": to_unit_id,
    }


@router.get("/ingredients/{oid}/prices", tags=["Ингредиенты"])
def prices(oid: int, db: Session = Depends(get_db)):
    """Возвращает полную историю цен."""
    get(db, Ingredient, oid)
    return [record(p) for p in rows(db, IngredientPrice, ingredient_id=oid)]


@router.post(
    "/ingredients/{oid}/prices", status_code=201, tags=["Ингредиенты"]
)
def add_price(
    oid: int,
    data: PriceWrite,
    db: Session = Depends(get_db),
    user=Depends(admin_user),
):
    """Дописывает цену без изменения исторических записей."""
    factor(db, oid, data.unit_id)
    values = data.model_dump(exclude_none=True)
    if data.effective_at and data.effective_at.tzinfo is None:
        raise HTTPException(422, "Дата цены должна содержать часовой пояс")
    obj = IngredientPrice(ingredient_id=oid, **values)
    db.add(obj)
    db.commit()
    return record(obj)


def find_recipes(db, q, category_id):
    """Находит рецепты по названию и категории."""
    query = select(Recipe).order_by(Recipe.id)
    if q:
        query = query.where(Recipe.title.ilike("%" + q + "%"))
    if category_id:
        query = query.join(RecipeCategory).where(
            RecipeCategory.category_id == category_id
        )
    return db.scalars(query).all()


@router.get("/recipes", tags=["Рецепты"])
def recipes(
    q: str = "", category_id: int | None = None, db: Session = Depends(get_db)
):
    """Возвращает список рецептов базовой версии."""
    return [recipe_info(db, r) for r in find_recipes(db, q, category_id)]


@v2_router.get("/recipes", tags=["Рецепты v2"])
def recipes_v2(
    q: str = "",
    category_id: int | None = None,
    page: int = Query(1, ge=1),
    page_size: int = Query(12, ge=1, le=100),
    db: Session = Depends(get_db),
):
    """Возвращает страницу рецептов расширенной версии."""
    found = find_recipes(db, q, category_id)
    return {
        "items": [
            recipe_info(db, r)
            for r in found[(page - 1) * page_size : page * page_size]
        ],
        "total": len(found),
        "page": page,
        "page_size": page_size,
    }


@router.get("/recipes/{oid}", tags=["Рецепты"])
def recipe_detail(oid: int, db: Session = Depends(get_db)):
    """Возвращает состав, этапы и расчёт стоимости."""
    return recipe_info(db, get(db, Recipe, oid))


@router.post("/recipes", status_code=201, tags=["Рецепты"])
def create_recipe(
    data: RecipeWrite, db: Session = Depends(get_db), user=Depends(admin_user)
):
    """Создаёт рецепт с проверкой графа этапов."""
    return recipe_info(db, write_recipe(db, data))


@router.put("/recipes/{oid}", tags=["Рецепты"])
def update_recipe(
    oid: int,
    data: RecipeWrite,
    db: Session = Depends(get_db),
    user=Depends(admin_user),
):
    """Полностью обновляет рецепт."""
    return recipe_info(db, write_recipe(db, data, get(db, Recipe, oid)))


@router.patch("/recipes/{oid}", tags=["Рецепты"])
def patch_recipe(
    oid: int,
    data: dict,
    db: Session = Depends(get_db),
    user=Depends(admin_user),
):
    """Частично обновляет поля рецепта с повторной валидацией."""
    from pydantic import ValidationError

    obj = get(db, Recipe, oid)
    current = recipe_info(db, obj)
    clean = {k: current[k] for k in RecipeWrite.model_fields}
    clean["ingredients"] = [
        {k: p[k] for k in Portion.model_fields} for p in current["ingredients"]
    ]
    clean["steps"] = [
        {k: s[k] for k in StepWrite.model_fields} for s in current["steps"]
    ]
    for step in clean["steps"]:
        step["ingredients"] = [
            {k: p[k] for k in ["ingredient_id", "quantity", "unit_id"]}
            for p in step["ingredients"]
        ]
    clean.update(data)
    try:
        payload = RecipeWrite.model_validate(clean)
    except ValidationError:
        raise HTTPException(422, "Некорректные поля рецепта")
    return recipe_info(db, write_recipe(db, payload, obj))


@v2_router.delete("/recipes/{oid}", status_code=204, tags=["Рецепты v2"])
def delete_recipe(
    oid: int, db: Session = Depends(get_db), user=Depends(admin_user)
):
    """Удаляет рецепт; метод доступен только в v2."""
    db.delete(get(db, Recipe, oid))
    db.commit()


@router.get("/recipes/{oid}/reviews", tags=["Отзывы"])
def reviews(oid: int, db: Session = Depends(get_db)):
    """Публикует только одобренные отзывы."""
    get(db, Recipe, oid)
    return [
        dict(record(r), username=get(db, User, r.user_id).username)
        for r in rows(db, Review, recipe_id=oid, status="approved")
    ]


@router.post("/recipes/{oid}/reviews", status_code=201, tags=["Отзывы"])
def add_review(
    oid: int,
    data: ReviewWrite,
    db: Session = Depends(get_db),
    user=Depends(current_user),
):
    """Отправляет отзыв на предмодерацию."""
    get(db, Recipe, oid)
    obj = Review(
        recipe_id=oid, user_id=user.id, status="pending", **data.model_dump()
    )
    db.add(obj)
    db.commit()
    return record(obj)


@router.get("/moderation/reviews", tags=["Отзывы"])
def moderation(db: Session = Depends(get_db), user=Depends(admin_user)):
    """Возвращает очередь отзывов для администратора."""
    return [
        dict(
            record(r),
            username=get(db, User, r.user_id).username,
            recipe_title=get(db, Recipe, r.recipe_id).title,
        )
        for r in rows(db, Review, status="pending")
    ]


@router.post("/reviews/{oid}/moderate", tags=["Отзывы"])
def moderate(
    oid: int,
    data: Moderation,
    db: Session = Depends(get_db),
    user=Depends(admin_user),
):
    """Одобряет или отклоняет отзыв."""
    obj = get(db, Review, oid)
    obj.status = data.status
    db.commit()
    return record(obj)


@router.get("/recipes/{oid}/stories", tags=["Истории"])
def stories(oid: int, db: Session = Depends(get_db)):
    """Выводит истории приготовления зарегистрированных пользователей."""
    get(db, Recipe, oid)
    return [
        dict(
            record(s),
            username=get(db, User, s.user_id).username,
            photos=[p.url for p in rows(db, StoryPhoto, story_id=s.id)],
        )
        for s in rows(db, Story, recipe_id=oid)
    ]


@router.post("/recipes/{oid}/stories", status_code=201, tags=["Истории"])
def add_story(
    oid: int,
    data: StoryWrite,
    db: Session = Depends(get_db),
    user=Depends(current_user),
):
    """Сохраняет историю приготовления и фотографии."""
    get(db, Recipe, oid)
    for url in data.photos:
        valid_photo(url)
    obj = Story(recipe_id=oid, user_id=user.id, text=data.text)
    db.add(obj)
    db.flush()
    for url in data.photos:
        db.add(StoryPhoto(story_id=obj.id, url=url))
    db.commit()
    return dict(record(obj), photos=data.photos)


@router.post("/media", status_code=201, tags=["Изображения"])
def upload(file: UploadFile = File(...), user=Depends(current_user)):
    """Проверяет и сохраняет JPEG, PNG или WebP до 5 МБ."""
    raw = file.file.read(5 * 1024 * 1024 + 1)
    if len(raw) > 5 * 1024 * 1024:
        raise HTTPException(413, "Файл больше 5 МБ")
    try:
        with Image.open(BytesIO(raw)) as img:
            if (
                img.format not in ["JPEG", "PNG", "WEBP"]
                or img.width * img.height > 25_000_000
            ):
                raise ValueError()
            img.verify()
        with Image.open(BytesIO(raw)) as img:
            converted = img.convert("RGB")
            filename = uuid4().hex + ".jpg"
            MEDIA_ROOT.mkdir(parents=True, exist_ok=True)
            converted.save(MEDIA_ROOT / filename, "JPEG", quality=90)
    except (
        UnidentifiedImageError,
        ValueError,
        OSError,
        Image.DecompressionBombError,
    ):
        raise HTTPException(422, "Некорректное изображение")
    return {"url": "/media/" + filename}


@router.get("/recipes/{oid}/export.{kind}", tags=["Экспорт"])
def export(oid: int, kind: str, db: Session = Depends(get_db)):
    """Скачивает рецепт в Word или Excel."""
    if kind not in ["docx", "xlsx"]:
        raise HTTPException(404, "Неизвестный формат")
    body = export_recipe(recipe_info(db, get(db, Recipe, oid)), kind)
    mime = "application/vnd.openxmlformats-officedocument." + (
        "wordprocessingml.document"
        if kind == "docx"
        else "spreadsheetml.sheet"
    )
    return Response(
        body,
        media_type=mime,
        headers={
            "Content-Disposition": f'attachment; filename="recipe-{oid}.{kind}"'
        },
    )
