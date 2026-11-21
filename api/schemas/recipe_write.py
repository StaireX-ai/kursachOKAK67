from datetime import datetime
from decimal import Decimal
from pydantic import BaseModel, Field, ConfigDict, field_validator

from api.schemas.portion import Portion
from api.schemas.step_write import StepWrite


class RecipeWrite(BaseModel):
    """Проверяет поля входного запроса."""

    model_config = ConfigDict(
        extra="forbid", str_strip_whitespace=True, allow_inf_nan=False
    )
    title: str = Field(min_length=1, max_length=200)
    description: str = Field(default="", max_length=20000)
    servings: int = Field(gt=0, le=10000)
    category_ids: list[int] = Field(default_factory=list)
    ingredients: list[Portion] = Field(min_length=1)
    steps: list[StepWrite] = Field(min_length=1)
    photos: list[str] = Field(default_factory=list)
