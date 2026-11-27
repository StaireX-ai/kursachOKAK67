import logging
from pydantic import BaseModel, ConfigDict


class CategoryRead(BaseModel):
    """Публичный контракт ответа CategoryRead."""

    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
