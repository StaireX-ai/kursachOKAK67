import logging
from datetime import datetime
from pydantic import BaseModel, ConfigDict


class StoryRead(BaseModel):
    """Публичный контракт ответа StoryRead."""

    model_config = ConfigDict(from_attributes=True)
    id: int
    recipe_id: int
    user_id: int
    text: str
    created_at: datetime
    username: str | None = None
    photos: list[str]
