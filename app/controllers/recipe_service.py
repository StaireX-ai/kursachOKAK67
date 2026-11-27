import logging
from sqlalchemy.exc import SQLAlchemyError

"Прикладные операции с рецептами и справочниками."
from collections import defaultdict
from datetime import datetime, timezone
from decimal import Decimal
from app.core.app_error import AppError
from sqlalchemy import select, delete
from app.models import (
    RecipePhoto,
    StepPhoto,
    Conversion,
    RecipeStep,
    Recipe,
    Unit,
    Category,
    RecipeCategory,
    Ingredient,
    StepIngredient,
    StepPredecessor,
    RecipeIngredient,
    IngredientPrice,
)
from app.core.calculations import schedule


async def get(session, model, object_id):
    """Получает обязательный объект по ключу."""
    try:
        obj = await session.get(model, object_id)
        if obj is None:
            raise AppError(404, "Запись не найдена")
        return obj
    except SQLAlchemyError:
        await session.rollback()
        logging.getLogger(__name__).error("Ошибка БД в get")
        raise
    except Exception:
        logging.getLogger(__name__).debug("Операция get завершилась ошибкой")
        raise


async def rows(session, model, **filters):
    """Возвращает строки с точными условиями отбора."""
    try:
        return (
            await session.scalars(select(model).filter_by(**filters).order_by(model.id))
        ).all()
    except SQLAlchemyError:
        await session.rollback()
        logging.getLogger(__name__).error("Ошибка БД в rows")
        raise
    except Exception:
        logging.getLogger(__name__).debug("Операция rows завершилась ошибкой")
        raise


def record(obj):
    """Преобразует строку ORM в словарь полей."""
    try:
        return {c.name: getattr(obj, c.name) for c in obj.__table__.columns}
    except Exception:
        logging.getLogger(__name__).debug("Операция record завершилась ошибкой")
        raise


async def factor(session, ingredient_id, unit_id):
    """Получает коэффициент единицы для конкретного продукта."""
    try:
        ingredient = await get(session, Ingredient, ingredient_id)
        await get(session, Unit, unit_id)
        if ingredient.base_unit_id == unit_id:
            return Decimal(1)
        conversion = await session.scalar(
            select(Conversion).where(
                Conversion.ingredient_id == ingredient_id,
                Conversion.unit_id == unit_id,
            )
        )
        if conversion is None:
            raise AppError(422, "Для ингредиента не задан перевод единицы")
        return conversion.factor
    except SQLAlchemyError:
        await session.rollback()
        logging.getLogger(__name__).error("Ошибка БД в factor")
        raise
    except Exception:
        logging.getLogger(__name__).debug("Операция factor завершилась ошибкой")
        raise


def valid_photo(url):
    """Разрешает только локальные загруженные изображения."""
    try:
        if not url.startswith("/media/") or ".." in url or "?" in url:
            raise AppError(422, "Выберите загруженное изображение")
    except Exception:
        logging.getLogger(__name__).debug("Операция valid_photo завершилась ошибкой")
        raise


async def ingredient_info(session, ingredient):
    """Собирает справочные данные и историю цен ингредиента."""
    try:
        result = record(ingredient)
        result["unit_name"] = (await get(session, Unit, ingredient.base_unit_id)).symbol
        result["conversions"] = [
            dict(
                record(c),
                unit_name=(await get(session, Unit, c.unit_id)).symbol,
            )
            for c in await rows(session, Conversion, ingredient_id=ingredient.id)
        ]
        result["prices"] = [
            record(p)
            for p in await rows(session, IngredientPrice, ingredient_id=ingredient.id)
        ]
        return result
    except SQLAlchemyError:
        await session.rollback()
        logging.getLogger(__name__).error("Ошибка БД в ingredient_info")
        raise
    except Exception:
        logging.getLogger(__name__).debug(
            "Операция ingredient_info завершилась ошибкой"
        )
        raise


async def write_recipe(session, payload, recipe=None):
    """Проверяет граф, количества и атомарно сохраняет рецепт."""
    try:
        data = payload.model_dump()
        for category_id in data["category_ids"]:
            await get(session, Category, category_id)
        if len(set(data["category_ids"])) != len(data["category_ids"]):
            raise AppError(422, "Категории повторяются")
        try:
            schedule(data["steps"])
        except ValueError as exc:
            raise AppError(422, str(exc)) from exc
        amounts = {}
        for part in data["ingredients"]:
            key = part["ingredient_id"]
            if key in amounts:
                raise AppError(422, "Ингредиент повторяется в составе")
            amounts[key] = part["quantity"] * await factor(
                session, key, part["unit_id"]
            )
        used = defaultdict(Decimal)
        for step in data["steps"]:
            seen = set()
            for part in step["ingredients"]:
                key = part["ingredient_id"]
                if key not in amounts or key in seen:
                    raise AppError(422, "Состав этапа не соответствует рецепту")
                seen.add(key)
                used[key] += part["quantity"] * await factor(
                    session, key, part["unit_id"]
                )
            for url in step["photos"]:
                valid_photo(url)
        if any((used[k] > amounts[k] for k in used)):
            raise AppError(
                422, "На этапах расходуется больше ингредиента, чем в рецепте"
            )
        for url in data["photos"]:
            valid_photo(url)
        if recipe is None:
            recipe = Recipe()
            session.add(recipe)
        else:
            for model in [
                RecipeCategory,
                RecipeIngredient,
                RecipePhoto,
                RecipeStep,
            ]:
                await session.execute(delete(model).where(model.recipe_id == recipe.id))
            await session.flush()
        for key in ["title", "description", "servings"]:
            setattr(recipe, key, data[key])
        await session.flush()
        for category_id in data["category_ids"]:
            session.add(RecipeCategory(recipe_id=recipe.id, category_id=category_id))
        for part in data["ingredients"]:
            session.add(RecipeIngredient(recipe_id=recipe.id, **part))
        for url in data["photos"]:
            session.add(RecipePhoto(recipe_id=recipe.id, url=url))
        steps = {}
        for item in data["steps"]:
            step = RecipeStep(
                recipe_id=recipe.id,
                position=item["position"],
                action=item["action"],
                duration_minutes=item["duration_minutes"],
            )
            session.add(step)
            await session.flush()
            steps[step.position] = step.id
            for part in item["ingredients"]:
                session.add(
                    StepIngredient(
                        step_id=step.id,
                        **{k: v for k, v in part.items() if k != "optional"}
                    )
                )
            for url in item["photos"]:
                session.add(StepPhoto(step_id=step.id, url=url))
        for item in data["steps"]:
            for parent in set(item["predecessors"]):
                session.add(
                    StepPredecessor(
                        step_id=steps[item["position"]],
                        predecessor_id=steps[parent],
                    )
                )
        await session.commit()
        return recipe
    except SQLAlchemyError:
        await session.rollback()
        logging.getLogger(__name__).error("Ошибка БД в write_recipe")
        raise
    except Exception:
        logging.getLogger(__name__).debug("Операция write_recipe завершилась ошибкой")
        raise


