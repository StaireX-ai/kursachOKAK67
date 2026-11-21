from decimal import Decimal

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    ForeignKey,
    Numeric,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column

from api.db import Base


class RecipeIngredient(Base):
    """Описывает таблицу предметной области и её ограничения."""

    __tablename__ = "recipe_ingredients"
    __table_args__ = (
        UniqueConstraint(
            "recipe_id", "ingredient_id", name="uq_recipe_ingredient"
        ),
        CheckConstraint("quantity > 0", name="ck_recipe_ingredient_quantity"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    recipe_id: Mapped[int] = mapped_column(
        ForeignKey("recipes.id", ondelete="CASCADE"), index=True
    )
    ingredient_id: Mapped[int] = mapped_column(ForeignKey("ingredients.id"))
    quantity: Mapped[Decimal] = mapped_column(Numeric(20, 6))
    unit_id: Mapped[int] = mapped_column(ForeignKey("units.id"))
    optional: Mapped[bool] = mapped_column(Boolean, default=False)
