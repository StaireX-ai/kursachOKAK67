from datetime import datetime
from decimal import Decimal
from pydantic import BaseModel, Field, ConfigDict, field_validator


class IngredientWrite(BaseModel):
    """Проверяет поля входного запроса."""

    model_config = ConfigDict(
        extra="forbid", str_strip_whitespace=True, allow_inf_nan=False
    )
    name: str = Field(min_length=1, max_length=160)
    base_unit_id: int = Field(gt=0)
    image_url: str | None = None
