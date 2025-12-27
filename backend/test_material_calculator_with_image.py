"""
Test Material Calculator Service with Real Image
"""
import asyncio
import sys
import os
import json
from pathlib import Path

# Add backend to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from services.material_calculator_service import material_calculator_service


async def test_material_calculator_with_image(image_path: str, project_description: str, room_name: str = None):
    """
    Test material calculator with a real image file.
    
    Args:
        image_path: Path to the image file
        project_description: What the user wants to do (e.g., "paint walls and ceiling")
        room_name: Optional room name
    """
    print("=" * 80)
    print("MATERIAL CALCULATOR TEST - REAL IMAGE ANALYSIS")
    print("=" * 80)
    
    # Load image
    print(f"\n📸 Loading image: {image_path}")
    try:
        with open(image_path, 'rb') as f:
            image_bytes = f.read()
        print(f"✅ Image loaded: {len(image_bytes):,} bytes")
    except Exception as e:
        print(f"❌ Failed to load image: {e}")
        return
    
    # Test parameters
    print(f"\n📋 Test Parameters:")
    print(f"   Project: {project_description}")
    print(f"   Room: {room_name or 'Not specified'}")
    print(f"   Images: 1")
    
    # Run material calculator
    print(f"\n🧮 Running Material Calculator...")
    print("-" * 80)
    
    try:
        result = await material_calculator_service.calculate_materials(
            image_bytes_list=[image_bytes],
            project_description=project_description,
            room_name=room_name,
            include_visuals=True
        )
        
        print("\n✅ CALCULATION COMPLETE!")
        print("=" * 80)
        
        # Display Room Analysis
        if 'room_analysis' in result:
            print("\n🏠 ROOM ANALYSIS")
            print("-" * 80)
            room_analysis = result['room_analysis']
            
            if 'dimensions' in room_analysis:
                dims = room_analysis['dimensions']
                print(f"\n📏 Dimensions:")
                for key, value in dims.items():
                    if isinstance(value, (int, float)):
                        print(f"   {key}: {value:.2f}")
                    else:
                        print(f"   {key}: {value}")
            
            if 'surfaces' in room_analysis:
                print(f"\n🎨 Surfaces Detected:")
                for surface in room_analysis['surfaces']:
                    print(f"   • {surface}")
            
            if 'materials_detected' in room_analysis:
                print(f"\n🔍 Materials Detected:")
                for material in room_analysis['materials_detected']:
                    print(f"   • {material}")
        
        # Display Material Calculations
        if 'material_calculations' in result:
            print("\n\n📊 MATERIAL CALCULATIONS")
            print("-" * 80)
            materials = result['material_calculations']
            
            if 'materials' in materials:
                for idx, material in enumerate(materials['materials'], 1):
                    print(f"\n{idx}. {material.get('material_name', 'Unknown Material')}")
                    print(f"   Surfaces: {', '.join(material.get('surfaces', []))}")
                    if 'total_area_sqft' in material:
                        print(f"   Total Area: {material['total_area_sqft']:.2f} sq ft")
                    if 'quantity_needed' in material:
                        print(f"   Quantity Needed: {material['quantity_needed']:.2f} {material.get('unit', 'units')}")
                    if 'quantity_recommended' in material:
                        print(f"   Recommended (with waste): {material['quantity_recommended']} {material.get('unit', 'units')}")
                    if 'waste_factor' in material:
                        print(f"   Waste Factor: {material['waste_factor']:.1%}")
                    if 'notes' in material:
                        print(f"   Notes: {material['notes']}")
        
        # Display Shopping List
        if 'shopping_list' in result:
            print("\n\n🛒 SHOPPING LIST")
            print("-" * 80)
            shopping = result['shopping_list']
            
            if 'items' in shopping:
                for idx, item in enumerate(shopping['items'], 1):
                    print(f"\n{idx}. {item.get('product_name', 'Unknown Product')}")
                    if 'quantity' in item:
                        print(f"   Quantity: {item['quantity']} {item.get('unit', 'units')}")
                    if 'estimated_price' in item:
                        print(f"   Est. Price: ${item['estimated_price']:.2f}")
                    if 'product_recommendations' in item:
                        print(f"   Recommendations: {item['product_recommendations']}")
        
        # Display Cost Estimate
        if 'cost_estimate' in result:
            print("\n\n💰 COST ESTIMATE")
            print("-" * 80)
            costs = result['cost_estimate']
            
            if 'total_materials_cost' in costs:
                print(f"   Materials: ${costs['total_materials_cost']:.2f}")
            if 'total_cost_range' in costs:
                range_val = costs['total_cost_range']
                print(f"   Total Range: ${range_val.get('min', 0):.2f} - ${range_val.get('max', 0):.2f}")
            if 'notes' in costs:
                print(f"   Notes: {costs['notes']}")
        
        # Display Visual Aids Info
        if 'visual_aids' in result:
            print("\n\n🎨 VISUAL AIDS GENERATED")
            print("-" * 80)
            visuals = result['visual_aids']

            # Visual aids is a dict with keys like 'measurement_diagram', 'shopping_list_infographic', etc.
            if isinstance(visuals, dict):
                for idx, (visual_type, visual_data) in enumerate(visuals.items(), 1):
                    print(f"\n{idx}. {visual_type.replace('_', ' ').title()}")
                    if isinstance(visual_data, str):
                        # It's a base64 data URL
                        preview = visual_data[:80] + "..." if len(visual_data) > 80 else visual_data
                        print(f"   Data: {preview}")
                        print(f"   Size: {len(visual_data):,} characters")
                    elif isinstance(visual_data, dict):
                        print(f"   Type: {visual_data.get('type', 'Unknown')}")
                        print(f"   Description: {visual_data.get('description', 'N/A')}")
                    else:
                        print(f"   Data: {visual_data}")
            else:
                print(f"   Unexpected format: {type(visuals)}")
        
        # Save full result to JSON for detailed inspection
        output_file = "test_material_calculator_output.json"
        with open(output_file, 'w') as f:
            json.dump(result, f, indent=2)
        print(f"\n\n💾 Full results saved to: {output_file}")
        
        print("\n" + "=" * 80)
        print("✅ TEST COMPLETED SUCCESSFULLY")
        print("=" * 80)
        
    except Exception as e:
        print(f"\n❌ CALCULATION FAILED: {e}")
        import traceback
        traceback.print_exc()


async def main():
    """Main test runner"""
    # Default image path (can be overridden via command line)
    default_image = r"C:\Users\ramma\Downloads\home-owner\600452521_122205076436287534_1075475356196037235_n.jpg"
    
    # Get parameters from command line or use defaults
    if len(sys.argv) > 1:
        image_path = sys.argv[1]
    else:
        image_path = default_image
    
    if len(sys.argv) > 2:
        project_description = sys.argv[2]
    else:
        project_description = "build exterior stairs with concrete foundation and wooden steps"

    if len(sys.argv) > 3:
        room_name = sys.argv[3]
    else:
        room_name = "Exterior Staircase Construction"
    
    # Run test
    await test_material_calculator_with_image(image_path, project_description, room_name)


if __name__ == "__main__":
    asyncio.run(main())

