import logging
from pydantic import BaseModel, ConfigDict, Field
from .error_detail import ErrorDetail


class ErrorBody(BaseModel):
    """Публичный контракт ответа ErrorBody."""

    model_config = ConfigDict(from_attributes=True)
    code: str
    message: str
    details: list[ErrorDetail] = Field(default_factory=list)
    request_id: str
