import logging
from decimal import Decimal
from pydantic import BaseModel, ConfigDict


class QuantityRead(BaseModel):
    """Публичный контракт ответа QuantityRead."""

    model_config = ConfigDict(from_attributes=True)
    quantity: Decimal
    unit_id: int
