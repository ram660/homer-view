#!/usr/bin/env python
"""Database migration helper script.

This script provides convenient commands for managing database migrations
using Alembic. It works with both local development and Cloud Run + Cloud SQL.

Usage:
    python migrate.py upgrade       # Apply all pending migrations
    python migrate.py downgrade     # Rollback one migration
    python migrate.py current       # Show current migration version
    python migrate.py history       # Show migration history
    python migrate.py create "description"  # Create a new migration

Environment:
    Set DATABASE_URL in .env to control which database to migrate.
    
Examples:
    # Local development (SQLite)
    DATABASE_URL=sqlite:///./homerview_ai.db python migrate.py upgrade
    
    # Local development (Postgres via docker-compose)
    DATABASE_URL=postgresql+psycopg2://homerview:homerview@localhost:5432/homerview_db python migrate.py upgrade
    
    # Cloud SQL (set in Cloud Run environment)
    DATABASE_URL=postgresql+pg8000://user:pass@/db?host=/cloudsql/project:region:instance python migrate.py upgrade
"""
import sys
import os
from pathlib import Path

# Add backend to path
backend_dir = Path(__file__).parent
sys.path.insert(0, str(backend_dir))

from alembic.config import Config
from alembic import command


def get_alembic_config():
    """Get Alembic configuration."""
    alembic_cfg = Config(str(backend_dir / "alembic.ini"))
    # Ensure script location is absolute
    alembic_cfg.set_main_option(
        "script_location",
        str(backend_dir / "database" / "migrations")
    )
    return alembic_cfg


def upgrade(revision="head"):
    """Apply migrations up to the specified revision."""
    print(f"🔄 Upgrading database to revision: {revision}")
    cfg = get_alembic_config()
    command.upgrade(cfg, revision)
    print("✅ Database upgrade complete!")


def downgrade(revision="-1"):
    """Rollback migrations to the specified revision."""
    print(f"⏪ Downgrading database to revision: {revision}")
    cfg = get_alembic_config()
    command.downgrade(cfg, revision)
    print("✅ Database downgrade complete!")


def current():
    """Show current migration version."""
    print("📍 Current database version:")
    cfg = get_alembic_config()
    command.current(cfg, verbose=True)


def history():
    """Show migration history."""
    print("📜 Migration history:")
    cfg = get_alembic_config()
    command.history(cfg, verbose=True)


def create_migration(message):
    """Create a new migration with autogenerate."""
    print(f"📝 Creating new migration: {message}")
    cfg = get_alembic_config()
    command.revision(cfg, message=message, autogenerate=True)
    print("✅ Migration file created!")
    print("⚠️  Please review the generated migration file before applying it.")


def stamp(revision="head"):
    """Mark the database as being at a specific revision without running migrations."""
    print(f"🏷️  Stamping database at revision: {revision}")
    cfg = get_alembic_config()
    try:
        command.stamp(cfg, revision)
        print(f"✅ Database stamped at revision: {revision}")
    except Exception as e:
        print(f"❌ Stamp failed: {str(e)}")
        raise


def show_help():
    """Show usage help."""
    print(__doc__)
    print("\nAvailable commands:")
    print("  upgrade [revision]     - Apply migrations (default: head)")
    print("  downgrade [revision]   - Rollback migrations (default: -1)")
    print("  current                - Show current version")
    print("  history                - Show migration history")
    print("  create <message>       - Create new migration with autogenerate")
    print("  stamp [revision]       - Mark DB at revision without running (default: head)")
    print("  help                   - Show this help message")


def main():
    """Main entry point."""
    if len(sys.argv) < 2:
        show_help()
        sys.exit(1)
    
    cmd = sys.argv[1].lower()
    
    try:
        if cmd == "upgrade":
            revision = sys.argv[2] if len(sys.argv) > 2 else "head"
            upgrade(revision)
        elif cmd == "downgrade":
            revision = sys.argv[2] if len(sys.argv) > 2 else "-1"
            downgrade(revision)
        elif cmd == "current":
            current()
        elif cmd == "history":
            history()
        elif cmd == "create":
            if len(sys.argv) < 3:
                print("❌ Error: Please provide a migration message")
                print("Usage: python migrate.py create 'your migration message'")
                sys.exit(1)
            message = sys.argv[2]
            create_migration(message)
        elif cmd == "stamp":
            revision = sys.argv[2] if len(sys.argv) > 2 else "head"
            stamp(revision)
        elif cmd == "help":
            show_help()
        else:
            print(f"❌ Unknown command: {cmd}")
            show_help()
            sys.exit(1)
    except Exception as e:
        print(f"❌ Migration failed: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()

