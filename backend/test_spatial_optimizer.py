"""
Test SpatialStepOptimizer
=========================

Tests step sequencing optimization based on room geometry and hazards.
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from services.spatial_step_optimizer import (
    SpatialStepOptimizer,
    StepPriority,
    WorkZone
)


def test_basic_optimization():
    """Test basic step optimization"""
    print("\n" + "="*70)
    print("TEST 1: Basic Step Optimization")
    print("="*70)
    
    tutorial_steps = [
        {
            "step_number": 1,
            "title": "Paint Walls",
            "description": "Apply two coats of paint",
            "time_minutes": 240,
            "step_type": "paint"
        },
        {
            "step_number": 2,
            "title": "Remove Old Flooring",
            "description": "Tear out existing tile",
            "time_minutes": 180,
            "step_type": "demolition"
        },
        {
            "step_number": 3,
            "title": "Install New Flooring",
            "description": "Lay laminate planks",
            "time_minutes": 300,
            "step_type": "install_flooring"
        }
    ]
    
    room_analysis = {
        "hazards": [],
        "condition_assessment": {
            "overall_condition": "good",
            "walls": {"condition": "good"},
            "flooring": {"condition": "good"}
        }
    }
    
    spatial_data = {
        "dimensions": {
            "floor_area_m2": 15.0,
            "width_m": 4.0,
            "length_m": 3.75
        }
    }
    
    optimizer = SpatialStepOptimizer()
    timeline = optimizer.optimize_steps(tutorial_steps, room_analysis, spatial_data)
    
    print(f"\n✅ Original steps: {len(tutorial_steps)}")
    print(f"✅ Optimized steps: {len(timeline.steps)}")
    print(f"✅ Total time: {timeline.total_time_hours:.1f} hours")
    print(f"✅ Adjustments: {timeline.spatial_adjustments_summary}")
    
    print("\n📋 Step Sequence:")
    for step in timeline.steps:
        print(f"   {step.step_number}. {step.title} ({step.priority.name}) - {step.estimated_time_hours:.1f}h")
    
    # Verify sequence: Demolition → Install → Paint
    assert timeline.steps[0].priority == StepPriority.FOUNDATION, "Demolition should be first"
    assert timeline.steps[-1].priority == StepPriority.FINISHING, "Paint should be last"
    
    print("\n✅ Test passed!")


def test_hazard_injection():
    """Test critical hazard step injection"""
    print("\n" + "="*70)
    print("TEST 2: Hazard Injection")
    print("="*70)
    
    tutorial_steps = [
        {
            "step_number": 1,
            "title": "Install Cabinets",
            "description": "Hang new kitchen cabinets",
            "time_minutes": 240,
            "step_type": "install_cabinets"
        }
    ]
    
    room_analysis = {
        "hazards": [
            {
                "type": "electrical",
                "severity": "CRITICAL",
                "location": "outlet near sink",
                "description": "Exposed wiring"
            },
            {
                "type": "mold",
                "severity": "HIGH",
                "location": "under sink",
                "description": "Black mold growth"
            }
        ],
        "condition_assessment": {
            "overall_condition": "poor",
            "walls": {"condition": "fair"}
        }
    }
    
    spatial_data = {
        "dimensions": {
            "floor_area_m2": 12.0,
            "width_m": 3.5,
            "length_m": 3.4
        }
    }
    
    optimizer = SpatialStepOptimizer()
    timeline = optimizer.optimize_steps(tutorial_steps, room_analysis, spatial_data)
    
    print(f"\n✅ Original steps: {len(tutorial_steps)}")
    print(f"✅ After hazard injection: {len(timeline.steps)}")
    print(f"✅ Professional help needed: {timeline.professional_help_needed}")
    
    print("\n🚨 Critical Steps Added:")
    for step in timeline.steps:
        if step.priority == StepPriority.CRITICAL:
            professional = "👷 PROFESSIONAL" if step.requires_professional else "🔧 DIY"
            print(f"   {step.step_number}. {step.title} - {professional}")
            print(f"      {step.description}")
    
    # Verify hazard fixes come first
    assert timeline.steps[0].priority == StepPriority.CRITICAL, "Critical hazards should be step 1"
    assert timeline.professional_help_needed, "Should require professional"
    
    print("\n✅ Test passed!")


def test_large_room_scaling():
    """Test time scaling for large rooms"""
    print("\n" + "="*70)
    print("TEST 3: Large Room Time Scaling")
    print("="*70)
    
    tutorial_steps = [
        {
            "step_number": 1,
            "title": "Paint Walls",
            "description": "Two coats on all walls",
            "time_minutes": 240,
            "step_type": "paint"
        },
        {
            "step_number": 2,
            "title": "Install Tile Flooring",
            "description": "Lay ceramic tiles",
            "time_minutes": 360,
            "step_type": "install_flooring"
        }
    ]
    
    room_analysis = {
        "hazards": [],
        "condition_assessment": {
            "overall_condition": "good"
        }
    }
    
    # Large room
    spatial_data_large = {
        "dimensions": {
            "floor_area_m2": 30.0,  # 2x reference size
            "width_m": 6.0,
            "length_m": 5.0
        }
    }
    
    optimizer = SpatialStepOptimizer()
    timeline_large = optimizer.optimize_steps(tutorial_steps, room_analysis, spatial_data_large)
    
    print(f"\n📏 Room Size: {spatial_data_large['dimensions']['floor_area_m2']}m²")
    print(f"✅ Total time (large room): {timeline_large.total_time_hours:.1f} hours")
    
    print("\n⏱️ Time Adjustments:")
    for step in timeline_large.steps:
        notes = " | ".join(step.spatial_notes) if step.spatial_notes else "No adjustments"
        print(f"   {step.title}: {step.estimated_time_hours:.1f}h - {notes}")
    
    # Verify time scaling
    paint_step = timeline_large.steps[0]
    assert paint_step.estimated_time_hours > 4.0, "Large room should increase paint time"
    assert any("Large room" in note for note in paint_step.spatial_notes), "Should have size warning"
    
    print("\n✅ Test passed!")


def test_poor_condition_scaling():
    """Test time scaling for poor condition rooms"""
    print("\n" + "="*70)
    print("TEST 4: Poor Condition Time Scaling")
    print("="*70)
    
    tutorial_steps = [
        {
            "step_number": 1,
            "title": "Install Cabinets",
            "description": "Hang new cabinets",
            "time_minutes": 240,
            "step_type": "install_cabinets"
        }
    ]
    
    room_analysis = {
        "hazards": [],
        "condition_assessment": {
            "overall_condition": "poor",
            "walls": {"condition": "poor"},
            "flooring": {"condition": "fair"}
        }
    }
    
    spatial_data = {
        "dimensions": {
            "floor_area_m2": 15.0,
            "width_m": 4.0,
            "length_m": 3.75
        }
    }
    
    optimizer = SpatialStepOptimizer()
    timeline = optimizer.optimize_steps(tutorial_steps, room_analysis, spatial_data)
    
    print(f"\n🏚️ Room Condition: {room_analysis['condition_assessment']['overall_condition']}")
    print(f"✅ Steps added for repairs: {len(timeline.steps) - len(tutorial_steps)}")
    print(f"✅ Total time: {timeline.total_time_hours:.1f} hours")
    
    print("\n🔧 Repair Steps Added:")
    for step in timeline.steps:
        if "Repair" in step.title:
            print(f"   {step.step_number}. {step.title}")
            print(f"      {step.description}")
    
    # Verify repairs were injected
    assert len(timeline.steps) > len(tutorial_steps), "Should add repair steps"
    assert any("Repair" in step.title for step in timeline.steps), "Should have repair steps"
    
    print("\n✅ Test passed!")


def test_dependency_ordering():
    """Test that dependencies are respected"""
    print("\n" + "="*70)
    print("TEST 5: Dependency Ordering")
    print("="*70)
    
    tutorial_steps = [
        {
            "step_number": 1,
            "title": "Install Backsplash Tile",
            "description": "Tile behind stove",
            "time_minutes": 180,
            "step_type": "install_backsplash"
        },
        {
            "step_number": 2,
            "title": "Install Countertop",
            "description": "Install quartz countertop",
            "time_minutes": 240,
            "step_type": "install_countertop"
        },
        {
            "step_number": 3,
            "title": "Hang Cabinets",
            "description": "Install upper and lower cabinets",
            "time_minutes": 300,
            "step_type": "install_cabinets"
        }
    ]
    
    room_analysis = {
        "hazards": [],
        "condition_assessment": {"overall_condition": "good"}
    }
    
    spatial_data = {
        "dimensions": {"floor_area_m2": 15.0, "width_m": 4.0, "length_m": 3.75}
    }
    
    optimizer = SpatialStepOptimizer()
    timeline = optimizer.optimize_steps(tutorial_steps, room_analysis, spatial_data)
    
    print("\n🔗 Step Dependencies:")
    for step in timeline.steps:
        deps = f" (requires steps {', '.join(map(str, step.dependencies))})" if step.dependencies else " (no dependencies)"
        print(f"   {step.step_number}. {step.title}{deps}")
    
    # Verify order: Cabinets → Countertop → Backsplash
    titles = [s.title for s in timeline.steps]
    cabinet_idx = next(i for i, s in enumerate(timeline.steps) if "Cabinet" in s.title)
    countertop_idx = next(i for i, s in enumerate(timeline.steps) if "Countertop" in s.title)
    backsplash_idx = next(i for i, s in enumerate(timeline.steps) if "Backsplash" in s.title)
    
    assert cabinet_idx < countertop_idx, "Cabinets must come before countertop"
    assert countertop_idx < backsplash_idx, "Countertop must come before backsplash"
    
    print("\n✅ Dependencies respected!")
    print("✅ Test passed!")


def test_zone_assignment():
    """Test work zone assignment"""
    print("\n" + "="*70)
    print("TEST 6: Work Zone Assignment")
    print("="*70)
    
    tutorial_steps = [
        {
            "step_number": 1,
            "title": "Install Hardwood Flooring",
            "description": "Lay oak planks",
            "time_minutes": 360,
            "step_type": "install_flooring"
        },
        {
            "step_number": 2,
            "title": "Paint Walls",
            "description": "Prime and paint",
            "time_minutes": 240,
            "step_type": "paint"
        },
        {
            "step_number": 3,
            "title": "Install Light Fixtures",
            "description": "Mount ceiling lights",
            "time_minutes": 120,
            "step_type": "install_fixtures"
        },
        {
            "step_number": 4,
            "title": "Hang Cabinets",
            "description": "Install kitchen cabinets",
            "time_minutes": 300,
            "step_type": "install_cabinets"
        }
    ]
    
    room_analysis = {
        "hazards": [],
        "condition_assessment": {"overall_condition": "good"}
    }
    
    spatial_data = {
        "dimensions": {"floor_area_m2": 15.0}
    }
    
    optimizer = SpatialStepOptimizer()
    timeline = optimizer.optimize_steps(tutorial_steps, room_analysis, spatial_data)
    
    print("\n🗺️ Work Zones:")
    zones_used = set()
    for step in timeline.steps:
        zone = step.zone.value if step.zone else "General"
        zones_used.add(zone)
        print(f"   {step.title} → {zone.upper()} zone")
    
    print(f"\n✅ Zones identified: {len(zones_used)}")
    
    # Verify zones assigned
    assert any(s.zone == WorkZone.FLOOR for s in timeline.steps), "Should have floor zone"
    assert any(s.zone == WorkZone.WALLS for s in timeline.steps), "Should have walls zone"
    assert any(s.zone == WorkZone.FIXTURES for s in timeline.steps), "Should have fixtures zone"
    
    print("✅ Test passed!")


if __name__ == "__main__":
    print("\n" + "🧪 " + "="*68 + " 🧪")
    print("   SPATIAL STEP OPTIMIZER TEST SUITE")
    print("🧪 " + "="*68 + " 🧪")
    
    try:
        test_basic_optimization()
        test_hazard_injection()
        test_large_room_scaling()
        test_poor_condition_scaling()
        test_dependency_ordering()
        test_zone_assignment()
        
        print("\n" + "🎉 " + "="*68 + " 🎉")
        print("   ALL TESTS PASSED!")
        print("🎉 " + "="*68 + " 🎉\n")
        
    except AssertionError as e:
        print(f"\n❌ Test failed: {e}")
        raise
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        raise