async def portion_info(session, part):
    """Добавляет к количеству названия продукта и единицы."""
    try:
        return dict(
            record(part),
            ingredient_name=(await get(session, Ingredient, part.ingredient_id)).name,
            unit_name=(await get(session, Unit, part.unit_id)).symbol,
        )
    except SQLAlchemyError:
        await session.rollback()
        logging.getLogger(__name__).error("Ошибка БД в portion_info")
        raise
    except Exception:
        logging.getLogger(__name__).debug("Операция portion_info завершилась ошибкой")
        raise


async def recipe_info(session, recipe):
    """Возвращает рецепт с расчётной стоимостью и временем."""
    try:
        result = record(recipe)
        result["categories"] = [
            record(await get(session, Category, c.category_id))
            for c in await rows(session, RecipeCategory, recipe_id=recipe.id)
        ]
        result["category_ids"] = [c["id"] for c in result["categories"]]
        result["ingredients"] = [
            await portion_info(session, p)
            for p in await rows(session, RecipeIngredient, recipe_id=recipe.id)
        ]
        result["photos"] = [
            p.url for p in await rows(session, RecipePhoto, recipe_id=recipe.id)
        ]
        steps = await rows(session, RecipeStep, recipe_id=recipe.id)
        positions = {s.id: s.position for s in steps}
        result["steps"] = []
        for step in steps:
            result["steps"].append(
                dict(
                    record(step),
                    predecessors=[
                        positions[p.predecessor_id]
                        for p in await rows(session, StepPredecessor, step_id=step.id)
                    ],
                    ingredients=[
                        await portion_info(session, p)
                        for p in await rows(session, StepIngredient, step_id=step.id)
                    ],
                    photos=[
                        p.url for p in await rows(session, StepPhoto, step_id=step.id)
                    ],
                )
            )
        result["steps"].sort(key=lambda s: s["position"])
        total_time, ancestors = schedule(result["steps"])
        result["cooking_minutes"] = total_time
        for step in result["steps"]:
            inherited = defaultdict(Decimal)
            for previous in result["steps"]:
                if previous["position"] in ancestors[step["position"]]:
                    for part in previous["ingredients"]:
                        inherited[part["ingredient_id"]] += part[
                            "quantity"
                        ] * await factor(
                            session, part["ingredient_id"], part["unit_id"]
                        )
            step["inherited_ingredients"] = [
                {
                    "ingredient_id": k,
                    "ingredient_name": (await get(session, Ingredient, k)).name,
                    "quantity": q,
                    "unit_name": (
                        await get(
                            session,
                            Unit,
                            (await get(session, Ingredient, k)).base_unit_id,
                        )
                    ).symbol,
                }
                for k, q in inherited.items()
            ]
        cost = Decimal(0)
        mandatory = Decimal(0)
        missing = []
        for part in result["ingredients"]:
            price = await session.scalar(
                select(IngredientPrice)
                .where(
                    IngredientPrice.ingredient_id == part["ingredient_id"],
                    IngredientPrice.effective_at <= datetime.now(timezone.utc),
                )
                .order_by(
                    IngredientPrice.effective_at.desc(),
                    IngredientPrice.id.desc(),
                )
            )
            if price is None:
                missing.append(part["ingredient_name"])
                continue
            base = part["quantity"] * await factor(
                session, part["ingredient_id"], part["unit_id"]
            )
            unit_cost = price.amount / (
                price.quantity
                * await factor(session, part["ingredient_id"], price.unit_id)
            )
            cost += base * unit_cost
            if not part["optional"]:
                mandatory += base * unit_cost
        result.update(
            estimated_cost=cost.quantize(Decimal(".01")),
            mandatory_cost=mandatory.quantize(Decimal(".01")),
            cost_complete=not missing,
            missing_prices=missing,
        )
        return result
    except SQLAlchemyError:
        await session.rollback()
        logging.getLogger(__name__).error("Ошибка БД в recipe_info")
        raise
    except Exception:
        logging.getLogger(__name__).debug("Операция recipe_info завершилась ошибкой")
        raise
