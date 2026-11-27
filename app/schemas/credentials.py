import logging
from pydantic import BaseModel, Field, ConfigDict


class Credentials(BaseModel):
    """Проверяет поля входного запроса."""

    model_config = ConfigDict(
        extra="forbid", str_strip_whitespace=False, allow_inf_nan=False
    )
    username: str = Field(min_length=3, max_length=80)
    password: str = Field(min_length=8, max_length=128)
