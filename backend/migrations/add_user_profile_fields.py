"""
Database migration: Add full_name and phone_number to users table
Run this script to update existing database schema
"""
from sqlalchemy import create_engine, Column, String, text
from db_config import get_database_url
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def migrate():
    """Add full_name and phone_number columns to users table"""
    engine = create_engine(get_database_url())
    
    with engine.connect() as conn:
        try:
            # Check if columns already exist
            result = conn.execute(text("""
                SELECT column_name 
                FROM information_schema.columns 
                WHERE table_name='users' AND column_name IN ('full_name', 'phone_number')
            """))
            existing_columns = [row[0] for row in result]
            
            # Add full_name if it doesn't exist
            if 'full_name' not in existing_columns:
                logger.info("Adding full_name column to users table...")
                conn.execute(text("ALTER TABLE users ADD COLUMN full_name VARCHAR"))
                conn.commit()
                logger.info("✅ Added full_name column")
            else:
                logger.info("ℹ️  full_name column already exists")
            
            # Add phone_number if it doesn't exist
            if 'phone_number' not in existing_columns:
                logger.info("Adding phone_number column to users table...")
                conn.execute(text("ALTER TABLE users ADD COLUMN phone_number VARCHAR"))
                conn.commit()
                logger.info("✅ Added phone_number column")
            else:
                logger.info("ℹ️  phone_number column already exists")
            
            logger.info("✅ Migration completed successfully!")
            
        except Exception as e:
            logger.error(f"❌ Migration failed: {e}")
            conn.rollback()
            raise

if __name__ == "__main__":
    migrate()

