"""Alembic environment configuration.

This module is called by Alembic to set up the migration environment.
It reads the database URL from environment variables and configures
SQLAlchemy to work with both local development and Cloud Run + Cloud SQL.
"""
import os
import sys
from logging.config import fileConfig

from sqlalchemy import engine_from_config, pool

from alembic import context

# Add the backend directory to the path so we can import our models
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))

# Import the Base and all models so Alembic can detect them
from db_config import Base

# Import all model modules to register them with Base.metadata
import models.user  # noqa: F401
import models.project_session_db  # noqa: F401
import services.activity_tracker  # noqa: F401

# This is the Alembic Config object, which provides access to the values
# within the .ini file in use.
config = context.config

# Interpret the config file for Python logging.
# This line sets up loggers basically.
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# Add your model's MetaData object here for 'autogenerate' support
target_metadata = Base.metadata

# Override sqlalchemy.url from environment variable
# This allows us to use the same DATABASE_URL for both the app and migrations
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./homerview_ai.db")

config.set_main_option("sqlalchemy.url", DATABASE_URL)


def run_migrations_offline() -> None:
    """Run migrations in 'offline' mode.

    This configures the context with just a URL and not an Engine, though
    an Engine is acceptable here as well. By skipping the Engine creation
    we don't even need a DBAPI to be available.

    Calls to context.execute() here emit the given string to the script output.
    """
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
        # Render CHECK constraints for SQLite
        render_as_batch=True,
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    """Run migrations in 'online' mode.

    In this scenario we need to create an Engine and associate a connection
    with the context.
    """
    # Get the database URL from config (which we set from DATABASE_URL env var above)
    configuration = config.get_section(config.config_ini_section)
    configuration["sqlalchemy.url"] = DATABASE_URL

    # For SQLite, we need special handling for ALTER TABLE operations
    # For Postgres/Cloud SQL, we can use standard pooling
    if "sqlite" in DATABASE_URL:
        configuration["sqlalchemy.poolclass"] = "sqlalchemy.pool.NullPool"
        connectable = engine_from_config(
            configuration,
            prefix="sqlalchemy.",
            poolclass=pool.NullPool,
            connect_args={"check_same_thread": False},
        )
    else:
        connectable = engine_from_config(
            configuration,
            prefix="sqlalchemy.",
            poolclass=pool.NullPool,  # Use NullPool for migrations to avoid connection issues
        )

    with connectable.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
            # Render migrations in batch mode for SQLite compatibility
            render_as_batch=True,
        )

        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()

