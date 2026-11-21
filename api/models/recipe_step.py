from decimal import Decimal

from sqlalchemy import (
    CheckConstraint,
    ForeignKey,
    Numeric,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column

from api.db import Base


class RecipeStep(Base):
    """Описывает таблицу предметной области и её ограничения."""

    __tablename__ = "recipe_steps"
    __table_args__ = (
        UniqueConstraint(
            "recipe_id", "position", name="uq_recipe_step_position"
        ),
        CheckConstraint("position > 0", name="ck_step_position"),
        CheckConstraint("duration_minutes >= 0", name="ck_step_duration"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    recipe_id: Mapped[int] = mapped_column(
        ForeignKey("recipes.id", ondelete="CASCADE"), index=True
    )
    position: Mapped[int] = mapped_column()
    action: Mapped[str] = mapped_column(Text)
    duration_minutes: Mapped[Decimal] = mapped_column(Numeric(12, 3))
