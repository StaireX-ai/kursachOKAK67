import logging
from decimal import Decimal
from pydantic import BaseModel, ConfigDict


class InheritedRead(BaseModel):
    """Публичный контракт ответа InheritedRead."""

    model_config = ConfigDict(from_attributes=True)
    ingredient_id: int
    ingredient_name: str
    quantity: Decimal
    unit_name: str
