"""
Test RiskAwareTutorialSelector
===============================

Tests tutorial risk assessment and safety recommendations.
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from services.risk_aware_tutorial_selector import (
    RiskAwareTutorialSelector,
    SkillLevel,
    RiskLevel
)


def test_critical_hazard_professional_required():
    """Test that critical hazards require professional"""
    print("\n" + "="*70)
    print("TEST 1: Critical Hazard - Professional Required")
    print("="*70)
    
    tutorial = {
        "url": "https://youtube.com/example",
        "title": "Kitchen Renovation",
        "estimated_time_hours": 12,
        "steps": [{"description": "Demo old cabinets"}],
        "required_tools": ["drill", "hammer"]
    }
    
    room_hazards = [
        {
            "type": "asbestos",
            "severity": "CRITICAL",
            "location": "ceiling tiles",
            "description": "Asbestos in popcorn ceiling"
        }
    ]
    
    selector = RiskAwareTutorialSelector()
    assessment = selector.assess_tutorial_risk(
        tutorial=tutorial,
        room_hazards=room_hazards,
        user_skill_level=SkillLevel.EXPERT  # Even experts can't do asbestos
    )
    
    print(f"\n✅ Tutorial: {assessment.tutorial_title}")
    print(f"⚠️ Risk Level: {assessment.risk_level.name}")
    print(f"👷 Professional Required: {assessment.requires_professional}")
    print(f"✅ Suitable for User: {assessment.suitable_for_user}")
    print(f"💡 Recommendation: {assessment.professional_recommendation}")
    
    assert assessment.requires_professional, "Asbestos MUST require professional"
    assert not assessment.suitable_for_user, "Should not be suitable for any DIY"
    assert "certified" in assessment.professional_recommendation.lower(), "Should mention certified contractor"
    
    print("\n✅ Test passed!")


def test_beginner_with_simple_project():
    """Test beginner with low-risk project"""
    print("\n" + "="*70)
    print("TEST 2: Beginner with Simple Project")
    print("="*70)
    
    tutorial = {
        "url": "https://youtube.com/example",
        "title": "Paint Kitchen Walls",
        "estimated_time_hours": 4,
        "steps": [
            {"description": "Tape edges"},
            {"description": "Apply primer"},
            {"description": "Paint two coats"}
        ],
        "required_tools": ["paint brush", "roller", "painter's tape"]
    }
    
    room_hazards = []  # No hazards
    
    selector = RiskAwareTutorialSelector()
    assessment = selector.assess_tutorial_risk(
        tutorial=tutorial,
        room_hazards=room_hazards,
        user_skill_level=SkillLevel.BEGINNER
    )
    
    print(f"\n✅ Tutorial: {assessment.tutorial_title}")
    print(f"⚠️ Risk Score: {assessment.risk_score}/100")
    print(f"⚠️ Risk Level: {assessment.risk_level.name}")
    print(f"✅ Suitable for Beginner: {assessment.suitable_for_user}")
    
    assert assessment.risk_level == RiskLevel.SAFE, "Painting should be SAFE"
    assert assessment.suitable_for_user, "Beginners can paint"
    assert not assessment.requires_professional, "No professional needed for painting"
    assert assessment.risk_score < 30, "Should have low risk score"
    
    print("\n✅ Test passed!")


def test_beginner_with_complex_project():
    """Test beginner with high-risk project"""
    print("\n" + "="*70)
    print("TEST 3: Beginner with Complex Project")
    print("="*70)
    
    tutorial = {
        "url": "https://youtube.com/example",
        "title": "Install Tile Backsplash with Electrical Work",
        "estimated_time_hours": 16,
        "steps": [
            {"description": "Remove old backsplash - irreversible"},
            {"description": "Move electrical outlets - helper needed"},
            {"description": "Cut and install tiles with tile saw"},
            # ... 15 more steps
        ] + [{"description": f"Step {i}"} for i in range(4, 18)],
        "required_tools": ["tile saw", "circular saw", "angle grinder", "drill"]
    }
    
    room_hazards = [
        {
            "type": "electrical",
            "severity": "MODERATE",
            "location": "outlets",
            "description": "Outlets need relocation"
        }
    ]
    
    selector = RiskAwareTutorialSelector()
    assessment = selector.assess_tutorial_risk(
        tutorial=tutorial,
        room_hazards=room_hazards,
        user_skill_level=SkillLevel.BEGINNER,
        user_tools=["drill"]  # Missing specialized tools
    )
    
    print(f"\n✅ Tutorial: {assessment.tutorial_title}")
    print(f"⚠️ Risk Score: {assessment.risk_score}/100")
    print(f"⚠️ Risk Level: {assessment.risk_level.name}")
    print(f"❌ Suitable for Beginner: {assessment.suitable_for_user}")
    print(f"\n🚨 Hazards: {len(assessment.hazard_risks)}")
    print(f"⚙️ Complexity Issues: {len(assessment.complexity_risks)}")
    print(f"🔧 Tool Concerns: {len(assessment.tool_risks)}")
    
    if assessment.professional_recommendation:
        print(f"\n💡 Recommendation: {assessment.professional_recommendation}")
    
    if assessment.safer_alternatives:
        print(f"\n🔄 Safer Alternatives: {len(assessment.safer_alternatives)}")
        for alt in assessment.safer_alternatives[:2]:
            print(f"   • {alt['title']}")
    
    assert not assessment.suitable_for_user, "Complex project not suitable for beginner"
    assert assessment.risk_score > 50, "Should have high risk score"
    assert len(assessment.complexity_risks) > 0, "Should identify complexity issues"
    assert len(assessment.tool_risks) > 0, "Should identify missing tools"
    assert len(assessment.safer_alternatives) > 0, "Should suggest alternatives"
    
    print("\n✅ Test passed!")


def test_skill_level_matching():
    """Test that skill levels are properly matched"""
    print("\n" + "="*70)
    print("TEST 4: Skill Level Matching")
    print("="*70)
    
    tutorial = {
        "url": "https://youtube.com/example",
        "title": "Install Kitchen Cabinets",
        "estimated_time_hours": 8,
        "steps": [
            {"description": "Remove old cabinets"},
            {"description": "Level and install uppers"},
            {"description": "Install base cabinets"}
        ],
        "required_tools": ["drill", "level", "stud finder"]
    }
    
    room_hazards = []
    
    selector = RiskAwareTutorialSelector()
    
    # Test with beginner
    beginner_assessment = selector.assess_tutorial_risk(
        tutorial, room_hazards, SkillLevel.BEGINNER
    )
    
    # Test with intermediate
    intermediate_assessment = selector.assess_tutorial_risk(
        tutorial, room_hazards, SkillLevel.INTERMEDIATE
    )
    
    # Test with expert
    expert_assessment = selector.assess_tutorial_risk(
        tutorial, room_hazards, SkillLevel.EXPERT
    )
    
    print(f"\n⚠️ Risk Level: {beginner_assessment.risk_level.name}")
    print(f"\n👤 BEGINNER: Suitable = {beginner_assessment.suitable_for_user}")
    print(f"👤 INTERMEDIATE: Suitable = {intermediate_assessment.suitable_for_user}")
    print(f"👤 EXPERT: Suitable = {expert_assessment.suitable_for_user}")
    
    # Moderate risk project should be suitable for intermediate+
    if beginner_assessment.risk_level == RiskLevel.MODERATE:
        assert not beginner_assessment.suitable_for_user, "Moderate not for beginners"
        assert intermediate_assessment.suitable_for_user, "Intermediate can handle moderate"
        assert expert_assessment.suitable_for_user, "Expert can handle moderate"
    
    print("\n✅ Test passed!")


def test_safety_requirements_generation():
    """Test safety requirements checklist"""
    print("\n" + "="*70)
    print("TEST 5: Safety Requirements Generation")
    print("="*70)
    
    tutorial = {
        "url": "https://youtube.com/example",
        "title": "Remove Mold and Install Tile",
        "estimated_time_hours": 12,
        "steps": [
            {"description": "Remove mold with bleach"},
            {"description": "Cut tiles with tile saw"},
            {"description": "Obtain building permit for bathroom work"}
        ],
        "required_tools": ["tile saw", "safety glasses"]
    }
    
    room_hazards = [
        {
            "type": "mold",
            "severity": "HIGH",
            "location": "bathroom walls",
            "description": "Black mold growth"
        },
        {
            "type": "electrical",
            "severity": "MODERATE",
            "location": "outlet",
            "description": "Outlet near water"
        }
    ]
    
    selector = RiskAwareTutorialSelector()
    assessment = selector.assess_tutorial_risk(
        tutorial=tutorial,
        room_hazards=room_hazards,
        user_skill_level=SkillLevel.INTERMEDIATE
    )
    
    print(f"\n✅ Safety Requirements: {len(assessment.safety_requirements)}")
    
    critical_requirements = [req for req in assessment.safety_requirements if req.is_critical]
    print(f"🔴 Critical: {len(critical_requirements)}")
    
    for req in assessment.safety_requirements:
        critical_label = "🔴 CRITICAL" if req.is_critical else "⚪ Optional"
        print(f"\n{critical_label} - {req.category}")
        print(f"   {req.requirement}")
        print(f"   If skipped: {req.consequence_if_skipped}")
    
    # Verify key requirements
    categories = [req.category for req in assessment.safety_requirements]
    assert "PPE" in categories, "Should have PPE requirements"
    assert "Tools" in categories, "Should have tool requirements"
    
    # Mold should require N95 mask
    mold_ppe = [req for req in assessment.safety_requirements if "N95" in req.requirement]
    assert len(mold_ppe) > 0, "Should require N95 for mold"
    
    print("\n✅ Test passed!")


def test_safer_alternatives():
    """Test safer alternative suggestions"""
    print("\n" + "="*70)
    print("TEST 6: Safer Alternative Suggestions")
    print("="*70)
    
    tutorial = {
        "url": "https://youtube.com/example",
        "title": "Complete Kitchen Cabinet Replacement",
        "estimated_time_hours": 20,
        "steps": [{"description": f"Step {i}"} for i in range(1, 18)],
        "required_tools": ["circular saw", "nail gun", "drill"]
    }
    
    room_hazards = []
    
    selector = RiskAwareTutorialSelector()
    assessment = selector.assess_tutorial_risk(
        tutorial=tutorial,
        room_hazards=room_hazards,
        user_skill_level=SkillLevel.BEGINNER
    )
    
    print(f"\n✅ Original: {assessment.tutorial_title}")
    print(f"❌ Suitable for Beginner: {assessment.suitable_for_user}")
    
    if assessment.safer_alternatives:
        print(f"\n🔄 Safer Alternatives ({len(assessment.safer_alternatives)}):")
        for alt in assessment.safer_alternatives:
            print(f"\n   • {alt['title']}")
            print(f"     Why: {alt['reason']}")
            print(f"     Search: {alt['search_query']}")
        
        # Should suggest painting instead of replacement
        titles = [alt['title'].lower() for alt in assessment.safer_alternatives]
        assert any("paint" in title for title in titles), "Should suggest painting"
    
    print("\n✅ Test passed!")


if __name__ == "__main__":
    print("\n" + "🧪 " + "="*68 + " 🧪")
    print("   RISK-AWARE TUTORIAL SELECTOR TEST SUITE")
    print("🧪 " + "="*68 + " 🧪")
    
    try:
        test_critical_hazard_professional_required()
        test_beginner_with_simple_project()
        test_beginner_with_complex_project()
        test_skill_level_matching()
        test_safety_requirements_generation()
        test_safer_alternatives()
        
        print("\n" + "🎉 " + "="*68 + " 🎉")
        print("   ALL TESTS PASSED!")
        print("🎉 " + "="*68 + " 🎉\n")
        
    except AssertionError as e:
        print(f"\n❌ Test failed: {e}")
        raise
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        raise
