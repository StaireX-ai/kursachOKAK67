import logging
from pydantic import BaseModel, ConfigDict


class ErrorDetail(BaseModel):
    """Публичный контракт ответа ErrorDetail."""

    model_config = ConfigDict(from_attributes=True)
    field: str
    issue: str
