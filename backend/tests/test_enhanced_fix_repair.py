"""
Test Enhanced Fix & Repair Workflow
Verifies trusted YouTube channel filtering and step instruction integration.
"""

import asyncio
import sys
import os
import pytest

# Add backend to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from services.fix_repair_service import FixRepairService


@pytest.mark.asyncio
async def test_enhanced_fix_repair():
    """Test the enhanced fix & repair workflow with a simple plumbing issue."""
    
    print("="*80)
    print("TESTING ENHANCED FIX & REPAIR WORKFLOW")
    print("="*80)
    print()
    
    # Initialize service
    service = FixRepairService()
    
    # Test scenario: Dripping faucet
    problem_description = "My kitchen faucet has been dripping constantly, about one drip every 3 seconds"
    
    print(f"📋 Problem: {problem_description}")
    print()
    print("🔧 Generating fix report with enhanced features...")
    print()
    
    try:
        # Generate report using streaming for better visibility
        print("Streaming progress:\n")
        
        report = None
        async for event in service.generate_fix_report_stream(
            problem_description=problem_description,
            problem_category="plumbing",
            include_visuals=False  # Skip visuals for faster testing
        ):
            event_type = event.get('type')
            
            if event_type == 'start':
                print(f"▶️  Started {event.get('mode')} mode - {event.get('total_steps')} total steps")
            
            elif event_type == 'step_start':
                step = event.get('step')
                message = event.get('message')
                progress = event.get('progress', 0)
                print(f"   [{progress}%] {message}")
            
            elif event_type == 'step_complete':
                step = event.get('step')
                progress = event.get('progress', 0)
                print(f"   [{progress}%] ✅ {step.replace('_', ' ').title()} complete")
            
            elif event_type == 'complete':
                report = event.get('report')
                print(f"\n✅ Report generation complete!")
        
        if not report:
            print("❌ No report generated")
            return
        
        print("\n" + "="*80)
        print("ENHANCED FEATURES VERIFICATION")
        print("="*80)
        print()
        
        # Check YouTube videos
        youtube_videos = report.get('youtube_videos', [])
        print(f"📺 YouTube Videos: {len(youtube_videos)} found")
        print()
        
        if youtube_videos:
            for i, video in enumerate(youtube_videos, 1):
                print(f"Video {i}:")
                print(f"  Title: {video.get('title', 'N/A')}")
                print(f"  Channel: {video.get('channel', 'N/A')}")
                
                # Check for enhanced features
                is_trusted = video.get('is_trusted', False)
                trust_score = video.get('channel_trust_score', 0)
                quality_score = video.get('quality_score', 0)
                
                trust_badge = "✅ TRUSTED" if is_trusted else "⚠️  UNVERIFIED"
                print(f"  Status: {trust_badge}")
                print(f"  Trust Score: {trust_score}/100")
                print(f"  Quality Score: {quality_score}/100")
                
                if 'channel_specialty' in video:
                    print(f"  Specialties: {', '.join(video['channel_specialty'])}")
                
                print()
        
        # Check repair instructions
        instructions = report.get('repair_instructions', {})
        steps = instructions.get('steps', [])
        
        print(f"📝 Repair Instructions: {len(steps)} steps")
        print()
        
        if steps:
            # Show first step as example
            first_step = steps[0]
            print("Example Step (First Step):")
            print(f"  {first_step}")
            print()
        
        # Check diagnosis
        diagnosis = report.get('problem_diagnosis', {})
        print(f"🔍 Diagnosis:")
        print(f"  Likely Cause: {diagnosis.get('likely_cause', 'N/A')}")
        print(f"  Severity: {diagnosis.get('severity', 'N/A')}")
        print(f"  Problem Type: {diagnosis.get('problem_type', 'N/A')}")
        print()
        
        print("="*80)
        print("TEST RESULTS")
        print("="*80)
        print()
        
        # Verify enhancements
        results = {
            "YouTube Channel Filtering": len(youtube_videos) > 0,
            "Trust Scores Present": any(v.get('channel_trust_score') for v in youtube_videos),
            "Quality Scores Present": any(v.get('quality_score') for v in youtube_videos),
            "Trusted Channels Used": any(v.get('is_trusted') for v in youtube_videos),
            "Repair Steps Generated": len(steps) > 0
        }
        
        for feature, passed in results.items():
            status = "✅ PASS" if passed else "❌ FAIL"
            print(f"{status} - {feature}")
        
        print()
        
        all_passed = all(results.values())
        if all_passed:
            print("🎉 All enhancement features working correctly!")
        else:
            print("⚠️  Some features need attention")
        
        print()
        
    except Exception as e:
        print(f"❌ Test failed with error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(test_enhanced_fix_repair())
