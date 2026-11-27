"""Профиль с ФИО и отзываемые refresh-сеансы."""

from alembic import op
import sqlalchemy as sa

revision = "20261127_async_profile"
down_revision = "247d6e8b8830"
branch_labels = None
depends_on = None


def upgrade():
    for name, length in [
        ("last_name", 50),
        ("first_name", 50),
        ("patronymic", 60),
    ]:
        op.add_column(
            "users",
            sa.Column(name, sa.String(length), nullable=False, server_default=""),
        )
    op.create_table(
        "auth_sessions",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column(
            "user_id",
            sa.Integer,
            sa.ForeignKey("users.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("revoked", sa.Boolean, nullable=False),
    )
    op.create_index("ix_auth_sessions_user_id", "auth_sessions", ["user_id"])


def downgrade():
    op.drop_table("auth_sessions")
    for name in ["patronymic", "first_name", "last_name"]:
        op.drop_column("users", name)
