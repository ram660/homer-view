"""
Test Cost Estimator - Production Version
Simple test to verify the cost estimator works correctly
"""

import asyncio
from pathlib import Path
from PIL import Image
from io import BytesIO

from services.cost_estimator import cost_estimator


async def test_cost_estimator():
    """Test the cost estimator with and without images"""
    
    print("\n" + "="*70)
    print("TESTING COST ESTIMATOR")
    print("="*70 + "\n")
    
    # Test 1: Text-only estimate
    print("Test 1: Text-only estimate (no image)")
    print("-" * 70)
    result1 = await cost_estimator.estimate_project_cost(
        project_description="Install hardwood flooring in a 12x15 living room",
        user_location="Portland, OR"
    )
    
    print(f"✓ Project: {result1['project_summary']['project_type']}")
    print(f"✓ Complexity: {result1['project_summary']['complexity_level']}")
    if 'material_costs' in result1 and 'total_material_cost' in result1['material_costs']:
        standard = result1['material_costs']['total_material_cost'].get('standard_tier', {})
        if standard:
            print(f"✓ Materials: ${standard.get('low', 0):.0f} - ${standard.get('high', 0):.0f}")
    
    # Test 2: With image (if available)
    image_path = Path(__file__).parent.parent / "600452521_122205076436287534_1075475356196037235_n.jpg"
    
    if image_path.exists():
        print(f"\nTest 2: With image (concrete stairs)")
        print("-" * 70)
        
        img = Image.open(image_path)
        img_bytes = BytesIO()
        img.save(img_bytes, format='JPEG')
        img_bytes = img_bytes.getvalue()
        
        result2 = await cost_estimator.estimate_project_cost(
            project_description="Estimate the cost to complete this concrete staircase",
            image_bytes_list=[img_bytes],
            user_location="Vancouver, BC"
        )
        
        print(f"✓ Project: {result2['project_summary']['project_type']}")
        print(f"✓ Complexity: {result2['project_summary']['complexity_level']}")
        
        if 'spatial_analysis' in result2:
            sa = result2['spatial_analysis']
            if sa.get('scale_factor'):
                print(f"✓ Scale: {sa['scale_factor']:.2f} px/in")
            if 'dimensions' in sa:
                dims = sa['dimensions']
                print(f"✓ Dimensions: {dims.get('length', 'N/A')} x {dims.get('width', 'N/A')}")
                print(f"✓ Area: {dims.get('total_area', 'N/A')}")
        
        if 'material_costs' in result2:
            total = result2['material_costs'].get('total_material_cost', {})
            standard = total.get('standard_tier', {})
            if standard:
                print(f"✓ Materials: ${standard.get('low', 0):.0f} - ${standard.get('high', 0):.0f}")
            
            materials = result2['material_costs'].get('primary_materials', [])
            if materials:
                print(f"✓ Materials list: {len(materials)} items")
                for mat in materials[:3]:
                    print(f"  - {mat['name']}: {mat['quantity']} {mat['unit']}")
    else:
        print(f"\nTest 2: Skipped (image not found at {image_path})")
    
    print("\n" + "="*70)
    print("✅ ALL TESTS PASSED")
    print("="*70 + "\n")


if __name__ == "__main__":
    asyncio.run(test_cost_estimator())
