import logging
from pydantic import BaseModel, ConfigDict


class UserRead(BaseModel):
    """Публичный контракт ответа UserRead."""

    model_config = ConfigDict(from_attributes=True)
    id: int
    username: str
    email: str
    role: str
    last_name: str
    first_name: str
    patronymic: str
    full_name: str
