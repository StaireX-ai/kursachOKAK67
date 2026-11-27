import logging
from datetime import datetime
from decimal import Decimal
from pydantic import BaseModel, ConfigDict
from .portion_read import PortionRead
from .step_read import StepRead
from .category_read import CategoryRead


class RecipeRead(BaseModel):
    """Публичный контракт ответа RecipeRead."""

    model_config = ConfigDict(from_attributes=True)
    id: int
    title: str
    description: str
    servings: int
    created_at: datetime
    category_ids: list[int]
    categories: list[CategoryRead]
    ingredients: list[PortionRead]
    steps: list[StepRead]
    photos: list[str]
    cooking_minutes: Decimal
    estimated_cost: Decimal
    mandatory_cost: Decimal
    cost_complete: bool
    missing_prices: list[str]
