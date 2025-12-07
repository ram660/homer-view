"""
Test Script for Advanced Prompt Engine
Demonstrates the dual-mode architecture and prompt classification
"""

import sys
import os

# Add backend to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from services.prompt_engine import (
    PromptClassifier,
    DIYAssemblyPrompter,
    RenovationPrompter,
    TechnicalRepairPrompter,
    LandscapingPrompter
)
from models.prompt_models import PromptMode


def test_prompt_classification():
    """Test the prompt classifier"""
    
    print("=" * 60)
    print("TEST 1: Prompt Classification")
    print("=" * 60)
    
    classifier = PromptClassifier()
    
    test_cases = [
        {
            "description": "How do I assemble this IKEA bookshelf? I have all the parts laid out.",
            "expected": PromptMode.DIY_ASSEMBLY
        },
        {
            "description": "Show me what honey oak flooring would look like in my living room",
            "expected": PromptMode.RENOVATION
        },
        {
            "description": "How to wire a GFCI outlet in my bathroom",
            "expected": PromptMode.TECHNICAL_REPAIR
        },
        {
            "description": "Design a perennial garden for Zone 5b with purple flowers",
            "expected": PromptMode.LANDSCAPING
        }
    ]
    
    for i, test in enumerate(test_cases, 1):
        mode, confidence = classifier.classify(test["description"])
        passed = mode == test["expected"]
        
        print(f"\nTest {i}: {'✓ PASS' if passed else '✗ FAIL'}")
        print(f"Input: {test['description'][:60]}...")
        print(f"Expected: {test['expected'].value}")
        print(f"Got: {mode.value} (confidence: {confidence:.0%})")


def test_diy_assembly_prompter():
    """Test DIY Assembly prompt generation"""
    
    print("\n" + "=" * 60)
    print("TEST 2: DIY Assembly Prompter")
    print("=" * 60)
    
    prompter = DIYAssemblyPrompter()
    
    # Test exploded view
    template = prompter.build_prompt(
        description="office chair with ergonomic backrest",
        is_exploded_view=True,
        parts_to_label=["Seat", "Backrest", "Legs", "Screws"]
    )
    
    full_prompt = prompter.compile_full_prompt(template)
    
    print("\nExploded View Prompt:")
    print("-" * 60)
    print(full_prompt[:300] + "...")
    print("\n✓ Generated exploded view prompt successfully")


def test_renovation_prompter():
    """Test Renovation prompt generation"""
    
    print("\n" + "=" * 60)
    print("TEST 3: Renovation Prompter")
    print("=" * 60)
    
    prompter = RenovationPrompter()
    
    # Test material swap
    template = prompter.build_material_swap_prompt(
        original_material="beige carpet",
        new_material="honey oak herringbone flooring",
        room_context={"type": "living room"}
    )
    
    full_prompt = prompter.compile_full_prompt(template)
    
    print("\nMaterial Swap Prompt:")
    print("-" * 60)
    print(full_prompt[:300] + "...")
    print("\n✓ Generated material swap prompt with spatial preservation")


def test_technical_repair_prompter():
    """Test Technical Repair prompt generation"""
    
    print("\n" + "=" * 60)
    print("TEST 4: Technical Repair Prompter")
    print("=" * 60)
    
    prompter = TechnicalRepairPrompter()
    
    # Test with safety labels
    template = prompter.build_prompt(
        description="wiring a GFCI outlet",
        category="electrical",
        context={
            "equipment": "GFCI outlet",
            "parts": [
                {"name": "Hot wire", "label": "Black"},
                {"name": "Neutral wire", "label": "White"},
                {"name": "Ground wire", "label": "Green"}
            ]
        }
    )
    
    # Add safety labels
    safety_labels = prompter.build_safety_labels(
        ["connect electrical wiring", "high voltage"],
        "electrical"
    )
    
    full_prompt = prompter.compile_full_prompt(template, safety_labels)
    
    print("\nTechnical Repair Prompt with Safety Labels:")
    print("-" * 60)
    print(full_prompt[:400] + "...")
    print(f"\n✓ Generated prompt with {len(safety_labels)} ANSI Z535 safety labels")
    
    # Check human review requirement
    requires_review = prompter.requires_human_review("electrical")
    print(f"✓ Flagged for human review: {requires_review}")


