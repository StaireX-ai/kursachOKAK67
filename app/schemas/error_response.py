import logging
from pydantic import BaseModel, ConfigDict
from .error_body import ErrorBody


class ErrorResponse(BaseModel):
    """Публичный контракт ответа ErrorResponse."""

    model_config = ConfigDict(from_attributes=True)
    error: ErrorBody
