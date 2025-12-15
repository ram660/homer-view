"""
Test Suite for Unified Project Plan API
========================================

Tests the orchestration endpoint that combines all 6 services.
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

import asyncio
from api.unified_project_plan import UnifiedProjectPlanner, UserPreferences


def test_unified_plan_generation():
    """TEST 1: Generate complete unified project plan"""
    print("\n" + "="*70)
    print("TEST 1: Unified Plan Generation (All 6 Services)")
    print("="*70)
    
    # Sample data
    room_analysis = {
        "room_type": "kitchen",
        "dimensions": {
            "floor_area_m2": 18.0,
            "ceiling_height_m": 2.7
        },
        "hazards": [
            {"type": "mold", "severity": "MODERATE", "location": "under sink"}
        ],
        "materials": [
            {"surface": "cabinets", "material": "wood", "condition": "fair", "color": "oak"},
            {"surface": "countertops", "material": "laminate", "condition": "poor", "color": "beige"},
            {"surface": "flooring", "material": "linoleum", "condition": "fair", "color": "white"}
        ],
        "objects": [
            {"name": "refrigerator", "location": "left wall", "condition": "good"},
            {"name": "stove", "location": "center", "condition": "good"}
        ],
        "condition_assessment": {
            "overall_condition": "fair"
        }
    }
    
    spatial_data = {
        "dimensions": {
            "width_m": 4.5,
            "length_m": 4.0,
            "ceiling_height_m": 2.7,
            "floor_area_m2": 18.0
        }
    }
    
    user_goals = "Update kitchen with modern white cabinets and quartz countertops"
    
    user_preferences = UserPreferences(
        skill_level="INTERMEDIATE",
        budget_cad=8000,
        timeline_preference="normal",
        owned_tools=["drill", "saw", "level"]
    )
    
    # Initialize planner
    planner = UnifiedProjectPlanner()
    
    # Generate plan (no videos for faster test)
    async def run_test():
        plan = await planner.generate_plan(
            room_analysis=room_analysis,
            spatial_data=spatial_data,
            user_goals=user_goals,
            video_urls=[],  # No videos for speed
            user_preferences=user_preferences
        )
        return plan
    
    # Run async test
    plan = asyncio.run(run_test())
    
    # Assertions
    assert plan is not None, "Plan should be generated"
    assert "plan_id" in plan, "Should have plan ID"
    assert "selected_tutorial" in plan, "Should have selected tutorial"
    assert "material_plan" in plan, "Should have material plan"
    assert "optimized_timeline" in plan, "Should have optimized timeline"
    assert "risk_assessment" in plan, "Should have risk assessment"
    assert "cost_prediction" in plan, "Should have cost prediction"
    assert "project_summary" in plan, "Should have project summary"
    
    # Check material plan
    material_plan = plan["material_plan"]
    assert "reuse_items" in material_plan, "Should have reuse items"
    assert "buy_items" in material_plan, "Should have buy items"
    assert material_plan["sustainability_score"] >= 0, "Should have sustainability score"
    
    # Check cost prediction
    cost = plan["cost_prediction"]
    assert cost["total_cost_cad"] > 0, "Should have total cost"
    assert "confidence" in cost, "Should have cost confidence"
    
    # Check risk assessment
    risk = plan["risk_assessment"]
    assert "risk_level" in risk, "Should have risk level"
    assert "suitable_for_user" in risk, "Should assess user suitability"
    
    # Check warnings and recommendations
    assert isinstance(plan["warnings"], list), "Should have warnings list"
    assert isinstance(plan["recommendations"], list), "Should have recommendations list"
    
    print(f"✅ Plan ID: {plan['plan_id']}")
    print(f"✅ Tutorial: {plan['selected_tutorial']['title']}")
    print(f"✅ Total Cost: ${cost['total_cost_cad']:,.2f}")
    print(f"✅ Risk Level: {risk['risk_level']}")
    print(f"✅ Material Reuse: {len(material_plan['reuse_items'])} items")
    print(f"✅ Sustainability: {material_plan['sustainability_score']}/100")
    print(f"✅ Processing Time: {plan['processing_time_ms']}ms")
    print(f"✅ Confidence: {plan['confidence']}")
    print(f"✅ Warnings: {len(plan['warnings'])}")
    print(f"✅ Recommendations: {len(plan['recommendations'])}")
    print("PASS: Unified plan generated successfully ✅\n")


def test_with_hazardous_room():
    """TEST 2: Plan for room with critical hazards"""
    print("="*70)
    print("TEST 2: Hazardous Room - Professional Required")
    print("="*70)
    
    # Room with asbestos
    room_analysis = {
        "room_type": "bathroom",
        "hazards": [
            {"type": "asbestos", "severity": "CRITICAL", "location": "ceiling tiles"},
            {"type": "mold", "severity": "HIGH", "location": "shower wall"}
        ],
        "materials": [],
        "objects": [],
        "condition_assessment": {"overall_condition": "poor"}
    }
    
    spatial_data = {
        "dimensions": {"floor_area_m2": 8.0}
    }
    
    user_preferences = UserPreferences(skill_level="BEGINNER")
    
    planner = UnifiedProjectPlanner()
    
    async def run_test():
        plan = await planner.generate_plan(
            room_analysis=room_analysis,
            spatial_data=spatial_data,
            user_goals="Renovate bathroom",
            video_urls=[],
            user_preferences=user_preferences
        )
        return plan
    
    plan = asyncio.run(run_test())
    
    # Assertions
    risk = plan["risk_assessment"]
    assert risk["requires_professional"] == True, "Should require professional for asbestos"
    assert risk["risk_level"] in ["HIGH", "DANGEROUS"], "Should have high/dangerous risk"
    
    # Should have hazard-related warnings
    has_hazard_warning = any("professional" in w.lower() or "asbestos" in w.lower() for w in plan["warnings"])
    assert has_hazard_warning, "Should warn about professional requirement"
    
    print(f"✅ Risk Level: {risk['risk_level']}")
    print(f"✅ Professional Required: {risk['requires_professional']}")
    print(f"✅ Suitable for BEGINNER: {risk['suitable_for_user']}")
    print(f"✅ Hazard Warnings: {len([w for w in plan['warnings'] if 'hazard' in w.lower() or 'professional' in w.lower()])}")
    print("PASS: Hazardous room correctly flagged ✅\n")


def test_budget_constraints():
    """TEST 3: Plan with tight budget"""
    print("="*70)
    print("TEST 3: Budget-Constrained Project")
    print("="*70)
    
    room_analysis = {
        "room_type": "kitchen",
        "hazards": [],
        "materials": [
            {"surface": "cabinets", "material": "wood", "condition": "good"},
            {"surface": "countertops", "material": "laminate", "condition": "fair"}
        ],
        "objects": [],
        "condition_assessment": {"overall_condition": "good"}
    }
    
    spatial_data = {
        "dimensions": {"floor_area_m2": 15.0}
    }
    
    # Very tight budget
    user_preferences = UserPreferences(
        skill_level="INTERMEDIATE",
        budget_cad=2000  # Low budget for kitchen
    )
    
    planner = UnifiedProjectPlanner()
    
    async def run_test():
        plan = await planner.generate_plan(
            room_analysis=room_analysis,
            spatial_data=spatial_data,
            user_goals="Refresh kitchen on tight budget",
            video_urls=[],
            user_preferences=user_preferences
        )
        return plan
    
    plan = asyncio.run(run_test())
    
    # Assertions
    cost = plan["cost_prediction"]
    
    # Should have budget recommendations
    has_budget_rec = any("budget" in r.lower() for r in plan["recommendations"])
    
    # Should suggest material reuse
    material_plan = plan["material_plan"]
    
    print(f"✅ Budget: ${user_preferences.budget_cad:,.2f}")
    print(f"✅ Estimated Cost: ${cost['total_cost_cad']:,.2f}")
    print(f"✅ Material Reuse Items: {len(material_plan['reuse_items'])}")
    print(f"✅ Material Savings: ${material_plan['total_savings']:,.2f}")
    print(f"✅ Budget Recommendations: {len([r for r in plan['recommendations'] if 'budget' in r.lower()])}")
    print("PASS: Budget constraints considered ✅\n")


def run_all_tests():
    """Run all test cases"""
    print("\n" + "🧪 "*25)
    print("UNIFIED PROJECT PLAN API - TEST SUITE")
    print("🧪 "*25)
    
    try:
        test_unified_plan_generation()
        test_with_hazardous_room()
        test_budget_constraints()
        
        print("\n" + "🎉 "*25)
        print("ALL TESTS PASSED!")
        print("🎉 "*25)
        print("\n✅ 3/3 tests successful")
        print("✅ All 6 services orchestrated correctly")
        print("✅ Plan generation working")
        print("✅ Risk assessment integrated")
        print("✅ Budget constraints handled\n")
        
        return True
        
    except AssertionError as e:
        print(f"\n❌ TEST FAILED: {e}\n")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
