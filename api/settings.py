"""Настройки из переменных окружения и локального .env."""

import os
from pathlib import Path
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql+psycopg://recipes:recipes@127.0.0.1:5433/recipes_orm",
)
JWT_SECRET = os.getenv(
    "JWT_SECRET", "local-demo-change-this-secret-before-deployment"
)
MEDIA_ROOT = Path(os.getenv("MEDIA_ROOT", str(ROOT / "media")))
