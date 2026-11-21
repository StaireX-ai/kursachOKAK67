from sqlalchemy import ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from api.db import Base


class RecipeCategory(Base):
    """Описывает таблицу предметной области и её ограничения."""

    __tablename__ = "recipe_categories"
    __table_args__ = (
        UniqueConstraint(
            "recipe_id", "category_id", name="uq_recipe_category"
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    recipe_id: Mapped[int] = mapped_column(
        ForeignKey("recipes.id", ondelete="CASCADE"), index=True
    )
    category_id: Mapped[int] = mapped_column(
        ForeignKey("categories.id", ondelete="CASCADE"), index=True
    )
