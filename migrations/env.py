"""Day 11 Lab 4: how Alembic connects and which tables it compares with the database.

You normally never change this file. It:
  1. reads DATABASE_URL from our config (so the address and password stay in .env)
  2. imports our models, so Base.metadata knows every table
  3. lets 'alembic revision --autogenerate' compare the models with the real database
"""

import sys
from logging.config import fileConfig
from pathlib import Path

from alembic import context
from sqlalchemy import create_engine

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from copilot import config as app_config  # noqa: E402
from copilot.db import models  # noqa: E402,F401  - importing registers the tables on Base.metadata
from copilot.db.base import Base  # noqa: E402

if context.config.config_file_name is not None:
    fileConfig(context.config.config_file_name)

target_metadata = Base.metadata
URL = app_config.DATABASE_URL


def run_migrations_offline() -> None:
    """'alembic upgrade head --sql': print the SQL instead of running it."""
    context.configure(url=URL, target_metadata=target_metadata, literal_binds=True, compare_type=True)
    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    """Normal mode: connect and run the migrations inside a transaction."""
    engine = create_engine(URL)
    with engine.connect() as connection:
        context.configure(connection=connection, target_metadata=target_metadata, compare_type=True)
        with context.begin_transaction():
            context.run_migrations()
    engine.dispose()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
