from sqlalchemy import ForeignKey, Text
from sqlalchemy.orm import Mapped, mapped_column

from api.db import Base


class RecipePhoto(Base):
    """Описывает таблицу предметной области и её ограничения."""

    __tablename__ = "recipe_photos"

    id: Mapped[int] = mapped_column(primary_key=True)
    recipe_id: Mapped[int] = mapped_column(
        ForeignKey("recipes.id", ondelete="CASCADE"), index=True
    )
    url: Mapped[str] = mapped_column(Text)
