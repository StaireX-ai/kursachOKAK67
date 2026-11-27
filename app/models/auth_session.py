import logging
from datetime import datetime
from sqlmodel import Field
from sqlalchemy import Column, DateTime, ForeignKey, Integer, String, Boolean
from app.models.base import Base


class AuthSession(Base, table=True):
    """Сеанс обновления токенов с отзывом и ротацией."""

    __tablename__ = "auth_sessions"
    id: str = Field(sa_column=Column(String(36), primary_key=True))
    user_id: int = Field(
        sa_column=Column(
            Integer,
            ForeignKey("users.id", ondelete="CASCADE"),
            nullable=False,
            index=True,
        )
    )
    expires_at: datetime = Field(
        sa_column=Column(DateTime(timezone=True), nullable=False)
    )
    revoked: bool = Field(
        default=False, sa_column=Column(Boolean, nullable=False, default=False)
    )
