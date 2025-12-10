"""
Design & Transformation Router
Handles image generation and room transformations using Gemini Nano Banana models
"""

from fastapi import APIRouter, UploadFile, File, HTTPException, Form, Body, Depends
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session
import logging
import base64
import json

from services.image_generation_service import image_generation_service

router = APIRouter(prefix="/api/v1/design", tags=["design"])
logger = logging.getLogger(__name__)


class TransformationRequest(BaseModel):
    """Request model for room transformation"""
    transformation_prompt: str
    style: Optional[str] = None
    resolution: str = "2048x2048"
    use_grounding: bool = True


class VariationRequest(BaseModel):
    """Request model for design variations"""
    variation_prompt: str
    count: int = 3


class TransformationCostRequest(BaseModel):
    """Request model for transformation cost analysis"""
    image: str  # Base64 encoded image
    prompt: str
    style: str = "modern"


@router.post("/transform")
async def transform_room(
    file: UploadFile = File(...),
    transformation_prompt: str = Form(...),
    style: Optional[str] = Form(None),
    resolution: str = Form("2048x2048"),
    use_grounding: bool = Form(True)
):
    """
    Generate professional room transformation using Nano Banana Pro
    
    - Supports up to 4K resolution
    - Google Search grounding for real-world accuracy
    - Thinking mode for complex compositions
    """
    try:
        image_bytes = await file.read()
        
        result = await image_generation_service.generate_room_transformation(
            input_image_bytes=image_bytes,
            transformation_prompt=transformation_prompt,
            style=style,
            resolution=resolution,
            use_grounding=use_grounding
        )
        
        # Ensure images are base64-encoded strings
        if "generated_images" in result:
            encoded_images = []
            for img in result["generated_images"]:
                if isinstance(img, bytes):
                    # Convert bytes to base64 string
                    encoded_images.append(base64.b64encode(img).decode('utf-8'))
                else:
                    # Already a string
                    encoded_images.append(img)
            result["generated_images"] = encoded_images
        
        return result
        
    except Exception as e:
        logger.error(f"Transformation error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/variations")
async def generate_variations(
    file: UploadFile = File(...),
    variation_prompt: str = Form(...),
    count: int = Form(3)
):
    """
    Generate quick design variations using Nano Banana (fast)
    
    - 1024x1024 resolution
    - Fast generation for interactive workflows
    - Multiple variations in one call
    """
    try:
        image_bytes = await file.read()
        
        variations = await image_generation_service.generate_design_variation(
            input_image_bytes=image_bytes,
            variation_prompt=variation_prompt,
            count=min(count, 5)  # Limit to 5 for performance
        )
        
        # Ensure variations are base64-encoded strings
        encoded_variations = []
        for img in variations:
            if isinstance(img, bytes):
                encoded_variations.append(base64.b64encode(img).decode('utf-8'))
            else:
                encoded_variations.append(img)
        
        return {"variations": encoded_variations, "count": len(encoded_variations)}
        
    except Exception as e:
        logger.error(f"Variation error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/analyze-transformation")
async def analyze_transformation(
    before_image: UploadFile = File(...),
    after_image: UploadFile = File(...),
    transformation_prompt: str = Form(...),
    style: str = Form("modern")
):
    """
    Analyze a transformation and provide renovation cost estimates
    
    Compares before and after images to determine:
    - Materials needed
    - Labor costs
    - Timeline estimate
    - Contractor types required
    """
    try:
        from services.transformation_cost_service import transformation_cost_service
        
        before_bytes = await before_image.read()
        after_bytes = await after_image.read()
        
        analysis = await transformation_cost_service.analyze_transformation(
            before_image=before_bytes,
            after_image=after_bytes,
            transformation_prompt=transformation_prompt,
            style=style
        )
        
        return analysis
        
    except Exception as e:
        logger.error(f"Transformation analysis error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/cost/analyze")
async def analyze_cost(request: TransformationCostRequest):
    """
    Analyze transformation costs from base64 image
    """
    try:
        from services.transformation_cost_service import transformation_cost_service
        import base64
        
        # Decode base64 image
        image_data = base64.b64decode(request.image)
        
        analysis = await transformation_cost_service.analyze_transformation_cost(
            image_data,
            request.prompt,
            request.style
        )
        
        return analysis
        
    except Exception as e:
        logger.error(f"Cost analysis failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/guide/generate")
async def generate_diy_guide(
    request: TransformationCostRequest, 
    materials: List[Dict[str, Any]] = Body(..., embed=True)
):
    """
    Generate a detailed DIY guide for the transformation
    """
    try:
        from agents.diy_thinking_agent import diy_thinking_agent
        from services.youtube_service import youtube_service
        
        # 1. Fetch relevant YouTube videos first
        # We use the prompt + top 3 materials for better search context
        material_names = [m.get('material', '') for m in materials[:3]]
        youtube_videos = await youtube_service.search_tutorial_videos(
            transformation_prompt=request.prompt,
            materials=material_names,
            max_results=3
        )
        
        # 2. Generate guide using agent with grounding + video context
        guide = await diy_thinking_agent.generate_guide(
            transformation_prompt=request.prompt,
            materials_list=materials,
            youtube_videos=youtube_videos
        )
        
        return guide
        
    except Exception as e:
        logger.error(f"DIY guide generation failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/guide/generate-stream")
