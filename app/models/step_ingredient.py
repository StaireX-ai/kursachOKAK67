import logging
from sqlmodel import Field
from sqlalchemy import Column, Integer
from app.models.base import Base
from decimal import Decimal
from sqlalchemy import CheckConstraint, ForeignKey, Numeric, UniqueConstraint


class StepIngredient(Base, table=True):
    """Описывает таблицу предметной области и её ограничения."""

    __tablename__ = "step_ingredients"
    __table_args__ = (
        UniqueConstraint("step_id", "ingredient_id", name="uq_step_ingredient"),
        CheckConstraint("quantity > 0", name="ck_step_ingredient_quantity"),
    )
    id: int | None = Field(
        default=None,
        sa_column=Column(Integer, primary_key=True, nullable=False),
    )
    step_id: int = Field(
        default=None,
        sa_column=Column(
            Integer,
            ForeignKey("recipe_steps.id", ondelete="CASCADE"),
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
