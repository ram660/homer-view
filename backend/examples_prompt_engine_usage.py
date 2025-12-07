"""
Example Usage: Advanced Prompt Engine Integration
Demonstrates how to use the new generate_with_mode method
"""

import asyncio
from services.image_generation_service import image_generation_service
from services.context_cache_manager import context_cache_manager
from models.prompt_models import PromptMode

async def example_renovation_mode():
    """Example: Renovation mode with material swap"""
    
    print("\n" + "="*60)
    print("EXAMPLE 1: Renovation Mode - Material Swap")
    print("="*60)
    
    # User uploads a photo of their living room
    # with open("user_living_room.jpg", "rb") as f:
    #     room_image = f.read()
    
    # For demo, using None (in production, would be actual image bytes)
    room_image = None
    
    description = "Show me what honey oak herringbone flooring would look like"
    
    context = {
        "room_type": "living room",
        "preserve": ["sofa", "coffee table", "windows", "wall color"],
        "change": ["flooring"]
    }
    
    result = await image_generation_service.generate_with_mode(
        description=description,
        input_image_bytes=room_image,
        session_id="user_123",
        context=context
        # mode will be auto-classified as RENOVATION
    )
    
    print(f"\n✓ Generated {len(result['generated_images'])} images")
    print(f"  Mode: {result['mode']}")
    print(f"  Confidence: {result['confidence']:.0%}")
    print(f"  Metadata: {result['metadata']}")


async def example_technical_repair_mode():
    """Example: Technical Repair mode with safety labels"""
    
    print("\n" + "="*60)
    print("EXAMPLE 2: Technical Repair Mode - Electrical")
    print("="*60)
    
    description = "How to wire a GFCI outlet in a bathroom"
    
    context = {
        "category": "electrical",
        "equipment": "GFCI outlet",
        "instructions": [
            "Turn off power at breaker",
            "Connect black wire to brass screw",
            "Connect white wire to silver screw",
            "Connect green ground wire"
        ],
        "parts": [
            {"name": "Hot wire", "label": "Black"},
            {"name": "Neutral wire", "label": "White"},
            {"name": "Ground wire", "label": "Green"}
        ]
    }
    
    result = await image_generation_service.generate_with_mode(
        description=description,
        context=context,
        use_grounding=True  # Will search for GFCI wiring specs
    )
    
    print(f"\n✓ Generated {len(result['generated_images'])} images")
    print(f"  Mode: {result['mode']}")
    print(f"  Safety Warnings: {result['metadata']['safety_warnings']}")
    print(f"  Requires Human Review: {result['metadata']['requires_human_review']}")


async def example_diy_assembly_mode():
    """Example: DIY Assembly mode with parts labeling"""
    
    print("\n" + "="*60)
    print("EXAMPLE 3: DIY Assembly Mode - Furniture")
    print("="*60)
    
    description = "Step-by-step assembly of an office chair"
    
    context = {
        "project_type": "furniture",
        "parts_list": [
            {"name": "Seat", "quantity": 1},
            {"name": "Backrest", "quantity": 1},
            {"name": "Legs", "quantity": 5},
            {"name": "Screws", "quantity": 20}
        ]
    }
    
    result = await image_generation_service.generate_with_mode(
        description=description,
        context=context,
        mode=PromptMode.DIY_ASSEMBLY  # Explicit mode override
    )
    
    print(f"\n✓ Generated {len(result['generated_images'])} images")
    print(f"  Mode: {result['mode']}")
    print(f"  Confidence: {result['confidence']:.0%}")


async def example_with_context_caching():
    """Example: Using context caching for cost reduction"""
    
    print("\n" + "="*60)
    print("EXAMPLE 4: Context Caching - 90% Cost Reduction")
    print("="*60)
    
    # User uploads reference images of their tools/materials
    # tool_photos = [
    #     open("dewalt_drill.jpg", "rb").read(),
    #     open("oak_flooring_sample.jpg", "rb").read(),
    #     open("subway_tile.jpg", "rb").read()
    # ]
    
    # For demo
    tool_photos = [b"mock_image_1", b"mock_image_2", b"mock_image_3"]
    
    # Cache the references
    cache_info = context_cache_manager.cache_user_references(
        session_id="user_456",
        images=tool_photos,
        materials=[
            {"type": "oak flooring", "color": "honey"},
            {"type": "subway tile", "color": "white"}
        ]
    )
    
    print(f"\n✓ Created cache: {cache_info.cache_id}")
    print(f"  Tokens cached: {cache_info.token_count}")
    
    # Now generate 20 steps using the cache
    print("\n  Generating 20-step guide...")
    
    for step in range(1, 21):
        description = f"Step {step}: Install flooring plank {step}"
        
        result = await image_generation_service.generate_with_mode(
            description=description,
            session_id="user_456",
            cache_id=cache_info.cache_id,  # Reference cached materials
            context={"project_type": "flooring"}
        )
        
        if step == 1:
            print(f"    Step 1: Generated (full tokens)")
        elif step == 20:
            print(f"    Step 20: Generated (using cached context)")
    
    # Get cost savings
    stats = context_cache_manager.get_cache_stats("user_456")
    print(f"\n✓ Cost Savings:")
    print(f"  Tokens saved: {stats['estimated_cost_savings']['tokens_saved']:,}")
    print(f"  Cost reduction: {stats['estimated_cost_savings']['reduction_percent']}%")
    print(f"  USD saved: ${stats['estimated_cost_savings']['cost_savings_usd']}")


async def example_landscaping_seasonal():
    """Example: Landscaping mode with seasonal progression"""
    
    print("\n" + "="*60)
    print("EXAMPLE 5: Landscaping Mode - Seasonal Progression")
    print("="*60)
    
    description = "Perennial garden bed with purple coneflowers and black-eyed susans"
    
    context = {
        "usda_zone": "5b",
        "plants": [
            {"name": "purple coneflower"},
            {"name": "black-eyed susan"}
        ]
    }
    
    # Generate for each season
    for season in ["spring", "summer", "fall", "winter"]:
        context["season"] = season
        
        result = await image_generation_service.generate_with_mode(
            description=description,
            context=context,
            mode=PromptMode.LANDSCAPING
        )
        
        print(f"\n  {season.capitalize()}: Generated {len(result['generated_images'])} images")


async def run_all_examples():
    """Run all examples"""
    
    print("\n" + "="*60)
    print("ADVANCED PROMPT ENGINE - USAGE EXAMPLES")
    print("="*60)
    
    try:
        await example_renovation_mode()
        await example_technical_repair_mode()
        await example_diy_assembly_mode()
        await example_with_context_caching()
        await example_landscaping_seasonal()
        
        print("\n" + "="*60)
        print("✓ ALL EXAMPLES COMPLETE")
        print("="*60)
        print("\nThe advanced prompt engine is integrated and ready to use!")
        
    except Exception as e:
        print(f"\n✗ Example failed: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    # Note: These are demonstration examples
    # In production, you would provide actual image bytes
    
    print("\n" + "="*60)
    print("NOTE: Examples use mock data for demonstration")
    print("In production, pass actual image bytes and enable API")
    print("="*60)
    
    asyncio.run(run_all_examples())
