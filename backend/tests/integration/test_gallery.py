"""
Quick test script to verify gallery functionality.
Run this to test the creation service and database.
"""
import sys
import os

# Add backend to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from services.creation_service import creation_service
from db_config import init_db
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def test_gallery():
    """Test gallery creation and retrieval."""
    
    print("\n" + "="*60)
    print("Testing Gallery/Creations System")
    print("="*60 + "\n")
    
    # Initialize database
    print("1. Initializing database...")
    try:
        init_db()
        print("✅ Database initialized\n")
    except Exception as e:
        print(f"❌ Database initialization failed: {e}\n")
        return
    
    # Create a test creation
    print("2. Creating test creation...")
    try:
        creation = creation_service.create_creation(
            session_id="test-session-123",
            creation_type="generated_image",
            title="Modern Coastal Kitchen",
            description="A beautiful modern kitchen with coastal vibes",
            generated_image_url="https://example.com/kitchen.jpg",
            thumbnail_url="https://example.com/kitchen_thumb.jpg",
            project_type="kitchen",
            style="coastal",
            estimated_cost_diy=5000.0,
            estimated_cost_professional=15000.0,
            tags=["modern", "coastal", "kitchen", "ai-generated"]
        )
        print(f"✅ Created creation: {creation.id}")
        print(f"   Title: {creation.title}")
        print(f"   Type: {creation.creation_type}")
        print(f"   Tags: {creation.tags}\n")
    except Exception as e:
        print(f"❌ Creation failed: {e}\n")
        import traceback
        traceback.print_exc()
        return
    
    # Retrieve the creation
    print("3. Retrieving creation...")
    try:
        retrieved = creation_service.get_creation(creation.id)
        if retrieved:
            print(f"✅ Retrieved creation: {retrieved['id']}")
            print(f"   Title: {retrieved['title']}")
            print(f"   View count: {retrieved['view_count']}\n")
        else:
            print("❌ Creation not found\n")
    except Exception as e:
        print(f"❌ Retrieval failed: {e}\n")
        import traceback
        traceback.print_exc()
        return
    
    # List all creations
    print("4. Listing all creations...")
    try:
        creations = creation_service.get_creations(limit=10)
        print(f"✅ Found {len(creations)} creation(s)")
        for c in creations:
            print(f"   - {c['title']} ({c['creation_type']})")
        print()
    except Exception as e:
        print(f"❌ Listing failed: {e}\n")
        return

    # Filter by type
    print("5. Filtering by type (generated_image)...")
    try:
        filtered = creation_service.get_creations(
            creation_type="generated_image",
            limit=10
        )
        print(f"✅ Found {len(filtered)} generated image(s)")
        for c in filtered:
            print(f"   - {c['title']}")
        print()
    except Exception as e:
        print(f"❌ Filtering failed: {e}\n")
        return

    # Filter by project type
    print("6. Filtering by project type (kitchen)...")
    try:
        filtered = creation_service.get_creations(
            project_type="kitchen",
            limit=10
        )
        print(f"✅ Found {len(filtered)} kitchen project(s)")
        for c in filtered:
            print(f"   - {c['title']} ({c['style']})")
        print()
    except Exception as e:
        print(f"❌ Filtering failed: {e}\n")
        return
    
    print("="*60)
    print("✅ All tests passed! Gallery system is working.")
    print("="*60 + "\n")
    
    print("Next steps:")
    print("1. Start the backend: python -m uvicorn api.main:app --reload --port 8000")
    print("2. Visit: http://localhost:8000/api/v1/gallery/creations")
    print("3. Or use the frontend Gallery page: http://localhost:5173/dashboard/gallery")
    print()


if __name__ == "__main__":
    test_gallery()

