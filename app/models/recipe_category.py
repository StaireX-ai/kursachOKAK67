import logging
from sqlmodel import Field
from sqlalchemy import Column, Integer
from app.models.base import Base
from sqlalchemy import ForeignKey, UniqueConstraint


class RecipeCategory(Base, table=True):
    """Описывает таблицу предметной области и её ограничения."""

    __tablename__ = "recipe_categories"
    __table_args__ = (
        UniqueConstraint("recipe_id", "category_id", name="uq_recipe_category"),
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
    category_id: int = Field(
        default=None,
        sa_column=Column(
            Integer,
            ForeignKey("categories.id", ondelete="CASCADE"),
            index=True,
            nullable=False,
        ),
    )
