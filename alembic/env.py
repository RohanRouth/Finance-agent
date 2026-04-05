"""Alembic environment configuration.

Uses the SYNC database URL (psycopg2) because Alembic is synchronous.
The FastAPI app uses asyncpg — these are two separate connections to the same DB.

CRITICAL: All models must be imported below for Alembic autogenerate to work.
If you add a new model file, import it here. If you remove an import, Alembic
will generate a migration that drops the corresponding table.
"""

import os
import sys
from logging.config import fileConfig

from sqlalchemy import create_engine, pool

from alembic import context

# Ensure app/ is on the path when running alembic from the project root
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Load settings (reads from .env file)
from app.config import get_settings  # noqa: E402

settings = get_settings()

# ============================================================
# CRITICAL: Import ALL models so Alembic sees their metadata.
# DO NOT REMOVE ANY IMPORT — doing so causes autogenerate to
# produce DROP TABLE migrations for the missing model.
# ============================================================
from app.models.base import Base  # noqa: E402, F401
from app.models.account import Account  # noqa: E402, F401
from app.models.transaction import Transaction  # noqa: E402, F401
from app.models.category import Category  # noqa: E402, F401
from app.models.budget import MonthlyBudget  # noqa: E402, F401
from app.models.goal import Goal  # noqa: E402, F401
from app.models.rule import CategoryRule  # noqa: E402, F401
from app.models.plaid_item import PlaidItem  # noqa: E402, F401

# Alembic config
config = context.config
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

target_metadata = Base.metadata


def run_migrations_offline() -> None:
    """Run migrations in 'offline' mode (no DB connection needed)."""
    context.configure(
        url=settings.sync_database_url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
        compare_type=True,
    )
    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    """Run migrations in 'online' mode (connects to DB)."""
    connectable = create_engine(
        settings.sync_database_url,
        poolclass=pool.NullPool,  # Don't pool — Alembic runs once and exits
    )
    with connectable.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
            compare_type=True,
        )
        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
