#!/usr/bin/env python
"""Quick script to check project sessions in the database."""
import sys
from pathlib import Path

# Add backend to path
backend_dir = Path(__file__).parent
sys.path.insert(0, str(backend_dir))

from sqlalchemy import create_engine, text
from config import settings
from models.project_session_db import ProjectSessionDB
from db_config import SessionLocal

def main():
    """Display all project sessions."""
    print("=" * 70)
    print("📊 Project Sessions in Database")
    print("=" * 70)
    
    db = SessionLocal()
    
    try:
        sessions = db.query(ProjectSessionDB).order_by(ProjectSessionDB.created_at.desc()).all()
        
        if not sessions:
            print("\n📭 No sessions found in database yet.")
            print("\n💡 Tip: Generate a DIY guide via the UI to create a session!")
        else:
            print(f"\n✅ Found {len(sessions)} session(s):\n")
            
            for i, session in enumerate(sessions, 1):
                print(f"{i}. Session ID: {session.session_id}")
                print(f"   Project: {session.project_name}")
                print(f"   Type: {session.project_type}")
                print(f"   Created: {session.created_at}")
                print(f"   Updated: {session.updated_at}")
                print(f"   Messages: {len(session.messages or [])}")
                print(f"   Has Guide: {'Yes' if session.guide_data else 'No'}")
                print(f"   Has Dimensions: {'Yes' if session.dimensions else 'No'}")
                print(f"   Reference Images: {len(session.reference_images or [])}")
                print()
        
        print("=" * 70)
        
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()


if __name__ == "__main__":
    main()

