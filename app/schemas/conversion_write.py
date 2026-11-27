import logging
from decimal import Decimal
from pydantic import BaseModel, Field, ConfigDict


class ConversionWrite(BaseModel):
    """Проверяет поля входного запроса."""

    model_config = ConfigDict(
        extra="forbid", str_strip_whitespace=True, allow_inf_nan=False
    )
    unit_id: int = Field(gt=0)
    factor: Decimal = Field(gt=0, max_digits=20, decimal_places=8)
