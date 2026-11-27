import logging
from datetime import datetime
from decimal import Decimal
from pydantic import BaseModel, ConfigDict


class PriceRead(BaseModel):
    """Публичный контракт ответа PriceRead."""

    model_config = ConfigDict(from_attributes=True)
    id: int
    ingredient_id: int
    unit_id: int
    amount: Decimal
    quantity: Decimal
    effective_at: datetime
