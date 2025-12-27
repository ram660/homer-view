"""
Test script for MaterialIntelligenceEngine service.

Tests smart material strategy generation.
"""

import asyncio
from services.material_intelligence_engine import MaterialIntelligenceEngine


# Sample room analysis with detected materials
SAMPLE_ROOM_ANALYSIS = {
    "room_type": "kitchen",
    "condition_assessment": {
        "overall_condition": "fair"
    },
    "materials": [
        {
            "surface": "cabinets",
            "material": "oak veneer particleboard",
            "color": "honey oak",
            "finish": "satin",
            "condition": "fair"
        },
        {
            "surface": "countertops",
            "material": "laminate",
            "color": "beige speckled",
            "finish": "glossy",
            "condition": "poor"
        },
        {
            "surface": "flooring",
            "material": "linoleum",
            "color": "tan",
            "finish": "matte",
            "condition": "fair"
        },
        {
            "surface": "backsplash",
            "material": "ceramic tile",
            "color": "white",
            "finish": "glossy",
            "condition": "good"
        },
        {
            "surface": "walls",
            "material": "painted drywall",
            "color": "off-white",
            "finish": "eggshell",
            "condition": "good"
        }
    ],
    "hazards": [
        {
            "type": "water damage",
            "location": "under sink",
            "severity": "MODERATE"
        }
    ]
}

# Sample tutorial materials
SAMPLE_VIDEO_MATERIALS = [
    {
        "name": "White paint (semi-gloss)",
        "quantity": "2 gallons"
    },
    {
        "name": "Quartz countertop",
        "quantity": "12 linear feet"
    },
    {
        "name": "Subway tile (backsplash)",
        "quantity": "30 sq ft"
    },
    {
        "name": "Cabinet hardware (brushed nickel)",
        "quantity": "16 pieces"
    }
]


