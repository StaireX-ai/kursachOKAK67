import logging
from sqlmodel import Field
from sqlalchemy import Column, Integer
from app.models.base import Base
from sqlalchemy import String


class Unit(Base, table=True):
    """Описывает таблицу предметной области и её ограничения."""

    __tablename__ = "units"
    id: int | None = Field(
        default=None,
        sa_column=Column(Integer, primary_key=True, nullable=False),
    )
    name: str = Field(
        default=None, sa_column=Column(String(80), unique=True, nullable=False)
    )
    symbol: str = Field(default=None, sa_column=Column(String(20), nullable=False))
