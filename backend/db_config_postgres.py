"""
PostgreSQL Database Configuration for Production (GCP Cloud SQL).

This replaces SQLite with PostgreSQL for production deployment.
Supports both local PostgreSQL and GCP Cloud SQL with Unix sockets.
"""
import os
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import NullPool
import logging

logger = logging.getLogger(__name__)

# Database Configuration
DATABASE_TYPE = os.getenv("DATABASE_TYPE", "sqlite")  # sqlite or postgresql

# PostgreSQL Configuration
POSTGRES_USER = os.getenv("POSTGRES_USER", "homeview")
POSTGRES_PASSWORD = os.getenv("POSTGRES_PASSWORD", "")
POSTGRES_DB = os.getenv("POSTGRES_DB", "homeview_ai")
POSTGRES_HOST = os.getenv("POSTGRES_HOST", "localhost")
POSTGRES_PORT = os.getenv("POSTGRES_PORT", "5432")

# GCP Cloud SQL Configuration
CLOUD_SQL_CONNECTION_NAME = os.getenv("CLOUD_SQL_CONNECTION_NAME", "")  # project:region:instance
USE_CLOUD_SQL_PROXY = os.getenv("USE_CLOUD_SQL_PROXY", "false").lower() == "true"

# SQLite Configuration (fallback for local development)
SQLITE_DB_PATH = os.getenv("SQLITE_DB_PATH", "homeview_ai.db")


def get_database_url() -> str:
    """
    Get database URL based on environment configuration.
    
    Priority:
    1. Cloud SQL with Unix socket (production on Cloud Run)
    2. PostgreSQL with TCP (local development or external DB)
    3. SQLite (fallback for quick local testing)
    """
    if DATABASE_TYPE == "postgresql":
        if CLOUD_SQL_CONNECTION_NAME and not USE_CLOUD_SQL_PROXY:
            # Cloud SQL with Unix socket (recommended for Cloud Run)
            # Format: postgresql+psycopg2://user:password@/dbname?host=/cloudsql/project:region:instance
            return f"postgresql+psycopg2://{POSTGRES_USER}:{POSTGRES_PASSWORD}@/{POSTGRES_DB}?host=/cloudsql/{CLOUD_SQL_CONNECTION_NAME}"
        else:
            # Standard PostgreSQL connection (local or Cloud SQL Proxy)
            return f"postgresql+psycopg2://{POSTGRES_USER}:{POSTGRES_PASSWORD}@{POSTGRES_HOST}:{POSTGRES_PORT}/{POSTGRES_DB}"
    else:
        # SQLite fallback
        return f"sqlite:///{SQLITE_DB_PATH}"


# Create database engine
DATABASE_URL = get_database_url()

if DATABASE_TYPE == "postgresql":
    # PostgreSQL engine with connection pooling
    engine = create_engine(
        DATABASE_URL,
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
        poolclass=NullPool,
        echo=False,
    )
    logger.info(f"✅ SQLite engine created: {SQLITE_DB_PATH}")

# Session factory
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base class for models
Base = declarative_base()


def init_db():
    """
    Initialize database tables.
    
    In development: Creates all tables automatically
    In production: Use Alembic migrations instead
    """
    from models.project_session_db import ProjectSessionDB
    from models.creation import Creation, CreationTag, CreationLike
    
    logger.info("🔧 Initializing database tables...")
    
    try:
        Base.metadata.create_all(bind=engine)
        logger.info("✅ Database tables created successfully")
    except Exception as e:
        logger.error(f"❌ Error creating database tables: {str(e)}", exc_info=True)
        raise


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


def test_connection():
    """Test database connection."""
    try:
        db = SessionLocal()
        db.execute("SELECT 1")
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

