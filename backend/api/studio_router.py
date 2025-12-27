"""
Studio Workflow API Router

Handles all Studio workflow endpoints:
- Virtual Staging (modern, cozy, budget styles)
- Unstaging (furniture removal, selective removal)
- Material Swap (walls, flooring, countertops)
- Fill Spaces (add decor, furniture)
- Sketch-to-Render (architectural drawings → photorealistic)
- Sky Colors (swap sky/time of day)
- Precision Edit (targeted modifications)

Architecture:
1. IntakeVisionAgent: Analyze image + generate segmentation mask
2. studio_prompts: Select appropriate prompt template
3. Nano Banana: Generate modified image using mask + prompt
"""

from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from fastapi.responses import StreamingResponse, JSONResponse
from typing import Optional, List, Literal
import asyncio
import json
import logging
import base64
from datetime import datetime

from adk_agents.intake_vision_agent import IntakeVisionAgent
from prompt_configs.studio_prompts import StudioPrompts
from services.image_generation_service import ImageGenerationService
from models.project_state import ProjectState

# Initialize router
router = APIRouter(prefix="/api/v1/studio", tags=["Studio Workflows"])
logger = logging.getLogger(__name__)

# Initialize services
vision_agent = IntakeVisionAgent(gemini_client=None)  # Will be injected
prompts = StudioPrompts()
image_service = ImageGenerationService()


# ========================================================================
# FOUNDATION TIER: Virtual Staging, Unstaging, Material Swap, Fill Spaces
# ========================================================================

@router.post("/virtual-staging")
async def virtual_staging(
    image: UploadFile = File(...),
    style: Literal["modern", "cozy", "budget"] = Form(...),
    room_type: str = Form(...),
    preserve_architecture: bool = Form(True),
    furniture_only: bool = Form(False)
):
    """
    **Virtual Staging Workflow**
    
    Transform empty rooms into furnished spaces.
    
    **Workflow Steps:**
    1. Analyze empty room (IntakeVisionAgent.analyze_empty_space)
    2. Detect existing furniture if any (IntakeVisionAgent.detect_furniture)
    3. Select staging prompt (StudioPrompts.get_staging_prompt)
    4. Generate staged image (Nano Banana with prompt)
    5. Return staged image + furniture list for shopping
    
    **Use Cases:**
    - Real estate listings (sell/rent faster)
    - Interior design visualization
    - Space planning before furniture purchase
    
    **Example Request:**
    ```bash
    curl -X POST http://localhost:8000/api/v1/studio/virtual-staging \\
      -F "image=@empty_living_room.jpg" \\
      -F "style=modern" \\
      -F "room_type=living_room" \\
      -F "preserve_architecture=true"
    ```
    
    **Response:**
    ```json
    {
      "staged_image_url": "data:image/png;base64,...",
      "style": "modern",
      "room_analysis": {
        "dimensions": {"length_m": 4.2, "width_m": 3.8},
        "lighting": {"natural_light": "large window on south wall"},
        "recommended_zones": [...]
      },
      "furniture_added": [
        {"item": "sectional sofa", "color": "charcoal gray", "approx_price_cad": 1200},
        {"item": "coffee table", "material": "glass top", "approx_price_cad": 300}
      ],
      "generation_time_ms": 4500
    }
    ```
    """
    logger.info(f"🏠 Virtual staging: {style} style for {room_type}")
    start_time = datetime.now()
    
    try:
        # Read image bytes
        image_bytes = await image.read()
        
        # Step 1: Analyze empty space
        logger.info("📏 Analyzing empty room...")
        room_analysis = await vision_agent.analyze_empty_space(image_bytes, room_type)
        
        # Step 2: Check for existing furniture
        logger.info("🪑 Checking for existing furniture...")
        existing_furniture = await vision_agent.detect_furniture(image_bytes, room_type)
        
        # Step 3: Get staging prompt
        logger.info(f"📝 Selecting {style} staging prompt...")
        staging_prompt = prompts.get_staging_prompt(
            style=style,
            room_type=room_type,
            room_dimensions=room_analysis.get("dimensions", {}),
            existing_furniture=[f["item"] for f in existing_furniture] if existing_furniture else []
        )
        
        # Step 4: Generate staged image with Nano Banana
        logger.info("🎨 Generating staged image with Nano Banana...")
        staged_image_bytes = await image_service.generate_image(
            prompt=staging_prompt.template,
            original_image=image_bytes,
            creativity=staging_prompt.creativity,
            preserve_structure=staging_prompt.preserve_structure
        )
        
        # Step 5: Identify furniture in staged image (for shopping)
        logger.info("🔍 Identifying furniture in staged image...")
        furniture_added = await vision_agent.identify_furniture_in_generated_image(
            staged_image_bytes,
            room_type
        )
        
        # Calculate duration
        duration_ms = int((datetime.now() - start_time).total_seconds() * 1000)
        
        # Encode result
        staged_image_b64 = base64.b64encode(staged_image_bytes).decode('utf-8')
        
        return JSONResponse({
            "staged_image_url": f"data:image/png;base64,{staged_image_b64}",
            "style": style,
            "room_type": room_type,
            "room_analysis": room_analysis,
            "existing_furniture": existing_furniture,
            "furniture_added": furniture_added,
            "generation_time_ms": duration_ms,
            "prompt_used": staging_prompt.description
        })
        
    except Exception as e:
        logger.error(f"❌ Virtual staging failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/unstaging")
