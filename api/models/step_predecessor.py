from sqlalchemy import CheckConstraint, ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from api.db import Base


class StepPredecessor(Base):
    """Описывает таблицу предметной области и её ограничения."""

    __tablename__ = "step_predecessors"
    __table_args__ = (
        UniqueConstraint(
            "step_id", "predecessor_id", name="uq_step_predecessor"
        ),
        CheckConstraint(
            "step_id != predecessor_id", name="ck_step_no_self_dependency"
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    step_id: Mapped[int] = mapped_column(
        ForeignKey("recipe_steps.id", ondelete="CASCADE"), index=True
    )
    predecessor_id: Mapped[int] = mapped_column(
        ForeignKey("recipe_steps.id", ondelete="CASCADE")
    )
