from sqlalchemy import ForeignKey, Text
from sqlalchemy.orm import Mapped, mapped_column

from api.db import Base


class StepPhoto(Base):
    """Описывает таблицу предметной области и её ограничения."""

    __tablename__ = "step_photos"

    id: Mapped[int] = mapped_column(primary_key=True)
    step_id: Mapped[int] = mapped_column(
        ForeignKey("recipe_steps.id", ondelete="CASCADE"), index=True
    )
    url: Mapped[str] = mapped_column(Text)
