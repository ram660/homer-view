"""
Example: Fix & Repair Workflow Enhancement Demo

Demonstrates how the enhanced step-by-step instructions and 
trusted YouTube channel filtering work together.
"""

import asyncio
from services.step_instruction_templates import StepInstructionTemplates
from services.enhanced_youtube_service import enhanced_youtube_service


async def demo_enhanced_fix_repair_workflow():
    """
    Demonstrate the enhanced Fix & Repair workflow with:
    1. Structured step-by-step instructions
    2. Trusted YouTube video recommendations
    """
    
    print("="*80)
    print("ENHANCED FIX & REPAIR WORKFLOW DEMONSTRATION")
    print("="*80)
    print()
    
    # =========================================================================
    # SCENARIO: User has a dripping kitchen faucet
    # =========================================================================
    
    problem_description = "My kitchen faucet has been dripping constantly for the past week"
    diagnosis = {
        "likely_cause": "worn washer or cartridge",
        "severity": "minor",
        "category": "plumbing"
    }
    
    print(f"📋 Problem: {problem_description}")
    print(f"🔍 Diagnosis: {diagnosis['likely_cause']}")
    print(f"📊 Severity: {diagnosis['severity']}")
    print(f"🏷️  Category: {diagnosis['category']}")
    print()
    
    # =========================================================================
    # PART 1: Generate Enhanced Step-by-Step Instructions
    # =========================================================================
    
    print("="*80)
    print("PART 1: ENHANCED STEP-BY-STEP INSTRUCTIONS")
    print("="*80)
    print()
    
    # Define the main repair steps (these would come from AI analysis)
    repair_steps = [
        {
            "title": "Remove the Faucet Handle",
            "instructions": [
                "Locate the decorative cap on top of the handle and pry it off gently",
                "Find the screw underneath and use the appropriate screwdriver",
                "Remove the screw completely and set it in your parts container",
                "Pull the handle straight up firmly but gently to remove it",
                "Inspect the cartridge or valve stem that's now exposed"
            ],
            "difficulty": "easy",
            "estimated_time": 10,
            "tools": ["flathead screwdriver", "Phillips screwdriver", "small container"],
            "materials": [],
            "visual_checkpoint": "Handle is removed cleanly, revealing the valve assembly underneath. All parts are accounted for.",
            "common_mistakes": [
                "Forcing the handle and breaking the internal mechanism",
                "Losing the small screw down the drain",
                "Not identifying screw type before starting"
            ],
            "pro_tips": [
                "Take a photo with your phone before removing anything",
                "Cover the drain with a towel to catch dropped parts",
                "If handle won't budge, try wiggling while pulling up"
            ],
            "image_prompt": "Close-up of kitchen faucet handle being removed, showing exposed cartridge underneath"
        },
        {
            "title": "Identify and Remove the Old Cartridge/Washer",
            "instructions": [
                "Identify your faucet type (compression, cartridge, ball, or ceramic disk)",
                "Use pliers or wrench to remove the packing nut if present",
                "Carefully extract the old cartridge or unscrew the valve stem",
                "Inspect the old part for wear, cracks, or mineral buildup",
                "Note the orientation of the cartridge before removal"
            ],
            "difficulty": "medium",
            "estimated_time": 15,
            "tools": ["adjustable wrench", "pliers", "flashlight"],
            "materials": [],
            "visual_checkpoint": "Old cartridge/washer is removed and you can see clear signs of wear such as cracks, hardening, or mineral deposits.",
            "common_mistakes": [
                "Not noting the cartridge orientation (can install backwards)",
                "Using too much force and damaging the faucet body",
                "Mixing up parts if doing multiple faucets"
            ],
            "pro_tips": [
                "Take the old cartridge to the hardware store for exact match",
                "Clean any mineral buildup from the faucet body while open",
                "Check manufacturer website for your faucet model's parts"
            ],
            "image_prompt": "Worn faucet cartridge being removed with pliers, showing visible wear and mineral deposits"
        },
        {
            "title": "Install the New Cartridge/Washer",
            "instructions": [
                "Compare new and old parts to confirm they match exactly",
                "Apply a thin layer of plumber's grease to all rubber O-rings",
                "Insert the new cartridge in the same orientation as the old one",
                "Ensure it's fully seated - you should feel it click into place",
                "Replace the packing nut and tighten snugly (don't overtighten)"
            ],
            "difficulty": "medium",
            "estimated_time": 15,
            "tools": ["adjustable wrench", "pliers"],
            "materials": ["new cartridge or washer", "plumber's grease"],
            "visual_checkpoint": "New cartridge is properly seated, greased O-rings are visible, and packing nut is hand-tight plus a quarter turn.",
            "common_mistakes": [
                "Installing cartridge backwards (won't seal properly)",
                "Skipping the plumber's grease (causes premature wear)",
                "Overtightening and cracking the plastic cartridge"
            ],
            "pro_tips": [
                "Plumber's grease is crucial - don't skip this step",
                "Hand-tight plus 1/4 turn is usually perfect",
                "Some cartridges have an arrow showing correct orientation"
            ],
            "image_prompt": "New faucet cartridge being installed with plumber's grease visible on O-rings, arrows showing correct orientation"
        },
        {
            "title": "Reassemble the Faucet Handle",
            "instructions": [
                "Reference your photo from disassembly",
                "Slide the handle back onto the valve stem or cartridge",
                "Align the handle to the desired 'off' position",
                "Replace and tighten the handle screw securely",
                "Snap the decorative cap back into place"
            ],
            "difficulty": "easy",
            "estimated_time": 5,
            "tools": ["screwdriver"],
            "materials": [],
            "visual_checkpoint": "Handle is firmly attached, aligned properly in the off position, and decorative cap is flush with the handle.",
            "common_mistakes": [
                "Not aligning handle properly (hot/cold backwards)",
                "Stripping the screw by using wrong size driver",
                "Forgetting to snap on the decorative cap"
            ],
            "pro_tips": [
                "Test the handle motion before fully tightening the screw",
                "Make sure the handle turns smoothly through full range",
                "Decorative cap should snap on easily - don't force it"
            ],
            "image_prompt": "Faucet handle being reattached, showing proper alignment and screw being tightened"
        }
    ]
    
    # Generate the complete step sequence
    steps = StepInstructionTemplates.generate_step_sequence(
        category=diagnosis['category'],
        problem_description=problem_description,
        likely_cause=diagnosis['likely_cause'],
        repair_steps=repair_steps,
        difficulty="medium"
    )
    
    # Display the steps in a user-friendly format
    total_time = sum(step.estimated_time_minutes for step in steps)
    print(f"📝 Generated {len(steps)} steps")
    print(f"⏱️  Total estimated time: {total_time} minutes ({total_time // 60}h {total_time % 60}m)")
    print()
    
    for i, step in enumerate(steps, 1):
        print(f"\n{'='*80}")
        print(f"STEP {step.step_number}: {step.title}")
        print(f"{'='*80}")
        print(f"⏱️  Time: {step.estimated_time_minutes} minutes")
        print(f"📊 Difficulty: {step.difficulty.upper()}")
        print()
        
        if step.safety_warnings:
            print("⚠️  SAFETY WARNINGS:")
            for warning in step.safety_warnings:
                print(f"   • {warning}")
            print()
        
        print("📋 INSTRUCTIONS:")
        for j, instruction in enumerate(step.instructions, 1):
            print(f"   {j}. {instruction}")
        print()
        
        if step.tools_needed:
            print(f"🔧 Tools Needed: {', '.join(step.tools_needed)}")
        if step.materials_needed:
            print(f"📦 Materials: {', '.join(step.materials_needed)}")
        if step.tools_needed or step.materials_needed:
            print()
        
        print(f"✅ VISUAL CHECKPOINT:")
        print(f"   {step.visual_checkpoint}")
        print()
        
        if step.common_mistakes:
            print("❌ COMMON MISTAKES TO AVOID:")
            for mistake in step.common_mistakes:
                print(f"   • {mistake}")
            print()
        
        if step.pro_tips:
            print("💡 PRO TIPS:")
            for tip in step.pro_tips:
                print(f"   • {tip}")
            print()
    
    # =========================================================================
    # PART 2: Get Trusted YouTube Video Recommendations
    # =========================================================================
    
    print("\n" + "="*80)
    print("PART 2: TRUSTED YOUTUBE VIDEO RECOMMENDATIONS")
    print("="*80)
    print()
    
    # Search for relevant videos using trusted channel filtering
    search_query = f"fix {diagnosis['likely_cause']} kitchen faucet repair"
    print(f"🔍 Searching: '{search_query}'")
    print(f"🏷️  Category: {diagnosis['category']}")
    print()
    
    videos = await enhanced_youtube_service.search_videos_with_channel_filter(
        query=search_query,
        category=diagnosis['category'],
        max_results=5
    )
    
    print(f"📺 Found {len(videos)} video(s)")
    print()
    
    for i, video in enumerate(videos, 1):
        print(f"\n{'-'*80}")
        print(f"VIDEO #{i}")
        print(f"{'-'*80}")
        print(f"🎬 Title: {video['title']}")
        print(f"👤 Channel: {video['channel']}")
        
        is_trusted = video.get('is_trusted', False)
        trust_score = video.get('channel_trust_score', 50)
        quality_score = video.get('quality_score', 50)
        
        trust_badge = "✅ TRUSTED" if is_trusted else "⚠️  UNVERIFIED"
        print(f"🏅 Status: {trust_badge}")
        print(f"📊 Trust Score: {trust_score}/100")
        print(f"⭐ Quality Score: {quality_score}/100")
        print(f"🔗 URL: {video['url']}")
        
        if 'channel_specialty' in video:
            print(f"🎯 Specialty: {', '.join(video['channel_specialty'])}")
        
        print()
    
    # =========================================================================
    # SUMMARY
    # =========================================================================
    
    print("\n" + "="*80)
    print("WORKFLOW ENHANCEMENT SUMMARY")
    print("="*80)
    print()
    print("✅ IMPROVEMENTS DEMONSTRATED:")
    print()
    print("1. 📝 Structured Step-by-Step Instructions:")
    print("   • Clear preparation, diagnosis, repair, test, and cleanup phases")
    print("   • Visual checkpoints after each step ('what success looks like')")
    print("   • Time estimates and difficulty ratings")
    print("   • Safety warnings integrated throughout")
    print("   • Common mistakes and pro tips for each step")
    print("   • Tool and material lists per step")
    print()
    print("2. 📺 Trusted YouTube Channel Filtering:")
    print("   • Videos filtered by category-specific trusted channels")
    print("   • Quality scoring based on channel trust, views, and relevance")
    print("   • Trust badges to help users identify reliable content")
    print("   • Fallback to general search if insufficient trusted videos")
    print()
    print("3. 🎯 User Experience Benefits:")
    print("   • More confidence with clear step validation")
    print("   • Better time planning with accurate estimates")
    print("   • Fewer mistakes with proactive warnings")
    print("   • More reliable video tutorials from known experts")
    print("   • Progressive learning with difficulty indicators")
    print()
    print("="*80)


if __name__ == "__main__":
    # Run the demonstration
    asyncio.run(demo_enhanced_fix_repair_workflow())
