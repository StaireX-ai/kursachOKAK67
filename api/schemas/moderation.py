from datetime import datetime
from decimal import Decimal
from pydantic import BaseModel, Field, ConfigDict, field_validator


class Moderation(BaseModel):
    """Проверяет поля входного запроса."""

    model_config = ConfigDict(
        extra="forbid", str_strip_whitespace=True, allow_inf_nan=False
    )
    status: str = Field(pattern="^(approved|rejected)$")
