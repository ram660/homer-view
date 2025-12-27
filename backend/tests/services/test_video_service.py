"""
Test VideoAnalysisService with real YouTube URLs.

Run with: python test_video_service.py
"""

import asyncio
import sys
import os

# Add backend to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from services.video_analysis_service import VideoAnalysisService


async def test_basic_analysis():
    """Test basic video analysis."""
    print("=" * 80)
    print("TEST 1: Basic Video Analysis")
    print("=" * 80)
    
    service = VideoAnalysisService()
    
    # Test with a kitchen renovation video
    test_url = "https://www.youtube.com/watch?v=dQw4w9WgXcQ"  # Replace with real DIY video
    
    print(f"\nAnalyzing: {test_url}")
    print("This may take 10-20 seconds...\n")
    
    try:
        result = await service.analyze_diy_video(test_url, use_flash=True)
        
        print("✅ Analysis complete!")
        print(f"\nTitle: {result.get('title', 'N/A')}")
        print(f"Difficulty: {result.get('difficulty', 'N/A')}")
        print(f"Time Estimate: {result.get('time_estimate', 'N/A')}")
        print(f"Cost Estimate: {result.get('cost_estimate', 'N/A')}")
        print(f"\nTimeline Steps: {len(result.get('timeline', []))}")
        print(f"Tools: {len(result.get('tools', []))}")
        print(f"Materials: {len(result.get('materials', []))}")
        print(f"Safety Warnings: {len(result.get('safety_warnings', []))}")
        
        if result.get('timeline'):
            print("\n--- First 3 Steps ---")
            for step in result['timeline'][:3]:
                print(f"  {step.get('sequence_number')}. [{step.get('start')}] {step.get('title')}")
        
        if result.get('safety_warnings'):
            print("\n--- Safety Warnings ---")
            for warning in result['safety_warnings']:
                print(f"  ⚠️ {warning}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error: {e}")
        return False


async def test_timeline_extraction():
    """Test detailed timeline extraction."""
    print("\n" + "=" * 80)
    print("TEST 2: Timeline Extraction")
    print("=" * 80)
    
    service = VideoAnalysisService()
    
    test_url = "https://www.youtube.com/watch?v=dQw4w9WgXcQ"  # Replace with real DIY video
    
    print(f"\nExtracting timeline from: {test_url}")
    print("This may take 10-20 seconds...\n")
    
    try:
        timeline = await service.extract_timeline_with_steps(test_url, use_flash=True)
        
        print(f"✅ Timeline extracted: {len(timeline)} steps")
        
        for step in timeline[:5]:  # Show first 5 steps
            print(f"\nStep {step.get('sequence_number')}:")
            print(f"  Time: {step.get('start')} - {step.get('end')}")
            print(f"  Title: {step.get('title')}")
            print(f"  Tools: {', '.join(step.get('tools', []))}")
            print(f"  Materials: {', '.join(step.get('materials', []))}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error: {e}")
        return False


async def test_timestamp_qa():
    """Test timestamp-based Q&A."""
    print("\n" + "=" * 80)
    print("TEST 3: Timestamp Q&A")
    print("=" * 80)
    
    service = VideoAnalysisService()
    
    test_url = "https://www.youtube.com/watch?v=dQw4w9WgXcQ"  # Replace with real DIY video
    timestamp = "2:15"
    question = "What tools are being used at this moment?"
    
    print(f"\nAsking about timestamp {timestamp}:")
    print(f"Question: \"{question}\"")
    print("This may take 5-10 seconds...\n")
    
    try:
        answer = await service.answer_timestamp_question(
            test_url,
            timestamp,
            question,
            use_flash=True
        )
        
        print(f"✅ Answer:\n{answer}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error: {e}")
        return False


async def main():
    """Run all tests."""
    print("\n🧪 Testing VideoAnalysisService")
    print("=" * 80)
    
    # Check API key
    if not os.getenv('GEMINI_API_KEY'):
        print("❌ ERROR: GEMINI_API_KEY environment variable not set!")
        print("\nPlease set it in your .env file or terminal:")
        print("  $env:GEMINI_API_KEY = 'your-api-key-here'")
        return
    
    print("✅ API Key found\n")
    
    # Run tests
    results = []
    
    results.append(await test_basic_analysis())
    results.append(await test_timeline_extraction())
    results.append(await test_timestamp_qa())
    
    # Summary
    print("\n" + "=" * 80)
    print("TEST SUMMARY")
    print("=" * 80)
    print(f"Tests passed: {sum(results)}/{len(results)}")
    
    if all(results):
        print("\n✅ All tests passed!")
    else:
        print("\n⚠️ Some tests failed")


if __name__ == "__main__":
    asyncio.run(main())