async def unstaging(
    image: UploadFile = File(...),
    mode: Literal["remove_all", "selective"] = Form(...),
    items_to_remove: Optional[str] = Form(None),  # Comma-separated list
    fill_method: Literal["contextual", "empty_white"] = Form("contextual")
):
    """
    **Unstaging Workflow**
    
    Remove furniture from staged/furnished rooms.
    
    **Workflow Steps:**
    1. Detect all furniture (IntakeVisionAgent.detect_furniture)
    2. Generate segmentation mask for items to remove (IntakeVisionAgent.generate_segmentation_mask)
    3. Select removal prompt (StudioPrompts.FURNITURE_REMOVAL or SELECTIVE_REMOVAL)
    4. Generate unstaged image (Nano Banana with mask + prompt)
    
    **Use Cases:**
    - Show empty space after tenant moves out
    - Prepare property for re-staging with different style
    - Virtual decluttering
    
    **Example Request:**
    ```bash
    # Remove all furniture
    curl -X POST http://localhost:8000/api/v1/studio/unstaging \\
      -F "image=@furnished_bedroom.jpg" \\
      -F "mode=remove_all" \\
      -F "fill_method=contextual"
    
    # Remove specific items
    curl -X POST http://localhost:8000/api/v1/studio/unstaging \\
      -F "image=@living_room.jpg" \\
      -F "mode=selective" \\
      -F "items_to_remove=sofa,coffee table" \\
      -F "fill_method=contextual"
    ```
    """
    logger.info(f"🧹 Unstaging: mode={mode}, fill={fill_method}")
    start_time = datetime.now()
    
    try:
        image_bytes = await image.read()
        
        # Step 1: Detect furniture
        logger.info("🪑 Detecting furniture...")
        all_furniture = await vision_agent.detect_furniture(image_bytes)
        
        # Step 2: Determine items to remove
        if mode == "remove_all":
            items_to_remove_list = [f["item"] for f in all_furniture]
            prompt_template = prompts.FURNITURE_REMOVAL
        else:
            items_to_remove_list = [item.strip() for item in items_to_remove.split(',')]
            prompt_template = prompts.SELECTIVE_REMOVAL
        
        logger.info(f"📝 Removing: {items_to_remove_list}")
        
        # Step 3: Generate segmentation mask
        logger.info("🎭 Generating segmentation mask...")
        mask_bytes = await vision_agent.generate_segmentation_mask(
            image_bytes,
            target_objects=items_to_remove_list
        )
        
        # Step 4: Format prompt
        removal_prompt = prompt_template.template.format(
            items_to_remove=", ".join(items_to_remove_list),
            fill_method=fill_method
        )
        
        # Step 5: Generate unstaged image
        logger.info("🎨 Generating unstaged image...")
        unstaged_image_bytes = await image_service.generate_image(
            prompt=removal_prompt,
            original_image=image_bytes,
            mask=mask_bytes,
            creativity=prompt_template.creativity
        )
        
        duration_ms = int((datetime.now() - start_time).total_seconds() * 1000)
        
        unstaged_image_b64 = base64.b64encode(unstaged_image_bytes).decode('utf-8')
        
        return JSONResponse({
            "unstaged_image_url": f"data:image/png;base64,{unstaged_image_b64}",
            "mode": mode,
            "items_removed": items_to_remove_list,
            "all_furniture_detected": all_furniture,
            "fill_method": fill_method,
            "generation_time_ms": duration_ms
        })
        
    except Exception as e:
        logger.error(f"❌ Unstaging failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/material-swap")
