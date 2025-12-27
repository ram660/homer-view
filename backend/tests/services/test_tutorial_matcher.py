"""
Test script for IntelligentTutorialMatcher service.

Tests smart tutorial matching with realistic room data.
"""

import asyncio
import os
import json
from services.intelligent_tutorial_matcher import IntelligentTutorialMatcher


# Sample comprehensive room analysis data
SAMPLE_ROOM_ANALYSIS = {
    "room_type": "kitchen",
    "overall_room_value_estimate": 8000,
    "condition_assessment": {
        "overall_condition": "fair"
    },
    "materials": [
        {
            "surface": "flooring",
            "material": "linoleum",
            "color": "beige",
            "finish": "matte"
        },
        {
            "surface": "countertops",
            "material": "laminate",
            "color": "light gray",
            "finish": "glossy"
        },
        {
            "surface": "cabinets",
            "material": "particleboard",
            "color": "oak veneer",
            "finish": "satin"
        }
    ],
    "hazards": [
        {
            "type": "water damage",
            "location": "under sink",
            "severity": "MODERATE",
            "description": "Water stains visible"
        }
    ],
    "objects": [
        {"name": "upper cabinets", "condition": "fair", "location": "wall-mounted"},
        {"name": "lower cabinets", "condition": "fair", "location": "floor-mounted"},
        {"name": "sink", "condition": "good", "location": "countertop"}
    ]
}

# Sample spatial analysis data
SAMPLE_SPATIAL_DATA = {
    "dimensions": {
        "width_m": 3.5,
        "length_m": 4.2,
        "ceiling_height_m": 2.7,
        "floor_area_m2": 14.7
    },
    "room_type": "kitchen",
    "confidence": 0.85,
    "method": "door_reference"
}


