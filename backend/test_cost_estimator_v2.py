"""
Test script for Cost Estimator V2 (Research-Based)

Tests the new cost estimation system with real-world project images.
"""

import asyncio
import json
import base64
from pathlib import Path
import sys

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent))

from services.cost_estimator_service_v2 import cost_estimator_service_v2


async def test_cost_estimator_v2():
    """Test cost estimator V2 with exterior stairway project"""
    
    print("=" * 80)
    print("COST ESTIMATOR V2 TEST - Exterior Stairway Construction")
    print("=" * 80)
    
    # Load image
    image_path = Path(r"C:\Users\ramma\Downloads\home-owner\600452521_122205076436287534_1075475356196037235_n.jpg")
    
    if not image_path.exists():
        print(f"❌ Image not found: {image_path}")
        return
    
    print(f"📸 Loading image: {image_path.name}")
    with open(image_path, "rb") as f:
        image_bytes = f.read()
    
    print(f"✓ Image loaded: {len(image_bytes):,} bytes\n")
    
    # Test scenarios
    scenarios = [
        {
            "name": "Basic - No Location",
            "description": "Exterior stairway construction with wooden treads and deep excavation for retaining walls",
            "location": None,
            "scope": "Complete exterior stairway replacement with excavation, gravel base, lumber framing, and concrete pour"
        },
        {
            "name": "Regional Pricing - Vancouver BC",
            "description": "Exterior stairway construction with wooden treads and deep excavation for retaining walls",
            "location": "Vancouver, BC",
            "scope": "Complete exterior stairway replacement with excavation, gravel base, lumber framing, and concrete pour",
            "custom": "Need permit information and contractor recommendations for BC building codes"
        },
        {
            "name": "DIY Enthusiast",
            "description": "I want to rebuild my front stairs myself - they're doing excavation for drainage around the walkway",
            "location": None,
            "scope": "DIY weekend project, looking for material list and YouTube tutorials"
        },
        {
            "name": "Contractor Bid",
            "description": "Exterior stairway and walkway reconstruction with retaining wall prep - need detailed BOM for client bid",
            "location": "Portland, OR",
            "scope": "Full takeoff needed: excavation, drainage, gravel base, lumber, concrete, retaining wall materials"
        }
    ]
    
    for idx, scenario in enumerate(scenarios, 1):
        print("\n" + "=" * 80)
        print(f"SCENARIO {idx}: {scenario['name']}")
        print("=" * 80)
        print(f"Description: {scenario['description']}")
        print(f"Location: {scenario['location'] or 'Not specified'}")
        print(f"Scope: {scenario['scope']}")
        if scenario.get('custom'):
            print(f"Custom: {scenario['custom']}")
        print("\n🔄 Generating estimate...\n")
        
        # Call service
        result = await cost_estimator_service_v2.estimate_project_cost(
            project_description=scenario['description'],
            image_bytes_list=[image_bytes],
            project_scope=scenario['scope'],
            user_location=scenario['location'],
            custom_prompt=scenario.get('custom')
        )
        
        # Display key results
        print("\n📊 RESULTS:")
        print("-" * 80)
        
        # Project Summary
        if "project_summary" in result:
            ps = result["project_summary"]
            print(f"\n🏗️  PROJECT SUMMARY:")
            print(f"   Type: {ps.get('project_type', 'N/A')}")
            print(f"   Complexity: {ps.get('complexity_level', 'N/A')}")
            print(f"   Confidence: {ps.get('confidence_level', 'N/A')}")
            if ps.get('image_limitations'):
                print(f"   ⚠️  Limitations: {ps['image_limitations']}")
        
        # Spatial Analysis
        if "spatial_analysis" in result:
            sa = result["spatial_analysis"]
            print(f"\n📐 SPATIAL ANALYSIS:")
            print(f"   Reference: {sa.get('reference_anchor_used', 'N/A')}")
            print(f"   Scale Factor: {sa.get('scale_factor', 'N/A')}")
            dims = sa.get('dimensions', {})
            print(f"   Dimensions: {dims.get('length', '?')} × {dims.get('width', '?')}")
            print(f"   Total Area: {dims.get('total_area', 'N/A')}")
            if dims.get('calculation_notes'):
                print(f"   Notes: {dims['calculation_notes'][:100]}...")
        
        # Material Takeoff (first 5 items)
        if "material_takeoff" in result and result["material_takeoff"]:
            print(f"\n📦 MATERIAL TAKEOFF (showing first 5):")
            for item in result["material_takeoff"][:5]:
                print(f"   • {item.get('item_name', 'N/A')}")
                print(f"     Category: {item.get('item_category', 'N/A')}")
                print(f"     Quantity: {item.get('quantity_with_waste', 'N/A')} (waste: {item.get('waste_factor_applied', 'N/A')})")
                print(f"     Budget: ${item.get('budget_unit_cost', 0):.2f}/unit")
            if len(result["material_takeoff"]) > 5:
                print(f"   ... and {len(result['material_takeoff']) - 5} more items")
        
        # Cost Estimates
        if "cost_estimates" in result:
            ce = result["cost_estimates"]
            print(f"\n💰 COST ESTIMATES:")
            for tier in ["budget", "mid_range", "premium"]:
                if tier in ce:
                    tier_data = ce[tier]
                    print(f"   {tier.upper().replace('_', ' ')}: {tier_data.get('material_total', 'N/A')}")
                    if tier_data.get('price_per_unit'):
                        print(f"      ({tier_data['price_per_unit']})")
            if ce.get('cost_breakdown_notes'):
                print(f"   Notes: {ce['cost_breakdown_notes'][:100]}...")
        
        # Labor Costs
        if "labor_costs" in result:
            lc = result["labor_costs"]
            print(f"\n👷 LABOR ESTIMATES:")
            if "diy_option" in lc:
                diy = lc["diy_option"]
                print(f"   DIY: {diy.get('estimated_hours', 'N/A')} hours ({diy.get('skill_level_required', 'N/A')} skill)")
                print(f"        {diy.get('time_commitment', 'N/A')}")
            if "professional_option" in lc:
                pro = lc["professional_option"]
                print(f"   Pro: ${pro.get('estimated_cost_low', 0):.0f}-${pro.get('estimated_cost_high', 0):.0f}")
                print(f"        ({pro.get('contractor_type', 'N/A')})")
        
        # Total Project Cost
        if "total_project_cost" in result:
            tpc = result["total_project_cost"]
            print(f"\n💵 TOTAL PROJECT COST:")
            for scenario_type, cost_data in tpc.items():
                if isinstance(cost_data, dict) and "low" in cost_data:
                    print(f"   {scenario_type.upper().replace('_', ' ')}: "
                          f"${cost_data['low']:.0f}-${cost_data['high']:.0f} {cost_data.get('currency', 'USD')}")
        
        # Safety Observations
        if "safety_observations" in result:
            so = result["safety_observations"]
            if so.get("immediate_hazards"):
                print(f"\n⚠️  IMMEDIATE HAZARDS:")
                for hazard in so["immediate_hazards"]:
                    print(f"   🚨 {hazard}")
            if so.get("potential_issues"):
                print(f"\n⚡ POTENTIAL ISSUES:")
                for issue in so["potential_issues"][:3]:
                    print(f"   ⚠️  {issue}")
        
        # Product Sourcing
        if "product_sourcing" in result:
            ps = result["product_sourcing"]
            if ps.get("search_queries"):
                print(f"\n🔍 PRODUCT SEARCH QUERIES:")
                for query in ps["search_queries"][:3]:
                    print(f"   • {query}")
            if ps.get("suggested_retailers"):
                print(f"   Retailers: {ps['suggested_retailers']}")
        
        # Customer Segment Detection
        desc_lower = scenario['description'].lower()
        detected_segment = "Unknown"
        if any(kw in desc_lower for kw in ["i want to", "myself", "diy", "weekend"]):
            detected_segment = "DIY Enthusiast"
        elif any(kw in desc_lower for kw in ["bom", "takeoff", "client", "bid"]):
            detected_segment = "Contractor"
        else:
            detected_segment = "Homeowner"
        print(f"\n👤 DETECTED SEGMENT: {detected_segment}")
        
        # Save full JSON
        output_file = Path(__file__).parent / f"test_output_scenario_{idx}.json"
        with open(output_file, "w") as f:
            json.dump(result, f, indent=2)
        print(f"\n💾 Full output saved: {output_file.name}")
        
        print("\n" + "=" * 80)
        
        # Pause between scenarios
        if idx < len(scenarios):
            print("\n⏸️  Press Enter to continue to next scenario...")
            input()


async def main():
    """Main test function"""
    try:
        await test_cost_estimator_v2()
        print("\n✅ All tests completed successfully!")
    except Exception as e:
        print(f"\n❌ Test failed: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(main())
