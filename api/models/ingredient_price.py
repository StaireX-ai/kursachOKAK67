from datetime import datetime
from decimal import Decimal

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, Numeric, func
from sqlalchemy.orm import Mapped, mapped_column

from api.db import Base


class IngredientPrice(Base):
    """Описывает таблицу предметной области и её ограничения."""

    __tablename__ = "ingredient_prices"
    __table_args__ = (
        CheckConstraint("amount >= 0", name="ck_price_amount"),
        CheckConstraint("quantity > 0", name="ck_price_quantity"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    ingredient_id: Mapped[int] = mapped_column(
        ForeignKey("ingredients.id", ondelete="CASCADE"), index=True
    )
    amount: Mapped[Decimal] = mapped_column(Numeric(20, 6))
    quantity: Mapped[Decimal] = mapped_column(Numeric(20, 6))
    unit_id: Mapped[int] = mapped_column(ForeignKey("units.id"))
    effective_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), index=True
    )
