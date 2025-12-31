"""
Reset and recreate the database with updated schema.

This script:
1. Backs up the existing database (if it exists)
2. Deletes the old database
3. Creates a new database with the updated schema including full_name and phone_number

Run this script when the database schema changes.
"""
import os
import shutil
from datetime import datetime
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def reset_database():
    """Reset the database with new schema"""

    # Change to backend directory if not already there
    script_dir = os.path.dirname(os.path.abspath(__file__))
    os.chdir(script_dir)
    logger.info(f"📁 Working directory: {os.getcwd()}")

    db_path = "homerview_ai.db"

    # Step 1: Backup existing database
    if os.path.exists(db_path):
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_path = f"homerview_ai_backup_{timestamp}.db"
        shutil.copy2(db_path, backup_path)
        logger.info(f"✅ Backed up existing database to: {backup_path}")

        # Step 2: Delete old database
        os.remove(db_path)
        logger.info(f"✅ Deleted old database: {db_path}")
    else:
        logger.info("ℹ️  No existing database found")

    # Step 3: Create new database with updated schema
    import sys
    sys.path.insert(0, script_dir)
    from db_config import init_db

    logger.info("🔧 Creating new database with updated schema...")
    init_db(use_migrations=False)
    logger.info("✅ Database reset complete!")
    logger.info("")
    logger.info("📋 New schema includes:")
    logger.info("   - email (unique)")
    logger.info("   - hashed_password")
    logger.info("   - full_name (NEW)")
    logger.info("   - phone_number (NEW)")
    logger.info("   - created_at")
    logger.info("   - total_spent")
    logger.info("   - usage_limit")
    logger.info("   - is_active")
    logger.info("")
    logger.info("🚀 You can now start the backend server!")

if __name__ == "__main__":
    reset_database()

