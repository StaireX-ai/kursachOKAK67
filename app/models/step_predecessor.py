import logging
from sqlmodel import Field
from sqlalchemy import Column, Integer
from app.models.base import Base
from sqlalchemy import CheckConstraint, ForeignKey, UniqueConstraint


class StepPredecessor(Base, table=True):
    """Описывает таблицу предметной области и её ограничения."""

    __tablename__ = "step_predecessors"
    __table_args__ = (
        UniqueConstraint("step_id", "predecessor_id", name="uq_step_predecessor"),
        CheckConstraint("step_id != predecessor_id", name="ck_step_no_self_dependency"),
    )
    id: int | None = Field(
        default=None,
        sa_column=Column(Integer, primary_key=True, nullable=False),
    )
    step_id: int = Field(
        default=None,
        sa_column=Column(
            Integer,
            ForeignKey("recipe_steps.id", ondelete="CASCADE"),
            index=True,
            nullable=False,
        ),
    )
    predecessor_id: int = Field(
        default=None,
        sa_column=Column(
            Integer,
            ForeignKey("recipe_steps.id", ondelete="CASCADE"),
            nullable=False,
        ),
    )