def test_material_strategy():
    """Test material strategy generation."""
    print("=" * 70)
    print("Testing MaterialIntelligenceEngine")
    print("=" * 70)
    
    engine = MaterialIntelligenceEngine()
    
    # Test case 1: Paint cabinets, replace countertop
    user_goals = "paint kitchen cabinets white and install new countertop"
    
    print(f"\n📝 User's Goal: {user_goals}")
    print(f"🏠 Room Condition: {SAMPLE_ROOM_ANALYSIS['condition_assessment']['overall_condition']}")
    print(f"🔍 Detected Materials: {len(SAMPLE_ROOM_ANALYSIS['materials'])}")
    print(f"📋 Tutorial Materials: {len(SAMPLE_VIDEO_MATERIALS)}")
    
    print("\n🧠 Generating material strategy...\n")
    
    plan = engine.generate_material_strategy(
        room_analysis=SAMPLE_ROOM_ANALYSIS,
        video_materials=SAMPLE_VIDEO_MATERIALS,
        user_goals=user_goals
    )
    
    # Display results
    print("=" * 70)
    print("MATERIAL STRATEGY")
    print("=" * 70)
    
    # Reuse items
    if plan.reuse_items:
        print(f"\n♻️  REUSE ({len(plan.reuse_items)} items)")
        print("-" * 70)
        for item in plan.reuse_items:
            print(f"\n📦 {item['surface'].title()}: {item['material']}")
            print(f"   Action: {item.get('action', 'Keep')}")
            print(f"   Reason: {item.get('reason', 'N/A')}")
            
            if 'savings' in item:
                print(f"   💰 Savings: ${item['savings']:.0f}")
            
            if 'estimated_cost' in item:
                print(f"   💵 Cost: ${item['estimated_cost']:.0f}")
            
            if item.get('alternatives'):
                print(f"   Alternatives: {', '.join(item['alternatives'])}")
    
    # Remove items
    if plan.remove_items:
        print(f"\n\n🗑️  REMOVE ({len(plan.remove_items)} items)")
        print("-" * 70)
        for item in plan.remove_items:
            print(f"\n❌ {item['surface'].title()}: {item['material']}")
            print(f"   Reason: {item['reason']}")
            print(f"   Disposal: ${item.get('disposal_cost', 0):.0f}")
    
    # Buy items
    if plan.buy_items:
        print(f"\n\n🛒 BUY ({len(plan.buy_items)} items)")
        print("-" * 70)
        for item in plan.buy_items:
            print(f"\n🆕 {item['name']}")
            print(f"   Quantity: {item['quantity']}")
            print(f"   Estimated Cost: ${item['estimated_cost']:.0f}")
            print(f"   Reason: {item['reason']}")
            
            if item.get('alternatives'):
                print(f"   💡 Alternatives:")
                for alt in item['alternatives']:
                    print(f"      • {alt}")
            
            if item.get('where_to_buy'):
                print(f"   🏪 Where to buy: {', '.join(item['where_to_buy'])}")
    
    # Summary
    print("\n\n" + "=" * 70)
    print("FINANCIAL SUMMARY")
    print("=" * 70)
    print(f"\n💰 Total Savings (from reuse): ${plan.total_savings:.0f}")
    print(f"💵 Total New Costs: ${plan.total_new_cost:.0f}")
    print(f"📊 Net Cost: ${plan.total_new_cost - plan.total_savings:.0f}")
    
    # Sustainability
    print("\n" + "=" * 70)
    print("SUSTAINABILITY")
    print("=" * 70)
    print(f"\n♻️  Sustainability Score: {plan.sustainability_score}/100")
    
    # Show bar
    filled = '█' * (plan.sustainability_score // 5)
    empty = '░' * (20 - (plan.sustainability_score // 5))
    print(f"   [{filled}{empty}] {plan.sustainability_score}%")
    
    if plan.sustainability_score >= 70:
        print("   🌟 Excellent! Low environmental impact")
    elif plan.sustainability_score >= 50:
        print("   ✓ Good balance of reuse and new materials")
    else:
        print("   ⚠️  Consider reusing more materials")
    
    # Recommendations
    if plan.recommendations:
        print("\n" + "=" * 70)
        print("RECOMMENDATIONS")
        print("=" * 70)
        for rec in plan.recommendations:
            print(f"\n   {rec}")
    
    print("\n" + "=" * 70)


def test_different_scenarios():
    """Test various renovation scenarios."""
    print("\n\n" + "=" * 70)
    print("Testing Different Scenarios")
    print("=" * 70)
    
    engine = MaterialIntelligenceEngine()
    
    scenarios = [
        {
            "name": "Budget Refresh",
            "goals": "paint walls and cabinets",
            "materials": [
                {"name": "Paint - walls", "quantity": "3 gallons"},
                {"name": "Paint - cabinets", "quantity": "2 gallons"}
            ]
        },
        {
            "name": "Full Renovation",
            "goals": "gut kitchen and replace everything",
            "materials": [
                {"name": "Hardwood flooring", "quantity": "150 sq ft"},
                {"name": "Custom cabinets", "quantity": "20 linear feet"},
                {"name": "Granite countertop", "quantity": "25 sq ft"}
            ]
        },
        {
            "name": "Flooring Only",
            "goals": "replace kitchen floor",
            "materials": [
                {"name": "Luxury vinyl plank", "quantity": "120 sq ft"}
            ]
        }
    ]
    
    for scenario in scenarios:
        print(f"\n\n📋 Scenario: {scenario['name']}")
        print("-" * 70)
        
        plan = engine.generate_material_strategy(
            room_analysis=SAMPLE_ROOM_ANALYSIS,
            video_materials=scenario['materials'],
            user_goals=scenario['goals']
        )
        
        print(f"♻️  Reuse: {len(plan.reuse_items)} items")
        print(f"🗑️  Remove: {len(plan.remove_items)} items")
        print(f"🛒 Buy: {len(plan.buy_items)} items")
        print(f"💰 Savings: ${plan.total_savings:.0f}")
        print(f"💵 New Cost: ${plan.total_new_cost:.0f}")
        print(f"♻️  Sustainability: {plan.sustainability_score}/100")
        
        if plan.recommendations:
            print(f"\n   Top Recommendation: {plan.recommendations[0]}")


def main():
    """Run all tests."""
    print("\n🧪 Material Intelligence Engine Test Suite\n")
    
    # Test 1: Full material strategy
    test_material_strategy()
    
    # Test 2: Different scenarios
    test_different_scenarios()
    
    print("\n\n" + "=" * 70)
    print("✅ Tests Complete")
    print("=" * 70)


if __name__ == "__main__":
    main()
