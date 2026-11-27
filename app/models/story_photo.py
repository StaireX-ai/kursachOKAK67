import logging
from sqlmodel import Field
from sqlalchemy import Column, Integer
from app.models.base import Base
from sqlalchemy import ForeignKey, Text


class StoryPhoto(Base, table=True):
    """Описывает таблицу предметной области и её ограничения."""

    __tablename__ = "story_photos"
    id: int | None = Field(
        default=None,
        sa_column=Column(Integer, primary_key=True, nullable=False),
    )
    story_id: int = Field(
        default=None,
        sa_column=Column(
            Integer,
            ForeignKey("stories.id", ondelete="CASCADE"),
            index=True,
            nullable=False,
        ),
    )
    url: str = Field(default=None, sa_column=Column(Text, nullable=False))