async def material_swap(
    image: UploadFile = File(...),
    target_surface: Literal["walls", "flooring", "countertops", "cabinets"] = Form(...),
    new_material: str = Form(...),  # e.g., "white subway tile", "oak hardwood"
    new_color: Optional[str] = Form(None),
    preserve_other_surfaces: bool = Form(True)
):
    """
    **Material Swap Workflow**
    
    Change specific surfaces without affecting rest of room.
    
    **Workflow Steps:**
    1. Detect current materials (IntakeVisionAgent)
    2. Generate mask for target surface (IntakeVisionAgent.generate_segmentation_mask)
    3. Select swap prompt (StudioPrompts.MATERIAL_SWAP_WALLS/FLOORING/COUNTERTOP)
    4. Generate swapped image (Nano Banana with mask + prompt)
    
    **Use Cases:**
    - Preview paint colors
    - Test flooring options
    - Visualize kitchen countertop upgrades
    - Cabinet refinishing preview
    
    **Example Request:**
    ```bash
    curl -X POST http://localhost:8000/api/v1/studio/material-swap \\
      -F "image=@kitchen.jpg" \\
      -F "target_surface=countertops" \\
      -F "new_material=white quartz" \\
      -F "new_color=pure white" \\
      -F "preserve_other_surfaces=true"
    ```
    """
    logger.info(f"🔄 Material swap: {target_surface} → {new_material}")
    start_time = datetime.now()
    
    try:
        image_bytes = await image.read()
        
        # Step 1: Select appropriate prompt
        prompt_map = {
            "walls": prompts.MATERIAL_SWAP_WALLS,
            "flooring": prompts.MATERIAL_SWAP_FLOORING,
            "countertops": prompts.MATERIAL_SWAP_COUNTERTOP,
            "cabinets": prompts.MATERIAL_SWAP_WALLS  # Reuse walls prompt pattern
        }
        
        prompt_template = prompt_map.get(target_surface, prompts.MATERIAL_SWAP_WALLS)
        
        # Step 2: Generate mask for target surface
        logger.info(f"🎭 Generating mask for {target_surface}...")
        mask_bytes = await vision_agent.generate_segmentation_mask(
            image_bytes,
            target_objects=[target_surface]
        )
        
        # Step 3: Format prompt
        swap_prompt = prompt_template.template.format(
            new_material=new_material,
            new_color=new_color or "natural",
            preserve_items="All other surfaces, furniture, lighting, and architectural features"
        )
        
        # Step 4: Generate swapped image
        logger.info("🎨 Generating material swap...")
        swapped_image_bytes = await image_service.generate_image(
            prompt=swap_prompt,
            original_image=image_bytes,
            mask=mask_bytes,
            creativity=prompt_template.creativity,
            preserve_structure=prompt_template.preserve_structure
        )
        
        duration_ms = int((datetime.now() - start_time).total_seconds() * 1000)
        
        swapped_image_b64 = base64.b64encode(swapped_image_bytes).decode('utf-8')
        
        return JSONResponse({
            "swapped_image_url": f"data:image/png;base64,{swapped_image_b64}",
            "target_surface": target_surface,
            "new_material": new_material,
            "new_color": new_color,
            "generation_time_ms": duration_ms
        })
        
    except Exception as e:
        logger.error(f"❌ Material swap failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/fill-spaces")