async def generate_diy_guide_stream(
    files: List[UploadFile] = File(...),
    transformation_prompt: str = Form(...),
    project_type: str = Form("general"),
    materials: Optional[str] = Form(None),  # JSON string
    context: Optional[str] = Form(None),  # JSON string
    session_id: Optional[str] = Form(None)
):
    """
    Generate DIY guide with real-time streaming updates (SSE).
    
    **OPEN TO ALL USERS - NO AUTHENTICATION REQUIRED**
    
    - Supports multiple image uploads
    - Shows thinking process in real-time
    - Streams sections as they complete
    - Generates interactive UI components
    - Persists state to session if session_id provided
    
    Returns: Server-Sent Events stream
    """
    try:
        from agents.diy_thinking_agent import diy_thinking_agent
        from services.youtube_service import youtube_service
        from api.streaming_utils import stream_json_events
        from fastapi.responses import StreamingResponse
        
        # Read all uploaded images
        logger.info("\n" + "=" * 100)
        logger.info("📥 RECEIVED DIY GUIDE GENERATION REQUEST")
        logger.info("=" * 100)

        project_images = []
        for idx, file in enumerate(files):
            image_bytes = await file.read()
            project_images.append(image_bytes)
            logger.info(f"   📷 Image {idx + 1}: {file.filename} ({len(image_bytes)} bytes)")

        logger.info(f"📊 Request Details:")
        logger.info(f"   - Images: {len(project_images)}")
        logger.info(f"   - Project Type: {project_type}")
        logger.info(f"   - Prompt: {transformation_prompt}")
        logger.info(f"   - Session ID: {session_id or 'None'}")

        # Parse materials and context if provided
        materials_list = json.loads(materials) if materials else []
        context_dict = json.loads(context) if context else None
        logger.info(f"   - Materials: {len(materials_list)}")
        logger.info(f"   - Context: {list(context_dict.keys()) if context_dict else 'None'}")

        # Fetch YouTube tutorials
        material_names = [m.get('item', m.get('material', '')) for m in materials_list[:3]]
        youtube_videos = None
        logger.info(f"🎬 Fetching YouTube tutorials for: {material_names}")
        try:
            youtube_videos = await youtube_service.search_tutorial_videos(
                transformation_prompt=transformation_prompt,
                materials=material_names,
                max_results=3
            )
            logger.info(f"✅ Found {len(youtube_videos) if youtube_videos else 0} YouTube videos")
        except Exception as e:
            logger.warning(f"⚠️  Could not fetch YouTube videos: {str(e)}")

        logger.info("=" * 100 + "\n")

        # Create streaming generator
        logger.info("🚀 Starting streaming guide generation...")
        update_generator = diy_thinking_agent.generate_guide_streaming(
            project_images=project_images,
            transformation_prompt=transformation_prompt,
            project_type=project_type,
            materials_list=materials_list,
            context=context_dict,
            youtube_videos=youtube_videos,
            session_id=session_id
        )
        
        # Convert to SSE format
        sse_generator = stream_json_events(update_generator)
        
        # Return as streaming response
        return StreamingResponse(
            sse_generator,
            media_type="text/event-stream",
            headers={
                "Cache-Control": "no-cache",
                "Connection": "keep-alive",
                "X-Accel-Buffering": "no"  # Disable nginx buffering
            }
        )
        
    except HTTPException:
        # Re-raise HTTP exceptions
        raise
    except Exception as e:
        logger.error(f"Streaming DIY guide generation failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/guide/extract-dimensions")
async def extract_project_dimensions(
    files: List[UploadFile] = File(...),
    project_type: str = Form("general")
):
    """
    Extract dimensions from multiple project images.
    
    Useful for getting size estimates before full guide generation.
    """
    try:
        from agents.diy_thinking_agent import diy_thinking_agent
        
        # Read images
        project_images = []
        for file in files:
            image_bytes = await file.read()
            project_images.append(image_bytes)
        
        # Extract dimensions
        image_contexts, dimensions = await diy_thinking_agent.analyze_multi_image_context(
            project_images, project_type
        )
        
        return {
            "image_contexts": [ctx.dict() for ctx in image_contexts],
            "dimensions": dimensions.dict(),
            "num_images_processed": len(project_images)
        }
        
    except Exception as e:
        logger.error(f"Dimension extraction failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/guide/generate-with-transform")
