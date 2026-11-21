from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column

from api.db import Base


class Unit(Base):
    """Описывает таблицу предметной области и её ограничения."""

    __tablename__ = "units"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(80), unique=True)
    symbol: Mapped[str] = mapped_column(String(20))
