import logging
from sqlmodel import Field
from sqlalchemy import Column, Integer
from app.models.base import Base
from datetime import datetime
from sqlalchemy import CheckConstraint, DateTime, String, Text, func


class Recipe(Base, table=True):
    """Описывает таблицу предметной области и её ограничения."""

    __tablename__ = "recipes"
    __table_args__ = (CheckConstraint("servings > 0", name="ck_recipe_servings"),)
    id: int | None = Field(
        default=None,
        sa_column=Column(Integer, primary_key=True, nullable=False),
    )
    title: str = Field(
        default=None, sa_column=Column(String(200), index=True, nullable=False)
    )
    description: str = Field(
        default="", sa_column=Column(Text, default="", nullable=False)
    )
    servings: int = Field(
        default=1, sa_column=Column(Integer, default=1, nullable=False)
    )
    created_at: datetime = Field(
        default=None,
        sa_column=Column(
            DateTime(timezone=True), server_default=func.now(), nullable=False
        ),
    )
