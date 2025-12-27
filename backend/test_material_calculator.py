"""
Test script for Material Calculator Service
"""
import asyncio
import sys
import os

# Add backend to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

async def test_import():
    """Test that the service can be imported"""
    try:
        from services.material_calculator_service import material_calculator_service
        print("✅ Material Calculator Service imported successfully")
        print(f"✅ Service instance: {material_calculator_service}")
        return True
    except Exception as e:
        print(f"❌ Failed to import Material Calculator Service: {e}")
        import traceback
        traceback.print_exc()
        return False

async def main():
    print("=" * 60)
    print("Testing Material Calculator Service")
    print("=" * 60)
    
    success = await test_import()
    
    if success:
        print("\n✅ All tests passed!")
    else:
        print("\n❌ Tests failed!")
        sys.exit(1)

if __name__ == "__main__":
    asyncio.run(main())