async def fill_spaces(
    image: UploadFile = File(...),
    fill_type: Literal["decor", "furniture"] = Form(...),
    target_area: str = Form(...),  # e.g., "empty corner", "blank wall"
    style_preference: Optional[str] = Form(None),
    items_to_add: Optional[str] = Form(None)  # Comma-separated suggestions
):
    """
    **Fill Spaces Workflow**
    
    Add decor or furniture to empty areas.
    
    **Use Cases:**
    - Enhance sparse staging
    - Add missing decor elements
    - Fill awkward empty corners
    - Complete room layouts
    
    **Example Request:**
    ```bash
    curl -X POST http://localhost:8000/api/v1/studio/fill-spaces \\
      -F "image=@living_room.jpg" \\
      -F "fill_type=decor" \\
      -F "target_area=blank wall above sofa" \\
      -F "style_preference=modern farmhouse" \\
      -F "items_to_add=wall art,decorative mirror"
    ```
    """
    logger.info(f"➕ Fill spaces: {fill_type} in {target_area}")
    start_time = datetime.now()
    
    try:
        image_bytes = await image.read()
        
        # Select prompt based on fill type
        prompt_template = prompts.FILL_SPACES_DECOR if fill_type == "decor" else prompts.FILL_SPACES_FURNITURE
        
        # Format prompt
        items_list = items_to_add.split(',') if items_to_add else []
        fill_prompt = prompt_template.template.format(
            target_area=target_area,
            style_preference=style_preference or "complementary to existing room",
            suggested_items=", ".join(items_list) if items_list else "appropriate items"
        )
        
        # Generate filled image (no mask needed, Nano Banana adds items)
        logger.info("🎨 Generating filled space...")
        filled_image_bytes = await image_service.generate_image(
            prompt=fill_prompt,
            original_image=image_bytes,
            creativity=prompt_template.creativity
        )
        
        duration_ms = int((datetime.now() - start_time).total_seconds() * 1000)
        
        filled_image_b64 = base64.b64encode(filled_image_bytes).decode('utf-8')
        
        return JSONResponse({
            "filled_image_url": f"data:image/png;base64,{filled_image_b64}",
            "fill_type": fill_type,
            "target_area": target_area,
            "items_added": items_list,
            "generation_time_ms": duration_ms
        })
        
    except Exception as e:
        logger.error(f"❌ Fill spaces failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ========================================================================
# WORKFLOWS TIER: Sketch-to-Render, Sky Colors, Precision Edit
# ========================================================================

@router.post("/sketch-to-render")
async def sketch_to_render(
    sketch_image: UploadFile = File(...),
    render_style: Literal["photorealistic", "architectural", "artistic"] = Form("photorealistic"),
    color_palette: Optional[str] = Form(None),
    materials_description: Optional[str] = Form(None)
):
    """
    **Sketch-to-Render Workflow**
    
    Convert architectural sketches/drawings to photorealistic renders.
    
    **Use Cases:**
    - Architect presentations
    - Client visualizations
    - Design concept exploration
    
    **Example Request:**
    ```bash
    curl -X POST http://localhost:8000/api/v1/studio/sketch-to-render \\
      -F "sketch_image=@floor_plan_sketch.jpg" \\
      -F "render_style=photorealistic" \\
      -F "materials_description=white walls, oak flooring, marble counters"
    ```
    """
    logger.info(f"✏️ Sketch-to-render: {render_style} style")
    start_time = datetime.now()
    
    try:
        sketch_bytes = await sketch_image.read()
        
        # Format prompt
        render_prompt = prompts.SKETCH_TO_RENDER.template.format(
            render_style=render_style,
            color_palette=color_palette or "natural, complementary colors",
            materials=materials_description or "modern materials"
        )
        
        # Generate photorealistic render
        logger.info("🎨 Generating photorealistic render...")
        rendered_image_bytes = await image_service.generate_image(
            prompt=render_prompt,
            original_image=sketch_bytes,
            creativity=0.6  # Higher creativity for artistic interpretation
        )
        
        duration_ms = int((datetime.now() - start_time).total_seconds() * 1000)
        
        rendered_image_b64 = base64.b64encode(rendered_image_bytes).decode('utf-8')
        
        return JSONResponse({
            "rendered_image_url": f"data:image/png;base64,{rendered_image_b64}",
            "render_style": render_style,
            "generation_time_ms": duration_ms
        })
        
    except Exception as e:
        logger.error(f"❌ Sketch-to-render failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/sky-colors")
async def sky_colors(
    image: UploadFile = File(...),
    sky_type: Literal["blue_sky", "sunset", "overcast", "golden_hour"] = Form(...),
    preserve_indoor: bool = Form(True)
):
    """
    **Sky Colors Workflow**
    
    Change outdoor sky/lighting without affecting interior.
    
    **Use Cases:**
    - Show property at different times of day
    - Improve curb appeal photos
    - Weather condition simulation
    
    **Example Request:**
    ```bash
    curl -X POST http://localhost:8000/api/v1/studio/sky-colors \\
      -F "image=@house_exterior.jpg" \\
      -F "sky_type=sunset" \\
      -F "preserve_indoor=true"
    ```
    """
    logger.info(f"🌅 Sky swap: {sky_type}")
    start_time = datetime.now()
    
    try:
        image_bytes = await image.read()
        
        # Select sky prompt
        sky_prompts = {
            "blue_sky": prompts.SKY_SWAP_BLUE,
            "sunset": prompts.SKY_SWAP_SUNSET,
            "overcast": prompts.SKY_SWAP_BLUE,  # Reuse with modified prompt
            "golden_hour": prompts.SKY_SWAP_SUNSET
        }
        
        prompt_template = sky_prompts.get(sky_type, prompts.SKY_SWAP_BLUE)
        
        # Generate sky-swapped image
        logger.info("🎨 Swapping sky...")
        swapped_image_bytes = await image_service.generate_image(
            prompt=prompt_template.template,
            original_image=image_bytes,
            creativity=prompt_template.creativity
        )
        
        duration_ms = int((datetime.now() - start_time).total_seconds() * 1000)
        
        swapped_image_b64 = base64.b64encode(swapped_image_bytes).decode('utf-8')
        
        return JSONResponse({
            "swapped_image_url": f"data:image/png;base64,{swapped_image_b64}",
            "sky_type": sky_type,
            "generation_time_ms": duration_ms
        })
        
    except Exception as e:
        logger.error(f"❌ Sky swap failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/precision-edit")
async def precision_edit(
    image: UploadFile = File(...),
    edit_description: str = Form(...),
    target_area: Optional[str] = Form(None),
    preserve_everything_else: bool = Form(True)
):
    """
    **Precision Edit Workflow**
    
    Targeted modifications with surgical precision.
    
    **Use Cases:**
    - Fix specific details
    - Add/remove small elements
    - Color corrections on specific objects
    
    **Example Request:**
    ```bash
    curl -X POST http://localhost:8000/api/v1/studio/precision-edit \\
      -F "image=@living_room.jpg" \\
      -F "edit_description=change throw pillow color to navy blue" \\
      -F "target_area=sofa" \\
      -F "preserve_everything_else=true"
    ```
    """
    logger.info(f"🎯 Precision edit: {edit_description}")
    start_time = datetime.now()
    
    try:
        image_bytes = await image.read()
        
        # Generate mask if target area specified
        mask_bytes = None
        if target_area:
            logger.info(f"🎭 Generating mask for {target_area}...")
            mask_bytes = await vision_agent.generate_segmentation_mask(
                image_bytes,
                target_objects=[target_area]
            )
        
        # Format precision edit prompt
        edit_prompt = prompts.PRECISION_EDIT.template.format(
            edit_description=edit_description,
            target_area=target_area or "specified area",
            preserve_items="All other elements, lighting, and composition"
        )
        
        # Generate edited image
        logger.info("🎨 Applying precision edit...")
        edited_image_bytes = await image_service.generate_image(
            prompt=edit_prompt,
            original_image=image_bytes,
            mask=mask_bytes,
            creativity=0.3  # Low creativity for precise changes
        )
        
        duration_ms = int((datetime.now() - start_time).total_seconds() * 1000)
        
        edited_image_b64 = base64.b64encode(edited_image_bytes).decode('utf-8')
        
        return JSONResponse({
            "edited_image_url": f"data:image/png;base64,{edited_image_b64}",
            "edit_description": edit_description,
            "target_area": target_area,
            "generation_time_ms": duration_ms
        })
        
    except Exception as e:
        logger.error(f"❌ Precision edit failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ========================================================================
# UTILITIES TIER: Smart Sourcing (handled by SourcingAgent)
# ========================================================================
# See backend/api/sourcing_router.py for:
# - /sourcing/multi-url-compare
# - /sourcing/furniture-finder


# ========================================================================
# STUDIO → GUIDE INTEGRATION
# ========================================================================

from services.studio_guide_session_manager import get_studio_guide_session_manager
from pydantic import BaseModel


class ExportToGuideRequest(BaseModel):
    """Request to export Studio results to DIY Guide."""
    original_image_url: str
    transformed_image_url: Optional[str] = None
    workflow_type: str
    workflow_params: Optional[dict] = None
    analysis: Optional[dict] = None
    metadata: Optional[dict] = None


class ExportToGuideResponse(BaseModel):
    """Response with Guide session ID and redirect URL."""
    guide_session_id: str
    guide_url: str
    expires_in_seconds: int
    message: str


@router.post("/export-to-guide", response_model=ExportToGuideResponse)
async def export_to_guide(request: ExportToGuideRequest):
    """
    **Export Studio Results to DIY Guide**

    Saves Studio transformation results to Firestore session for seamless
    transfer to DIY Guide page. Session expires after 1 hour.

    **Use Case:**
    1. User completes Studio transformation (virtual staging, material swap, etc.)
    2. Frontend calls this endpoint with results
    3. Backend saves to Firestore with unique session ID
    4. Frontend redirects to Guide page with session ID
    5. Guide page retrieves cached data and pre-populates form

    **Request Body:**
    ```json
    {
      "original_image_url": "data:image/png;base64,...",
      "transformed_image_url": "data:image/png;base64,...",
      "workflow_type": "virtual-staging",
      "workflow_params": {"style": "modern", "room_type": "living_room"},
      "analysis": {
        "dimensions": {"length_m": 4.2, "width_m": 3.8},
        "materials": [...],
        "hazards": [...]
      },
      "metadata": {
        "generation_time_ms": 4500,
        "cost_usd": 0.05
      }
    }
    ```

    **Response:**
    ```json
    {
      "guide_session_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
      "guide_url": "/dashboard/unified-plan?session=a1b2c3d4-e5f6-7890-abcd-ef1234567890",
      "expires_in_seconds": 3600,
      "message": "Studio results saved. Redirecting to DIY Guide..."
    }
    ```
    """
    logger.info(f"📤 Exporting Studio results to Guide: {request.workflow_type}")

    try:
        session_manager = get_studio_guide_session_manager()

        guide_session_id = await session_manager.export_studio_to_guide(
            original_image_url=request.original_image_url,
            transformed_image_url=request.transformed_image_url,
            workflow_type=request.workflow_type,
            workflow_params=request.workflow_params,
            analysis=request.analysis,
            metadata=request.metadata
        )

        return ExportToGuideResponse(
            guide_session_id=guide_session_id,
            guide_url=f"/dashboard/unified-plan?session={guide_session_id}",
            expires_in_seconds=3600,  # 1 hour
            message="Studio results saved. Redirecting to DIY Guide..."
        )

    except Exception as e:
        logger.error(f"❌ Export to Guide failed: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to export Studio results: {str(e)}")
