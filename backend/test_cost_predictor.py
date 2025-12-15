"""
Test Suite for IntelligentCostPredictor
========================================

Tests personalized cost prediction with:
- Room size scaling
- Condition adjustments
- Hazard mitigation costs
- Material reuse savings
- Professional labor detection
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from services.intelligent_cost_predictor import (
    IntelligentCostPredictor,
    CostPrediction,
    CostConfidence
)


def test_basic_cost_prediction():
    """TEST 1: Basic cost prediction with standard room"""
    print("\n" + "="*70)
    print("TEST 1: Basic Cost Prediction")
    print("="*70)
    
    tutorial_baseline = {
        "materials_cost": 2000,
        "estimated_time_hours": 12,
        "steps": [],
        "required_tools": []
    }
    
    room_analysis = {
        "hazards": [],
        "condition_assessment": {"overall_condition": "good"}
    }
    
    spatial_data = {
        "dimensions": {"floor_area_m2": 15.0}  # Reference size
    }
    
    predictor = IntelligentCostPredictor(region="Toronto, ON")
    prediction = predictor.predict_costs(
        tutorial_baseline=tutorial_baseline,
        room_analysis=room_analysis,
        spatial_data=spatial_data
    )
    
    # Assertions
    assert prediction.total_cost_cad > 0, "Should have positive cost"
    assert prediction.materials_cost == 2000, "Materials should match baseline (1x size, 1x region)"
    assert prediction.room_size_multiplier == 1.0, "Reference room = 1x multiplier"
    assert prediction.condition_multiplier == 1.0, "Good condition = 1x multiplier"
    assert prediction.hazard_mitigation_cost == 0, "No hazards = no mitigation cost"
    
    print(f"✅ Total Cost: ${prediction.total_cost_cad:,.2f}")
    print(f"✅ Materials: ${prediction.materials_cost:,.2f}")
    print(f"✅ Size Multiplier: {prediction.room_size_multiplier}x")
    print(f"✅ Condition Multiplier: {prediction.condition_multiplier}x")
    print("PASS: Basic prediction works ✅\n")


def test_room_size_scaling():
    """TEST 2: Large room doubles material costs"""
    print("="*70)
    print("TEST 2: Room Size Scaling")
    print("="*70)
    
    tutorial_baseline = {
        "materials_cost": 2000,
        "estimated_time_hours": 12,
        "steps": [],
        "required_tools": []
    }
    
    room_analysis = {
        "hazards": [],
        "condition_assessment": {"overall_condition": "good"}
    }
    
    # Large room (30 m² = 2x reference)
    spatial_data = {
        "dimensions": {"floor_area_m2": 30.0}
    }
    
    predictor = IntelligentCostPredictor()
    prediction = predictor.predict_costs(
        tutorial_baseline=tutorial_baseline,
        room_analysis=room_analysis,
        spatial_data=spatial_data
    )
    
    # Assertions
    assert prediction.room_size_multiplier == 2.0, "30m² should be 2x multiplier"
    assert prediction.materials_cost == 4000, "Materials should double (2000 * 2.0)"
    
    print(f"✅ Room Size: 30 m² (2x reference)")
    print(f"✅ Size Multiplier: {prediction.room_size_multiplier}x")
    print(f"✅ Scaled Materials: ${prediction.materials_cost:,.2f} (2x baseline)")
    print("PASS: Size scaling works ✅\n")


def test_poor_condition_adjustment():
    """TEST 3: Poor condition increases costs by 60%"""
    print("="*70)
    print("TEST 3: Condition Adjustment")
    print("="*70)
    
    tutorial_baseline = {
        "materials_cost": 2000,
        "estimated_time_hours": 12,
        "steps": [],
        "required_tools": []
    }
    
    room_analysis = {
        "hazards": [],
        "condition_assessment": {"overall_condition": "poor"}
    }
    
    spatial_data = {
        "dimensions": {"floor_area_m2": 15.0}
    }
    
    predictor = IntelligentCostPredictor()
    prediction = predictor.predict_costs(
        tutorial_baseline=tutorial_baseline,
        room_analysis=room_analysis,
        spatial_data=spatial_data
    )
    
    # Assertions
    assert prediction.condition_multiplier == 1.6, "Poor condition = 1.6x multiplier"
    # Note: Labor time also scaled by condition, not just materials
    
    print(f"✅ Condition: poor")
    print(f"✅ Condition Multiplier: {prediction.condition_multiplier}x")
    print(f"✅ Total Cost: ${prediction.total_cost_cad:,.2f}")
    print("PASS: Condition adjustment works ✅\n")


def test_hazard_mitigation_costs():
    """TEST 4: Hazard costs added for mold and electrical issues"""
    print("="*70)
    print("TEST 4: Hazard Mitigation Costs")
    print("="*70)
    
    tutorial_baseline = {
        "materials_cost": 2000,
        "estimated_time_hours": 12,
        "steps": [],
        "required_tools": []
    }
    
    room_analysis = {
        "hazards": [
            {"type": "mold", "severity": "HIGH"},
            {"type": "electrical", "severity": "MODERATE"}
        ],
        "condition_assessment": {"overall_condition": "good"}
    }
    
    spatial_data = {
        "dimensions": {"floor_area_m2": 15.0}
    }
    
    predictor = IntelligentCostPredictor()
    prediction = predictor.predict_costs(
        tutorial_baseline=tutorial_baseline,
        room_analysis=room_analysis,
        spatial_data=spatial_data
    )
    
    # Assertions
    assert prediction.hazard_mitigation_cost > 0, "Should have hazard costs"
    # Mold (HIGH) = 2000, Electrical (MODERATE) = 200
    expected_hazard_cost = 2000 + 200
    assert prediction.hazard_mitigation_cost == expected_hazard_cost, f"Expected ${expected_hazard_cost}"
    
    # Check line items
    hazard_items = [item for item in prediction.line_items if item.category == "Hazard Mitigation"]
    assert len(hazard_items) == 2, "Should have 2 hazard line items"
    
    print(f"✅ Hazards: mold (HIGH), electrical (MODERATE)")
    print(f"✅ Hazard Mitigation Cost: ${prediction.hazard_mitigation_cost:,.2f}")
    print(f"✅ Hazard Line Items: {len(hazard_items)}")
    print("PASS: Hazard costs calculated ✅\n")


def test_material_reuse_savings():
    """TEST 5: Material reuse reduces total cost"""
    print("="*70)
    print("TEST 5: Material Reuse Savings")
    print("="*70)
    
    tutorial_baseline = {
        "materials_cost": 3000,
        "estimated_time_hours": 12,
        "steps": [],
        "required_tools": []
    }
    
    room_analysis = {
        "hazards": [],
        "condition_assessment": {"overall_condition": "good"}
    }
    
    spatial_data = {
        "dimensions": {"floor_area_m2": 15.0}
    }
    
    # Material reuse plan
    material_plan = {
        "reuse_items": [
            {"name": "backsplash", "savings_cad": 500},
            {"name": "hardware", "savings_cad": 200}
        ]
    }
    
    predictor = IntelligentCostPredictor()
    prediction = predictor.predict_costs(
        tutorial_baseline=tutorial_baseline,
        room_analysis=room_analysis,
        spatial_data=spatial_data,
        material_plan=material_plan
    )
    
    # Assertions
    expected_savings = 500 + 200
    assert prediction.material_reuse_savings == expected_savings, f"Expected ${expected_savings} savings"
    
    # Check savings line items
    savings_items = [item for item in prediction.line_items if item.category == "Savings" and "Reusing" in item.description]
    assert len(savings_items) == 2, "Should have 2 reuse savings items"
    
    print(f"✅ Reuse Items: backsplash ($500), hardware ($200)")
    print(f"✅ Total Reuse Savings: ${prediction.material_reuse_savings:,.2f}")
    print(f"✅ Savings Line Items: {len(savings_items)}")
    print("PASS: Material reuse saves money ✅\n")


def test_professional_labor_required():
    """TEST 6: Professional labor cost when risk assessment requires it"""
    print("="*70)
    print("TEST 6: Professional Labor Required")
    print("="*70)
    
    tutorial_baseline = {
        "materials_cost": 2000,
        "estimated_time_hours": 20,
        "steps": [],
        "required_tools": []
    }
    
    room_analysis = {
        "hazards": [],
        "condition_assessment": {"overall_condition": "good"}
    }
    
    spatial_data = {
        "dimensions": {"floor_area_m2": 15.0}
    }
    
    # Risk assessment requires professional
    risk_assessment = {
        "requires_professional": True
    }
    
    predictor = IntelligentCostPredictor()
    prediction = predictor.predict_costs(
        tutorial_baseline=tutorial_baseline,
        room_analysis=room_analysis,
        spatial_data=spatial_data,
        risk_assessment=risk_assessment
    )
    
    # Assertions
    assert prediction.labor_cost > 0, "Should have labor cost for professional"
    # 20 hours * $85/hour = $1700
    expected_labor = 20 * 85
    assert prediction.labor_cost == expected_labor, f"Expected ${expected_labor} labor cost"
    assert prediction.diy_labor_savings == 0, "No DIY savings when professional required"
    
    # Check labor line items
    labor_items = [item for item in prediction.line_items if item.category == "Labor"]
    assert len(labor_items) == 1, "Should have 1 labor line item"
    assert "Professional" in labor_items[0].description, "Should mention professional"
    
    print(f"✅ Professional Required: Yes")
    print(f"✅ Labor Cost: ${prediction.labor_cost:,.2f} (20 hours @ $85/hr)")
    print(f"✅ DIY Savings: ${prediction.diy_labor_savings:,.2f} (none when professional required)")
    print("PASS: Professional labor calculated ✅\n")


def test_diy_labor_savings():
    """TEST 7: DIY shows potential labor savings"""
    print("="*70)
    print("TEST 7: DIY Labor Savings")
    print("="*70)
    
    tutorial_baseline = {
        "materials_cost": 2000,
        "estimated_time_hours": 16,
        "steps": [],
        "required_tools": []
    }
    
    room_analysis = {
        "hazards": [],
        "condition_assessment": {"overall_condition": "good"}
    }
    
    spatial_data = {
        "dimensions": {"floor_area_m2": 15.0}
    }
    
    # No professional required
    risk_assessment = {
        "requires_professional": False
    }
    
    predictor = IntelligentCostPredictor()
    prediction = predictor.predict_costs(
        tutorial_baseline=tutorial_baseline,
        room_analysis=room_analysis,
        spatial_data=spatial_data,
        risk_assessment=risk_assessment
    )
    
    # Assertions
    assert prediction.labor_cost == 0, "DIY should have no labor cost"
    assert prediction.diy_labor_savings > 0, "Should show DIY savings"
    # 16 hours * $85/hour = $1360
    expected_savings = 16 * 85
    assert prediction.diy_labor_savings == expected_savings, f"Expected ${expected_savings} savings"
    
    # Check savings line items
    savings_items = [item for item in prediction.line_items if item.category == "Savings" and "DIY" in item.description]
    assert len(savings_items) == 1, "Should have 1 DIY savings item"
    
    print(f"✅ DIY Approach: Yes")
    print(f"✅ Labor Cost: ${prediction.labor_cost:,.2f} (no professional needed)")
    print(f"✅ DIY Savings: ${prediction.diy_labor_savings:,.2f} (16 hours @ $85/hr)")
    print("PASS: DIY savings shown ✅\n")


def test_confidence_levels():
    """TEST 8: Confidence increases with more data"""
    print("="*70)
    print("TEST 8: Confidence Levels")
    print("="*70)
    
    tutorial_baseline = {
        "materials_cost": 2000,
        "estimated_time_hours": 12,
        "steps": [],
        "required_tools": []
    }
    
    room_analysis = {
        "hazards": [],
        "condition_assessment": {"overall_condition": "good"},
        "dimensions": {"floor_area_m2": 15.0}
    }
    
    spatial_data = {
        "dimensions": {"floor_area_m2": 15.0}
    }
    
    predictor = IntelligentCostPredictor()
    
    # Test 1: Minimal data (LOW confidence)
    prediction_low = predictor.predict_costs(
        tutorial_baseline={},
        room_analysis={},
        spatial_data={}
    )
    
    # Test 2: Some data (MEDIUM confidence)
    prediction_medium = predictor.predict_costs(
        tutorial_baseline=tutorial_baseline,
        room_analysis=room_analysis,
        spatial_data=spatial_data
    )
    
    # Test 3: All data (HIGH confidence)
    prediction_high = predictor.predict_costs(
        tutorial_baseline=tutorial_baseline,
        room_analysis=room_analysis,
        spatial_data=spatial_data,
        material_plan={"reuse_items": []},
        risk_assessment={"requires_professional": False}
    )
    
    # Assertions
    assert prediction_low.confidence == CostConfidence.LOW, "Minimal data = LOW confidence"
    assert prediction_medium.confidence == CostConfidence.MEDIUM, "Some data = MEDIUM confidence"
    assert prediction_high.confidence == CostConfidence.HIGH, "All data = HIGH confidence"
    
    print(f"✅ Minimal Data: {prediction_low.confidence.value} confidence")
    print(f"✅ Some Data: {prediction_medium.confidence.value} confidence")
    print(f"✅ Complete Data: {prediction_high.confidence.value} confidence")
    print("PASS: Confidence scales with data completeness ✅\n")


def test_budget_recommendations():
    """TEST 9: Budget recommendations when over budget"""
    print("="*70)
    print("TEST 9: Budget Recommendations")
    print("="*70)
    
    tutorial_baseline = {
        "materials_cost": 5000,
        "estimated_time_hours": 20,
        "steps": [],
        "required_tools": []
    }
    
    room_analysis = {
        "hazards": [
            {"type": "mold", "severity": "HIGH"}
        ],
        "condition_assessment": {"overall_condition": "good"}
    }
    
    spatial_data = {
        "dimensions": {"floor_area_m2": 15.0}
    }
    
    # User budget
    user_budget = 6000
    
    predictor = IntelligentCostPredictor()
    prediction = predictor.predict_costs(
        tutorial_baseline=tutorial_baseline,
        room_analysis=room_analysis,
        spatial_data=spatial_data,
        user_budget=user_budget
    )
    
    # Assertions
    assert len(prediction.budget_recommendations) > 0, "Should have recommendations"
    
    # Check for budget warning
    has_budget_warning = any("exceeds budget" in rec for rec in prediction.budget_recommendations)
    assert has_budget_warning, "Should warn about budget overage"
    
    # Check for hazard priority recommendation
    has_hazard_rec = any("hazards first" in rec for rec in prediction.budget_recommendations)
    assert has_hazard_rec, "Should recommend addressing hazards first"
    
    print(f"✅ User Budget: ${user_budget:,.2f}")
    print(f"✅ Total Cost: ${prediction.total_cost_cad:,.2f}")
    print(f"✅ Recommendations ({len(prediction.budget_recommendations)}):")
    for i, rec in enumerate(prediction.budget_recommendations, 1):
        print(f"   {i}. {rec}")
    print("PASS: Budget recommendations generated ✅\n")


def run_all_tests():
    """Run all test cases"""
    print("\n" + "🧪 "*25)
    print("INTELLIGENT COST PREDICTOR - TEST SUITE")
    print("🧪 "*25)
    
    try:
        test_basic_cost_prediction()
        test_room_size_scaling()
        test_poor_condition_adjustment()
        test_hazard_mitigation_costs()
        test_material_reuse_savings()
        test_professional_labor_required()
        test_diy_labor_savings()
        test_confidence_levels()
        test_budget_recommendations()
        
        print("\n" + "🎉 "*25)
        print("ALL TESTS PASSED!")
        print("🎉 "*25)
        print("\n✅ 9/9 tests successful")
        print("✅ Cost prediction accurate")
        print("✅ Adjustments working correctly")
        print("✅ Savings calculated properly")
        print("✅ Recommendations generated\n")
        
        return True
        
    except AssertionError as e:
        print(f"\n❌ TEST FAILED: {e}\n")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
