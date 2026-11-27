import logging
from sqlmodel import Field
from sqlalchemy import Column, Integer
from app.models.base import Base
from datetime import datetime
from sqlalchemy import CheckConstraint, DateTime, String, func


class User(Base, table=True):
    """Описывает таблицу предметной области и её ограничения."""

    __tablename__ = "users"
    __table_args__ = (
        CheckConstraint("role IN ('user', 'admin')", name="ck_user_role"),
    )
    id: int | None = Field(
        default=None,
        sa_column=Column(Integer, primary_key=True, nullable=False),
    )
    username: str = Field(
        default=None, sa_column=Column(String(80), unique=True, nullable=False)
    )
    email: str = Field(
        default=None,
        sa_column=Column(String(254), unique=True, nullable=False),
    )
    password_hash: str = Field(
        default=None, sa_column=Column(String(300), nullable=False)
    )
    role: str = Field(
        default="user",
        sa_column=Column(String(10), default="user", nullable=False),
    )
    created_at: datetime = Field(
        default=None,
        sa_column=Column(
            DateTime(timezone=True), server_default=func.now(), nullable=False
        ),
    )
    last_name: str = Field(
        default="",
        sa_column=Column(String(50), nullable=False, server_default=""),
    )
    first_name: str = Field(
        default="",
        sa_column=Column(String(50), nullable=False, server_default=""),
    )
    patronymic: str = Field(
        default="",
        sa_column=Column(String(60), nullable=False, server_default=""),
    )

    def get_full_name(self) -> str:
        """Собирает ФИО из непустых частей без лишних пробелов."""
        try:
            return " ".join(
                (
                    part.strip()
                    for part in [
                        self.last_name,
                        self.first_name,
                        self.patronymic,
                    ]
                    if part and part.strip()
                )
            )
        except Exception:
            logging.getLogger(__name__).debug(
                "Операция get_full_name завершилась ошибкой"
            )
            raise