async def test_tutorial_matching():
    """Test finding tutorials for kitchen renovation."""
    print("=" * 70)
    print("Testing IntelligentTutorialMatcher")
    print("=" * 70)
    
    # Check for API key
    youtube_key = os.getenv('YOUTUBE_API_KEY')
    if not youtube_key:
        print("\n⚠️  YOUTUBE_API_KEY not set - will use mock data")
        print("Set environment variable for real YouTube search:\n")
        print("  $env:YOUTUBE_API_KEY = 'your-api-key'  # PowerShell")
        print("  export YOUTUBE_API_KEY=your-api-key   # Bash\n")
    else:
        print(f"\n✅ YouTube API key found: {youtube_key[:10]}...")
    
    # Initialize matcher
    matcher = IntelligentTutorialMatcher(youtube_api_key=youtube_key)
    
    # Test case: Kitchen cabinet painting
    user_goals = "paint kitchen cabinets white"
    
    print(f"\n📝 User's Goal: {user_goals}")
    print(f"🏠 Room: {SAMPLE_SPATIAL_DATA['dimensions']['floor_area_m2']:.1f}m² kitchen")
    print(f"📊 Condition: {SAMPLE_ROOM_ANALYSIS['condition_assessment']['overall_condition']}")
    print(f"⚠️  Hazards: {len(SAMPLE_ROOM_ANALYSIS['hazards'])} detected")
    
    print("\n🔍 Finding matching tutorials...")
    
    try:
        results = await matcher.find_best_tutorials(
            room_analysis=SAMPLE_ROOM_ANALYSIS,
            spatial_data=SAMPLE_SPATIAL_DATA,
            user_goals=user_goals,
            max_results=3
        )
        
        if not results:
            print("\n❌ No tutorials found")
            return
        
        print(f"\n✅ Found {len(results)} compatible tutorials\n")
        
        for i, tutorial in enumerate(results, 1):
            print("=" * 70)
            print(f"Tutorial #{i}")
            print("=" * 70)
            
            print(f"\n📺 Title: {tutorial['title']}")
            print(f"🔗 URL: {tutorial['url']}")
            print(f"👤 Channel: {tutorial['channel']}")
            
            # Compatibility score
            score = tutorial['compatibility_score']
            print(f"\n🎯 Compatibility Score: {score}/100")
            
            # Show score bar
            filled = '█' * (score // 5)
            empty = '░' * (20 - (score // 5))
            print(f"   [{filled}{empty}] {score}%")
            
            # Compatibility reasons
            print("\n📋 Why this tutorial matches:")
            for reason in tutorial['compatibility_reasons']:
                print(f"   {reason}")
            
            # Video analysis summary
            video_analysis = tutorial.get('video_analysis', {})
            if video_analysis:
                print("\n📊 Tutorial Details:")
                print(f"   Difficulty: {video_analysis.get('difficulty', 'N/A')}")
                print(f"   Estimated Time: {video_analysis.get('time_estimate', 'N/A')}")
                print(f"   Estimated Cost: {video_analysis.get('cost_estimate', 'N/A')}")
                
                tools = video_analysis.get('tools', [])
                if tools:
                    print(f"   Tools Needed: {len(tools)} items")
            
            # Personalized adjustments
            adjustments = tutorial.get('personalized_adjustments', {})
            if adjustments:
                print("\n🔧 Adjustments for Your Room:")
                
                # Material adjustments
                if adjustments.get('materials'):
                    print("\n   Materials:")
                    for mat in adjustments['materials'][:3]:  # Show first 3
                        print(f"   • {mat['name']}")
                        print(f"     Tutorial uses: {mat.get('video_quantity', 'N/A')}")
                        print(f"     You need: {mat.get('your_quantity', 'N/A')}")
                        print(f"     Why: {mat.get('reason', 'N/A')}")
                
                # Timeline adjustments
                if adjustments.get('timeline'):
                    extra_days = adjustments['timeline'].get('extra_days', 0)
                    if extra_days > 0:
                        print(f"\n   Timeline: Add {extra_days} extra day(s)")
                        print(f"   Reason: {adjustments['timeline'].get('reason', '')}")
                
                # Special notes
                if adjustments.get('special_notes'):
                    print("\n   ⚠️  Special Notes:")
                    for note in adjustments['special_notes']:
                        print(f"   {note}")
            
            print()  # Blank line between tutorials
    
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()


async def test_search_params():
    """Test search parameter generation."""
    print("\n" + "=" * 70)
    print("Testing Search Parameter Generation")
    print("=" * 70)
    
    matcher = IntelligentTutorialMatcher()
    
    # Test different scenarios
    scenarios = [
        {
            "name": "Small kitchen, beginner",
            "room_analysis": {
                "hazards": [{"severity": "MODERATE"}],
                "materials": [{"material": "laminate"}],
                "condition_assessment": {"overall_condition": "fair"}
            },
            "spatial_data": {
                "dimensions": {"floor_area_m2": 8}
            },
            "user_goals": "install new countertop"
        },
        {
            "name": "Large kitchen, advanced",
            "room_analysis": {
                "hazards": [],
                "materials": [{"material": "granite"}, {"material": "hardwood"}],
                "condition_assessment": {"overall_condition": "excellent"}
            },
            "spatial_data": {
                "dimensions": {"floor_area_m2": 25}
            },
            "user_goals": "renovate kitchen island"
        }
    ]
    
    for scenario in scenarios:
        print(f"\n📋 Scenario: {scenario['name']}")
        
        params = matcher._build_search_params(
            scenario['room_analysis'],
            scenario['spatial_data'],
            scenario['user_goals']
        )
        
        print(f"   Room Size: {params['room_size']}")
        print(f"   Skill Level: {params['skill_level']}")
        print(f"   Materials: {params.get('existing_materials', [])}")
        print(f"   Conditions: {params.get('special_conditions', [])}")
        
        smart_query = matcher._build_smart_query(params)
        print(f"   🔍 Smart Query: '{smart_query}'")


async def main():
    """Run all tests."""
    print("\n🧪 Intelligent Tutorial Matcher Test Suite\n")
    
    # Test 1: Search params
    await test_search_params()
    
    # Test 2: Full matching
    await test_tutorial_matching()
    
    print("\n" + "=" * 70)
    print("✅ Tests Complete")
    print("=" * 70)


if __name__ == "__main__":
    asyncio.run(main())
