"""
Database configuration and session management.

Supports both SQLite (development) and PostgreSQL (production).
Includes GCP Cloud SQL support with Unix sockets.
"""
import os
import logging
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import NullPool, QueuePool

logger = logging.getLogger(__name__)

# Database Configuration
DATABASE_TYPE = os.getenv("DATABASE_TYPE", "sqlite")  # sqlite or postgresql

# PostgreSQL Configuration
POSTGRES_USER = os.getenv("POSTGRES_USER", "homerview")
POSTGRES_PASSWORD = os.getenv("POSTGRES_PASSWORD", "")
POSTGRES_DB = os.getenv("POSTGRES_DB", "homerview_ai")
POSTGRES_HOST = os.getenv("POSTGRES_HOST", "localhost")
POSTGRES_PORT = os.getenv("POSTGRES_PORT", "5432")

# GCP Cloud SQL Configuration
CLOUD_SQL_CONNECTION_NAME = os.getenv("CLOUD_SQL_CONNECTION_NAME", "")  # project:region:instance
USE_CLOUD_SQL_PROXY = os.getenv("USE_CLOUD_SQL_PROXY", "false").lower() == "true"

# SQLite Configuration (fallback for local development)
SQLITE_DB_PATH = os.getenv("SQLITE_DB_PATH", "homerview_ai.db")


def get_database_url() -> str:
    """
    Get database URL based on environment configuration.

    Priority:
    1. Explicit DATABASE_URL environment variable (for migrations)
    2. Cloud SQL with Unix socket (production on Cloud Run)
    3. PostgreSQL with TCP (local development or external DB)
    4. SQLite (fallback for quick local testing)
    """
    # Check for explicit DATABASE_URL first (for Alembic migrations)
    explicit_url = os.getenv("DATABASE_URL")
    if explicit_url:
        return explicit_url

    if DATABASE_TYPE == "postgresql":
        if CLOUD_SQL_CONNECTION_NAME and not USE_CLOUD_SQL_PROXY:
            # Cloud SQL with Unix socket (recommended for Cloud Run)
            return f"postgresql+psycopg2://{POSTGRES_USER}:{POSTGRES_PASSWORD}@/{POSTGRES_DB}?host=/cloudsql/{CLOUD_SQL_CONNECTION_NAME}"
        else:
            # Standard PostgreSQL connection (local or Cloud SQL Proxy)
            return f"postgresql+psycopg2://{POSTGRES_USER}:{POSTGRES_PASSWORD}@{POSTGRES_HOST}:{POSTGRES_PORT}/{POSTGRES_DB}"
    else:
        # SQLite fallback
        return f"sqlite:///{SQLITE_DB_PATH}"


# Create database URL
DATABASE_URL = get_database_url()

# Create database engine with appropriate configuration
if DATABASE_TYPE == "postgresql":
    # PostgreSQL engine with connection pooling
    engine = create_engine(
        DATABASE_URL,
        poolclass=QueuePool,
        pool_size=5,  # Number of connections to keep open
        max_overflow=10,  # Max connections beyond pool_size
        pool_timeout=30,  # Timeout for getting connection from pool
        pool_recycle=1800,  # Recycle connections after 30 minutes
        pool_pre_ping=True,  # Verify connections before using
        echo=False,  # Set to True for SQL query logging
    )
    logger.info(f"✅ PostgreSQL engine created: {POSTGRES_HOST}:{POSTGRES_PORT}/{POSTGRES_DB}")
else:
    # SQLite engine (simpler configuration)
    engine = create_engine(
        DATABASE_URL,
        connect_args={"check_same_thread": False},
        poolclass=NullPool if ":memory:" in DATABASE_URL else None,
        echo=False,
    )
    logger.info(f"✅ SQLite engine created: {SQLITE_DB_PATH}")

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


def get_db():
    """
    Dependency for FastAPI routes to get database session.

    Usage:
        @app.get("/items")
        def read_items(db: Session = Depends(get_db)):
            return db.query(Item).all()
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db(use_migrations: bool = False):
    """
    Initialize database tables.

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

    logger.info("🔧 Initializing database tables...")

    try:
        if not use_migrations:
            # Development mode: auto-create tables
            Base.metadata.create_all(bind=engine)
            logger.info("✅ Database tables created successfully")
        else:
            # Production mode: tables should be created via Alembic migrations
            # Run: alembic upgrade head
            logger.info("Skipping create_all() - using Alembic migrations")
    except Exception as e:
        logger.error(f"❌ Error creating database tables: {str(e)}", exc_info=True)
        raise


def test_connection():
    """Test database connection."""
    from sqlalchemy import text
    try:
        db = SessionLocal()
        db.execute(text("SELECT 1"))
        db.close()
        logger.info("✅ Database connection successful")
        return True
    except Exception as e:
        logger.error(f"❌ Database connection failed: {str(e)}", exc_info=True)
        return False


# Export commonly used items
__all__ = [
    "engine",
    "SessionLocal",
    "Base",
    "init_db",
    "get_db",
    "test_connection",
    "DATABASE_URL",
    "DATABASE_TYPE",
]
