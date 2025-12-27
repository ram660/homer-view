"""
Test script for Nano Banana (Gemini 2.5 Flash Image) integration.
Run this to verify the VisualTransformationAgent is working.
"""

import asyncio
import logging
from pathlib import Path

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


async def test_transformation():
    """Test basic transformation capability."""
    try:
        from adk_agents.visual_transformation_agent import VisualTransformationAgent
        from adk_config import get_gemini_image_client
        
        logger.info("🧪 Testing Nano Banana Integration...")
        
        # Initialize
        client = get_gemini_image_client()
        agent = VisualTransformationAgent(client)
        
        # Load test image (replace with your own)
        test_image_path = "test_kitchen.jpg"  # Put a test image here
        if not Path(test_image_path).exists():
            logger.error(f"❌ Test image not found: {test_image_path}")
            logger.info("Please provide a test kitchen image as 'test_kitchen.jpg'")
            return
        
        with open(test_image_path, "rb") as f:
            image_bytes = f.read()
        
        logger.info(f"📸 Loaded test image ({len(image_bytes) // 1024} KB)")
        
        # Generate transformation
        logger.info("🎨 Generating 'Modern Farmhouse' transformation...")
        result_bytes = await agent.generate_transformation(
            original_image=image_bytes,
            style_prompt="Modern Farmhouse with navy blue cabinets, white subway tile backsplash, and brass hardware",
            lighting_preset="real_estate",
            camera_preset="eye_level"
        )
        
        if result_bytes:
            # Save result
            output_path = "test_result_after.jpg"
            with open(output_path, "wb") as f:
                f.write(result_bytes)
            
            logger.info(f"✅ Transformation successful!")
            logger.info(f"📁 Saved to: {output_path} ({len(result_bytes) // 1024} KB)")
            logger.info("\n🎉 Nano Banana integration is working!")
        else:
            logger.error("❌ Transformation returned no image")
            
    except ImportError as e:
        logger.error(f"❌ Import error: {e}")
        logger.info("Make sure all dependencies are installed")
    except Exception as e:
        logger.error(f"❌ Test failed: {e}", exc_info=True)


async def test_inpainting():
    """Test in-painting (changing specific element)."""
    try:
        from adk_agents.visual_transformation_agent import VisualTransformationAgent
        from adk_config import get_gemini_image_client
        
        logger.info("\n🧪 Testing In-Painting...")
        
        client = get_gemini_image_client()
        agent = VisualTransformationAgent(client)
        
        test_image_path = "test_kitchen.jpg"
        if not Path(test_image_path).exists():
            logger.warning("⚠️ Test image not found, skipping in-painting test")
            return
        
        with open(test_image_path, "rb") as f:
            image_bytes = f.read()
        
        logger.info("🖌️ Replacing floor with white oak...")
        result_bytes = await agent.inpaint_element(
            image=image_bytes,
            element_description="floor",
            replacement_material="wood_oak_matte"
        )
        
        if result_bytes:
            with open("test_inpaint_floor.jpg", "wb") as f:
                f.write(result_bytes)
            logger.info(f"✅ In-painting successful! Saved to test_inpaint_floor.jpg")
        else:
            logger.error("❌ In-painting failed")
            
    except Exception as e:
        logger.error(f"❌ In-painting test failed: {e}", exc_info=True)


async def check_model_availability():
    """Check if Gemini 2.5 Flash Image is available."""
    try:
        from adk_config import get_gemini_image_client
        
        logger.info("\n🔍 Checking Gemini model availability...")
        
        client = get_gemini_image_client()
        models = client.models.list()
        
        image_models = []
        for model in models:
            if "image" in model.name.lower() or "flash" in model.name.lower():
                image_models.append(model.name)
                logger.info(f"  ✅ {model.name}")
        
        if "gemini-2.5-flash-image" in [m.lower() for m in image_models]:
            logger.info("\n🎉 Gemini 2.5 Flash Image is available!")
        else:
            logger.warning("\n⚠️ Gemini 2.5 Flash Image not found in model list")
            logger.info("Available models with 'image' or 'flash':")
            for m in image_models:
                logger.info(f"  - {m}")
                
    except Exception as e:
        logger.error(f"❌ Model check failed: {e}", exc_info=True)


async def main():
    """Run all tests."""
    logger.info("="*60)
    logger.info("NANO BANANA INTEGRATION TEST SUITE")
    logger.info("="*60)
    
    await check_model_availability()
    await test_transformation()
    await test_inpainting()
    
    logger.info("\n" + "="*60)
    logger.info("TEST SUITE COMPLETE")
    logger.info("="*60)


if __name__ == "__main__":
    asyncio.run(main())
