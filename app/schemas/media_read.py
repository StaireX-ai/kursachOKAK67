import logging
from pydantic import BaseModel, ConfigDict


class MediaRead(BaseModel):
    """Публичный контракт ответа MediaRead."""

    model_config = ConfigDict(from_attributes=True)
    url: str
