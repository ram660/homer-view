"""
API endpoints for serving and manipulating generated images.
"""

from fastapi import APIRouter, HTTPException, File, UploadFile, Form
from fastapi.responses import Response, StreamingResponse
from typing import Optional
import logging
from io import BytesIO

from utils.image_utils import save_generated_image, load_generated_image
from adk_agents.visual_transformation_agent import VisualTransformationAgent
from adk_config import get_gemini_image_client

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/v1/images", tags=["images"])


@router.get("/{session_id}/{image_type}")
async def get_generated_image(session_id: str, image_type: str = "after"):
    """
    Retrieve a generated image.
    
    Args:
        session_id: Session identifier
        image_type: Type of image (e.g., "after", "before", "variation")
        
    Returns:
        Image as JPEG
    """
    image_bytes = load_generated_image(session_id, image_type)
    
    if not image_bytes:
        raise HTTPException(status_code=404, detail=f"Image not found: {session_id}/{image_type}")
    
    return Response(content=image_bytes, media_type="image/jpeg")


@router.post("/transform")
async def transform_image(
    image: UploadFile = File(...),
    style: str = Form(...),
    lighting: str = Form("real_estate"),
    camera: str = Form("eye_level")
):
    """
    Generate a transformation of an uploaded image with comprehensive metadata.
    
    Args:
        image: Image file to transform
        style: Style description (e.g., "Modern Farmhouse")
        lighting: Lighting preset
        camera: Camera preset
        
    Returns:
        JSON with transformed image (base64), spatial analysis, detected objects/materials, and transformation metadata
    """
    try:
        # Read uploaded image
        image_bytes = await image.read()
        
        # Initialize transformation agent (image API requires v1beta)
        gemini_client = get_gemini_image_client()
        agent = VisualTransformationAgent(gemini_client)
        
        # Generate transformation with full metadata
        result = await agent.generate_transformation(
            original_image=image_bytes,
            style_prompt=style,
            lighting_preset=lighting,
            camera_preset=camera
        )
        
        if not result or not result.get("image_bytes"):
            raise HTTPException(status_code=500, detail="Transformation failed")
        
        # Convert image bytes to base64 for JSON response
        import base64
        image_base64 = base64.b64encode(result["image_bytes"]).decode('utf-8')
        
        return {
            "transformed_image": f"data:image/jpeg;base64,{image_base64}",
            "spatial_analysis": result.get("spatial_analysis", {}),
            "detected_objects": result.get("detected_objects", []),
            "materials_detected": result.get("materials_detected", []),
            "colors_detected": result.get("colors_detected", []),
            "transformation_metadata": result.get("transformation_metadata", {})
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Transform endpoint failed: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Transform endpoint failed")


@router.post("/inpaint")
async def inpaint_element(
    image: UploadFile = File(...),
    element: str = Form(...),
    material: str = Form(...)
):
    """
    Replace a specific element in an image.
    
    Args:
        image: Original image
        element: Element to replace (e.g., "floor", "cabinets")
        material: Material key or description
        
    Returns:
        Modified image
    """
    try:
        image_bytes = await image.read()
        
        gemini_client = get_gemini_image_client()
        agent = VisualTransformationAgent(gemini_client)
        
        result_bytes = await agent.inpaint_element(
            image=image_bytes,
            element_description=element,
            replacement_material=material
        )
        
        if not result_bytes:
            raise HTTPException(status_code=500, detail="In-painting failed")
        
        return StreamingResponse(
            BytesIO(result_bytes),
            media_type="image/jpeg"
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Inpaint endpoint failed: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Inpaint endpoint failed")
