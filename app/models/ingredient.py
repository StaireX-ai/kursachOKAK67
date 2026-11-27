import logging
from sqlmodel import Field
from sqlalchemy import Column, Integer
from app.models.base import Base
from sqlalchemy import ForeignKey, String, Text


class Ingredient(Base, table=True):
    """Описывает таблицу предметной области и её ограничения."""

    __tablename__ = "ingredients"
    id: int | None = Field(
        default=None,
        sa_column=Column(Integer, primary_key=True, nullable=False),
    )
    name: str = Field(
        default=None,
        sa_column=Column(String(160), unique=True, nullable=False),
    )
    base_unit_id: int = Field(
        default=None,
        sa_column=Column(Integer, ForeignKey("units.id"), nullable=False),
    )
    image_url: str | None = Field(default=None, sa_column=Column(Text, nullable=True))
