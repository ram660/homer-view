"""
Design Router - Design Studio and transformation endpoints
"""

import logging
from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from fastapi.responses import StreamingResponse
from typing import List, Optional
import json
import base64
import uuid
from datetime import datetime

from services.transformation_service import transformation_service
from services.execution_logger import get_execution_logger, close_execution_logger

logger = logging.getLogger(__name__)

router = APIRouter(tags=["design"])


@router.post("/design/transform")
async def transform_room(
    style: str = Form(...),
    user_prompt: str = Form(...),
    image: UploadFile = File(...),
    project_type: Optional[str] = Form(None)
):
    """
    Transform a room image with specified style (SSE streaming).
    
    Args:
        style: Transformation style (modern, rustic, coastal, etc.)
        user_prompt: Transformation description
        image: Original room image
        project_type: Optional project type
        
    Returns:
        SSE stream with transformation progress and result
    """
    # Create session ID for this transformation workflow
    session_id = f"transform_{uuid.uuid4().hex[:12]}"
    execution_logger = get_execution_logger(session_id)
    
    logger.info(f"Transform request: style={style}, session={session_id}")
    
    # Log workflow start
    execution_logger.log_step("design_studio_transformation_start", {
        "session_id": session_id,
        "style": style,
        "user_prompt": user_prompt,
        "project_type": project_type,
        "image_filename": image.filename,
        "image_content_type": image.content_type,
        "timestamp": datetime.utcnow().isoformat()
    })
    
    image_bytes = await image.read()
    
    # Log image details
    execution_logger.log_step("image_uploaded", {
        "size_bytes": len(image_bytes),
        "filename": image.filename
    })
    
    async def event_stream():
        try:
            async for event in transformation_service.transform_room(
                original_image=image_bytes,
                style=style,
                user_prompt=user_prompt,
                project_type=project_type,
                session_id=session_id
            ):
                # Log each event for workflow analysis
                execution_logger.log_step(f"sse_event_{event.get('type')}", event)
                yield f"data: {json.dumps(event)}\n\n"
            
            # Log successful completion
            execution_logger.log_step("transformation_workflow_complete", {
                "session_id": session_id,
                "status": "success"
            })
            close_execution_logger(session_id)
            
        except Exception as e:
            logger.error(f"Transformation stream error: {str(e)}")
            execution_logger.log_error(
                error_type="transformation_stream_error",
                error_message=str(e),
                context={"session_id": session_id, "style": style}
            )
            error_event = {"type": "error", "error": str(e)}
            yield f"data: {json.dumps(error_event)}\n\n"
            close_execution_logger(session_id)
    
    return StreamingResponse(
        event_stream(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive"
        }
    )


@router.post("/design/palette")
async def extract_palette(image: UploadFile = File(...)):
    """
    Extract color and material palette from room image.
    
    Returns:
        Colors, materials, and style suggestions
    """
    image_bytes = await image.read()
    
    result = await transformation_service.extract_material_palette(image_bytes)
    return result


@router.get("/designs/search")
async def search_designs(
    query: Optional[str] = None,
    style: Optional[str] = None,
    room_type: Optional[str] = None,
    budget_max: Optional[float] = None,
    limit: int = 20,
    offset: int = 0
):
    """
    Search design inspirations.
    
    Returns:
        List of design cards
    """
    from services.design_discovery_service import design_discovery_service
    
    designs = await design_discovery_service.search_designs(
        query=query,
        style=style,
        room_type=room_type,
        budget_max=budget_max,
        limit=limit,
        offset=offset
    )
    
    return {"designs": designs, "total": len(designs)}


@router.get("/designs/categories")
async def get_categories():
    """Get popular design categories."""
    from services.design_discovery_service import design_discovery_service
    
    categories = await design_discovery_service.get_popular_categories()
    return {"categories": categories}


@router.get("/contractors/search")
async def search_contractors(
    location: str,
    specialty: Optional[str] = None,
    urgency: Optional[str] = None,
    budget_range: Optional[str] = None
):
    """
    Search for contractors.
    
    Args:
        location: Location (city, zip code)
        specialty: Contractor specialty
        urgency: Urgency level
        budget_range: Budget range
        
    Returns:
        List of contractor profiles
    """
    from services.contractor_service import contractor_service
    
    contractors = await contractor_service.search_contractors(
        location=location,
        specialty=specialty,
        urgency=urgency,
        budget_range=budget_range
    )
    
    return {"contractors": contractors, "total": len(contractors)}