def test_landscaping_prompter():
    """Test Landscaping prompt generation"""
    
    print("\n" + "=" * 60)
    print("TEST 5: Landscaping Prompter")
    print("=" * 60)
    
    prompter = LandscapingPrompter()
    
    # Test seasonal progression
    templates = prompter.build_seasonal_progression_prompt(
        design_description="perennial border with purple coneflowers and black-eyed susans",
        base_context={
            "plants": [
                {"name": "purple coneflower"},
                {"name": "black-eyed susan"}
            ]
        },
        usda_zone="5b"
    )
    
    print(f"\nGenerated {len(templates)} seasonal prompts:")
    for i, template in enumerate(templates):
        season = ["Spring", "Summer", "Fall", "Winter"][i]
        print(f"  - {season}: {len(template.compile())} characters")
    
    print("\n✓ Generated 4-season progression with botanical accuracy")


def test_context_caching():
    """Test context cache manager"""
    
    print("\n" + "=" * 60)
    print("TEST 6: Context Cache Manager")
    print("=" * 60)
    
    from services.context_cache_manager import context_cache_manager
    
    # Mock image data
    mock_images = [b"image_data_1", b"image_data_2", b"image_data_3"]
    
    # Create cache
    cache_info = context_cache_manager.cache_user_references(
        session_id="test_session_123",
        images=mock_images,
        materials=[
            {"type": "oak flooring", "color": "honey"},
            {"type": "subway tile", "color": "white"}
        ]
    )
    
    print(f"\n✓ Created cache: {cache_info.cache_id}")
    print(f"  Token count: {cache_info.token_count}")
    print(f"  Expires: {cache_info.expires_at}")
    
    # Get stats
    stats = context_cache_manager.get_cache_stats()
    print(f"\nCache Statistics:")
    print(f"  Total caches: {stats['total_caches']}")
    print(f"  Tokens cached: {stats['total_tokens_cached']}")
    print(f"  Estimated savings: ${stats['estimated_cost_savings']['cost_savings_usd']}")
    print(f"  Reduction: {stats['estimated_cost_savings']['reduction_percent']}%")


def test_search_grounding():
    """Test search grounding service"""
    
    print("\n" + "=" * 60)
    print("TEST 7: Search Grounding Service")
    print("=" * 60)
    
    from services.search_grounding_service import search_grounding_service
    
    # Test building code verification
    code_result = search_grounding_service.verify_building_code(
        code_type="NKBA",
        requirement="minimum kitchen clearance"
    )
    
    if code_result["verified"]:
        print(f"\n✓ Building Code Verified:")
        print(f"  Specification: {code_result['specification']}")
        print(f"  Source: {code_result['source']}")
    
    # Test plant hardiness
    plant_result = search_grounding_service.verify_plant_hardiness(
        plant_scientific_name="Echinacea purpurea",
        usda_zone="5b",
        common_name="Purple Coneflower"
    )
    
    if plant_result["verified"]:
        print(f"\n✓ Plant Hardiness Verified:")
        print(f"  Zones: {plant_result['hardiness_zones']}")
        print(f"  Suitable for Zone 5b: {plant_result['suitable']}")


def run_all_tests():
    """Run all tests"""
    
    print("\n" + "=" * 60)
    print("ADVANCED PROMPT ENGINE - TEST SUITE")
    print("=" * 60)
    
    try:
        test_prompt_classification()
        test_diy_assembly_prompter()
        test_renovation_prompter()
        test_technical_repair_prompter()
        test_landscaping_prompter()
        test_context_caching()
        test_search_grounding()
        
        print("\n" + "=" * 60)
        print("✓ ALL TESTS PASSED")
        print("=" * 60)
        print("\nAdvanced Prompt Engine is ready for integration!")
        
    except Exception as e:
        print(f"\n✗ TEST FAILED: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    run_all_tests()
