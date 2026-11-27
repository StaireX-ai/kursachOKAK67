import logging

"Настройки локального учебного запуска."
import os
from pathlib import Path
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[2]
load_dotenv(ROOT / ".env")
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql+asyncpg://recipes:recipes@127.0.0.1:5433/recipes_async",
)
if not DATABASE_URL.startswith("postgresql+asyncpg://"):
    raise RuntimeError("API требует DATABASE_URL с драйвером postgresql+asyncpg")
JWT_SECRET = os.getenv("JWT_SECRET", "local-demo-change-this-secret-before-deployment")
MEDIA_ROOT = Path(os.getenv("MEDIA_ROOT", str(ROOT / "media")))
REPORT_DIR = Path(os.getenv("REPORT_DIR", str(ROOT / "reports")))
RATE_LIMIT = int(os.getenv("RATE_LIMIT", "300"))
