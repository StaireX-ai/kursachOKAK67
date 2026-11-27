import logging
from decimal import Decimal
from pydantic import BaseModel, ConfigDict
from .portion_read import PortionRead
from .inherited_read import InheritedRead


class StepRead(BaseModel):
    """Публичный контракт ответа StepRead."""

    model_config = ConfigDict(from_attributes=True)
    id: int
    position: int
    action: str
    duration_minutes: Decimal
    predecessors: list[int]
    ingredients: list[PortionRead]
    inherited_ingredients: list[InheritedRead]
    photos: list[str]
