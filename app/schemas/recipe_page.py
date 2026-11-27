import logging
from pydantic import BaseModel, ConfigDict
from .recipe_read import RecipeRead


class RecipePage(BaseModel):
    """Публичный контракт ответа RecipePage."""

    model_config = ConfigDict(from_attributes=True)
    items: list[RecipeRead]
    total: int
    page: int
    page_size: int
    pages: int
