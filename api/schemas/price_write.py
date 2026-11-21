from datetime import datetime
from decimal import Decimal
from pydantic import BaseModel, Field, ConfigDict, field_validator


class PriceWrite(BaseModel):
    """Проверяет поля входного запроса."""

    model_config = ConfigDict(
        extra="forbid", str_strip_whitespace=True, allow_inf_nan=False
    )
    amount: Decimal = Field(ge=0, max_digits=20, decimal_places=6)
    quantity: Decimal = Field(gt=0, max_digits=20, decimal_places=6)
    unit_id: int = Field(gt=0)
    effective_at: datetime | None = None
