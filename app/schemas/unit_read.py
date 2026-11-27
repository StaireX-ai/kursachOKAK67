import logging
from pydantic import BaseModel, ConfigDict


class UnitRead(BaseModel):
    """Публичный контракт ответа UnitRead."""

    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    symbol: str
