import logging
from decimal import Decimal
from pydantic import BaseModel, ConfigDict


class ConversionRead(BaseModel):
    """Публичный контракт ответа ConversionRead."""

    model_config = ConfigDict(from_attributes=True)
    id: int
    ingredient_id: int
    unit_id: int
    factor: Decimal
    unit_name: str | None = None
