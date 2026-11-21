from decimal import Decimal

from sqlalchemy import CheckConstraint, ForeignKey, Numeric, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from api.db import Base


class StepIngredient(Base):
    """Описывает таблицу предметной области и её ограничения."""

    __tablename__ = "step_ingredients"
    __table_args__ = (
        UniqueConstraint(
            "step_id", "ingredient_id", name="uq_step_ingredient"
        ),
        CheckConstraint("quantity > 0", name="ck_step_ingredient_quantity"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    step_id: Mapped[int] = mapped_column(
        ForeignKey("recipe_steps.id", ondelete="CASCADE"), index=True
    )
    ingredient_id: Mapped[int] = mapped_column(ForeignKey("ingredients.id"))
    quantity: Mapped[Decimal] = mapped_column(Numeric(20, 6))
    unit_id: Mapped[int] = mapped_column(ForeignKey("units.id"))
