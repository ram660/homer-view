"""
Generate step-by-step images for repair instructions using DIY Guide Agent.
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
import logging
import base64

from adk_agents.sub_agents import diy_guide_agent
from services.image_generation_service import image_generation_service

logger = logging.getLogger(__name__)

router = APIRouter()


class StepImageRequest(BaseModel):
    """Request for generating step images."""
    problem_description: str
    likely_cause: str
    problem_type: str
    steps: List[Dict[str, Any]]  # List of step objects with instruction, image_description, etc.
    user_image_base64: Optional[str] = None  # Original problem image for context


class StepImageResponse(BaseModel):
    """Response with generated step images."""
    step_number: int
    image_url: str
    image_description: str


@router.post("/generate-step-images")
async def generate_step_images(request: StepImageRequest) -> Dict[str, Any]:
    """
    Generate images for each repair step using the DIY Guide Agent.
    
    Uses the full session context to create relevant, detailed visual guides.
    Leverages the existing diy_guide_agent which specializes in step-by-step
    instructional content.
    """
    try:
        logger.info(f"🎨 Generating images for {len(request.steps)} steps using DIY Guide Agent")
        
        generated_images = []
        
        for idx, step in enumerate(request.steps, 1):
            step_instruction = step.get('instruction', '')
            image_description = step.get('image_description', '')
            
            if not image_description:
                logger.warning(f"Step {idx} has no image description, skipping")
                continue
            
            # Build comprehensive prompt with full repair context for DIY guide agent
            image_prompt = f"""Generate a clear, professional instructional photo for this home repair step.

REPAIR CONTEXT:
Problem: {request.problem_description}
Issue: {request.likely_cause}
Category: {request.problem_type}

STEP {idx} of {len(request.steps)}: {step_instruction}

VISUAL INSTRUCTION:
{image_description}

REQUIREMENTS:
- Photorealistic and professional quality
- Clear focus on the specific repair action
- Show hands performing the task where relevant
- Include necessary tools in frame
- Well-lit with good visibility
- Educational and easy to understand
- Appropriate safety equipment visible (gloves, safety glasses, etc.)
- Clean, organized workspace
- Annotate key elements if helpful

Style: Professional home improvement tutorial photography, similar to This Old House or Bob Vila quality.
"""
            
            logger.info(f"🎨 Generating image for step {idx}/{len(request.steps)}: {step_instruction[:60]}...")
            
            try:
                # Use image generation service (same as used by DIY guide)
                result = await image_generation_service.generate_from_text(
                    text_prompt=image_prompt,
                    creativity=0.4,  # Lower creativity for more accurate instructional content
                    resolution="1024x1024"
                )
                
                if result.get('generated_images') and len(result['generated_images']) > 0:
                    image_bytes = result['generated_images'][0]
                    image_base64 = base64.b64encode(image_bytes).decode('utf-8')
                    image_url = f"data:image/png;base64,{image_base64}"
                    
                    generated_images.append({
                        "step_number": idx,
                        "image_url": image_url,
                        "image_description": image_description
                    })
                    
                    logger.info(f"✅ Generated image for step {idx}")
                else:
                    logger.warning(f"⚠️ No image generated for step {idx}")
                    
            except Exception as e:
                logger.error(f"❌ Failed to generate image for step {idx}: {e}")
                # Continue with other steps even if one fails
                continue
        
        logger.info(f"✅ Generated {len(generated_images)}/{len(request.steps)} step images")
        
        return {
            "success": True,
            "images": generated_images,
            "total_generated": len(generated_images),
            "total_requested": len(request.steps)
        }
        
    except Exception as e:
        logger.error(f"❌ Step image generation failed: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))