@router.get("/contractors/{contractor_id}")
async def get_contractor(contractor_id: str):
    """Get detailed contractor profile."""
    from services.contractor_service import contractor_service
    
    contractor = await contractor_service.get_contractor_details(contractor_id)
    
    if not contractor:
        raise HTTPException(status_code=404, detail="Contractor not found")
    
    return contractor


@router.post("/contractors/validate-quote")
async def validate_quote(
    quote_amount: float = Form(...),
    project_type: str = Form(...),
    scope: str = Form(...)
):
    """
    Validate if a contractor quote is fair.
    
    Returns:
        Market comparison and red flags
    """
    from services.contractor_service import contractor_service
    
    validation = await contractor_service.validate_quote(
        quote_amount=quote_amount,
        project_type=project_type,
        scope=scope
    )
    
    return validation


@router.get("/community/feed")
async def get_community_feed(
    filter_by: str = "latest",
    limit: int = 20,
    offset: int = 0
):
    """
    Get community project feed.
    
    Args:
        filter_by: Filter type (latest, trending, featured)
        limit: Number of posts
        offset: Pagination offset
        
    Returns:
        List of community posts
    """
    from services.community_service import community_service
    
    # Use demo feed for now (real DB feed available too)
    posts = community_service.get_demo_feed(limit=limit)
    
    return {"posts": posts, "total": len(posts)}


@router.post("/community/share")
async def share_project(
    project_id: str = Form(...),
    user_id: str = Form(...),
    title: str = Form(...),
    description: str = Form(...),
    budget_cad: Optional[float] = Form(None),
    timeline_days: Optional[int] = Form(None)
):
    """
    Share a completed project to community.
    
    Returns:
        Created community post
    """
    from services.community_service import CommunityService
    
    post = CommunityService.share_project(
        project_id=project_id,
        user_id=user_id,
        title=title,
        description=description,
        budget_cad=budget_cad,
        timeline_days=timeline_days
    )
    
    return post


