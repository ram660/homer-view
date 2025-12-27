"""
Test Code Execution with Google Gemini API

Tests the Design Studio Agent's code execution capabilities for accurate
material quantity calculations.

Run with:
    cd backend
    python tests/test_code_execution_google_api.py
"""

import asyncio
import logging
import sys
import os

# Add backend to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from google import genai
from config import settings
from adk_agents.design_studio_agent import DesignStudioAgent
from models.project_state import ProjectState, ProjectPhase, RoomDimensions

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


async def test_flooring_calculation():
    """Test flooring calculation with code execution."""
    print("\n" + "="*80)
    print("TEST 1: Flooring Calculation with Code Execution")
    print("="*80)
    
    # Initialize client
    client = genai.Client(api_key=settings.gemini_api_key)
    
    # Initialize agent with code execution enabled
    agent = DesignStudioAgent(
        gemini_client=client,
        image_gen_service=None,
        enable_code_exec=True
    )
    
    # Test flooring calculation
    room_length = 15.0  # feet
    room_width = 12.0   # feet
    
    print(f"\n📐 Calculating flooring for room: {room_length}ft × {room_width}ft")
    
    result = await agent._calculate_flooring_with_code(room_length, room_width)
    
    print(f"\n✅ Flooring Calculation Results:")
    print(f"   Total Square Feet: {result['total_sqft']:.2f} sqft")
    print(f"   Calculation Method: {result['calculation_method']}")
    print(f"   Accuracy: {result['accuracy']}")
    
    if result['code']:
        print(f"\n💻 Code Executed:")
        print("   " + "\n   ".join(result['code'].split('\n')))
    
    if result['result']:
        print(f"\n📊 Code Result: {result['result']}")
    
    # Verify result is reasonable
    expected_min = room_length * room_width  # Base area
    expected_max = expected_min * 1.2  # With waste factor
    
    assert expected_min <= result['total_sqft'] <= expected_max, \
        f"Flooring calculation out of expected range: {result['total_sqft']}"
    
    print(f"\n✅ Test passed! Flooring quantity is within expected range.")
    
    return result


async def test_paint_calculation():
    """Test paint calculation with code execution."""
    print("\n" + "="*80)
    print("TEST 2: Paint Calculation with Code Execution")
    print("="*80)
    
    # Initialize client
    client = genai.Client(api_key=settings.gemini_api_key)
    
    # Initialize agent with code execution enabled
    agent = DesignStudioAgent(
        gemini_client=client,
        image_gen_service=None,
        enable_code_exec=True
    )
    
    # Test paint calculation
    room_length = 15.0  # feet
    room_width = 12.0   # feet
    ceiling_height = 8.0  # feet
    
    print(f"\n🎨 Calculating paint for room: {room_length}ft × {room_width}ft × {ceiling_height}ft")
    
    result = await agent._calculate_paint_with_code(room_length, room_width, ceiling_height)
    
    print(f"\n✅ Paint Calculation Results:")
    print(f"   Gallons Needed: {result['gallons_needed']:.2f} gallons")
    print(f"   Calculation Method: {result['calculation_method']}")
    print(f"   Accuracy: {result['accuracy']}")
    
    if result['code']:
        print(f"\n💻 Code Executed:")
        print("   " + "\n   ".join(result['code'].split('\n')))
    
    if result['result']:
        print(f"\n📊 Code Result: {result['result']}")
    
    # Verify result is reasonable (rough estimate: wall area / 400 sqft per gallon)
    wall_area = (room_length + room_width) * 2 * ceiling_height
    expected_min = (wall_area * 2) / 500  # Conservative estimate
    expected_max = (wall_area * 2) / 300  # Liberal estimate
    
    assert expected_min <= result['gallons_needed'] <= expected_max, \
        f"Paint calculation out of expected range: {result['gallons_needed']}"
    
    print(f"\n✅ Test passed! Paint quantity is within expected range.")
    
    return result


async def main():
    """Run all code execution tests."""
    print("\n" + "="*80)
    print("🧪 TESTING CODE EXECUTION WITH GOOGLE GEMINI API")
    print("="*80)
    
    try:
        # Test 1: Flooring calculation
        flooring_result = await test_flooring_calculation()
        
        # Test 2: Paint calculation
        paint_result = await test_paint_calculation()
        
        # Summary
        print("\n" + "="*80)
        print("📊 TEST SUMMARY")
        print("="*80)
        print(f"\n✅ All tests passed!")
        print(f"\nFlooring: {flooring_result['total_sqft']:.2f} sqft ({flooring_result['calculation_method']})")
        print(f"Paint: {paint_result['gallons_needed']:.2f} gallons ({paint_result['calculation_method']})")
        
    except Exception as e:
        print(f"\n❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())

