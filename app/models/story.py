import logging
from sqlmodel import Field
from sqlalchemy import Column, Integer
from app.models.base import Base
from datetime import datetime
from sqlalchemy import DateTime, ForeignKey, Text, func


class Story(Base, table=True):
    """Описывает таблицу предметной области и её ограничения."""

    __tablename__ = "stories"
    id: int | None = Field(
        default=None,
        sa_column=Column(Integer, primary_key=True, nullable=False),
    )
    recipe_id: int = Field(
        default=None,
        sa_column=Column(
            Integer,
            ForeignKey("recipes.id", ondelete="CASCADE"),
            index=True,
            nullable=False,
        ),
    )
    user_id: int = Field(
        default=None,
        sa_column=Column(Integer, ForeignKey("users.id"), nullable=False),
    )
    text: str = Field(default=None, sa_column=Column(Text, nullable=False))
    created_at: datetime = Field(
        default=None,
        sa_column=Column(
            DateTime(timezone=True), server_default=func.now(), nullable=False
        ),
    )