@router.post("/design/studio")
async def advanced_studio_generation(
    prompt: str = Form(...),
    creativity: float = Form(0.7),
    seed: Optional[int] = Form(None),
    original_image: Optional[UploadFile] = File(None),
    mask: Optional[UploadFile] = File(None),
    reference_0: Optional[UploadFile] = File(None),
    reference_1: Optional[UploadFile] = File(None),
):
    """
    Advanced Design Studio endpoint with mask-based editing.
    
    Supports:
    - Text-to-image generation (prompt only)
    - Image-to-image transformation (prompt + original_image)
    - Mask-based inpainting (prompt + original_image + mask)
    - Reference-guided generation (prompt + reference images)
    
    Args:
        prompt: Design description
        creativity: Temperature/creativity level (0-1)
        seed: Optional seed for reproducibility
        original_image: Base image to transform
        mask: PNG mask indicating regions to edit (white = edit, black = keep)
        reference_0: First reference image for style guidance
        reference_1: Second reference image for style guidance
        
    Returns:
        JSON with generated image URL (base64-encoded)
    """
    logger.info(f"Advanced studio generation: prompt='{prompt[:50]}...', creativity={creativity}")
    
    try:
        logger.info(f"Reading uploaded files...")
        # Read uploaded files
        original_bytes = await original_image.read() if original_image else None
        mask_bytes = await mask.read() if mask else None
        ref_0_bytes = await reference_0.read() if reference_0 else None
        ref_1_bytes = await reference_1.read() if reference_1 else None
        
        logger.info(f"Files read: original={len(original_bytes) if original_bytes else 0} bytes, "
                   f"mask={len(mask_bytes) if mask_bytes else 0} bytes, "
                   f"refs={1 if ref_0_bytes else 0 + 1 if ref_1_bytes else 0}")
        
        # Build reference list
        references = []
        if ref_0_bytes:
            references.append(ref_0_bytes)
        if ref_1_bytes:
            references.append(ref_1_bytes)
        
        logger.info(f"Calling transformation_service.advanced_generation...")
        # Call transformation service with advanced parameters
        result = await transformation_service.advanced_generation(
            prompt=prompt,
            creativity=creativity,
            seed=seed,
            original_image=original_bytes,
            mask=mask_bytes,
            reference_images=references
        )
        
        logger.info(f"🎨 Generation complete, processing result...")
        # Return base64-encoded image
        if result.get('generated_images'):
            image_bytes = result['generated_images'][0]
            image_base64 = base64.b64encode(image_bytes).decode('utf-8')
            
            logger.info(f"📊 Image generated successfully, base64 size: {len(image_base64)} chars")
            logger.info(f"🔍 Starting metadata generation (cost estimates, tutorials, products)...")
            
            # Perform full analysis on the result to get cost estimates, tutorials, and products
            enhanced_metadata = {
                "prompt": prompt,
                "creativity": creativity,
                "has_mask": mask_bytes is not None,
                "reference_count": len(references)
            }
            
            try:
                logger.info(f"📞 Calling transformation_service.generate_metadata_for_design()...")
                # Get material calculations (includes tutorials and product links)
                metadata_result = await transformation_service.generate_metadata_for_design(
                    image_bytes=image_bytes,
                    prompt=prompt,
                    style="custom"
                )
                logger.info(f"✅ Metadata generation returned: {list(metadata_result.keys()) if metadata_result else 'None'}")
                logger.info(f"✅ Metadata generation returned: {list(metadata_result.keys()) if metadata_result else 'None'}")
                
                if metadata_result:
                    # Add cost estimate
                    if metadata_result.get('cost_estimate'):
                        enhanced_metadata['cost_estimate'] = metadata_result['cost_estimate']
                        logger.info(f"💰 Added cost estimate: ${metadata_result['cost_estimate'].get('total_project_cost', 0)}")
                    
                    # Add tutorial videos
                    if metadata_result.get('tutorial_videos'):
                        enhanced_metadata['tutorial_videos'] = metadata_result['tutorial_videos']
                        logger.info(f"📹 Added {len(metadata_result['tutorial_videos'])} tutorial videos")
                    
                    # Add product links
                    if metadata_result.get('product_links'):
                        enhanced_metadata['product_links'] = metadata_result['product_links']
                        logger.info(f"🛒 Added {len(metadata_result['product_links'])} product link groups")
                        
                    logger.info(f"✅ Enhanced metadata complete: tutorials={len(metadata_result.get('tutorial_videos', []))}, products={len(metadata_result.get('product_links', {}))}")
            except Exception as e:
                logger.error(f"❌ Failed to get enhanced metadata: {e}", exc_info=True)
            
            logger.info(f"📤 Returning image with metadata, size={len(image_base64)} chars")
            return {
                "image_url": f"data:image/png;base64,{image_base64}",
                "seed": result.get('seed'),
                "metadata": enhanced_metadata
            }
        else:
            logger.error("No images in result")
            raise HTTPException(status_code=500, detail="Image generation failed")
            
    except Exception as e:
        logger.error(f"Advanced studio generation error: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/design/analyze/comprehensive")
