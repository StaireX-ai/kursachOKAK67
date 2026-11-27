import asyncio
from alembic import context
from sqlmodel import SQLModel
from app.db.database import engine
from app.core.config import DATABASE_URL
import app.models

target_metadata = SQLModel.metadata


def configure(connection):
    context.configure(
        connection=connection,
        target_metadata=target_metadata,
        compare_type=True,
        include_object=lambda obj, name, type_, reflected, compare_to: type_ != "table"
        or name in target_metadata.tables,
    )
    with context.begin_transaction():
        context.run_migrations()


async def online():
    async with engine.connect() as connection:
        await connection.run_sync(configure)
    await engine.dispose()


if context.is_offline_mode():
    context.configure(
        url=DATABASE_URL, target_metadata=target_metadata, literal_binds=True
    )
    with context.begin_transaction():
        context.run_migrations()
else:
    asyncio.run(online())
