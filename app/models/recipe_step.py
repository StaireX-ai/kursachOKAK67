import logging
from sqlmodel import Field
from sqlalchemy import Column, Integer
from app.models.base import Base
from decimal import Decimal
from sqlalchemy import (
    CheckConstraint,
    ForeignKey,
    Numeric,
    Text,
    UniqueConstraint,
)


class RecipeStep(Base, table=True):
    """Описывает таблицу предметной области и её ограничения."""

    __tablename__ = "recipe_steps"
    __table_args__ = (
        UniqueConstraint("recipe_id", "position", name="uq_recipe_step_position"),
        CheckConstraint("position > 0", name="ck_step_position"),
        CheckConstraint("duration_minutes >= 0", name="ck_step_duration"),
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
    position: int = Field(default=None, sa_column=Column(Integer, nullable=False))
    action: str = Field(default=None, sa_column=Column(Text, nullable=False))
    duration_minutes: Decimal = Field(
        default=None, sa_column=Column(Numeric(12, 3), nullable=False)
    )
