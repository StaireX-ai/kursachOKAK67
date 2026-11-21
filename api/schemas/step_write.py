from datetime import datetime
from decimal import Decimal
from pydantic import BaseModel, Field, ConfigDict, field_validator

from api.schemas.portion import Portion


class StepWrite(BaseModel):
    """Проверяет поля входного запроса."""

    model_config = ConfigDict(
        extra="forbid", str_strip_whitespace=True, allow_inf_nan=False
    )
    position: int = Field(gt=0)
    action: str = Field(min_length=1, max_length=5000)
    duration_minutes: Decimal = Field(ge=0, le=100000, decimal_places=3)
    predecessors: list[int] = Field(default_factory=list)
    ingredients: list[Portion] = Field(default_factory=list)
    photos: list[str] = Field(default_factory=list)
