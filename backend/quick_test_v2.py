"""Test actual cost estimator V2 call to see response"""

import asyncio
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent))

from services.cost_estimator_service_v2 import cost_estimator_service_v2


async def quick_test():
    """Quick test with small example"""
    
    print("=" * 80)
    print("QUICK COST ESTIMATOR V2 TEST")
    print("=" * 80)
    
    result = await cost_estimator_service_v2.estimate_project_cost(
        project_description="Install hardwood flooring in a 12x15 living room",
        user_location="Portland, OR"
    )
    
    print("\nRESULT SUMMARY:")
    print(f"   Project Type: {result.get('project_summary', {}).get('project_type', 'N/A')}")
    print(f"   Complexity: {result.get('project_summary', {}).get('complexity_level', 'N/A')}")
    
    if result.get('spatial_analysis'):
        sa = result['spatial_analysis']
        print(f"\nSpatial Analysis:")
        print(f"   Reference: {sa.get('reference_anchor_used', 'N/A')}")
        print(f"   Scale Factor: {sa.get('scale_factor', 'N/A')}")
    
    if result.get('material_takeoff'):
        print(f"\nMaterials: {len(result['material_takeoff'])} items")
        for item in result['material_takeoff'][:3]:
            print(f"   - {item.get('item_name', 'N/A')}: {item.get('quantity_with_waste', 'N/A')}")
    
    if result.get('cost_estimates'):
        ce = result['cost_estimates']
        for tier in ['budget', 'mid_range', 'premium']:
            if tier in ce:
                print(f"\nCOST {tier.upper()}: {ce[tier].get('material_total', 'N/A')}")
    
    # Check if it's fallback schema
    is_fallback = (
        result.get('project_summary', {}).get('project_type') == 'unknown' and
        result.get('material_costs', {}).get('total_material_cost', {}).get('low', -1) == 0
    )
    
    if is_fallback:
        print("\nXX Got fallback schema - something went wrong!")
        print("\nFull result keys:", list(result.keys()))
    else:
        print("\nOK Got real data from Gemini!")
    
    # Save for inspection
    output_file = Path(__file__).parent / "quick_test_output.json"
    with open(output_file, "w") as f:
        json.dump(result, f, indent=2)
    print(f"\nSaved to: {output_file.name}")


if __name__ == "__main__":
    asyncio.run(quick_test())
