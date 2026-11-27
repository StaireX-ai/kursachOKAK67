import logging
from datetime import datetime
from pydantic import BaseModel, ConfigDict


class ReviewRead(BaseModel):
    """Публичный контракт ответа ReviewRead."""

    model_config = ConfigDict(from_attributes=True)
    id: int
    recipe_id: int
    user_id: int
    rating: int
    text: str
    status: str
    created_at: datetime
    username: str | None = None
    recipe_title: str | None = None
