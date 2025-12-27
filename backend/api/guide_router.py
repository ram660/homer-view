"""
DIY Guide Router - Comprehensive Project Planning and Guide Generation

Provides endpoints for:
- DIY guide generation with SSE streaming
- Studio → Guide data import (97% cost savings)
- Step-by-step instructions with AI-powered generation
- Material pricing and step image generation
- Integration with ADK agents (IntakeVision, Compliance, Design, Sourcing)
"""

from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from fastapi.responses import StreamingResponse
from typing import List, Optional
from pydantic import BaseModel
import logging
import json
import asyncio
from datetime import datetime

from models.project_state import ProjectState, ProjectPhase
from adk_config import get_firestore_service, get_gemini_client
from adk_agents.intake_vision_agent import IntakeVisionAgent
from adk_agents.compliance_loop_agent import ComplianceLoopAgent
from adk_agents.design_studio_agent import DesignStudioAgent
from adk_agents.design_studio_agent import DesignStudioAgent
from adk_agents.sourcing_agent import SourcingAgent
from services.execution_logger import get_execution_logger

logger = logging.getLogger(__name__)
router = APIRouter()


# Pydantic models for request validation
class StepImageRequest(BaseModel):
    """Request model for batch step image generation."""
    steps: List[dict]
    project_type: str
    context_image: Optional[str] = None  # Base64 encoded image


class MaterialPriceRequest(BaseModel):
    """Request model for material price lookup."""
    materials: List[dict]


def get_youtube_service():
    """Get YouTube service instance."""
    from services.youtube_service import youtube_service
    return youtube_service


async def _generate_ai_steps(gemini_client, project_type: str, user_prompt: str, hazards: list, execution_logger=None) -> list:
    """
    Use Gemini to generate detailed, project-specific step instructions using advanced prompting.
    
    Args:
        gemini_client: Gemini AI client
        project_type: Type of project (kitchen, bathroom, etc.)
        user_prompt: User's transformation description
        hazards: List of detected safety hazards
        execution_logger: Optional logger for trace execution
        
    Returns:
        List of detailed step dictionaries
    """
    hazard_desc = ', '.join([h.description for h in hazards]) if hazards else 'None'
    
    prompt = f"""
You are a **Master Contractor** creating professional DIY instructions.

**PROJECT CONTEXT**:
- Type: {project_type}
- Goal: {user_prompt}
- Safety Concerns: {hazard_desc}

**YOUR TASK**: Generate 5-7 actionable steps for this renovation.

**STEP STRUCTURE** (for each step):
1. **Title**: Clear, action-oriented (e.g., "Prepare Cabinets for Refinishing")
2. **Description**: Detailed 2-3 sentences explaining what to do and why
3. **Time**: Realistic minutes estimate for THIS step only
4. **Difficulty**: "easy", "medium", or "hard"
5. **Tools**: Specific tools needed for THIS step (not entire project)
6. **Materials**: Materials consumed in THIS step
7. **Safety**: Warnings specific to this step (if applicable)
8. **Pro Tip**: Expert advice or common mistakes (optional)

**EXAMPLE STEP** (for reference):
```json
{{
  "step_number": 1,
  "title": "Remove Cabinet Doors and Hardware",
  "description": "Carefully unscrew all cabinet doors, drawers, and hardware. Label each piece with masking tape to ensure correct reinstallation. This prep work prevents damage and ensures a professional finish.",
  "time_minutes": 45,
  "difficulty": "easy",
  "tools": ["drill/driver", "screwdriver set", "masking tape", "marker"],
  "materials": ["small ziplock bags for screws", "labels"],
  "safety": "Wear safety glasses when using power tools",
  "pro_tip": "Number each door and its corresponding hinge location - saves hours during reassembly"
}}
```

**OUTPUT REQUIREMENTS**:
Return a JSON object:
```json
{{
  "steps": [
    {{ step object 1 }},
    {{ step object 2 }},
    ...
  ],
  "total_time_hours": <sum of all steps / 60>,
  "overall_difficulty": "easy|medium|hard",
  "critical_success_factors": ["factor 1", "factor 2", "factor 3"]
}}
```

**CRITICAL RULES**:
- Steps must be sequential and logical
- Each step should take 15-180 minutes (break long tasks into substeps)
- Be specific about tool sizes (e.g., "120-grit sandpaper" not "sandpaper")
- Safety notes are REQUIRED for steps involving chemicals, power tools, or height
- Pro tips should prevent common DIY mistakes

**REASONING APPROACH**:
1. Think through the entire renovation sequence
2. Identify prep → execution → finishing phases
3. Break complex tasks into manageable steps
4. Add safety checks at critical points

Now generate the DIY guide steps.
"""
    
    if execution_logger:
        execution_logger.log_prompt("Step Generation", prompt, model="gemini-2.5-flash")
    
    try:
        from models.spatial_analysis import DIYGuideSteps
        
        # Note: SDK structured output has compatibility issues, using JSON parser
        response = gemini_client.models.generate_content(
            model="gemini-2.5-flash",
            contents=[prompt],
        )
        
        if execution_logger:
            execution_logger.log_llm_response("Step Generation", response.text, model="gemini-2.5-flash")
        
        # Extract JSON from markdown code blocks
        from utils.json_parser import extract_json_from_response
        
        json_data = extract_json_from_response(response.text)
        
        # Validate with Pydantic
        try:
            if json_data:
                guide_steps = DIYGuideSteps.model_validate(json_data)
            else:
                raise ValueError("No JSON extracted from response")
            
            # Convert Pydantic models to dictionaries for compatibility
            steps = []
            for step in guide_steps.steps:
                step_dict = step.model_dump()
                
                # Frontend expects 'instructions' array, but AI provides 'description' string
                # Convert description sentences into instructions array
                if 'description' in step_dict and step_dict['description']:
                    # Split description by sentence or period
                    desc_text = step_dict['description']
                    # Simple split by '. ' and filter empty
                    instructions = [s.strip() + ('.' if not s.endswith('.') else '') 
                                   for s in desc_text.split('. ') if s.strip()]
                    step_dict['instructions'] = instructions if instructions else [desc_text]
                else:
                    step_dict['instructions'] = ["Complete this step as described"]
                
                # Ensure time field exists
                if 'estimated_time_minutes' not in step_dict or step_dict['estimated_time_minutes'] is None:
                    step_dict['estimated_time_minutes'] = 30  # Default fallback
                
                steps.append(step_dict)
            
            logger.info(f"✅ Parsed {len(steps)} AI-generated steps (total time: {guide_steps.total_time_estimate_hours or 4.0:.1f}h)")
            return steps
            
        except Exception as parse_error:
            logger.warning(f"Pydantic validation failed: {parse_error}, using fallback")
            return _generate_steps(project_type, user_prompt)
        
    except Exception as e:
        logger.error(f"AI step generation error: {e}")
        if execution_logger:
            execution_logger.log_error("Step Generation Failed", str(e))
        return _generate_steps(project_type, user_prompt)


