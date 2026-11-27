import logging
from sqlmodel import Field
from sqlalchemy import Column, Integer
from app.models.base import Base
from datetime import datetime
from decimal import Decimal
from sqlalchemy import CheckConstraint, DateTime, ForeignKey, Numeric, func


class IngredientPrice(Base, table=True):
    """Описывает таблицу предметной области и её ограничения."""

    __tablename__ = "ingredient_prices"
    __table_args__ = (
        CheckConstraint("amount >= 0", name="ck_price_amount"),
        CheckConstraint("quantity > 0", name="ck_price_quantity"),
    )
    id: int | None = Field(
        default=None,
        sa_column=Column(Integer, primary_key=True, nullable=False),
    )
    ingredient_id: int = Field(
        default=None,
        sa_column=Column(
            Integer,
            ForeignKey("ingredients.id", ondelete="CASCADE"),
            index=True,
            nullable=False,
        ),
    )
    amount: Decimal = Field(
        default=None, sa_column=Column(Numeric(20, 6), nullable=False)
    )
    quantity: Decimal = Field(
        default=None, sa_column=Column(Numeric(20, 6), nullable=False)
    )
    unit_id: int = Field(
        default=None,
        sa_column=Column(Integer, ForeignKey("units.id"), nullable=False),
    )
    effective_at: datetime = Field(
        default=None,
        sa_column=Column(
            DateTime(timezone=True),
            server_default=func.now(),
            index=True,
            nullable=False,
        ),
    )
