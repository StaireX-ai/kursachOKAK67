import logging
from pydantic import BaseModel, ConfigDict
from .user_read import UserRead


class TokenPair(BaseModel):
    """Публичный контракт ответа TokenPair."""

    model_config = ConfigDict(from_attributes=True)
    access_token: str
    refresh_token: str
    token_type: str
    user: UserRead
