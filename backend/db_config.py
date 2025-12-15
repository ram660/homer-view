"""
Database configuration and session management
"""
import os
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

# Use database URL from environment variable (for migrations)
# Falls back to SQLite if not set
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./homeview_ai.db")

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False} if "sqlite" in DATABASE_URL else {},
    poolclass=None if "sqlite" in DATABASE_URL and ":memory:" in DATABASE_URL else None
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


def get_db():
    """Dependency for getting database session"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
def init_db(use_migrations: bool = False):
    """Initialize database tables.

    We lazily import all modules that define SQLAlchemy models so they
    are registered on the shared ``Base`` metadata before calling
    ``create_all``. This works both for local development (SQLite or
    Postgres) and when running on Cloud Run with Cloud SQL.

    Args:
        use_migrations: If True, skip create_all() and rely on Alembic
                       migrations instead. Recommended for production.
                       If False (default), use create_all() for quick
                       local development setup.
    """

    # Import models that use Base so their tables are registered
    # NOTE: imports are inside the function to avoid circular imports
    # during module load.
    import models.user  # noqa: F401
    import services.activity_tracker  # noqa: F401
    import models.project_session_db  # noqa: F401
    import models.creation  # noqa: F401 - Gallery/creations tables

    if not use_migrations:
        # Development mode: auto-create tables
        Base.metadata.create_all(bind=engine)
    else:
        # Production mode: tables should be created via Alembic migrations
        # Run: alembic upgrade head
        import logging
        logger = logging.getLogger(__name__)
        logger.info("Skipping create_all() - using Alembic migrations")