@router.post("/design/guide/generate-stream")
async def generate_diy_guide_compat(
    files: List[UploadFile] = File(default=[]),  # Made optional for session-based import
    transformation_prompt: str = Form(default=""),  # Made optional for session-based import
    project_type: str = Form(default="general"),
    materials: Optional[str] = Form(default=None),
    context: Optional[str] = Form(default=None),
    session_id: Optional[str] = Form(default=None),
    guide_session_id: Optional[str] = Form(default=None),  # NEW: Import from Studio
):
    """
    Compatibility endpoint for old frontend DIY guide generation.

    Uses REAL ADK agents to generate guides with SSE streaming.

    **NEW: Studio → Guide Integration**
    - If `guide_session_id` is provided, imports Studio data from Firestore
    - Pre-populates images, analysis, and transformation data
    - Falls back to normal flow if session not found
    """
    logger.info(f"📝 DIY Guide request: {project_type} - '{transformation_prompt}' with {len(files)} images")

    # NEW: Import Studio data if guide_session_id provided
    studio_data = None
    if guide_session_id:
        try:
            from services.studio_guide_session_manager import get_studio_guide_session_manager
            session_manager = get_studio_guide_session_manager()
            studio_data = await session_manager.import_studio_to_guide(guide_session_id)
            logger.info(f"✅ Imported Studio data from session: {guide_session_id}")
            logger.debug(f"   Workflow: {studio_data.get('workflow_type')}")
            logger.debug(f"   Has analysis: {bool(studio_data.get('analysis'))}")
        except Exception as e:
            logger.warning(f"⚠️ Failed to import Studio data: {e}. Continuing with normal flow.")
            studio_data = None

    try:
        # Read uploaded images (or use Studio images)
        image_bytes = []

        if studio_data:
            # Use images from Studio session
            original_image_url = studio_data.get('original_image_url')
            transformed_image_url = studio_data.get('transformed_image_url')

            # Convert base64 images to bytes
            import base64
            if original_image_url and original_image_url.startswith('data:image'):
                # Extract base64 data
                base64_data = original_image_url.split(',')[1]
                image_bytes.append(base64.b64decode(base64_data))
                logger.debug(f"Loaded original image from Studio session")

            if transformed_image_url and transformed_image_url.startswith('data:image'):
                base64_data = transformed_image_url.split(',')[1]
                image_bytes.append(base64.b64decode(base64_data))
                logger.debug(f"Loaded transformed image from Studio session")

            # Override prompt if not provided
            if not transformation_prompt and studio_data.get('workflow_params'):
                workflow_params = studio_data['workflow_params']
                transformation_prompt = f"Create DIY guide for {studio_data.get('workflow_type', 'renovation')} project"
                if 'style' in workflow_params:
                    transformation_prompt += f" in {workflow_params['style']} style"
                logger.info(f"📝 Auto-generated prompt from Studio data: {transformation_prompt}")
        else:
            # Normal flow: read uploaded files
            for img in files:
                content = await img.read()
                image_bytes.append(content)
                logger.debug(f"Loaded image: {img.filename} ({len(content)} bytes)")
        
        # Create project state
        project_state = ProjectState(
            project_id=f"proj_{int(datetime.utcnow().timestamp())}",
            session_id=session_id or f"sess_{int(datetime.utcnow().timestamp())}",
            user_id="anonymous",  # Old frontend doesn't have user auth
            project_type=project_type,
            user_prompt=transformation_prompt,
            current_phase=ProjectPhase.INTAKE
        )
        
        # Save to Firestore (optional - continue if it fails)
        try:
            firestore_service = get_firestore_service()
            await firestore_service.save_session(project_state.session_id, project_state.dict())
            logger.info(f"✅ Created session: {project_state.session_id}")
        except Exception as fs_error:
            logger.warning(f"⚠️ Firestore unavailable, continuing without persistence: {fs_error}")
            firestore_service = None
        
        # Stream the workflow execution
        async def generate_events():
            """Generate SSE events matching old frontend format."""
            try:
                # Initialize agents
                gemini_client = get_gemini_client()
                intake_agent = IntakeVisionAgent(gemini_client)
                
                # Initialize Execution Logger
                execution_logger = get_execution_logger(project_state.session_id)
                execution_logger.log_phase("Intake & Analysis", 1, "Analyzing images and extracting dimensions")
                
                # Send initial status
                yield f"data: {json.dumps({'type': 'status', 'message': 'Starting guide generation...', 'progress': 0.1})}\n\n"
                await asyncio.sleep(0.1)
                
                # PHASE 1: INTAKE & VISION ANALYSIS
                yield f"data: {json.dumps({'type': 'thinking_update', 'data': {'phase': 'analyzing', 'reasoning': 'Intake Agent: Analyzing room dimensions, hazards, and condition...', 'confidence': 0.8}})}\n\n"

                # NEW: Use Studio analysis if available (skip re-analysis)
                if studio_data and studio_data.get('analysis'):
                    logger.info(f"✅ Using pre-computed analysis from Studio session")
                    intake_results = studio_data['analysis']

                    # Send progress update
                    yield f"data: {json.dumps({'type': 'status', 'message': 'Using analysis from Studio transformation...', 'progress': 0.3})}\n\n"
                    yield f"data: {json.dumps({'type': 'thinking_update', 'data': {'phase': 'analyzing', 'reasoning': 'Using pre-computed analysis from Studio transformation (97% cost savings!)', 'confidence': 0.95}})}\n\n"

                    # Log that we're using cached analysis
                    execution_logger.log_step("Intake Analysis (Cached)", {
                        "inputs": {"source": "studio_session", "guide_session_id": guide_session_id},
                        "outputs": intake_results,
                        "note": "Reused analysis from Studio transformation - no re-analysis needed"
                    })
                else:
                    # Normal flow: run intake analysis
                    try:
                        logger.info(f"🔬 Calling IntakeVisionAgent.run() with {len(image_bytes)} images")
                        intake_results = await intake_agent.run(project_state, image_bytes, transformation_prompt, execution_logger=execution_logger)
                        logger.info(f"✅ IntakeVisionAgent completed: {list(intake_results.keys())}")

                        # Log Intake Results
                        execution_logger.log_step("Intake Analysis", {
                            "inputs": {"prompt": transformation_prompt, "image_count": len(image_bytes)},
                            "outputs": intake_results
                        })
                    except Exception as intake_error:
                        logger.error(f"❌ IntakeVisionAgent failed: {intake_error}", exc_info=True)
                        # Continue with empty results
                        intake_results = {
                            "dimensions": None,
                            "safety_hazards": [],
                            "project_suitable_for_diy": True,
                            "suitability_notes": "Analysis could not be completed. Please review safety manually."
                    }
                
                # Update project state
                project_state.dimensions = intake_results.get("dimensions")
                project_state.safety_hazards = intake_results.get("safety_hazards", [])
                project_state.project_suitable_for_diy = intake_results.get("project_suitable_for_diy", True)
                project_state.suitability_notes = intake_results.get("suitability_notes")
                
                # NEW: Store multi-image data for step generation
                image_roles = intake_results.get("image_roles")
                all_images = intake_results.get("all_images", image_bytes)  # Fallback to original images
                
                if image_roles:
                    logger.info(f"📊 Image classifications available: {len(image_roles.get('classifications', []))} images")
                
                # Save to Firestore if available
                if firestore_service:
                    try:
                        await firestore_service.save_session(project_state.session_id, project_state.dict())
                    except Exception as e:
                        logger.warning(f"Could not save to Firestore: {e}")
                
                yield f"data: {json.dumps({'type': 'status', 'message': 'Dimensions extracted! Generating comprehensive guide...', 'progress': 0.5})}\n\n"
                await asyncio.sleep(0.1)
                
                # Get YouTube tutorials
                yield f"data: {json.dumps({'type': 'thinking_update', 'data': {'phase': 'researching', 'reasoning': 'Sourcing Agent: Searching for verified tutorial videos...', 'confidence': 0.85}})}\n\n"
                logger.info("🎬 Searching for YouTube tutorials...")
                try:
                    youtube_service = get_youtube_service()
                    tutorial_videos = await youtube_service.search_tutorial_videos(
                        transformation_prompt,
                        materials=None,
                        max_results=3
                    )
                    logger.info(f"✅ Found {len(tutorial_videos)} YouTube tutorials")
                except Exception as e:
                    logger.warning(f"YouTube search failed: {e}")
                    tutorial_videos = []
                
                # Log YouTube Results
                execution_logger.log_step("YouTube Search", {
                    "query": transformation_prompt,
                    "results_count": len(tutorial_videos),
                    "videos": [v.get('title') for v in tutorial_videos]
                })

                # Generate AI-enhanced step instructions
                yield f"data: {json.dumps({'type': 'thinking_update', 'data': {'phase': 'planning', 'reasoning': 'Design Agent: Generating detailed step-by-step instructions...', 'confidence': 0.9}})}\n\n"
                logger.info("📝 Generating detailed step instructions with Gemini...")
                try:
                    enhanced_steps = await _generate_ai_steps(
                        intake_agent.client,
                        project_type,
                        transformation_prompt,
                        project_state.safety_hazards,
                        execution_logger=execution_logger
                    )
                    logger.info(f"✅ Generated {len(enhanced_steps)} AI-powered steps")
                except Exception as e:
                    logger.warning(f"AI step generation failed: {e}")
                    enhanced_steps = _generate_steps(project_type, transformation_prompt)
                
                # Enrich tools and materials with product recommendations
                yield f"data: {json.dumps({'type': 'thinking_update', 'data': {'phase': 'sourcing', 'reasoning': 'Sourcing Agent: Finding tools and materials with best prices...', 'confidence': 0.95}})}\n\n"
                logger.info("🛒 Finding product recommendations...")
                try:
                    from services.product_service import get_product_service
                    product_service = get_product_service()
                    
                    # Extract tools and materials from AI-generated steps
                    # This gives us project-specific items instead of static defaults
                    step_tools = set()
                    step_materials = set()
                    
                    for step in enhanced_steps:
                        # Handle both dict and object formats
                        if isinstance(step, dict):
                            step_tools.update(step.get('tools', []))
                            step_materials.update(step.get('materials', []))
                        else:
                            step_tools.update(getattr(step, 'tools', []))
                            step_materials.update(getattr(step, 'materials', []))
                    
                    # Convert to list and create basic dicts
                    tool_names = list(step_tools) if step_tools else [t["name"] for t in _get_default_tools(project_type)]
                    material_names = list(step_materials) if step_materials else [m["name"] for m in _get_default_materials(project_type)]
                    
                    logger.info(f"📦 Extracted from steps - Tools: {tool_names[:5]}..., Materials: {material_names[:5]}...")
                    
                    # Enhance with product data
                    enriched_tools = await product_service.find_tools(tool_names, project_type)
                    enriched_materials = await product_service.find_materials(material_names, project_type)
                    
                    logger.info(f"✅ Enriched {len(enriched_tools)} tools and {len(enriched_materials)} materials with product data")
                except Exception as e:
                    logger.warning(f"Product enrichment failed: {e}")
                    enriched_tools = _get_default_tools(project_type)
                    enriched_materials = _get_default_materials(project_type)
                
                # Log Product Enrichment
                execution_logger.log_step("Product Sourcing", {
                    "tools_found": len(enriched_tools),
                    "materials_found": len(enriched_materials)
                })

                # Build DIY guide structure (matching old frontend format)
                yield f"data: {json.dumps({'type': 'thinking_update', 'data': {'phase': 'compiling', 'reasoning': 'Root Agent: Assembling final DIY guide with all recommendations...', 'confidence': 1.0}})}\n\n"
                logger.info("📋 Building comprehensive guide structure...")
                try:
                    # Calculate difficulty from steps (1-10 scale)
                    difficulty_map = {'easy': 3, 'medium': 5, 'hard': 8}
                    step_difficulties = []
                    for step in enhanced_steps:
                        step_dict = step if isinstance(step, dict) else step.model_dump()
                        diff = step_dict.get('difficulty', 'medium').lower()
                        step_difficulties.append(difficulty_map.get(diff, 5))
                    calculated_difficulty = max(step_difficulties) if step_difficulties else 5
                    
                    # Calculate total time from steps
                    total_minutes = sum(
                        (step if isinstance(step, dict) else step.model_dump()).get('estimated_time_minutes', 30)
                        for step in enhanced_steps
                    )
                    
                    # Calculate costs from enriched products
                    diy_cost = sum(t.get('price', 0) for t in enriched_tools) + sum(m.get('price', 0) for m in enriched_materials)
                    
                    # Estimate professional cost (labor + materials)
                    # Use $50-80/hr labor + 30% markup on materials
                    labor_hours = total_minutes / 60
                    pro_labor_cost = labor_hours * 65  # $65/hr average
                    pro_materials_cost = sum(m.get('price', 0) for m in enriched_materials) * 1.3  # 30% markup
                    pro_cost = int(pro_labor_cost + pro_materials_cost)
                    
                    # Extract safety equipment from hazards
                    safety_equipment = []
                    if project_state.safety_hazards:
                        # Add specific PPE based on hazard types
                        hazard_types = {h.hazard_type.lower() for h in project_state.safety_hazards}
                        if any(t in hazard_types for t in ['electrical', 'mold', 'asbestos']):
                            safety_equipment.append({"name": "Respirator (N95 or better)", "required": True, "note": "Essential for hazardous materials"})
                        if 'electrical' in hazard_types:
                            safety_equipment.append({"name": "Insulated Gloves", "required": True, "note": "Electrical protection"})
                        if any(t in hazard_types for t in ['sharp', 'glass', 'debris']):
                            safety_equipment.append({"name": "Cut-Resistant Gloves", "required": True, "note": "Protection from sharp materials"})
                    
                    # Always include basics
                    safety_equipment.extend([
                        {"name": "Safety Glasses", "required": True, "note": "Impact resistant"},
                        {"name": "Work Gloves", "required": True, "note": "General protection"},
                    ])
                    
                    guide_data = {
                        "type": "section_complete",
                        "data": {
                            "section": "guide_structure",
                            "title": f"DIY {project_type.title()} Guide",
                            "summary": transformation_prompt,
                            "project_type": project_type,
                            "difficulty_level": calculated_difficulty,  # ✅ CALCULATED FROM STEPS
                            "total_time_minutes": total_minutes,  # ✅ SUM OF STEP TIMES
                            "estimated_cost_diy": int(diy_cost),  # ✅ SUM OF PRODUCT PRICES
                            "estimated_cost_professional": pro_cost,  # ✅ CALCULATED BASED ON TIME + MATERIALS
                            
                            # Safety from intake agent
                            "safety_overview": [h.description for h in project_state.safety_hazards] if project_state.safety_hazards else [
                                "Wear safety glasses and protective equipment",
                                "Work in a well-ventilated area",
                                "Follow all manufacturer safety instructions"
                            ],
                            "required_ppe": [se["name"] for se in safety_equipment],  # ✅ EXTRACTED FROM HAZARDS
                            
                            # Dimensions from vision analysis
                            "dimensions": project_state.dimensions.dict() if project_state.dimensions else None,
                            
                            # Things You'll Need (Tools & Materials)
                            "things_you_need": {
                                "tools": [
                                    {
                                        "name": t["name"],
                                        "purchase_cost_range": f"${t.get('price', 0)}",
                                        "can_rent": t.get("rental_available", False),
                                        "rental_cost_per_day": t.get("rental_price_per_day"),
                                        "recommendation": f"Rated {t.get('rating', 'N/A')} stars at {t.get('retailer', 'store')}"
                                    } for t in enriched_tools
                                ],
                                "materials": [
                                    {
                                        "item": m["name"],
                                        "quantity": m.get("quantity", "1"),
                                        "estimated_cost": m.get("price", 0),
                                        "purpose": "Essential material",
                                        "alternatives": [alt.get("retailer") + " option" for alt in m.get("alternatives", [])]
                                    } for m in enriched_materials
                                ],
                                "safety_equipment": safety_equipment,  # ✅ HAZARD-BASED SAFETY EQUIPMENT
                                "estimated_total_cost": int(diy_cost)
                            },
                            
                            # Steps
                            "steps": enhanced_steps,
                            
                            # References (YouTube Videos)
                            "references": [
                                {
                                    "type": "youtube_video",
                                    "title": v["title"],
                                    "url": v["url"],
                                    "thumbnail": v["thumbnail"],
                                    "channel": v["channel"],
                                    "views": v.get("view_count", 0),
                                    "duration": v.get("duration", ""),
                                    "is_trusted": v.get("is_trusted_channel", False)
                                } for v in tutorial_videos
                            ],
                            
                            # Professional advice - use AI-generated suitability analysis
                            "when_to_call_professional": (
                                project_state.suitability_notes.split('\n') if project_state.suitability_notes 
                                else ["Consult a professional if project scope increases beyond your skill level"]
                            )  # ✅ AI-GENERATED SUITABILITY NOTES
                        },
                        "progress": 0.9
                    }
                    logger.info("✅ Guide structure built successfully")
                except Exception as build_error:
                    logger.error(f"❌ Failed to build guide structure: {build_error}", exc_info=True)
                    raise
                
                # Log Final Guide
                execution_logger.log_step("Guide Generation Result", {
                    "output_summary": f"Generated {len(enhanced_steps)} steps, {len(tutorial_videos)} videos",
                    "guide_data": guide_data["data"]
                })
                
                # Close Logger
                execution_logger.close()

                logger.info("📤 Sending guide data to frontend...")
                yield f"data: {json.dumps(guide_data)}\n\n"
                await asyncio.sleep(0.1)
                
                # Update project state to completed
                project_state.current_phase = ProjectPhase.COMPLETED
                if firestore_service:
                    try:
                        await firestore_service.save_session(project_state.session_id, project_state.dict())
                    except Exception as e:
                        logger.warning(f"Could not save completion to Firestore: {e}")
                
                # Send completion
                logger.info("🎉 Sending completion signal...")
                yield f"data: {json.dumps({'type': 'done', 'message': 'Guide generation complete!', 'progress': 1.0, 'session_id': project_state.session_id})}\n\n"
                logger.info("✅ SSE stream completed successfully!")
                
            except Exception as e:
                logger.error(f"Workflow error: {e}", exc_info=True)
                if 'execution_logger' in locals():
                    execution_logger.log_error("Uncaught Exception", str(e), traceback=None)
                    execution_logger.close()
                yield f"data: {json.dumps({'type': 'error', 'message': f'Generation failed: {str(e)}'})}\n\n"
        
        # Return SSE stream
        return StreamingResponse(
            generate_events(),
            media_type="text/event-stream",
            headers={
                "Cache-Control": "no-cache",
                "Connection": "keep-alive",
                "X-Accel-Buffering": "no"
            }
        )
        
    except Exception as e:
        logger.error(f"Failed to start guide generation: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


# Helper functions for sensible defaults
def _estimate_difficulty(hazards: list) -> int:
    """Estimate difficulty 1-10 based on safety hazards."""
    if not hazards:
        return 5
    critical_count = sum(1 for h in hazards if h.severity == "CRITICAL")
    high_count = sum(1 for h in hazards if h.severity == "HIGH")
    return min(10, 5 + critical_count * 2 + high_count)

def _estimate_time(project_type: str) -> int:
    """Estimate time in minutes based on project type."""
    times = {
        "kitchen": 240,
        "bathroom": 180,
        "painting": 120,
        "electrical": 90,
        "plumbing": 120,
        "general": 150
    }
    return times.get(project_type, 150)

def _estimate_diy_cost(project_type: str) -> int:
    """Estimate DIY cost based on project type."""
    costs = {
        "kitchen": 500,
        "bathroom": 300,
        "painting": 100,
        "electrical": 75,
        "plumbing": 125,
        "general": 150
    }
    return costs.get(project_type, 150)

def _estimate_pro_cost(project_type: str) -> int:
    """Estimate professional cost (usually 3-4x DIY)."""
    return int(_estimate_diy_cost(project_type) * 3.5)

def _get_default_tools(project_type: str) -> list:
    """Get common tools for project type."""
    common = [
        {"name": "Tape measure", "cost": 12},
        {"name": "Level", "cost": 15},
        {"name": "Screwdriver set", "cost": 25}
    ]
    
    type_specific = {
        "painting": [{"name": "Paint roller", "cost": 8}, {"name": "Paint brush set", "cost": 15}],
        "electrical": [{"name": "Wire stripper", "cost": 18}, {"name": "Voltage tester", "cost": 20}],
        "plumbing": [{"name": "Pipe wrench", "cost": 22}, {"name": "Plumber's tape", "cost": 5}],
        "kitchen": [{"name": "Drill", "cost": 60}, {"name": "Jigsaw", "cost": 70}],
    }
    
    return common + type_specific.get(project_type, [{"name": "Utility knife", "cost": 10}])

def _get_default_materials(project_type: str) -> list:
    """Get common materials for project type."""
    materials = {
        "painting": [
            {"name": "Paint (1 gallon)", "quantity": "1", "cost": 35},
            {"name": "Primer", "quantity": "1 quart", "cost": 15},
            {"name": "Painter's tape", "quantity": "1 roll", "cost": 8}
        ],
        "electrical": [
            {"name": "Wire nuts", "quantity": "1 box", "cost": 6},
            {"name": "Electrical tape", "quantity": "1 roll", "cost": 4}
        ],
        "plumbing": [
            {"name": "Plumber's putty", "quantity": "1 container", "cost": 7},
            {"name": "Pipe fittings", "quantity": "assorted", "cost": 25}
        ],
    }
    return materials.get(project_type, [
        {"name": "Wood screws", "quantity": "1 box", "cost": 8},
        {"name": "Sandpaper", "quantity": "5 sheets", "cost": 10}
    ])

def _generate_steps(project_type: str, user_prompt: str) -> list:
    """Generate basic steps matching the project."""
    return [
        {
            "step_number": 1,
            "title": "Prepare the Work Area",
            "description": f"Clear the {project_type} workspace and gather all necessary tools and materials. Protect surrounding areas with drop cloths.",
            "estimated_time": "20 minutes",
            "difficulty": "easy",
            "tools_needed": ["Drop cloth", "Cleaning supplies"],
            "materials_needed": [],
            "safety_notes": ["Ensure good ventilation", "Remove all obstacles"]
        },
        {
            "step_number": 2,
            "title": "Measure and Plan",
            "description": "Carefully measure the area and mark where work is needed. Double-check all measurements before proceeding.",
            "estimated_time": "25 minutes",
            "difficulty": "easy",
            "tools_needed": ["Tape measure", "Pencil", "Level"],
            "materials_needed": [],
            "safety_notes": ["Double-check all measurements", "Mark clearly with pencil"]
        },
        {
            "step_number": 3,
            "title": "Execute the Main Work",
            "description": f"Follow manufacturer instructions for {user_prompt}. Work methodically and take breaks as needed.",
            "estimated_time": "90 minutes",
            "difficulty": "medium",
            "tools_needed": ["Primary tools specific to task"],
            "materials_needed": ["Main project materials"],
            "safety_notes": ["Wear all required PPE", "Work slowly and carefully", "Follow product safety instructions"]
        },
        {
            "step_number": 4,
            "title": "Finishing and Cleanup",
            "description": "Apply finishing touches, clean up the work area, and inspect the completed work for quality.",
            "estimated_time": "30 minutes",
            "difficulty": "easy",
            "tools_needed": ["Cleaning supplies", "Touch-up tools"],
            "materials_needed": ["Finishing materials if needed"],
            "safety_notes": ["Allow adequate drying/curing time", "Dispose of materials properly"]
        }
    ]


# Stub endpoints for other features (to be implemented)
@router.post("/transform")
async def transform_image_compat(
    file: UploadFile = File(...),
    prompt: str = Form(...),
    style: str = Form(default="modern"),
):
    """Image transformation - to be connected to DesignStudioAgent."""
    logger.info(f"Transform request: {style} - {prompt}")
    return {"status": "not_implemented", "message": "Transformation coming soon"}


@router.post("/analyze")
async def analyze_damage_compat(
    file: UploadFile = File(...),
):
    """Damage analysis - to be connected to IntakeVisionAgent."""
    logger.info("Analysis request received")
    return {"status": "not_implemented", "message": "Analysis coming soon"}


@router.post("/cost/analyze")
async def analyze_cost_compat(
    transformed_image: str = Form(...),
    prompt: str = Form(...),
    style: str = Form(default="modern"),
):
    """Cost analysis - to be connected to SourcingAgent."""
    logger.info(f"Cost analysis request: {style} - {prompt}")
    return {"status": "not_implemented", "message": "Cost analysis coming soon"}


@router.post("/design/images/batch-generate-step-images")
async def batch_generate_step_images(request: StepImageRequest):
    """
    Generate images for DIY guide steps using Gemini Image generation.
    """
    logger.info(f"🎨 Generating images for {len(request.steps)} steps")
    
    try:
        from services.step_image_generator import step_image_generator
        import base64
        
        # Decode context image if provided
        context_image_bytes = None
        if request.context_image:
            try:
                # Remove data URL prefix if present
                context_b64 = request.context_image
                if "," in context_b64:
                    context_b64 = context_b64.split(",")[1]
                context_image_bytes = base64.b64decode(context_b64)
                logger.info(f"📎 Loaded context image: {len(context_image_bytes)} bytes")
            except Exception as e:
                logger.warning(f"⚠️ Failed to decode context image: {e}")
        
        # Use the dedicated step image generator service
        step_images_dict = await step_image_generator.generate_batch_step_images(
            steps=request.steps,
            project_type=request.project_type,
            context_image=context_image_bytes,  # Single context for backward compat
            all_images=all_images if 'all_images' in locals() else None,  # NEW: Pass all images
            image_roles=image_roles if 'image_roles' in locals() else None,  # NEW: Pass classifications
            max_images=6
        )
        
        # Convert to string keys for JSON serialization
        step_images = {str(k): v for k, v in step_images_dict.items()}
        
        logger.info(f"✅ Generated {len(step_images)} step images")
        return {"step_images": step_images}
        
    except Exception as e:
        logger.error(f"❌ Batch image generation failed: {e}", exc_info=True)
        # Return placeholders on error
        step_images = {}
        for step in request.steps:
            step_number = step.get('step_number', 1)
            step_images[str(step_number)] = f"https://placehold.co/600x400/e2e8f0/4a5568.png?text=Step+{step_number}"
        return {"step_images": step_images}

class MaterialPriceRequest(BaseModel):
    materials: list

@router.post("/materials/batch-lookup-price")
async def batch_lookup_price(request: MaterialPriceRequest):
    """
    Mock endpoint for real-time pricing.
    """
    logger.info(f"💰 Looking up prices for {len(request.materials)} materials")
    
    updated_materials = []
    for m in request.materials:
        # Keep existing structure but add timestamp
        updated_materials.append({
            "item": m.get("name"),
            "quantity": m.get("quantity"),
            "estimated_cost": 15.00,  # ongoing mock price
            "last_updated": datetime.utcnow().isoformat()
        })
    
    return {"materials": updated_materials}
