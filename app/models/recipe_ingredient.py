import logging
from sqlmodel import Field
from sqlalchemy import Column, Integer, Boolean
from app.models.base import Base
from decimal import Decimal
from sqlalchemy import (
    Boolean,
    CheckConstraint,
    ForeignKey,
    Numeric,
    UniqueConstraint,
)


class RecipeIngredient(Base, table=True):
    """Описывает таблицу предметной области и её ограничения."""

    __tablename__ = "recipe_ingredients"
    __table_args__ = (
        UniqueConstraint("recipe_id", "ingredient_id", name="uq_recipe_ingredient"),
        CheckConstraint("quantity > 0", name="ck_recipe_ingredient_quantity"),
    )
    id: int | None = Field(
        default=None,
        sa_column=Column(Integer, primary_key=True, nullable=False),
    )
    recipe_id: int = Field(
        default=None,
        sa_column=Column(
            Integer,
            ForeignKey("recipes.id", ondelete="CASCADE"),
            index=True,
            nullable=False,
        ),
    )
    ingredient_id: int = Field(
        default=None,
        sa_column=Column(Integer, ForeignKey("ingredients.id"), nullable=False),
    )
    quantity: Decimal = Field(
        default=None, sa_column=Column(Numeric(20, 6), nullable=False)
    )
    unit_id: int = Field(
        default=None,
        sa_column=Column(Integer, ForeignKey("units.id"), nullable=False),
    )
    optional: bool = Field(
        default=False, sa_column=Column(Boolean, default=False, nullable=False)
    )
