#!/usr/bin/env python
"""Test script to verify database migrations are working correctly.

This script:
1. Checks that Alembic is configured correctly
2. Verifies the database connection
3. Shows current migration status
4. Tests that all tables exist
"""
import sys
from pathlib import Path

# Add backend to path
backend_dir = Path(__file__).parent
sys.path.insert(0, str(backend_dir))

from sqlalchemy import inspect, text
from db_config import engine, SessionLocal
from config import settings


def test_database_connection():
    """Test that we can connect to the database."""
    print("🔌 Testing database connection...")
    try:
        with engine.connect() as conn:
            result = conn.execute(text("SELECT 1"))
            assert result.scalar() == 1
        print("✅ Database connection successful!")
        print(f"   📍 URL: {settings.database_url.split('@')[-1] if '@' in settings.database_url else settings.database_url}")
        return True
    except Exception as e:
        print(f"❌ Database connection failed: {str(e)}")
        return False


def test_alembic_version_table():
    """Check if alembic_version table exists."""
    print("\n📋 Checking migration status...")
    try:
        inspector = inspect(engine)
        tables = inspector.get_table_names()
        
        if "alembic_version" in tables:
            print("✅ Alembic version table exists")
            
            # Get current version
            with engine.connect() as conn:
                result = conn.execute(text("SELECT version_num FROM alembic_version"))
                version = result.scalar()
                if version:
                    print(f"   📍 Current migration: {version}")
                else:
                    print("   ⚠️  No migrations applied yet")
            return True
        else:
            print("⚠️  Alembic version table not found - migrations not yet applied")
            print("   Run: python migrate.py upgrade")
            return False
    except Exception as e:
        print(f"❌ Error checking migration status: {str(e)}")
        return False


def test_expected_tables():
    """Check that all expected tables exist."""
    print("\n📊 Checking database schema...")
    
    expected_tables = [
        "users",
        "guides",
        "transactions",
        "activities",
        "project_sessions",
    ]
    
    try:
        inspector = inspect(engine)
        existing_tables = inspector.get_table_names()
        
        print(f"   Found {len(existing_tables)} tables:")
        for table in existing_tables:
            print(f"      • {table}")
        
        missing_tables = set(expected_tables) - set(existing_tables)
        
        if missing_tables:
            print(f"\n⚠️  Missing tables: {', '.join(missing_tables)}")
            print("   Run: python migrate.py upgrade")
            return False
        else:
            print("\n✅ All expected tables exist!")
            return True
    except Exception as e:
        print(f"❌ Error checking tables: {str(e)}")
        return False


def test_project_sessions_schema():
    """Verify the project_sessions table has the correct schema."""
    print("\n🔍 Verifying project_sessions schema...")
    
    expected_columns = {
        "id", "session_id", "user_id", "project_name", "project_type",
        "created_at", "updated_at", "messages", "state", "dimensions",
        "guide_data", "reference_images"
    }
    
    try:
        inspector = inspect(engine)
        
        if "project_sessions" not in inspector.get_table_names():
            print("❌ project_sessions table does not exist")
            return False
        
        columns = inspector.get_columns("project_sessions")
        column_names = {col["name"] for col in columns}
        
        print(f"   Found {len(column_names)} columns:")
        for col in columns:
            col_type = str(col["type"])
            nullable = "NULL" if col["nullable"] else "NOT NULL"
            print(f"      • {col['name']}: {col_type} ({nullable})")
        
        missing_columns = expected_columns - column_names
        
        if missing_columns:
            print(f"\n⚠️  Missing columns: {', '.join(missing_columns)}")
            return False
        else:
            print("\n✅ project_sessions schema is correct!")
            return True
    except Exception as e:
        print(f"❌ Error checking schema: {str(e)}")
        return False


def test_session_crud():
    """Test basic CRUD operations on project_sessions."""
    print("\n🧪 Testing session CRUD operations...")
    
    try:
        from models.project_session_db import ProjectSessionDB
        from datetime import datetime
        
        db = SessionLocal()
        
        # Create
        test_session = ProjectSessionDB(
            session_id="test-session-123",
            project_name="Test Project",
            project_type="kitchen",
            messages=[{"role": "user", "content": "Hello", "timestamp": datetime.now().timestamp()}],
            state={"current_phase": "planning"},
            dimensions={"width": 10, "height": 8},
            guide_data={"title": "Test Guide"},
            reference_images=[],
        )
        db.add(test_session)
        db.commit()
        print("   ✅ Create: Session created")
        
        # Read
        retrieved = db.query(ProjectSessionDB).filter(
            ProjectSessionDB.session_id == "test-session-123"
        ).first()
        assert retrieved is not None
        assert retrieved.project_name == "Test Project"
        print("   ✅ Read: Session retrieved")
        
        # Update
        retrieved.project_name = "Updated Project"
        db.commit()
        print("   ✅ Update: Session updated")
        
        # Delete
        db.delete(retrieved)
        db.commit()
        print("   ✅ Delete: Session deleted")
        
        db.close()
        print("\n✅ All CRUD operations successful!")
        return True
    except Exception as e:
        print(f"❌ CRUD test failed: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """Run all tests."""
    print("=" * 70)
    print("🧪 HomeView AI - Database Migration Test Suite")
    print("=" * 70)
    
    results = []
    
    results.append(("Database Connection", test_database_connection()))
    results.append(("Migration Status", test_alembic_version_table()))
    results.append(("Expected Tables", test_expected_tables()))
    results.append(("Project Sessions Schema", test_project_sessions_schema()))
    results.append(("CRUD Operations", test_session_crud()))
    
    print("\n" + "=" * 70)
    print("📊 Test Results Summary")
    print("=" * 70)
    
    for test_name, passed in results:
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"{status} - {test_name}")
    
    all_passed = all(result[1] for result in results)
    
    print("=" * 70)
    if all_passed:
        print("🎉 All tests passed! Database is ready to use.")
        return 0
    else:
        print("⚠️  Some tests failed. Please review the output above.")
        return 1


if __name__ == "__main__":
    sys.exit(main())

