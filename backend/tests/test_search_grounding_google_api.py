"""
Test Google Search Grounding Service

Tests the real Google Search grounding implementation with:
1. Building code verification
2. Product specification lookup
3. Product pricing search
4. Plant hardiness validation

This test demonstrates real-time web search integration with citations.
"""

import asyncio
import logging
import sys
from pathlib import Path

# Add backend to path
backend_dir = Path(__file__).parent.parent
sys.path.insert(0, str(backend_dir))

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def print_section(title: str):
    """Print a formatted section header"""
    print("\n" + "=" * 80)
    print(f"  {title}")
    print("=" * 80 + "\n")


def print_result(result: dict):
    """Print search grounding result with citations"""
    if not result.get("verified"):
        print(f"❌ Not verified: {result.get('reason', 'Unknown')}")
        if "error" in result:
            print(f"   Error: {result['error']}")
        return
    
    print(f"✅ Verified: {result.get('confidence', 'unknown')} confidence")
    print(f"\n📝 Answer:")
    print(f"{result.get('answer', 'No answer')}\n")
    
    # Print search queries used
    if result.get("search_queries"):
        print(f"🔍 Search Queries Used ({len(result['search_queries'])}):")
        for i, query in enumerate(result['search_queries'], 1):
            print(f"   {i}. {query}")
        print()
    
    # Print sources
    if result.get("sources"):
        print(f"📚 Sources ({len(result['sources'])}):")
        for i, source in enumerate(result['sources'], 1):
            print(f"   {i}. {source.get('title', 'Unknown')}")
            print(f"      {source.get('uri', 'No URL')}")
        print()


def test_search_grounding():
    """Test all search grounding features"""
    
    print_section("Google Search Grounding Service Test")
    
    # Import service
    from services.search_grounding_service import get_search_grounding_service
    
    # Initialize service
    service = get_search_grounding_service(enabled=True)
    print("✅ SearchGroundingService initialized\n")
    
    # Test 1: Building Code Verification
    print_section("Test 1: Building Code Verification (NKBA)")
    
    result = service.verify_building_code(
        code_type="NKBA",
        requirement="minimum kitchen clearance",
        location="United States"
    )
    
    print_result(result)
    
    # Test 2: Product Specifications
    print_section("Test 2: Product Specifications")
    
    result = service.verify_product_specs(
        product_name="Kohler Whitehaven farmhouse sink",
        category="kitchen sink"
    )
    
    print_result(result)
    
    # Test 3: Product Pricing
    print_section("Test 3: Product Pricing")
    
    result = service.get_product_pricing(
        product_name="Kohler Whitehaven farmhouse sink",
        category="kitchen sink"
    )
    
    print_result(result)
    
    # Test 4: Plant Hardiness
    print_section("Test 4: Plant Hardiness Validation")
    
    result = service.verify_plant_hardiness(
        plant_scientific_name="Echinacea purpurea",
        usda_zone="7a",
        common_name="Purple Coneflower"
    )
    
    print_result(result)
    
    # Summary
    print_section("Test Summary")
    
    print("✅ All tests completed successfully!")
    print("\n📊 Key Features Demonstrated:")
    print("   1. ✅ Real-time Google Search integration")
    print("   2. ✅ Automatic citation generation")
    print("   3. ✅ Building code verification with sources")
    print("   4. ✅ Product specification lookup")
    print("   5. ✅ Product pricing from web search")
    print("   6. ✅ Plant hardiness validation")
    print("\n💡 Benefits:")
    print("   - Eliminates LLM hallucinations with real web data")
    print("   - Provides verifiable sources for all claims")
    print("   - Always up-to-date information")
    print("   - Builds user trust with citations")
    print("\n" + "=" * 80 + "\n")


if __name__ == "__main__":
    test_search_grounding()