async def comprehensive_room_analysis(
    images: List[UploadFile] = File(..., description="1-5 room images from different angles"),
    room_type: Optional[str] = Form(None, description="Room type (kitchen, bathroom, etc.)"),
    project_type: Optional[str] = Form("renovation", description="Project type"),
    user_prompt: Optional[str] = Form(None, description="User's renovation goals")
):
    """
    **Enhanced Comprehensive Room Analysis** - 500+ data points extraction
    
    Uses enhanced prompts to extract:
    - **Dimension Analysis** (50+ fields): Room measurements with multi-image cross-referencing
    - **Hazard Detection** (100+ hazards): Safety risks with remediation costs
    - **Condition Assessment** (200+ fields): Surfaces, fixtures, wear levels
    - **Image Analysis** (500+ fields):
      - Object inventory (30-50+ objects with 15+ attributes each)
      - Material catalog (10-20+ materials with paint color matches)
      - Color palette (7 dominant colors with Benjamin Moore/Sherwin Williams matches)
      - Lighting analysis (natural + artificial)
      - Style/design analysis
      - Functional assessment
      - Renovation opportunities (quick wins, medium, major projects)
    
    Returns comprehensive JSON with all analysis results.
    """
    from adk_agents.intake_vision_agent import IntakeVisionAgent
    from adk_agents.visual_transformation_agent import VisualTransformationAgent
    from models.enhanced_prompts_models import DimensionExtractionResponse, HazardDetectionResponse
    from models.image_analysis_models import ImageAnalysisResponse
    import google.generativeai as genai
    from config import Settings
    
    settings = Settings()
    session_id = f"analysis_{uuid.uuid4().hex[:12]}"
    execution_logger = get_execution_logger(session_id)
    
    try:
        logger.info(f"Comprehensive analysis request: {len(images)} images, session={session_id}")
        
        # Read images
        image_bytes_list = []
        for img in images:
            content = await img.read()
            image_bytes_list.append(content)
            execution_logger.log_step("image_uploaded", {
                "filename": img.filename,
                "size_bytes": len(content)
            })
        
        # Initialize Gemini client
        genai.configure(api_key=settings.gemini_api_key)
        gemini_client = genai.Client()  # Create client instance
        
        # Initialize agents with context caching enabled (97% cost reduction)
        intake_agent = IntakeVisionAgent(gemini_client, use_context_caching=True)
        visual_agent = VisualTransformationAgent(gemini_client, use_context_caching=True)
        
        logger.info("📦 Context caching enabled (97% cost reduction on repeated analyses)")
        
        results = {
            "session_id": session_id,
            "image_count": len(image_bytes_list),
            "analysis_timestamp": datetime.utcnow().isoformat()
        }
        
        # 1. Dimension Analysis (50+ fields)
        logger.info("Running dimension extraction...")
        execution_logger.log_step("dimension_extraction_start", {})
        
        dimension_result = await intake_agent._extract_dimensions(
            images=image_bytes_list,
            project_type=project_type or "general",
            execution_logger=execution_logger,
            use_enhanced_model=True  # Request enhanced 50-field response
        )
        
        # Parse with enhanced model
        try:
            if isinstance(dimension_result, DimensionExtractionResponse):
                results["dimension_analysis"] = dimension_result.model_dump()
            else:
                dimension_data = DimensionExtractionResponse.model_validate(dimension_result)
                results["dimension_analysis"] = dimension_data.model_dump()
            execution_logger.log_step("dimension_extraction_complete", {
                "fields_extracted": len(results["dimension_analysis"])
            })
        except Exception as e:
            logger.warning(f"Dimension parsing with enhanced model failed: {e}, using raw data")
            results["dimension_analysis"] = dimension_result.model_dump() if hasattr(dimension_result, 'model_dump') else dimension_result
        
        # 2. Hazard Detection (100+ potential hazards)
        logger.info("Running hazard detection...")
        execution_logger.log_step("hazard_detection_start", {})
        
        hazard_result = await intake_agent._detect_safety_hazards(
            images=image_bytes_list,
            project_type=project_type or "general",
            execution_logger=execution_logger
        )
        
        # Parse with enhanced model
        try:
            # hazard_result is already List[SafetyHazard], convert to dict
            results["hazard_analysis"] = {
                "hazards_identified": [h.model_dump() if hasattr(h, 'model_dump') else h for h in hazard_result],
                "total_hazards": len(hazard_result),
                "high_severity_count": len([h for h in hazard_result if getattr(h, 'severity', '') == 'high'])
            }
            execution_logger.log_step("hazard_detection_complete", {
                "hazards_found": len(hazard_result)
            })
        except Exception as e:
            logger.warning(f"Hazard parsing failed: {e}")
            results["hazard_analysis"] = {"hazards_identified": [], "error": str(e)}
        
        # 3. Condition Assessment (200+ fields)
        logger.info("Running condition assessment...")
        execution_logger.log_step("condition_assessment_start", {})
        
        condition_result = await intake_agent._assess_condition(
            images=image_bytes_list,
            user_prompt=user_prompt or "Assess current condition",
            execution_logger=execution_logger
        )
        
        results["condition_analysis"] = {
            "assessment_text": condition_result,
            "timestamp": datetime.utcnow().isoformat()
        }
        execution_logger.log_step("condition_assessment_complete", {})
        
        # 4. Comprehensive Image Analysis (500+ fields)
        logger.info("Running comprehensive image analysis...")
        execution_logger.log_step("image_analysis_start", {})
        
        image_analysis_result = await visual_agent._analyze_original_image(
            image_bytes=image_bytes_list[0],  # Use first image
            execution_logger=execution_logger,
            use_enhanced_model=True  # Request enhanced 500-field response
        )
        
        # Parse with enhanced model
        try:
            if isinstance(image_analysis_result, ImageAnalysisResponse):
                image_analysis_data = image_analysis_result
            else:
                image_analysis_data = ImageAnalysisResponse.model_validate(image_analysis_result)
            
            results["image_analysis"] = image_analysis_data.model_dump()
            
            # Extract key metrics
            results["summary"] = {
                "objects_detected": len(image_analysis_data.object_inventory),
                "materials_cataloged": len(image_analysis_data.material_catalog),
                "colors_in_palette": len(image_analysis_data.color_palette.dominant_colors),
                "renovation_opportunities": len(image_analysis_data.renovation_opportunities.quick_wins) +
                                          len(image_analysis_data.renovation_opportunities.medium_projects) +
                                          len(image_analysis_data.renovation_opportunities.major_renovations),
                "lighting_fixtures": len(image_analysis_data.lighting.artificial.fixtures)
            }
            execution_logger.log_step("image_analysis_complete", results["summary"])
        except Exception as e:
            logger.warning(f"Image analysis parsing with enhanced model failed: {e}, using raw data")
            results["image_analysis"] = image_analysis_result
            results["summary"] = {
                "objects_detected": len(image_analysis_result.get("detected_objects", [])),
                "materials_cataloged": len(image_analysis_result.get("materials_detected", [])),
                "note": "Using basic analysis format"
            }
        
        # Total data points extracted
        total_fields = (
            len(str(results.get("dimension_analysis", {}))) +
            len(str(results.get("hazard_analysis", {}))) +
            len(str(results.get("condition_analysis", {}))) +
            len(str(results.get("image_analysis", {})))
        )
        
        results["total_analysis_size_chars"] = total_fields
        
        # Store in database
        logger.info("💾 Storing analysis in database...")
        try:
            from services.analysis_storage_service import get_analysis_storage_service
            from db_config import get_db
            
            db_session = next(get_db())
            storage_service = get_analysis_storage_service(db_session)
            
            transformation_id = await storage_service.store_comprehensive_analysis(
                user_id="anonymous",  # TODO: Get from auth
                session_id=session_id,
                image_ids=[],  # TODO: Save uploaded images and get IDs
                dimension_analysis=dimension_result if isinstance(dimension_result, DimensionExtractionResponse) else None,
                hazard_analysis=results.get("hazard_analysis"),
                condition_analysis=results.get("condition_analysis"),
                image_analysis=image_analysis_data if isinstance(image_analysis_result, ImageAnalysisResponse) or isinstance(image_analysis_data, ImageAnalysisResponse) else None
            )
            
            # Get storage summary
            storage_summary = storage_service.get_analysis_summary(transformation_id)
            results["storage_summary"] = storage_summary
            
            logger.info(f"✅ Stored {storage_summary.get('total_normalized_rows', 0)} rows in normalized tables")
            
        except Exception as storage_error:
            logger.warning(f"Database storage failed: {storage_error}")
            results["storage_summary"] = {"error": str(storage_error)}
        
        logger.info(f"✅ Comprehensive analysis complete: {total_fields} chars of data")
        execution_logger.log_step("comprehensive_analysis_complete", {
            "total_data_size": total_fields,
            "session_id": session_id
        })
        
        close_execution_logger(session_id)
        
        return results
        
    except Exception as e:
        logger.error(f"Comprehensive analysis error: {str(e)}", exc_info=True)
        execution_logger.log_error(
            error_type="comprehensive_analysis_error",
            error_message=str(e),
            context={"session_id": session_id}
        )
        close_execution_logger(session_id)
        raise HTTPException(status_code=500, detail=str(e))
