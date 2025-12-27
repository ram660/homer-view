"""Test Vancouver BC default and DIY continuation with warnings"""

import asyncio
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent))

from services.cost_estimator_service_v2 import cost_estimator_service_v2


async def test_vancouver_defaults():
    """Test Vancouver BC defaults and DIY project handling"""
    
    print("=" * 80)
    print("VANCOUVER BC DEFAULT + DIY CONTINUATION TEST")
    print("=" * 80)
    
    # Load image if available
    image_path = Path(r"C:\Users\ramma\Downloads\home-owner\600452521_122205076436287534_1075475356196037235_n.jpg")
    image_bytes = None
    if image_path.exists():
        with open(image_path, "rb") as f:
            image_bytes = f.read()
        print(f"\nImage loaded: {len(image_bytes):,} bytes")
    
    # Test 1: No location specified (should default to Vancouver, BC)
    print("\n" + "=" * 80)
    print("TEST 1: No Location Specified (Should Default to Vancouver, BC)")
    print("=" * 80)
    
    result1 = await cost_estimator_service_v2.estimate_project_cost(
        project_description="Install hardwood flooring in a 12x15 living room",
        image_bytes_list=None,
        project_scope=None,
        user_location=None  # Explicitly None - should default
    )
    
    print(f"\nProject Type: {result1.get('project_summary', {}).get('project_type', 'N/A')}")
    print(f"Complexity: {result1.get('project_summary', {}).get('complexity_level', 'N/A')}")
    
    if result1.get('cost_estimates'):
        ce = result1['cost_estimates']
        if 'budget' in ce:
            print(f"Budget Estimate: {ce['budget'].get('material_total', 'N/A')}")
            print(f"Regional Multiplier: {ce['budget'].get('regional_multiplier_applied', 'N/A')}")
    
    # Test 2: DIY project that's too complex (should continue with warnings)
    print("\n" + "=" * 80)
    print("TEST 2: DIY Complex Project (Should Continue with Warnings)")
    print("=" * 80)
    
    result2 = await cost_estimator_service_v2.estimate_project_cost(
        project_description="I want to rebuild my exterior stairs myself with concrete and retaining walls",
        image_bytes_list=[image_bytes] if image_bytes else None,
        project_scope="DIY weekend project",
        user_location=None  # Should default to Vancouver, BC
    )
    
    print(f"\nProject Type: {result2.get('project_summary', {}).get('project_type', 'N/A')}")
    print(f"Complexity: {result2.get('project_summary', {}).get('complexity_level', 'N/A')}")
    print(f"Confidence: {result2.get('project_summary', {}).get('confidence_level', 'N/A')}")
    
    if result2.get('labor_costs'):
        lc = result2['labor_costs']
        if 'diy_option' in lc:
            diy = lc['diy_option']
            print(f"\nDIY Hours: {diy.get('estimated_hours', 'N/A')}")
            print(f"Skill Required: {diy.get('skill_level_required', 'N/A')}")
            print(f"Difficulty: {diy.get('difficulty_rating', 'N/A')}")
            if diy.get('learning_curve'):
                print(f"Warning: {diy['learning_curve'][:150]}...")
    
    if result2.get('cost_estimates'):
        ce = result2['cost_estimates']
        print(f"\nMaterial Costs:")
        for tier in ['budget', 'mid_range', 'premium']:
            if tier in ce:
                print(f"  {tier.upper()}: {ce[tier].get('material_total', 'N/A')}")
                if ce[tier].get('regional_multiplier_applied'):
                    print(f"    Multiplier: {ce[tier]['regional_multiplier_applied']}")
    
    if result2.get('safety_observations'):
        so = result2['safety_observations']
        if so.get('immediate_hazards'):
            print(f"\nCRITICAL HAZARDS ({len(so['immediate_hazards'])}):")
            for hazard in so['immediate_hazards'][:2]:
                print(f"  - {hazard[:100]}...")
    
    # Check if we got real data (not fallback)
    is_fallback = (
        result2.get('project_summary', {}).get('project_type') == 'unknown' or
        result2.get('cost_estimates', {}).get('budget', {}).get('material_total') is None
    )
    
    if is_fallback:
        print("\n!! WARNING: Got fallback schema - DIY continuation may have failed")
    else:
        print("\nSUCCESS: Got complete estimate with DIY warnings!")
    
    # Save results
    for idx, result in enumerate([result1, result2], 1):
        output_file = Path(__file__).parent / f"test_vancouver_output_{idx}.json"
        with open(output_file, "w") as f:
            json.dump(result, f, indent=2)
        print(f"\nSaved: {output_file.name}")
    
    print("\n" + "=" * 80)
    print("TESTS COMPLETED")
    print("=" * 80)


if __name__ == "__main__":
    asyncio.run(test_vancouver_defaults())
