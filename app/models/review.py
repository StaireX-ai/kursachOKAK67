import logging
from sqlmodel import Field
from sqlalchemy import Column, Integer
from app.models.base import Base
from datetime import datetime
from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    String,
    Text,
    func,
)


class Review(Base, table=True):
    """Описывает таблицу предметной области и её ограничения."""

    __tablename__ = "reviews"
    __table_args__ = (
        CheckConstraint("rating >= 0 AND rating <= 10", name="ck_review_rating"),
        CheckConstraint(
            "status IN ('pending', 'approved', 'rejected')",
            name="ck_review_status",
        ),
    )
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
    rating: int = Field(default=None, sa_column=Column(Integer, nullable=False))
    text: str = Field(default=None, sa_column=Column(Text, nullable=False))
    status: str = Field(
        default="pending",
        sa_column=Column(String(12), default="pending", index=True, nullable=False),
    )
    created_at: datetime = Field(
        default=None,
        sa_column=Column(
            DateTime(timezone=True), server_default=func.now(), nullable=False
        ),
    )
