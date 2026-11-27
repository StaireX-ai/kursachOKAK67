import logging
from pydantic import BaseModel, ConfigDict, Field, EmailStr, field_validator
import re


class Registration(BaseModel):
    """Поля регистрации; клиент не может назначить себе роль."""

    model_config = ConfigDict(extra="forbid")
    username: str = Field(min_length=3, max_length=80, pattern="^[a-zA-Z0-9_]+$")
    email: EmailStr = Field(max_length=254)
    password: str = Field(min_length=8, max_length=128)
    last_name: str = Field(min_length=1, max_length=50, pattern="^[А-Яа-яЁё -]+$")
    first_name: str = Field(min_length=1, max_length=50, pattern="^[А-Яа-яЁё -]+$")
    patronymic: str = Field(default="", max_length=60, pattern="^[А-Яа-яЁё -]*$")

    @field_validator("password")
    @classmethod
    def check_password(cls, value: str) -> str:
        """Выполняет операцию check_password; ошибки передаёт вызывающему слою."""
        try:
            if not (
                re.search("[A-Za-z]", value)
                and re.search("[0-9]", value)
                and re.search("[^A-Za-z0-9\\s]", value)
            ):
                raise ValueError("Нужны латинская буква, цифра и специальный символ")
            return value
        except Exception:
            logging.getLogger(__name__).debug(
                "Операция check_password завершилась ошибкой"
            )
            raise

    @field_validator("last_name", "first_name", "patronymic", mode="before")
    @classmethod
    def normalize_name(cls, value):
        """Выполняет операцию normalize_name; ошибки передаёт вызывающему слою."""
        try:
            return " ".join(value.split()) if isinstance(value, str) else value
        except Exception:
            logging.getLogger(__name__).debug(
                "Операция normalize_name завершилась ошибкой"
            )
            raise
