"""
Debug test for material calculator - shows full AI responses
"""
import asyncio
import sys
from pathlib import Path
from PIL import Image
from io import BytesIO
import logging

# Setup detailed logging
logging.basicConfig(
    level=logging.DEBUG,
    format='%(levelname)s - %(name)s - %(message)s'
)

from services.material_calculator_service import MaterialCalculatorService

async def test_debug():
    """Test with full debug output"""
    
    # Load image
    image_path = r"C:\Users\ramma\Downloads\home-owner\600452521_122205076436287534_1075475356196037235_n.jpg"
    
    print("=" * 80)
    print("MATERIAL CALCULATOR DEBUG TEST")
    print("=" * 80)
    print(f"\n📸 Loading image: {image_path}")
    
    with open(image_path, 'rb') as f:
        image_bytes = f.read()
    
    print(f"✅ Image loaded: {len(image_bytes):,} bytes\n")
    
    # Initialize service
    service = MaterialCalculatorService()
    
    # Test parameters
    project_description = "build exterior stairs with concrete foundation and wooden steps"
    room_name = "Exterior Staircase Construction"
    
    print(f"📋 Test Parameters:")
    print(f"   Project: {project_description}")
    print(f"   Room: {room_name}")
    print(f"   Images: 1\n")
    
    print("🧮 Running Material Calculator with DEBUG logging...\n")
    print("=" * 80)
    
    # Run calculation
    result = await service.calculate_materials(
        image_bytes_list=[image_bytes],
        project_description=project_description,
        room_name=room_name,
        include_visuals=False  # Skip visuals for faster debugging
    )
    
    print("\n" + "=" * 80)
    print("✅ CALCULATION COMPLETE!")
    print("=" * 80)
    
    # Show results
    print("\n🏠 ROOM ANALYSIS")
    print("-" * 80)
    room_analysis = result.get("room_analysis", {})
    if room_analysis:
        dims = room_analysis.get("room_dimensions", {})
        print(f"Dimensions: {dims.get('length_ft')}×{dims.get('width_ft')}×{dims.get('height_ft')} ft")
        print(f"Confidence: {room_analysis.get('confidence_score', 0)}")
        print(f"Notes: {room_analysis.get('notes', 'N/A')}")
    
    print("\n📊 MATERIAL CALCULATIONS")
    print("-" * 80)
    materials = result.get("material_calculations", {}).get("materials", [])
    if materials:
        for idx, mat in enumerate(materials, 1):
            print(f"\n{idx}. {mat.get('material_name', 'Unknown')}")
            print(f"   Quantity: {mat.get('quantity_recommended', 0)} {mat.get('unit', 'units')}")
            print(f"   Notes: {mat.get('notes', 'N/A')}")
    else:
        print("⚠️ No materials calculated!")
    
    print("\n🛒 SHOPPING LIST")
    print("-" * 80)
    shopping_list = result.get("shopping_list", [])
    if shopping_list:
        for idx, item in enumerate(shopping_list, 1):
            print(f"{idx}. {item.get('item', 'Unknown')} - {item.get('quantity', 0)} {item.get('unit', 'units')}")
    else:
        print("⚠️ No shopping list items!")
    
    print("\n💰 COST ESTIMATE")
    print("-" * 80)
    cost = result.get("cost_estimate", {})
    total_range = cost.get("total_cost_range", {})
    print(f"Total Range: ${total_range.get('min', 0):.2f} - ${total_range.get('max', 0):.2f}")
    
    # Show warnings
    warnings = result.get("warnings")
    if warnings:
        print("\n⚠️ WARNINGS:")
        print("-" * 80)
        for warning in warnings:
            print(f"  • {warning}")

if __name__ == "__main__":
    asyncio.run(test_debug())

