from decimal import Decimal

from sqlalchemy import CheckConstraint, ForeignKey, Numeric, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from api.db import Base


class Conversion(Base):
    """Описывает таблицу предметной области и её ограничения."""

    __tablename__ = "conversions"
    __table_args__ = (
        UniqueConstraint(
            "ingredient_id", "unit_id", name="uq_conversion_ingredient_unit"
        ),
        CheckConstraint("factor > 0", name="ck_conversion_positive"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    ingredient_id: Mapped[int] = mapped_column(
        ForeignKey("ingredients.id", ondelete="CASCADE"), index=True
    )
    unit_id: Mapped[int] = mapped_column(ForeignKey("units.id"))
    factor: Mapped[Decimal] = mapped_column(Numeric(20, 8))
