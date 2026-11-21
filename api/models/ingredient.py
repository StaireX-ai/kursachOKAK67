from sqlalchemy import ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from api.db import Base


class Ingredient(Base):
    """Описывает таблицу предметной области и её ограничения."""

    __tablename__ = "ingredients"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(160), unique=True)
    base_unit_id: Mapped[int] = mapped_column(ForeignKey("units.id"))
    image_url: Mapped[str | None] = mapped_column(Text, nullable=True)
