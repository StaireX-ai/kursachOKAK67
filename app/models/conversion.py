import logging
from sqlmodel import Field
from sqlalchemy import Column, Integer
from app.models.base import Base
from decimal import Decimal
from sqlalchemy import CheckConstraint, ForeignKey, Numeric, UniqueConstraint


class Conversion(Base, table=True):
    """Описывает таблицу предметной области и её ограничения."""

    __tablename__ = "conversions"
    __table_args__ = (
        UniqueConstraint(
            "ingredient_id", "unit_id", name="uq_conversion_ingredient_unit"
        ),
        CheckConstraint("factor > 0", name="ck_conversion_positive"),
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
    unit_id: int = Field(
        default=None,
        sa_column=Column(Integer, ForeignKey("units.id"), nullable=False),
    )
    factor: Decimal = Field(
        default=None, sa_column=Column(Numeric(20, 8), nullable=False)
    )
