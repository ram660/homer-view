"""
Design Router - Step Image Generation Endpoints
"""

from fastapi import APIRouter, HTTPException, Body
from pydantic import BaseModel
from typing import List, Optional
import logging
import base64

from services.step_image_generator import step_image_generator

router = APIRouter(prefix="/api/v1/design/images", tags=["step-images"])
logger = logging.getLogger(__name__)


class GenerateStepImageRequest(BaseModel):
    """Request to generate a single step visualization"""
    step_number: int
    step_title: str
    instructions: List[str]
    project_type: str
    context_image_base64: Optional[str] = None
    annotations: Optional[List[str]] = None
    dimensions: Optional[dict] = None  # {'width': int, 'height': int}
    mode: Optional[str] = None  # 'assembly', 'renovation', 'repair', 'landscaping'


class BatchGenerateStepImagesRequest(BaseModel):
    """Request to generate multiple step visualizations"""
    steps: List[dict]  # List of step dicts
    project_type: str
    context_image_base64: Optional[str] = None
    max_images: int = 6
    dimensions: Optional[dict] = None  # {'width': int, 'height': int}


@router.post("/generate-step-image")
async def generate_step_image(request: GenerateStepImageRequest):
    """
    Generate a visual illustration for a single DIY step.
    Uses Nano Banana Pro (4K quality).
    """
    try:
        logger.info(f"🎨 Generating image for Step {request.step_number}")
        
        # Convert base64 context image if provided
        context_image = None
        if request.context_image_base64:
            context_image = base64.b64decode(
                request.context_image_base64.split(',')[1]  # Remove data:image/png;base64, prefix
            )
        
        # Generate image with dimension preservation and mode detection
        image_data = await step_image_generator.generate_step_visualization(
            step_number=request.step_number,
            step_title=request.step_title,
            instructions=request.instructions,
            project_type=request.project_type,
            context_image=context_image,
            annotations=request.annotations,
            dimensions=request.dimensions,
            mode=request.mode
        )
        
        if image_data:
            return {
                "success": True,
                "step_number": request.step_number,
                "image_data": image_data,
                "message": "Step visualization generated successfully"
            }
        else:
            raise HTTPException(status_code=500, detail="Image generation failed")
            
    except Exception as e:
        logger.error(f"Error generating step image: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/batch-generate-step-images")
async def batch_generate_step_images(request: BatchGenerateStepImagesRequest):
    """
    Generate visual illustrations for multiple DIY steps concurrently.
    Intelligently selects the most important steps to visualize.
    """
    try:
        logger.info(f"🎨 Batch generating images for {len(request.steps)} steps")
        
        # Convert base64 context image if provided
        context_image = None
        if request.context_image_base64:
            context_image = base64.b64decode(
                request.context_image_base64.split(',')[1]
            )
        
        # Generate images for important steps with dimension preservation
        step_images = await step_image_generator.generate_batch_step_images(
            steps=request.steps,
            project_type=request.project_type,
            context_image=context_image,
            max_images=request.max_images,
            dimensions=request.dimensions
        )
        
        return {
            "success": True,
            "total_steps": len(request.steps),
            "images_generated": len(step_images),
            "step_images": step_images,  # {step_number: image_data}
            "message": f"Generated {len(step_images)} step visualizations"
        }
        
    except Exception as e:
        logger.error(f"Error in batch image generation: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/create-before-after")
async def create_before_after_comparison(
    before_image: str = Body(..., embed=True),
    after_image: str = Body(..., embed=True)
):
    """
    Create a side-by-side before/after comparison image.
    """
    try:
        # Decode base64 images
        before_bytes = base64.b64decode(before_image.split(',')[1])
        after_bytes = base64.b64decode(after_image.split(',')[1])
        
        # Create comparison
        comparison_image = step_image_generator.create_before_after_comparison(
            before_image=before_bytes,
            after_image=after_bytes
        )
        
        if comparison_image:
            return {
                "success": True,
                "comparison_image": comparison_image
            }
        else:
            raise HTTPException(status_code=500, detail="Comparison creation failed")
            
    except Exception as e:
        logger.error(f"Error creating before/after: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))
