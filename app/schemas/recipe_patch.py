import logging
from pydantic import BaseModel, ConfigDict, Field
from .portion import Portion
from .step_write import StepWrite


class RecipePatch(BaseModel):
    """Только переданные поля заменяют значения существующего рецепта."""

    model_config = ConfigDict(extra="forbid")
    title: str | None = Field(default=None, min_length=1, max_length=200)
    description: str | None = Field(default=None, max_length=20000)
    servings: int | None = Field(default=None, gt=0, le=10000)
    category_ids: list[int] | None = None
    ingredients: list[Portion] | None = Field(default=None, min_length=1)
    steps: list[StepWrite] | None = Field(default=None, min_length=1, max_length=100)
    photos: list[str] | None = None