async def generate_guide_with_transformation(
    files: List[UploadFile] = File(...),
    transformation_prompt: str = Form(...),
    project_type: str = Form("general"),
    materials: Optional[str] = Form(None),
    context: Optional[str] = Form(None),
    session_id: Optional[str] = Form(None)
):
    """
    TWO-PHASE DIY Guide Generation (Better UX)
    
    Phase 1 (Immediate): Returns transformation + spatial analysis
    Phase 2 (Background): Streams complete DIY guide
    
    This gives users instant visual feedback while the detailed guide
    generates in the background.
    
    Returns: SSE stream with two phases:
      1. transformation_ready event with before/after images + dimensions
      2. guide_section events as guide generates
      3. guide_complete event with full guide
    """
    try:
        from agents.diy_thinking_agent import diy_thinking_agent
        from services.youtube_service import youtube_service
        from services.image_generation_service import image_generation_service
        from api.streaming_utils import stream_json_events
        from fastapi.responses import StreamingResponse
        import asyncio
        
        # Read uploaded images
        project_images = []
        for file in files:
            image_bytes = await file.read()
            project_images.append(image_bytes)
        
        logger.info(f"🚀 Starting TWO-PHASE generation: {len(project_images)} images")
        
        # Parse materials if provided
        materials_list = json.loads(materials) if materials else []
        context_dict = json.loads(context) if context else None
        
        async def two_phase_generator():
            """Generator that yields transformation first, then guide"""
            
            # ===== PHASE 1: TRANSFORMATION + DIMENSIONS (INSTANT) =====
            try:
                logger.info("📸 PHASE 1: Generating transformation...")
                
                # Extract dimensions
                image_contexts, dimensions = await diy_thinking_agent.analyze_multi_image_context(
                    project_images, project_type
                )
                
                # Generate transformation image (before -> after)
                transformation_result = await image_generation_service.generate_room_transformation(
                    input_image_bytes=project_images[0],
                    transformation_prompt=transformation_prompt,
                    style=None,
                    resolution="2048x2048"
                )
                
                # Encode before image
                before_image_b64 = f"data:image/jpeg;base64,{base64.b64encode(project_images[0]).decode('utf-8')}"
                
                # Encode after image
                after_image_b64 = None
                if transformation_result and transformation_result.get('generated_images'):
                    after_data = transformation_result['generated_images'][0]
                    after_image_b64 = f"data:image/png;base64,{after_data}"
                
                # Yield transformation event
                yield {
                    "event": "transformation_ready",
                    "data": {
                        "before_image": before_image_b64,
                        "after_image": after_image_b64,
                        "dimensions": dimensions.dict() if dimensions and hasattr(dimensions, 'dict') else dimensions,
                        "image_contexts": [ctx.dict() if hasattr(ctx, 'dict') else ctx for ctx in image_contexts] if image_contexts else [],
                        "transformation_prompt": transformation_prompt
                    }
                }
                
                logger.info("✅ PHASE 1 COMPLETE - Transformation sent to frontend")
                
            except Exception as e:
                logger.error(f"❌ Phase 1 failed: {str(e)}")
                # Continue anyway - guide is still useful
                yield {
                    "event": "transformation_error",
                    "data": {"error": str(e)}
                }
            
            # ===== PHASE 2: DIY GUIDE (BACKGROUND) =====
            logger.info("📝 PHASE 2: Generating DIY guide in background...")
            
            # Fetch YouTube videos
            material_names = [m.get('item', m.get('material', '')) for m in materials_list[:3]]
            youtube_videos = None
            try:
                youtube_videos = await youtube_service.search_tutorial_videos(
                    transformation_prompt=transformation_prompt,
                    materials=material_names,
                    max_results=3
                )
            except Exception as e:
                logger.warning(f"Could not fetch YouTube videos: {str(e)}")
            
            # Generate guide with streaming
            guide_generator = diy_thinking_agent.generate_guide_streaming(
                project_images=project_images,
                transformation_prompt=transformation_prompt,
                project_type=project_type,
                materials_list=materials_list,
                context=context_dict,
                youtube_videos=youtube_videos,
                session_id=session_id
            )
            
            # Forward all guide events
            async for update in guide_generator:
                yield update
        
        # Convert to SSE format
        sse_generator = stream_json_events(two_phase_generator())
        
        return StreamingResponse(
            sse_generator,
            media_type="text/event-stream",
            headers={
                "Cache-Control": "no-cache",
                "Connection": "keep-alive",
                "X-Accel-Buffering": "no"
            }
        )
        
    except Exception as e:
        logger.error(f"Two-phase generation failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/sessions/{session_id}/guide")
async def get_diy_guide_for_session(session_id: str):
    """Return the last generated DIY guide for a given project session.

    This reads from the in-memory SessionManager. In production you would
    likely back this with a database so guides survive process restarts.
    """
    from services.session_manager import session_manager

    session = session_manager.get_session(session_id)
    if not session or not session.guide_data:
        raise HTTPException(status_code=404, detail="Guide not found for this session")

    return session.guide_data


@router.get("/sessions/{session_id}")
async def get_project_session(session_id: str):
    """Return the full ProjectSession state for a given session_id.

    Includes messages, dimensions, guide_data, and reference_images so the
    frontend can restore conversations and context by session.
    """
    from services.session_manager import session_manager

    session = session_manager.get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    return session
