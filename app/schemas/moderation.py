import logging
from pydantic import BaseModel, Field, ConfigDict


class Moderation(BaseModel):
    """Проверяет поля входного запроса."""

    model_config = ConfigDict(
        extra="forbid", str_strip_whitespace=True, allow_inf_nan=False
    )
    status: str = Field(pattern="^(approved|rejected)$")
