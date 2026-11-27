import logging
from pydantic import BaseModel, ConfigDict
from .conversion_read import ConversionRead
from .price_read import PriceRead


class IngredientRead(BaseModel):
    """Публичный контракт ответа IngredientRead."""

    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    base_unit_id: int
    image_url: str | None
    unit_name: str
    conversions: list[ConversionRead]
    prices: list[PriceRead]
