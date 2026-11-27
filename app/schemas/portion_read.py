import logging
from decimal import Decimal
from pydantic import BaseModel, ConfigDict


class PortionRead(BaseModel):
    """Публичный контракт ответа PortionRead."""

    model_config = ConfigDict(from_attributes=True)
    ingredient_id: int
    quantity: Decimal
    unit_id: int
    ingredient_name: str
    unit_name: str
    optional: bool = False
