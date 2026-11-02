import os
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql+psycopg://recipes:recipes@127.0.0.1:5433/recipes_orm")
