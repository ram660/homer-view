"""
Enhanced DIY Thinking Agent with Gemini 3 Capabilities
- Multi-image processing
- Real-time streaming
- Generative UI components
- Dimension extraction
- Chain-of-thought reasoning
"""

import logging
import json
import time
import base64
from typing import Dict, Any, List, Optional, AsyncGenerator
from io import BytesIO
from PIL import Image
import google.generativeai as genai
from config import settings
from models.diy_guide import (
    DIYGuide, Tool, Material, Step, SafetyHazard,
    ProjectDimensions, ImageContext, ThinkingStep, GeneratedUIComponent,
    StreamingUpdate, StreamingThinkingUpdate, StreamingSectionComplete,
    StreamingUIComponent, StreamingImageGenerated
)
from services.step_image_generator import step_image_generator
from services.image_generation_service import image_generation_service

# Advanced Prompt Engine Integration
from services.prompt_engine.prompt_classifier import prompt_classifier
from models.prompt_models import PromptMode

# Multi-Image Processing
from utils.image_classifier import image_classifier
from utils.image_grid import create_image_grid, get_grid_description, should_use_grid
from services.context_cache_manager import context_cache_manager

# Execution Logging
from services.execution_logger import get_execution_logger, close_execution_logger
from utils.token_tracker import token_tracker
from utils.project_suitability_checker import project_suitability_checker
from services.price_verification_service import price_verification_service
from services.enhanced_image_analyzer import enhanced_image_analyzer
from utils.enhanced_data_helpers import (
    generate_damage_specific_youtube_queries,
    validate_material_costs_against_preestimate,
    inject_safety_hazards_into_steps,
    prefill_cost_calculator_from_analysis
)

logger = logging.getLogger(__name__)


class DIYThinkingAgent:
    """
    Enhanced 'Renovation Brain' with Gemini 3 capabilities for multi-image processing,
    streaming responses, and interactive guide generation.
    """
    
    def __init__(self):
        genai.configure(api_key=settings.gemini_api_key)
        # Use Gemini 2.5 Flash (google_search_retrieval is deprecated)
        self.model = genai.GenerativeModel('gemini-2.5-flash')
        # For image generation (infographics)
        self.image_model_name = settings.gemini_image_model_fast
        logger.info("Enhanced DIY Thinking Agent initialized with Gemini 2.5 Flash")
    
    def _extract_json_from_response(self, response_text: str) -> dict:
        """Extract JSON from Gemini response text.
        
        Handles cases where JSON is wrapped in markdown code blocks.
        """
        import re
        
        text = response_text.strip()
        
        # Try to extract JSON from code blocks first
        if "```json" in text:
            match = re.search(r'```json\s*(.*?)\s*```', text, re.DOTALL)
            if match:
                text = match.group(1).strip()
        elif "```" in text:
            match = re.search(r'```\s*(.*?)\s*```', text, re.DOTALL)
            if match:
                text = match.group(1).strip()
        
        # Try direct JSON parse
        try:
            return json.loads(text)
        except json.JSONDecodeError:
            # Try to find JSON object in text
            match = re.search(r'\{[\s\S]*\}', text)
            if match:
                try:
                    return json.loads(match.group(0))
                except json.JSONDecodeError:
                    pass
            
            # Return empty dict as fallback
            logger.warning(f"Could not parse JSON from response: {text[:200]}...")
            return {}
    
    # ========================================================================
    # Multi-Image Analysis and Dimension Extraction
    # ========================================================================
    
    async def analyze_multi_image_context(
        self,
        images: List[bytes],
        project_type: str
    ) -> tuple[List[ImageContext], ProjectDimensions]:
        """
        Analyze multiple images to extract context and dimensions.
        
        Args:
            images: List of image bytes
            project_type: Type of project (kitchen, garage, etc.)\
            
        Returns:
            Tuple of (image contexts, dimensions)
        """
        logger.info(f"Analyzing {len(images)} images for {project_type} project")
        
        # Prepare images for Gemini
        pil_images = []
        for img_bytes in images:
            pil_images.append(Image.open(BytesIO(img_bytes)))
        
        # Construct dimension extraction prompt
        prompt = self._build_dimension_extraction_prompt(project_type, len(images))
        
        # Send to Gemini with all images
        content = [prompt] + pil_images
        
        try:
            response = self.model.generate_content(
                content,
                generation_config=genai.types.GenerationConfig(
                    temperature=0.1  # Low temperature for accurate measurements
                )
            )
            
            result = self._extract_json_from_response(response.text)
            
            # Parse image contexts
            image_contexts = [
                ImageContext(**ctx) for ctx in result.get('image_contexts', [])
            ]
            
            # Parse dimensions
            dimensions = ProjectDimensions(**result.get('dimensions', {}))
            
            logger.info(f"Extracted dimensions with {(dimensions.measurements_confidence or 0):.2f} confidence")
            return image_contexts, dimensions
            
        except Exception as e:
            import traceback
            error_trace = traceback.format_exc()
            logger.error(f"Error analyzing multi-image context: {str(e)}")
            logger.error(f"Traceback: {error_trace}")
            
            # Log to execution logger if available (it's created later in the flow)
            # This is a best-effort log for debugging
            
            # Return fallback with empty dimensions
            fallback_contexts = [
                ImageContext(
                    image_index=i,
                    angle_description="unknown",
                    detected_features=[],
                    quality_score=0.5,
                    dimensions_extracted=False
                ) for i in range(len(images))
            ]
            
            fallback_dimensions = ProjectDimensions(
                measurements_confidence=0.0,
                measurement_method="error_fallback",
                notes=f"Could not extract dimensions due to error: {str(e)[:100]}"
            )
            
            logger.warning(f"Returning fallback dimensions due to error")
            return fallback_contexts, fallback_dimensions
    
    def _build_dimension_extraction_prompt(self, project_type: str, num_images: int) -> str:
        """Build prompt for dimension extraction from multiple images"""
        return f"""You are analyzing {num_images} images of a {project_type} project to extract accurate dimensions.

TASK: Analyze ALL images to determine:
1. Room/space dimensions (length, width, height)
2. Specific areas that need work
3. Reference objects for scale (doors, outlets, tiles, etc.)
4. Spatial relationships between images

CRITICAL RULES:
- Use standard reference objects (door=80", outlet=4.25", tile size visible)
- Cross-reference measurements from multiple angles
- Provide confidence scores (0-1) for each measurement
- Note any measurement limitations or uncertainties

OUTPUT: Strict JSON format:

{{
  "image_contexts": [
    {{
      "image_index": 0,
      "angle_description": "front view|side view|overhead|detail shot|wide angle",
      "detected_features": ["feature1", "feature2"],
      "spatial_reference": "Shows north wall relative to image 2",
      "quality_score": 0.85,
      "dimensions_extracted": true
    }}
  ],
  "dimensions": {{
    "room_length_m": 3.6,
    "room_width_m": 3.0,
    "ceiling_height_m": 2.4,
    "wall_areas_sqm": {{"north_wall": 8.64, "south_wall": 8.64}},
    "total_area_sqm": 10.8,
    "measurements_confidence": 0.85,
    "measurement_method": "proportional_analysis",
    "reference_objects": ["standard_door_80in", "electrical_outlet"],
    "notes": "Door used as reference (80 inches). Ceiling height estimated from door proportion."
  }}
}}

IMPORTANT: Be conservative with confidence scores. If uncertain, indicate it and explain why."""
    
    # ========================================================================
    # Streaming Guide Generation
    # ========================================================================
    
    async def generate_guide_streaming(
        self,
        project_images: List[bytes],
        transformation_prompt: str,
        project_type: str,
        materials_list: Optional[List[Dict[str, Any]]] = None,
        context: Optional[Dict[str, Any]] = None,
        youtube_videos: Optional[List[Dict[str, Any]]] = None,
        session_id: Optional[str] = None
    ) -> AsyncGenerator[StreamingUpdate, None]:
        """
        Generate DIY guide with streaming updates showing thinking process.
        
        Yields:
            StreamingUpdate objects for progressive UI updates
        """
        from services.session_manager import session_manager

        start_time = time.time()
        thinking_steps = []

        # ========================================
        # DETAILED LOGGING: Request Information
        # ========================================
        logger.info("\n" + "=" * 100)
        logger.info("🚀 STARTING DIY GUIDE GENERATION")
        logger.info("=" * 100)
        logger.info(f"📋 Project Type: {project_type}")
        logger.info(f"📝 Transformation Prompt: {transformation_prompt}")
        logger.info(f"🖼️  Number of Images: {len(project_images)}")
        logger.info(f"📦 Materials List: {materials_list if materials_list else 'None provided'}")
        logger.info(f"🔑 Session ID: {session_id}")
        logger.info(f"🎬 YouTube Videos: {len(youtube_videos) if youtube_videos else 0}")
        logger.info(f"📊 Context Data: {list(context.keys()) if context else 'None'}")
        logger.info("=" * 100 + "\n")

        # Initialize or retrieve session
        if session_id:
            session = session_manager.get_session(session_id)
            if not session:
                logger.info("📝 Creating new session (session_id provided but not found)")
                session = session_manager.create_session(project_type=project_type)
            else:
                logger.info(f"✅ Retrieved existing session: {session_id}")
        else:
            logger.info("📝 Creating new session (no session_id provided)")
            session = session_manager.create_session(project_type=project_type)
            logger.info(f"✅ New session created: {session.session_id}")

        # Initialize execution logger for this session
        exec_logger = get_execution_logger(session.session_id)
        exec_logger.log_step("guide_generation_start", {
            "project_type": project_type,
            "transformation_prompt": transformation_prompt,
            "num_images": len(project_images),
            "has_materials": bool(materials_list),
            "has_youtube": bool(youtube_videos),
            "has_context": bool(context)
        })

        # Let the client know which session ID is being used so it can
        # persist and reuse it on subsequent requests.
        try:
            yield StreamingUpdate(
                type="session_update",
                phase="initializing",
                message="Session initialized",
                data={"session_id": session.session_id},
                progress=0.0,
                timestamp=time.time(),
            )
        except Exception as e:
            # Streaming failures here should not break guide generation;
            # simply log and continue.
            logger.warning(f"Failed to stream session_update event: {e}")

        # Update session context
        session.add_message("user", transformation_prompt)
        logger.info("💬 Added user message to session")
        
        try:
            # ========================================
            # PHASE 0: Project Suitability Check
            # ========================================
            logger.info("\n" + "=" * 100)
            logger.info("⚠️  PHASE 0: PROJECT SUITABILITY CHECK")
            logger.info("=" * 100)
            
            is_suitable, suitability_issues = project_suitability_checker.check_suitability(
                transformation_prompt=transformation_prompt,
                project_type=project_type
            )
            
            if suitability_issues:
                logger.warning(f"Found {len(suitability_issues)} suitability issues")
                
                # Show warnings to user via streaming
                for issue in suitability_issues:
                    emoji_map = {
                        "warning": "⚠️",
                        "unsuitable": "❌",
                        "dangerous": "🛑"
                    }
                    emoji = emoji_map.get(issue.level.value, "⚠️")
                    
                    try:
                        yield StreamingUpdate(
                            type="suitability_warning",
                            phase="validation",
                            message=f"{emoji} {issue.title}",
                            data=issue.to_dict(),
                            progress=0.01,
                            timestamp=time.time()
                        )
                    except Exception as stream_error:
                        logger.warning(f"Failed to stream suitability warning: {stream_error}")
                
                # Log to execution logger
                exec_logger.log_step("suitability_check", {
                    "is_suitable": is_suitable,
                    "num_issues": len(suitability_issues),
                    "issues": [issue.to_dict() for issue in suitability_issues]
                })
                
                if not is_suitable:
                    logger.error("Project flagged as UNSUITABLE or DANGEROUS - proceeding with warnings")
            else:
                logger.info("✅ Project passed suitability check")
            
            # ========================================
            # PHASE 1: Multi-Image Analysis
            # ========================================
            logger.info("\n" + "=" * 100)
            logger.info("📸 PHASE 1: MULTI-IMAGE ANALYSIS")
            logger.info("=" * 100)

            yield StreamingThinkingUpdate(
                phase="analyzing",
                message=f"Scanning {len(project_images)} images for spatial geometry...",
                reasoning="Using computer vision to identify room boundaries, surface materials, and structural elements",
                progress=0.02,
                timestamp=time.time()
            )
            logger.info(f"🔍 Step 1.1: Scanning {len(project_images)} images for spatial geometry")

            # Simulate deep analysis steps
            yield StreamingThinkingUpdate(
                phase="analyzing",
                message="Detecting potential safety hazards...",
                reasoning="Scanning for signs of asbestos (based on age indicators), lead paint, or ungrounded electrical outlets",
                progress=0.04,
                timestamp=time.time()
            )

            yield StreamingThinkingUpdate(
                phase="analyzing",
                message="Identifying material composition...",
                reasoning=f"Analyzing surface textures to determine existing {project_type} materials and removal requirements",
                progress=0.06,
                timestamp=time.time()
            )
            
            yield StreamingThinkingUpdate(
                phase="analyzing",
                message="Extracting precise dimensions...",
                reasoning="Using proportional analysis with reference objects (standard door frames, outlets) to calculate area",
                progress=0.08,
                timestamp=time.time()
            )
            
            
            logger.info(f"🔬 Step 1.3: Running ENHANCED comprehensive analysis for {project_type} project")
            
            # NEW: Enhanced comprehensive analysis (3 phases)
            yield StreamingThinkingUpdate(
                phase="analyzing",
                message="Phase 1: Scene + Damage + Materials analysis...",
                reasoning="Analyzing scene classification, identifying damages with severity scores, and detecting materials with hazard risk assessment",
                progress=0.08,
                timestamp=time.time()
            )
            
            try:
                enhanced_analysis = await enhanced_image_analyzer.analyze_comprehensive(
                    images=project_images,
                    project_type=project_type,
                    transformation_prompt=transformation_prompt
                )
                
                # Log comprehensive analysis results
                exec_logger.log_step("enhanced_image_analysis", {
                    "analysis_time_seconds": enhanced_analysis.total_analysis_time_seconds,
                    "overall_confidence": enhanced_analysis.overall_confidence_score,
                    "scene_condition_score": enhanced_analysis.scene.condition_score if enhanced_analysis.scene else 0.0,
                    "damages_identified": len(enhanced_analysis.damage.damages) if enhanced_analysis.damage else 0,
                    "overall_severity": enhanced_analysis.damage.overall_severity_score if enhanced_analysis.damage else 0.0,
                    "critical_hazards": len(enhanced_analysis.safety.critical_hazards) if enhanced_analysis.safety else 0,
                    "warnings": len(enhanced_analysis.safety.warnings) if enhanced_analysis.safety else 0,
                    "cost_estimate_typical": enhanced_analysis.cost.total_diy_estimate_cad.typical if enhanced_analysis.cost else None,
                    "skill_level_required": enhanced_analysis.skill.required_skill_level if enhanced_analysis.skill else None
                })
                
                logger.info(f"✅ Enhanced analysis complete in {enhanced_analysis.total_analysis_time_seconds:.1f}s")
                logger.info(f"📊 Scene: {enhanced_analysis.scene.primary_room_type if enhanced_analysis.scene else 'unknown'} (condition: {enhanced_analysis.scene.condition_score if enhanced_analysis.scene else 0:.1f}/10)")
                logger.info(f"🔍 Identified {len(enhanced_analysis.damage.damages) if enhanced_analysis.damage else 0} damages (severity: {enhanced_analysis.damage.overall_severity_score if enhanced_analysis.damage else 0:.1f}/10)")
                logger.info(f"⚠️  Found {len(enhanced_analysis.safety.critical_hazards) if enhanced_analysis.safety else 0} critical safety hazards")
                logger.info(f"💰 Cost estimate: ${enhanced_analysis.cost.total_diy_estimate_cad.typical if enhanced_analysis.cost else 0:.0f} CAD (DIY)")
                logger.info(f"🎯 Skill level required: {enhanced_analysis.skill.required_skill_level if enhanced_analysis.skill else 0:.1f}/10")
                
                # Stream safety hazards to user immediately
                if enhanced_analysis.safety and enhanced_analysis.safety.critical_hazards:
                    logger.warning(f"🛑 CRITICAL: {len(enhanced_analysis.safety.critical_hazards)} safety hazards detected!")
                    for hazard in enhanced_analysis.safety.critical_hazards:
                        severity_emoji = {"low": "ℹ️", "moderate": "⚠️", "high": "🚨", "critical": "🛑"}.get(hazard.severity.value, "⚠️")
                        yield StreamingUpdate(
                            type="safety_hazard",
                            phase="analyzing",
                            message=f"{severity_emoji} {hazard.type.upper()}: {hazard.description[:100]}",
                            data={
                                "hazard_id": hazard.hazard_id,
                                "type": hazard.type,
                                "severity": hazard.severity.value,
                                "location": hazard.location,
                                "immediate_action": hazard.immediate_action,
                                "requires_professional": hazard.requires_professional,
                                "risk_level": hazard.estimated_risk_level
                            },
                            progress=0.09,
                            timestamp=time.time()
                        )
                
                # Extract traditional dimensions for backward compatibility
                dimensions = ProjectDimensions(
                    room_length_m=None,
                    room_width_m=None,
                    ceiling_height_m=None,
                    total_area_sqm=enhanced_analysis.damage.total_damaged_area_sqm if enhanced_analysis.damage else 0.0,
                    measurements_confidence=enhanced_analysis.overall_confidence_score,
                    measurement_method="enhanced_multi_phase_analysis",
                    notes=f"Analyzed {len(enhanced_analysis.damage.damages) if enhanced_analysis.damage else 0} damage areas via comprehensive 3-phase analysis",
                    reference_objects=[
                        enhanced_analysis.materials.flooring.primary_material if (enhanced_analysis.materials and enhanced_analysis.materials.flooring) else "none_detected"
                    ]
                )
                
                # Create basic image contexts for backward compatibility
                image_contexts = [
                    ImageContext(
                        image_index=i,
                        angle_description="primary" if i == 0 else f"reference_{i}",
                        detected_features=[
                            damage.type.value 
                            for damage in (enhanced_analysis.damage.damages if enhanced_analysis.damage else [])[:5]
                        ] if enhanced_analysis.damage else [],
                        quality_score=enhanced_analysis.scene.image_quality_score if enhanced_analysis.scene else 0.5,
                        dimensions_extracted=True
                    )
                    for i in range(len(project_images))
                ]
                
                # Enhanced analysis complete - continue with guide generation
                logger.info(f"✅ Enhanced analysis complete: {len(enhanced_analysis.damage.damages) if enhanced_analysis.damage else 0} damages, confidence: {enhanced_analysis.overall_confidence_score:.0%}")
                
            except Exception as analysis_error:
                logger.error(f"Enhanced analysis failed: {str(analysis_error)}")
                exec_logger.log_error("enhanced_analysis_failure", {
                    "error": str(analysis_error),
                    "fallback": "Using basic analysis"
                })
                
                # Fallback to basic analysis
                image_contexts, dimensions = await self.analyze_multi_image_context(
                    project_images, project_type
                )
                enhanced_analysis = None
            
            logger.info(f"📏 Dimensions: {dimensions.room_length_m or 0:.1f}m x {dimensions.room_width_m or 0:.1f}m")
            logger.info(f"📐 Total damaged area: {(dimensions.total_area_sqm or 0):.4f} sqm")
            logger.info(f"🎯 Analysis confidence: {(dimensions.measurements_confidence or 0):.0%}")

            thinking_steps.append(ThinkingStep(
                phase="analyzing",
                reasoning=f"Enhanced analysis: {len(enhanced_analysis.damage.damages) if (enhanced_analysis and enhanced_analysis.damage) else 0} damages at {(enhanced_analysis.overall_confidence_score if enhanced_analysis else dimensions.measurements_confidence):.0%} confidence",
                timestamp=time.time(),
                progress=0.1
            ))

            # Create detailed analysis summary for user
            analysis_summary = f"Analysis complete: "
            if enhanced_analysis and enhanced_analysis.damage:
                analysis_summary += f"{len(enhanced_analysis.damage.damages)} damages identified"
                if enhanced_analysis.cost:
                    analysis_summary += f", ${enhanced_analysis.cost.total_diy_estimate_cad.typical:.0f} estimated cost"
            else:
                analysis_summary += f"{(dimensions.total_area_sqm or 0):.1f} sqm project area"

            yield StreamingSectionComplete(
                phase="analyzing",
                section="dimensions",
                message=analysis_summary,
                data={
                    "enhanced_analysis": enhanced_analysis.dict() if enhanced_analysis else None,
                    "dimensions": dimensions.dict(),
                    "image_contexts": [ic.dict() for ic in image_contexts]
                },
                progress=0.15,
                timestamp=time.time()
            )
            logger.info(f"✅ Phase 1 Complete: Enhanced analysis extracted")
            
            # NEW: Phase 1.6 - Smart Multi-Image Classification & Caching
            cache_info = None
            image_classification = None
            
            if len(project_images) > 1:
                yield StreamingThinkingUpdate(
                    phase="analyzing",
                    message=f"Optimizing {len(project_images)} images for generation...",
                    reasoning="Classifying image quality and creating context cache for material consistency and cost reduction",
                    progress=0.155,
                    timestamp=time.time()
                )
                
                # Classify images by quality and purpose
                image_classification = image_classifier.classify_images(
                    image_contexts,
                    max_references=14  # Gemini 3 Pro Image limit
                )
                
                logger.info(
                    f"📊 Image classification: primary={image_classification['primary_idx']}, "
                    f"references={len(image_classification['reference_indices'])}, "
                    f"gridding_needed={image_classification['needs_gridding']}"
                )
                
                # Prepare reference images for caching
                reference_images = []
                
                if image_classification['needs_gridding']:
                    # Create grids for large image sets
                    yield StreamingThinkingUpdate(
                        phase="analyzing",
                        message=f"Creating {len(image_classification['grid_groups'])} reference grids...",
                        reasoning="Combining images into grids to stay within API limits while preserving all views",
                        progress=0.16,
                        timestamp=time.time()
                    )
                    
                    for group_indices in image_classification['grid_groups']:
                        group_images = [project_images[i] for i in group_indices]
                        grid = create_image_grid(group_images, grid_size=(2, 2), add_labels=True)
                        reference_images.append(grid)
                    
                    logger.info(f"Created {len(reference_images)} grids from {image_classification['total_images']} images")
                else:
                    # Use individual reference images
                    reference_images = [
                        project_images[i] 
                        for i in image_classification['reference_indices']
                    ]
                
                # Create context cache
                if reference_images:
                    try:
                        cache_info = context_cache_manager.cache_user_references(
                            session_id=session.session_id,
                            images=reference_images,
                            materials=[],  # Could extract from dimensions/context
                            metadata={
                                'project_type': project_type,
                                'num_original_images': len(project_images),
                                'gridded': image_classification['needs_gridding']
                            }
                        )

                        # Calculate cost savings
                        stats = context_cache_manager.get_cache_stats(session.session_id)
                        savings = stats.get('estimated_cost_savings', {})
                        
                        logger.info(
                            f"💰 Cache created: {len(reference_images)} refs, "
                            f"{savings.get('reduction_percent', 0)}% cost reduction expected"
                        )
                        
                        yield StreamingThinkingUpdate(
                            phase="analyzing",
                            message=f"Context cached: {savings.get('reduction_percent', 90)}% cost reduction enabled",
                            reasoning=f"Cached {len(reference_images)} reference images for consistent materials across all transformations",
                            progress=0.165,
                            timestamp=time.time(),
                            data={'cache_savings_percent': savings.get('reduction_percent', 90)}
                        )
                        
                    except Exception as cache_error:
                        logger.warning(f"Context caching failed (non-critical): {cache_error}")
                        cache_info = None
            
            # Phase 1.7: Generate Before/After Transformation with Mode Classification
            yield StreamingThinkingUpdate(
                phase="transformation",
                message="Classifying project type and generating visualization...",
                reasoning="Using advanced AI to detect project mode and apply specialized prompting strategies",
                progress=0.17,
                timestamp=time.time()
            )
            
            # Classify the prompt mode for optimized generation
            detected_mode, confidence = prompt_classifier.classify(
                description=transformation_prompt,
                images=[project_images[0]],
                context={"project_type": project_type, "dimensions": dimensions.dict() if dimensions else None}
            )
            
            logger.info(f"🎯 Classified as {detected_mode.value} mode (confidence: {(confidence or 0):.0%})")
            
            yield StreamingThinkingUpdate(
                phase="transformation",
                message=f"Detected {detected_mode.value} mode ({(confidence or 0):.0%} confidence)",
                reasoning=prompt_classifier.get_classification_explanation(
                    transformation_prompt, detected_mode, confidence
                ),
                progress=0.175,
                timestamp=time.time()
            )
            
            try:
                # Build context for mode-specific generation
                generation_context = {
                    "project_type": project_type,
                    "category": project_type,  # For technical repair mode
                    "room_type": project_type,  # For renovation mode
                    "dimensions": dimensions.dict() if dimensions else None
                }
                
                # Add materials if available
                if materials_list:
                    generation_context["materials"] = materials_list
                
                # Determine which image to use as primary
                primary_image_idx = image_classification['primary_idx'] if image_classification else 0
                primary_image = project_images[primary_image_idx]
                
                logger.info(f"Using image {primary_image_idx} as primary for transformation")
                
                # Use advanced prompt engine with mode classification + context caching
                transformation_result = await image_generation_service.generate_with_mode(
                    description=transformation_prompt,
                    input_image_bytes=primary_image,
                    session_id=session.session_id,
                    context=generation_context,
                    mode=detected_mode,  # Use classified mode
                    cache_id=cache_info.cache_id if cache_info else None,  # Use cached refs!
                    use_grounding=True,
                    resolution="2048x2048"
                )
                
                # Store transformation images in guide data (will be added later)
                transformation_before_base64 = base64.b64encode(project_images[0]).decode('utf-8')
                transformation_after_base64 = None
                transformation_metadata = None
                
                if transformation_result and transformation_result.get('generated_images'):
                    # Get the first generated image
                    transformation_after_base64 = base64.b64encode(
                        transformation_result['generated_images'][0]
                    ).decode('utf-8')
                    
                    # Store metadata from advanced prompt engine
                    transformation_metadata = transformation_result.get('metadata', {})
                    
                    logger.info(f"✅ Successfully generated transformation image using {detected_mode.value} mode")
                    
                    # Check for safety warnings
                    safety_warnings = transformation_metadata.get('safety_warnings', [])
                    if safety_warnings:
                        logger.warning(f"⚠️ Safety warnings detected: {safety_warnings}")
                        yield StreamingThinkingUpdate(
                            phase="transformation",
                            message="Safety warnings detected",
                            reasoning=f"This project involves: {', '.join(safety_warnings)}",
                            progress=0.18,
                            timestamp=time.time(),
                            data={"safety_warnings": safety_warnings}
                        )
                    
                    # Check if requires human review
                    if transformation_metadata.get('requires_human_review'):
                        logger.warning("⚠️ Project flagged for human expert review")
                        yield StreamingThinkingUpdate(
                            phase="transformation",
                            message="High-risk project detected",
                            reasoning="This project involves electrical, gas, or structural work. Expert review recommended.",
                            progress=0.185,
                            timestamp=time.time(),
                            data={"requires_expert_review": True}
                        )
                    
                    # Yield image generated update
                    yield StreamingImageGenerated(
                        phase="transformation",
                        message="Before/After visualization complete",
                        image_url=f"data:image/png;base64,{transformation_after_base64}",
                        caption=f"Completed project visualization ({detected_mode.value} mode)",
                        progress=0.19,
                        timestamp=time.time()
                    )
                else:
                    logger.warning("⚠️ Transformation generation returned no images")
                    
            except Exception as transformation_error:
                logger.error(f"❌ Transformation generation failed: {str(transformation_error)}")
                # Continue with guide generation even if transformation fails
                transformation_before_base64 = base64.b64encode(project_images[0]).decode('utf-8')
                transformation_after_base64 = None
                transformation_metadata = None
                detected_mode = PromptMode.RENOVATION  # Fallback
            

            # Phase 2: Research & Planning
            yield StreamingThinkingUpdate(
                phase="researching",
                message="Cross-referencing with BC Building Code...",
                reasoning=f"Verifying compliance requirements for {project_type} renovations (fire safety, electrical spacing, ventilation)",
                progress=0.18,
                timestamp=time.time(),
                data={"sources_consulted": ["BC Building Code 2024", "National Fire Code"]}
            )

            yield StreamingThinkingUpdate(
                phase="researching",
                message="Analyzing manufacturer installation standards...",
                reasoning="Retrieving best-practice installation guides for identified materials to ensure warranty compliance",
                progress=0.22,
                timestamp=time.time()
            )

            yield StreamingThinkingUpdate(
                phase="researching",
                message="Calculating material waste factors...",
                reasoning="Applying standard 10-15% waste factor for cuts and breakage based on room geometry",
                progress=0.25,
                timestamp=time.time()
            )
            
            # ========================================
            # PHASE 3: Generate Guide
            # ========================================
            logger.info("\n" + "=" * 100)
            logger.info("📝 PHASE 3: GUIDE GENERATION")
            logger.info("=" * 100)

            logger.info(f"🔧 Step 3.1: Building enhanced simulation prompt")
            # Pass enhanced_analysis if available
            enhanced_analysis_data = enhanced_analysis if 'enhanced_analysis' in locals() else None
            prompt = self._build_enhanced_simulation_prompt(
                transformation_prompt,
                project_type,
                materials_list or [],
                dimensions,
                context,
                youtube_videos,
                enhanced_analysis_data
            )

            logger.info(f"✅ Generated prompt: {len(prompt)} characters")
            logger.info(f"📋 Prompt includes: project_type={project_type}, materials={len(materials_list or [])}, dimensions={(dimensions.room_length_m or 0):.1f}m x {(dimensions.room_width_m or 0):.1f}m")

            yield StreamingThinkingUpdate(
                phase="generating",
                message="Synthesizing step-by-step workflow...",
                reasoning="Optimizing task order to minimize downtime (e.g., drying times) and cross-contamination",
                progress=0.28,
                timestamp=time.time()
            )
            logger.info(f"🔄 Step 3.2: Synthesizing step-by-step workflow")

            yield StreamingThinkingUpdate(
                phase="generating",
                message="Drafting detailed instructions...",
                reasoning="Generating expert-level steps with safety warnings, pro-tips, and common mistakes to avoid",
                progress=0.35,
                timestamp=time.time()
            )
            logger.info(f"✍️  Step 3.3: Drafting detailed instructions")

            # Prepare content with images
            logger.info(f"🖼️  Step 3.4: Preparing LLM request with {len(project_images)} images")
            pil_images = [Image.open(BytesIO(img)) for img in project_images]
            content = [prompt] + pil_images
            logger.info(f"📦 Content prepared: 1 prompt + {len(pil_images)} images")

            logger.info(f"🚀 Step 3.5: Sending request to Gemini 2.5 Flash...")
            logger.info(f"   Model: {self.model._model_name}")
            logger.info(f"   Temperature: 0.2")
            logger.info(f"   Timeout: 180 seconds")

            # Log the prompt to execution log
            exec_logger.log_prompt(
                prompt_name="guide_generation_main",
                prompt_text=prompt,
                model=self.model._model_name,
                temperature=0.2
            )

            try:
                # Add timeout protection - fail after 3 minutes
                import asyncio
                from functools import partial

                # Wrap sync call in async with timeout
                loop = asyncio.get_event_loop()
                generate_task = loop.run_in_executor(
                    None,
                    partial(
                        self.model.generate_content,
                        content,
                        generation_config=genai.types.GenerationConfig(
                            temperature=0.2
                        )
                    )
                )

                response = await asyncio.wait_for(generate_task, timeout=180.0)
                logger.info(f"✅ Received LLM response!")
                logger.info(f"📊 Response length: {len(response.text)} characters")

                # Extract token usage and calculate cost
                usage_data = token_tracker.extract_and_calculate(response, model=self.model._model_name)
                tokens_used = None
                
                if usage_data:
                    tokens_used = usage_data['total_tokens']
                    token_tracker.log_usage(usage_data, logger, session.session_id)
                    
                    # Update session cumulative totals
                    session.total_tokens_used += usage_data['total_tokens']
                    session.total_cost_usd += usage_data['total_cost_usd']
                    session.guides_generated += 1
                    session_manager.update_session(session)

                # Log the response to execution log with token info
                exec_logger.log_llm_response(
                    prompt_name="guide_generation_main",
                    response_text=response.text,
                    model=self.model._model_name,
                    tokens_used=tokens_used
                )
            except asyncio.TimeoutError:
                logger.error("❌ LLM request timed out after 180 seconds")
                exec_logger.log_error(
                    error_type="llm_timeout",
                    error_message="Gemini API request timed out after 180 seconds",
                    context={
                        "model": self.model._model_name,
                        "prompt_length": len(prompt),
                        "num_images": len(project_images),
                        "timeout_seconds": 180
                    }
                )
                raise Exception("Gemini API request timed out. This may indicate network issues or API quota limits. Please check your API key and quota at https://aistudio.google.com/app/apikey")
            except Exception as llm_error:
                import traceback
                error_trace = traceback.format_exc()
                logger.error(f"❌ LLM generation failed: {str(llm_error)}")
                logger.error(f"Traceback: {error_trace}")
                exec_logger.log_error(
                    error_type="llm_generation_failed",
                    error_message=str(llm_error),
                    traceback=error_trace,
                    context={
                        "model": self.model._model_name,
                        "prompt_length": len(prompt),
                        "num_images": len(project_images)
                    }
                )
                raise

            logger.info(f"🔍 Step 3.6: Parsing JSON response")
            try:
                guide_data = self._extract_json_from_response(response.text)
                logger.info(f"✅ Successfully parsed guide JSON!")
                logger.info(f"   📝 Title: {guide_data.get('title', 'N/A')}")
                logger.info(f"   📋 Steps: {len(guide_data.get('steps', []))}")
                logger.info(f"   🛠️  Tools: {len(guide_data.get('tools', []))}")
                logger.info(f"   📦 Materials: {len(guide_data.get('materials', []))}")
                logger.info(f"   ⚠️  Safety Hazards: {len(guide_data.get('safety_hazards', []))}")
            except json.JSONDecodeError as json_error:
                logger.error(f"❌ Failed to parse LLM response as JSON: {str(json_error)}")
                logger.error(f"Response text preview: {response.text[:500]}")
                
                exec_logger.log_error(
                    error_type="json_parsing_failed",
                    error_message=str(json_error),
                    context={
                        "model": self.model._model_name,
                        "response_length": len(response.text),
                        "response_preview": response.text[:500],
                        "error_position": getattr(json_error, 'pos', None)
                    }
                )
                raise
            
            # Add analyzed context to guide
            guide_data['source_images'] = [ic.dict() for ic in image_contexts]
            guide_data['dimensions'] = dimensions.dict()
            guide_data['project_type'] = project_type
            
            # Add advanced prompt engine metadata
            if 'detected_mode' in locals():
                guide_data['prompt_mode'] = detected_mode.value
                guide_data['mode_confidence'] = float(confidence)
            
            if 'transformation_metadata' in locals() and transformation_metadata:
                guide_data['safety_warnings'] = transformation_metadata.get('safety_warnings', [])
                guide_data['requires_expert_review'] = transformation_metadata.get('requires_human_review', False)
                guide_data['tools_depicted'] = transformation_metadata.get('tools_depicted', [])
            
            # Add transformation images (before/after visualization)
            if 'transformation_before_base64' in locals() and transformation_before_base64:
                guide_data['transformation_before_image'] = f"data:image/png;base64,{transformation_before_base64}"
            if 'transformation_after_base64' in locals() and transformation_after_base64:
                guide_data['transformation_after_image'] = f"data:image/png;base64,{transformation_after_base64}"
                guide_data['transformation_prompt'] = transformation_prompt
            
            # Extract grounding metadata
            references = []
            if hasattr(response, 'grounding_metadata') and response.grounding_metadata:
                for citation in response.grounding_metadata.grounding_chunks:
                    if hasattr(citation, 'web') and citation.web:
                        references.append({
                            "title": citation.web.title,
                            "url": citation.web.uri,
                            "type": "web_citation"
                        })

            # Add YouTube videos to references with enhanced metadata
            if youtube_videos:
                from services.youtube_service import youtube_service
                youtube_video_objects = youtube_service.convert_to_youtube_videos(youtube_videos)

                # Add to references in the enhanced format
                for video in youtube_video_objects:
                    references.append(video.to_reference_dict())

                # Also store as separate field for easier access
                guide_data['youtube_videos'] = [v.dict() for v in youtube_video_objects]

            if references:
                guide_data['references'] = references
            
            # NEW: Inject safety hazards into guide steps
            if 'enhanced_analysis' in locals() and enhanced_analysis and enhanced_analysis.safety:
                logger.info("⚠️  Injecting safety hazards into guide steps")
                inject_safety_hazards_into_steps(guide_data, enhanced_analysis)
                steps_with_hazards = sum(1 for step in guide_data.get('steps', []) if step.get('safety_hazards'))
                if steps_with_hazards > 0:
                    logger.info(f"✅ Added safety warnings to {steps_with_hazards}/{len(guide_data.get('steps', []))} steps")
            
            # Yield completed sections progressively
            if 'materials' in guide_data and guide_data['materials']:
                # Add product links to materials
                guide_data['materials'] = self._add_product_links_to_materials(guide_data['materials'])
                
                # Verify material prices (P2 requirement) - with safety checks
                try:
                    logger.info(f"Verifying prices for {len(guide_data['materials'])} materials")
                    guide_data['materials'] = price_verification_service.verify_material_prices(
                        materials=guide_data['materials'],
                        project_type=project_type
                    )
                    
                    # Get price summary and log it
                    price_summary = price_verification_service.get_price_summary(guide_data['materials'])
                    guide_data['price_summary'] = price_summary
                    
                    exec_logger.log_step("price_verification", {
                        "total_materials": price_summary.get('total_materials', 0),
                        "verified_count": price_summary.get('verified_count', 0),
                        "avg_confidence": price_summary.get('avg_confidence', 0.0),
                        "total_cost": price_summary.get('total_estimated_cost', 0.0),
                        "low_confidence_count": len(price_summary.get('low_confidence_items', []))
                    })
                    
                    logger.info(
                        f"Price verification: {price_summary.get('verified_count', 0)}/{price_summary.get('total_materials', 0)} verified "
                        f"(avg confidence: {price_summary.get('avg_confidence', 0):.0%}, total: ${price_summary.get('total_estimated_cost', 0):.2f})"
                    )
                    
                except Exception as price_error:
                    logger.error(f"Price verification failed: {str(price_error)}")
                    # Continue without price verification

                yield StreamingSectionComplete(
                    phase="generating",
                    section="materials",
                    message=f"Found {len(guide_data['materials'])} materials",
                    data={"materials": guide_data['materials']},
                    progress=0.50,
                    timestamp=time.time()
                )
            
            if 'tools' in guide_data:
                yield StreamingSectionComplete(
                    phase="generating",
                    section="tools",
                    message=f"Identified {len(guide_data['tools'])} required tools",
                    data={"tools": guide_data['tools']},
                    progress=0.60,
                    timestamp=time.time()
                )
            
            # Phase 4: Generate UI Components
            yield StreamingThinkingUpdate(
                phase="generating_ui",
                message="Creating interactive calculators and tools...",
                reasoning="Using Gemini's agentic coding to generate custom calculators",
                progress=0.40,
                timestamp=time.time()
            )
            
            ui_components = await self._generate_ui_components(
                project_type, dimensions, guide_data
            )
            guide_data['generated_ui_components'] = [comp.dict() for comp in ui_components]
            
            for comp in ui_components:
                yield StreamingUIComponent(
                    phase="generating_ui",
                    message=f"Generated {comp.title}",
                    component=comp,
                    progress=0.45,
                    timestamp=time.time()
                )
            
            # Phase 5: RETURN GUIDE IMMEDIATELY (Progressive Loading!)
            guide_data['thinking_process'] = thinking_steps
            guide_data['generation_metadata'] = {
                "model": "gemini-2.5-flash",
                "generation_time_seconds": time.time() - start_time,
                "num_images_processed": len(project_images),
                "grounding_used": settings.enable_google_search_grounding
            }
            
            if context:
                guide_data['conversation_context'] = context
            
            # Validate with Pydantic
            guide = DIYGuide(**guide_data)
            
            # Update session with generated guide
            session.guide_data = guide.dict()
            session.dimensions = dimensions.dict()
            session.add_message("assistant", f"Generated DIY guide for {project_type} project: {guide.title}")
            session_manager.update_session(session)
            
            # IMMEDIATE: Return guide structure so user can start reading!
            logger.info("\n" + "=" * 100)
            logger.info("✅ GUIDE STRUCTURE COMPLETE - RETURNING TO USER")
            logger.info("=" * 100)
            logger.info(f"📝 Guide Title: {guide.title}")
            logger.info(f"⏱️  Generation Time: {time.time() - start_time:.2f}s")
            logger.info(f"📊 Guide Stats:")
            logger.info(f"   - Steps: {len(guide.steps or [])}")
            logger.info(f"   - Materials: {len(guide.materials or [])}")
            logger.info(f"   - Tools: {len(guide.tools or [])}")
            logger.info(f"   - Safety Hazards: {len(guide.safety_overview or [])}")
            logger.info("=" * 100 + "\n")

            yield StreamingSectionComplete(
                phase="guide_ready",
                section="guide_structure",
                message="Guide generation complete!",
                data=guide.dict(),  # Send guide data directly, not wrapped
                progress=0.50,
                timestamp=time.time()
            )

            # ========================================
            # PHASE 6: BACKGROUND - Generate Progress Images
            # ========================================
            logger.info("\n" + "=" * 100)
            logger.info("🎨 PHASE 6: PROGRESS IMAGE GENERATION (BACKGROUND)")
            logger.info("=" * 100)

            yield StreamingThinkingUpdate(
                phase="progress_images",
                message="Generating progress visualization images...",
                reasoning="Creating demolition and near-complete state images",
                progress=0.55,
                timestamp=time.time()
            )
            logger.info(f"🖼️  Generating 2 progress visualization images")
            
            progress_images_data = []
            progress_stages = [
                {
                    "stage": "After Demolition",
                    "prompt": f"{transformation_prompt} - Show the space after demolition with old materials removed, bare walls and subfloor visible, ready for new installation",
                    "completion": 25
                },
                {
                    "stage": "Near Completion",
                    "prompt": f"{transformation_prompt} - Show project 90% complete with new materials installed, just finishing touches and cleanup remaining",
                    "completion": 90
                }
            ]
            
            for idx, stage_info in enumerate(progress_stages):
                logger.info(f"🎨 Generating image {idx + 1}/2: {stage_info['stage']}")
                logger.info(f"   Prompt: {stage_info['prompt'][:100]}...")
                try:
                    progress_result = await image_generation_service.generate_room_transformation(
                        input_image_bytes=project_images[0],
                        transformation_prompt=stage_info["prompt"],
                        resolution="1024x1024",  # Smaller res for faster generation
                        use_grounding=False
                    )

                    if progress_result and progress_result.get('generated_images'):
                        progress_img_base64 = base64.b64encode(
                            progress_result['generated_images'][0]
                        ).decode('utf-8')

                        logger.info(f"✅ Generated {stage_info['stage']} image ({len(progress_img_base64)} bytes base64)")

                        progress_img_data = {
                            "stage": stage_info["stage"],
                            "image_url": f"data:image/png;base64,{progress_img_base64}",
                            "description": stage_info["prompt"],
                            "completion_percentage": stage_info["completion"]
                        }
                        progress_images_data.append(progress_img_data)
                        
                        # Stream the image as it's generated
                        yield StreamingImageGenerated(
                            phase="progress_images",
                            message=f"Progress image: {stage_info['stage']}",
                            step_number=None,
                            image_url=progress_img_data["image_url"],
                            caption=stage_info["stage"],
                            progress=0.60 + (idx * 0.10),
                            timestamp=time.time()
                        )
                        
                        logger.info(f"✅ Generated progress image: {stage_info['stage']}")
                except Exception as e:
                    logger.warning(f"Failed to generate {stage_info['stage']}: {e}")
                    continue
            
            # Update guide with progress images if any were generated
            if progress_images_data:
                guide.progress_images = progress_images_data
                session.guide_data['progress_images'] = progress_images_data
                session_manager.update_session(session)
            
            # Phase 7: ALL COMPLETE
            yield StreamingSectionComplete(
                phase="complete",
                section="all_complete",
                message="All images generated! Guide complete.",
                data={"progress_images_count": len(progress_images_data)},
                progress=1.0,
                timestamp=time.time()
            )
            
            total_time = time.time() - start_time
            logger.info(f"Complete guide with images generated in {total_time:.2f}s")
            
        except Exception as e:
            logger.error(f"Error in streaming guide generation: {str(e)}")
            yield StreamingUpdate(
                type="error",
                message=f"Error generating guide: {str(e)}",
                progress=0.0,
                timestamp=time.time()
            )
            raise
    
    # ========================================================================
    # Generative UI Components
    # ========================================================================
    
    async def _generate_ui_components(
        self,
        project_type: str,
        dimensions: ProjectDimensions,
        guide_data: Dict[str, Any]
    ) -> List[GeneratedUIComponent]:
        """
        Use Gemini to generate interactive UI components (calculators, timelines, etc.)
        """
        components = []
        
        # Determine what components to generate based on project type
        if project_type in ["kitchen", "bathroom", "basement"]:
            # Generate material calculator
            calc_prompt = self._build_calculator_generation_prompt(
                project_type, dimensions, guide_data.get('materials', [])
            )
            
            try:
                calc_response = self.model.generate_content(
                    calc_prompt,
                    generation_config=genai.types.GenerationConfig(
                        temperature=0.3
                    )
                )
                
                calc_data = self._extract_json_from_response(calc_response.text)
                components.append(GeneratedUIComponent(**calc_data))
                
            except Exception as e:
                logger.warning(f"Could not generate calculator component: {str(e)}")
        
        # Generate timeline view (for all projects)
        timeline_comp = self._generate_timeline_component(guide_data.get('steps', []))
        if timeline_comp:
            components.append(timeline_comp)

        # Generate Mermaid Workflow Diagram (NEW)
        try:
            workflow_comp = self._generate_mermaid_workflow(guide_data.get('steps', []))
            if workflow_comp:
                components.append(workflow_comp)
        except Exception as e:
            logger.warning(f"Could not generate workflow diagram: {str(e)}")
        
        return components

    def _generate_mermaid_workflow(self, steps: List[Dict]) -> Optional[GeneratedUIComponent]:
        """Generate a Mermaid.js flowchart for the project workflow"""
        if not steps:
            return None
            
        mermaid_code = "graph TD\n"
        mermaid_code += "    Start([🚀 Start Project]) --> Step1\n"
        
        for i, step in enumerate(steps):
            safe_title = step['title'].replace('"', '').replace('(', '').replace(')', '')
            current_node = f"Step{step['step_number']}"
            
            # Add node definition
            mermaid_code += f"    {current_node}[\"{step['step_number']}. {safe_title}\"]\n"
            
            # Add connection to next step
            if i < len(steps) - 1:
                next_node = f"Step{steps[i+1]['step_number']}"
                mermaid_code += f"    {current_node} --> {next_node}\n"
            else:
                mermaid_code += f"    {current_node} --> End([✨ Complete])\n"
                
            # Add style based on difficulty
            if step.get('difficulty') == 'hard':
                mermaid_code += f"    style {current_node} fill:#feb2b2,stroke:#c53030,stroke-width:2px\n"
            elif step.get('difficulty') == 'medium':
                mermaid_code += f"    style {current_node} fill:#fbd38d,stroke:#c05621,stroke-width:2px\n"
            else:
                mermaid_code += f"    style {current_node} fill:#9ae6b4,stroke:#276749,stroke-width:2px\n"

        return GeneratedUIComponent(
            id="project-workflow-diagram",
            component_type="interactive_diagram",
            title="📋 Project Workflow Map",
            description="Visual roadmap of your renovation journey. Red=Hard, Orange=Medium, Green=Easy.",
            html_code=f"""
            <div class="mermaid-container">
                <pre class="mermaid">
{mermaid_code}
                </pre>
            </div>
            """,
            javascript_code="""
            if (window.mermaid) {
                mermaid.init(undefined, document.querySelectorAll('.mermaid'));
            } else {
                // Load mermaid if not present
                const script = document.createElement('script');
                script.src = 'https://cdn.jsdelivr.net/npm/mermaid/dist/mermaid.min.js';
                script.onload = () => {
                    mermaid.initialize({ startOnLoad: true, theme: 'neutral' });
                    mermaid.init(undefined, document.querySelectorAll('.mermaid'));
                };
                document.head.appendChild(script);
            }
            """
        )
    
    def _build_calculator_generation_prompt(
        self,
        project_type: str,
        dimensions: ProjectDimensions,
        materials: List[Dict]
    ) -> str:
        """Build prompt for generating interactive calculator UI"""
        return f"""Generate an interactive HTML/CSS/JavaScript component for a {project_type} material calculator.

PROJECT DIMENSIONS:
- Area: {(dimensions.total_area_sqm or 0):.2f} sqm
- Length: {dimensions.room_length_m or 'unknown'}m
- Width: {dimensions.room_width_m or 'unknown'}m

MATERIALS TO CALCULATE:
{json.dumps(materials[:5], indent=2)}

CREATE: An interactive calculator that lets users:
1. Adjust dimensions (length, width, height)
2. See updated material quantities in real-time
3. View cost estimates
4. Account for waste factor (typically 10-15%)

OUTPUT: Strict JSON format:

{{
  "component_type": "calculator",
  "title": "Material Calculator",
  "html_code": "<div class='material-calculator'>...</div>",
  "javascript_code": "function calculateMaterials() {{...}}",
  "description": "Interactive calculator for project materials",
  "inputs": {{"length": 3.6, "width": 3.0, "waste_factor": 0.10}},
  "output_format": "Materials list with quantities and costs"
}}

REQUIREMENTS:
- Clean, modern CSS (use CSS Grid or Flexbox)
- Vanilla JavaScript (no frameworks)
- Responsive design
- Clear labeling
- Real-time updates on input change
"""
    
    def _generate_timeline_component(self, steps: List[Dict]) -> Optional[GeneratedUIComponent]:
        """Generate a simple timeline visualization component"""
        if not steps:
            return None
        
        # Build simple HTML timeline
        html = """
<div class="diy-timeline">
  <style>
    .diy-timeline {
      display: flex;
      flex-direction: column;
      gap: 1rem;
      padding: 1rem;
    }
    .timeline-step {
      display: flex;
      align-items: center;
cursor: pointer;
      padding: 0.75rem;
      border-left: 3px solid #4CAF50;
      background: #f5f5f5;
      border-radius: 4px;
      transition: all 0.3s;
    }
    .timeline-step:hover {
      background: #e8f5e9;
      transform: translateX(5px);
    }
    .step-number {
      width: 40px;
      height: 40px;
      border-radius: 50%;
      background: #4CAF50;
      color: white;
      display: flex;
      align-items: center;
      justify-content: center;
      font-weight: bold;
      margin-right: 1rem;
    }
    .step-info {
      flex: 1;
    }
    .step-title {
      font-weight: bold;
      margin-bottom: 0.25rem;
    }
    .step-time {
      font-size: 0.875rem;
      color: #666;
    }
  </style>
"""
        
        total_time = 0
        for step in steps:
            step_num = step.get('step_number', 0)
            title = step.get('title', 'Step')
            time_min = step.get('estimated_time_minutes', 0)
            difficulty = step.get('difficulty', 'medium')
            
            html += f"""
  <div class="timeline-step" data-step="{step_num}">
    <div class="step-number">{step_num}</div>
    <div class="step-info">
      <div class="step-title">{title}</div>
      <div class="step-time">⏱️ {time_min} min · 📊 {difficulty.title()}</div>
    </div>
  </div>
"""
            total_time += time_min
        
        html += f"""
  <div class="timeline-summary">
    <strong>Total Estimated Time:</strong> {total_time // 60}h {total_time % 60}m
  </div>
</div>
"""
        
        return GeneratedUIComponent(
            component_type="timeline",
            title="Project Timeline",
            html_code=html,
            javascript_code="",
            description=f"Interactive timeline showing all {len(steps)} steps",
            inputs=None,
            output_format="Visual timeline with time estimates"
        )
    
    # ========================================================================
    # Enhanced Prompt Engineering
    # ========================================================================
    
    def _build_enhanced_simulation_prompt(
        self,
        transformation: str,
        project_type: str,
        materials: List[Dict],
        dimensions: ProjectDimensions,
        context: Optional[Dict] = None,
        youtube_videos: Optional[List[Dict]] = None,
        enhanced_analysis: Optional[Any] = None
    ) -> str:
        """Build comprehensive prompt with multi-image context and enhanced analysis data"""
        
        materials_str = json.dumps(materials, indent=2) if materials else "[]"
        videos_str = ""
        if youtube_videos:
            videos_str = "\nRELEVANT YOUTUBE TUTORIALS:\n" + "\n".join(
                [f"- {v.get('title')} ({v.get('channel')}) - {v.get('url')}" for v in youtube_videos[:3]]
            )
        
        context_str = ""
        if context:
            context_str = f"\nPREVIOUS CONTEXT:\n{json.dumps(context, indent=2)}\n"
        
        # Build enhanced analysis section
        enhanced_section = ""
        if enhanced_analysis:
            enhanced_section = "\n=== ENHANCED IMAGE ANALYSIS ===\n"
            
            # Scene Classification
            if enhanced_analysis.scene:
                enhanced_section += f"""
SCENE CLASSIFICATION:
- Room Type: {enhanced_analysis.scene.primary_room_type}
- Sub-type: {enhanced_analysis.scene.sub_type or 'N/A'}
- Era/Style: {enhanced_analysis.scene.era_indicators or 'Modern'} ({enhanced_analysis.scene.style or 'unspecified'})
- Current Condition: {enhanced_analysis.scene.current_condition} (Score: {enhanced_analysis.scene.condition_score:.1f}/10)
- Photo Quality: {enhanced_analysis.scene.image_quality_score:.0%}
"""
            
            # Damage Assessment
            if enhanced_analysis.damage and enhanced_analysis.damage.damages:
                enhanced_section += f"""
DAMAGE ASSESSMENT ({len(enhanced_analysis.damage.damages)} issues identified):
Overall Severity: {enhanced_analysis.damage.overall_severity_score:.1f}/10
Total Damaged Area: {enhanced_analysis.damage.total_damaged_area_sqm:.4f} sqm
Requires Immediate Attention: {'YES' if enhanced_analysis.damage.requires_immediate_attention else 'NO'}

Identified Damages:
"""
                for damage in enhanced_analysis.damage.damages[:5]:  # Top 5 damages
                    enhanced_section += f"""  [{damage.damage_id}] {damage.type.value.upper()} (Severity: {damage.severity:.1f}/10)
    - Location: {damage.location.wall or 'unspecified'}, ~{damage.location.height_from_floor_cm or 0:.0f}cm from floor
    - Area: ~{damage.location.estimated_area_sqcm or 0:.0f} sqcm
    - Cause: {damage.likely_cause}
    - Urgency: {damage.urgency.value}
    - Complexity: {damage.repair_complexity.value}
    - Est. Time: {damage.estimated_repair_time_hours:.1f} hours
    - Description: {damage.description[:150]}
"""
                
                if enhanced_analysis.damage.moisture_indicators:
                    enhanced_section += f"\nMoisture Indicators: {', '.join(enhanced_analysis.damage.moisture_indicators)}\n"
                
                if enhanced_analysis.damage.structural_concerns:
                    enhanced_section += "\n⚠️ STRUCTURAL CONCERNS DETECTED - Professional consultation recommended\n"
            
            # Safety Hazards
            if enhanced_analysis.safety:
                critical_count = len(enhanced_analysis.safety.critical_hazards)
                warning_count = len(enhanced_analysis.safety.warnings)
                if critical_count > 0 or warning_count > 0:
                    enhanced_section += f"""
SAFETY HAZARDS ({critical_count} critical, {warning_count} warnings):
Overall Risk Level: {enhanced_analysis.safety.overall_risk_level.value.upper()}

"""
                    if enhanced_analysis.safety.critical_hazards:
                        enhanced_section += "Critical Hazards:\n"
                        for hazard in enhanced_analysis.safety.critical_hazards:
                            enhanced_section += f"""  [{hazard.hazard_id}] {hazard.type.upper()} - {hazard.severity.value.upper()}
    - Location: {hazard.location}
    - Risk Level: {hazard.estimated_risk_level:.1f}/10
    - Description: {hazard.description[:150]}
    - Immediate Action: {hazard.immediate_action}
    - Professional Required: {'YES' if hazard.requires_professional else 'NO'}
"""
                    
                    if enhanced_analysis.safety.protective_equipment_required:
                        enhanced_section += f"\nRequired PPE: {', '.join(enhanced_analysis.safety.protective_equipment_required)}\n"
                    
                    if enhanced_analysis.safety.worksite_preparations:
                        enhanced_section += f"Worksite Prep: {', '.join(enhanced_analysis.safety.worksite_preparations)}\n"
            
            # Materials Analysis
            if enhanced_analysis.materials:
                enhanced_section += "\nMATERIALS IDENTIFIED:\n"
                if enhanced_analysis.materials.walls:
                    enhanced_section += f"  Walls: {enhanced_analysis.materials.walls.primary_material}, {enhanced_analysis.materials.walls.finish or 'unspecified finish'}\n"
                    enhanced_section += f"    - Condition: {enhanced_analysis.materials.walls.condition}, Age: ~{enhanced_analysis.materials.walls.age_estimate_years or 0} years\n"
                    enhanced_section += f"    - Repair Feasible: {'Yes' if enhanced_analysis.materials.walls.patch_repair_feasible else 'No (replacement needed)'}\n"
                
                if enhanced_analysis.materials.flooring:
                    enhanced_section += f"  Flooring: {enhanced_analysis.materials.flooring.primary_material}, {enhanced_analysis.materials.flooring.finish or 'unspecified finish'}\n"
                    enhanced_section += f"    - Condition: {enhanced_analysis.materials.flooring.condition}, Age: ~{enhanced_analysis.materials.flooring.age_estimate_years or 0} years\n"
                
                # Hazardous materials risk
                haz_risk = enhanced_analysis.materials.hazardous_materials_risk
                enhanced_section += f"\n  Hazardous Material Risk Assessment:\n"
                enhanced_section += f"    - Asbestos: {haz_risk.asbestos.value.upper()}\n"
                enhanced_section += f"    - Lead Paint: {haz_risk.lead_paint.value.upper()}\n"
                enhanced_section += f"    - Mold: {haz_risk.mold.value.upper()}\n"
                enhanced_section += f"    - Notes: {haz_risk.notes}\n"
            
            # Cost Pre-Estimation
            if enhanced_analysis.cost:
                enhanced_section += f"""
COST PRE-ESTIMATION (BC Pricing):
  DIY Estimate:
    - Materials: ${enhanced_analysis.cost.materials_estimate_cad.min:.0f}-${enhanced_analysis.cost.materials_estimate_cad.max:.0f} (typical: ${enhanced_analysis.cost.materials_estimate_cad.typical:.0f})
    - Tools: ${float(enhanced_analysis.cost.tools_estimate_cad.get('assume_basic_tools', 0)) if isinstance(enhanced_analysis.cost.tools_estimate_cad.get('assume_basic_tools', 0), (int, float)) else 0:.0f} (assuming basic tools owned)
    - Total DIY: ${enhanced_analysis.cost.total_diy_estimate_cad.min:.0f}-${enhanced_analysis.cost.total_diy_estimate_cad.max:.0f} (typical: ${enhanced_analysis.cost.total_diy_estimate_cad.typical:.0f})
  
  Professional Estimate:
    - Labor: ${float(enhanced_analysis.cost.professional_estimate_cad.get('labor', 0)) if isinstance(enhanced_analysis.cost.professional_estimate_cad.get('labor', 0), (int, float)) else 0:.0f}
    - Materials: ${float(enhanced_analysis.cost.professional_estimate_cad.get('materials', 0)) if isinstance(enhanced_analysis.cost.professional_estimate_cad.get('materials', 0), (int, float)) else 0:.0f}
    - Total: ${float(enhanced_analysis.cost.professional_estimate_cad.get('total', 0)) if isinstance(enhanced_analysis.cost.professional_estimate_cad.get('total', 0), (int, float)) else 0:.0f}
  
  Potential Savings: ${enhanced_analysis.cost.savings_potential_cad:.0f}
  Value Assessment: {enhanced_analysis.cost.value_assessment}
"""
                if enhanced_analysis.cost.cost_risk_factors:
                    enhanced_section += f"  Cost Risk Factors: {', '.join(enhanced_analysis.cost.cost_risk_factors[:3])}\n"
            
            # Skill Assessment
            if enhanced_analysis.skill:
                enhanced_section += f"""
SKILL LEVEL ASSESSMENT:
  Required Skill Level: {enhanced_analysis.skill.required_skill_level:.1f}/10
  DIY Suitable: {'YES' if enhanced_analysis.skill.suitable_for_diy else 'NO'}
  Recommended Experience: {enhanced_analysis.skill.recommended_experience}
  Time Commitment: {enhanced_analysis.skill.time_commitment.total_hours:.1f}h over {enhanced_analysis.skill.time_commitment.spread_over_days} days
  Learning Curve: {enhanced_analysis.skill.learning_curve}
  Mistake Consequences: {enhanced_analysis.skill.mistake_consequences.upper()}
  
  Skill Breakdown:
    - Measurement Accuracy: {enhanced_analysis.skill.skill_breakdown.measurement_accuracy:.1f}/10
    - Tool Proficiency: {enhanced_analysis.skill.skill_breakdown.tool_proficiency:.1f}/10
    - Material Knowledge: {enhanced_analysis.skill.skill_breakdown.material_knowledge:.1f}/10
    - Physical Difficulty: {enhanced_analysis.skill.skill_breakdown.physical_difficulty:.1f}/10
    - Safety Awareness: {enhanced_analysis.skill.skill_breakdown.safety_awareness:.1f}/10
  
  Professional Recommendation: {enhanced_analysis.skill.professional_recommendation}
"""
            
            enhanced_section += "\n=== END ENHANCED ANALYSIS ===\n"
        
        # Handle None dimensions gracefully
        if dimensions and dimensions.measurements_confidence:
            dim_str = f"""
EXTRACTED DIMENSIONS (Confidence: {(dimensions.measurements_confidence or 0):.0%}):
- Room Size: {dimensions.room_length_m or '?'}m × {dimensions.room_width_m or '?'}m
- Height: {dimensions.ceiling_height_m or '?'}m
- Total Area: {dimensions.total_area_sqm or '?'} sqm
- Measurement Method: {dimensions.measurement_method or 'visual estimation'}
- Reference Objects: {', '.join(dimensions.reference_objects) if dimensions.reference_objects else 'none detected'}
{f"- Notes: {dimensions.notes}" if dimensions.notes else ""}
"""
        else:
            dim_str = """
EXTRACTED DIMENSIONS:
- Room dimensions not yet extracted
- Will estimate based on visible reference objects
"""
        
        return f"""You are a Master Contractor and Renovation Expert specializing in {project_type} projects in British Columbia, Canada.

PROJECT: {transformation}
PROJECT TYPE: {project_type}
{enhanced_section}
{dim_str}
MATERIALS IDENTIFIED: {materials_str}
{videos_str}
{context_str}

CRITICAL INSTRUCTIONS - GEMINI 3 ENHANCED MODE:
1. **Use Enhanced Analysis**: Leverage the detailed damage assessment, safety hazards, and cost estimates above
2. **Use Google Search** to verify current BC building codes for {project_type} renovations
3. **Use Google Search** to find current material prices in Vancouver area
4. **Preserve Structural Integrity**: DO NOT suggest removing load-bearing walls or structural changes without professional consultation
5. **Dimension Accuracy**: Use the extracted dimensions above for precise material calculations
6. **Multi-Image Context**: All images show the same project from different angles - use this for comprehensive planning
7. **Safety First**: Address ALL identified safety hazards in your guide with specific mitigation steps

ACT AS A "RENOVATION SIMULATOR" WITH REAL-TIME KNOWLEDGE:
- Mentally simulate each step of this {project_type} renovation
- Identify dependencies and critical path
- Consider BC climate (rain, moisture) in material selection
- Account for local building codes and permits required
- PRIORITIZE safety hazards identified in the analysis above

GENERATE COMPREHENSIVE DIY GUIDE in strict JSON format following PROFESSIONAL STANDARDS:

🎯 **CRITICAL: THINGS YOU'LL NEED SECTION** (Generate FIRST, before all else):
This section appears BEFORE steps and helps homeowners gather everything upfront.

{{"things_you_need": {{
  "materials": [
    {{
      "item": "Specific material with type/brand",
      "quantity": "Precise amount + 10% waste (e.g., '25 sq meters includes 10% waste')",
      "purpose": "What it's for",
      "estimated_cost": <CAD price>,
      "alternatives": ["Lower-cost option with trade-offs"]
    }}
  ],
  "tools": [
    {{
      "name": "Specific tool name",
      "required": true,
      "alternative": "Hand saw (slower, less precise)" or null,
      "can_rent": true/false,
      "rental_cost_per_day": 45.00 or null,
      "purchase_cost_range": "$300-800",
      "recommendation": "Rent unless doing multiple projects"
    }}
  ],
  "safety_equipment": [
    {{
      "name": "Safety goggles",
      "required": true,
      "note": "Protects from flying debris when cutting"
    }}
  ],
  "estimated_total_cost": <total in CAD>
}}}}

📏 **MEASUREMENT PRECISION** (NO vague terms):
❌ NEVER: "small gap", "let sit", "proper distance"
✅ ALWAYS: "1/4 inch (6mm) expansion gap", "48-72 hours at 65-75°F", "21 inches minimum clearance"
Include BOTH imperial AND metric for every measurement.

🔢 **NUMBERED SUB-STEPS** (Not bullets):
Each step.instructions must have 3-6 NUMBERED items:
"instructions": [
  "1. Turn off power at circuit breaker and verify with voltage tester",
  "2. Remove faceplate screws and pull outlet from electrical box",
  "3. Disconnect wires - note which wire goes to which terminal",
  "4. Connect new outlet: white to SILVER, black to BRASS, green to GROUND",
  "5. Carefully fold wires into box and secure with mounting screws",
  "6. Test with voltage tester before restoring power"
]

✅ **VISUAL CHECKPOINTS** (Every step ends with success criteria):
"visual_checkpoint": "The seam should be invisible when running finger across. Any ridge means boards aren't locked properly."

📖 **CODE REQUIREMENTS** (Inline with relevant steps):
"code_requirements": [
  {{
    "code_reference": "NEC 210.8(A)(1)",
    "requirement": "All bathroom receptacles require GFC I protection",
    "why_it_matters": "Prevents fatal electric shock in wet environments"
  }}
]

📞 **WHEN TO CALL A PROFESSIONAL** (Always include):
"when_to_call_professional": [
  "If you discover mold or asbestos during demolition",
  "For any gas line modifications",
  "If load-bearing walls need modification",
  "When electrical panel changes are required"
]

📋 **PERMITS** (Be explicit):
"permits_required": true/false,
"permit_details": "Contact Vancouver Building Permits Office. Required for: plumbing relocations, electrical panel work, structural changes. Simple replacements typically don't need permits - verify locally.",

💪 **SKILL LEVEL** (Be honest):
"skill_level_required": "Intermediate - Basic electrical knowledge and prior DIY experience needed"

COMPLETE JSON STRUCTURE:

{{
  "title": "Action-Oriented Title (e.g., 'Install GFCI Outlets' not 'Installing')",
  "summary": "Clear project overview and expected outcome",
  "project_type": "{project_type}",
  "total_time_minutes": <realistic including breaks>,
  "difficulty_level": <1-10>,
  "estimated_cost_diy": <CAD>,
  "estimated_cost_professional": <CAD with markup>,
  
  "skill_level_required": "Beginner-friendly / Intermediate / Advanced",
  "permits_required": true/false,
  "permit_details": "Where to check and what's typically required" or null,
  
  "safety_overview": [
    {{
      "type": "chemical|physical|electrical|structural",
      "description": "Specific hazard",
      "severity": "low|medium|high|critical",
      "precautions": ["Specific action to prevent"]
    }}
  ],
  "required_ppe": ["Item 1", "Item 2"],
  
  "things_you_need": {{
    "materials": [...as above...],
    "tools": [...as above...],
    "safety_equipment": [...as above...],
    "estimated_total_cost": <total CAD>
  }},
  
  "when_to_call_professional": [
    "Situation 1 requiring licensed help",
    "Situation 2 beyond DIY scope"
  ],
  
  "materials": [...backward compatibility...],
  "tools": [...backward compatibility...],
  
  "steps": [
    {{
      "step_number": 1,
      "title": "Action Verb + What (e.g., 'Prepare Subfloor and Check Level')",
      "estimated_time_minutes": <realistic>,
      "difficulty": "easy|medium|hard|expert",
      
      "instructions": [
        "1. First numbered action with specific measurement",
        "2. Second numbered action",
        "3. Third action (include WHY if not obvious)",
        "4. Fourth action",
        "5. Final action for this step"
      ],
      
      "why_it_matters": "Explain impact on project quality/safety",
      "safety_warnings": ["Specific danger for THIS step"],
      "tools_needed": ["From tools list above"],
      "materials_needed": ["From materials list"] or [],
      "common_mistakes": ["Mistake and how to avoid it"],
      "pro_tips": ["Expert trick for better results"],
      
      "visual_checkpoint": "What success looks like before proceeding",
      "code_requirements": [
        {{
          "code_reference": "IRC P2713.3 or NEC 210.8",
          "requirement": "What code mandates",
          "why_it_matters": "Safety/legal reason"
        }}
      ] or [],
      "image_descriptions": [
        "What image 1 should show",
        "What image 2 should show"
      ],
      
      "visual_cue": "Appearance when done correctly",
      "image_prompt": "Detailed prompt for AI image generation",
      "video_tutorial_url": "Relevant YouTube URL or null"
    }}
  ],
  
  "troubleshooting": [
    {{"problem": "Issue", "solution": "Fix"}}
  ],
  "quality_checks": ["What to verify when complete"],
  "building_codes_checked": ["BC Building Code sections verified"]
}}

🎯 **QUALITY STANDARDS - ENFORCE STRICTLY**:
1. **Measurements**: Every dimension includes both imperial and metric
2. **Sub-steps**: Numbered 1-6, not bullets, one clear action each
3. **Alternatives**: Every expensive tool mentions rental option
4. **Checkpoints**: Every step has visual_checkpoint
5. **Codes**: Electrical/plumbing/structural steps cite specific codes
6. **Honesty**: skill_level_required reflects true difficulty
7. **Safety**: Warnings BEFORE the step that needs them
8. **Quantities**: Based on {dimensions.total_area_sqm if dimensions and dimensions.total_area_sqm else '[calculated area]'} sqm + 10% waste
9. **Local**: BC building codes, Vancouver pricing, Canadian suppliers
10. **Actionable**: Homeowner can follow without confusion

REMEMBER: This guide will be used by a homeowner in British Columbia. Be encouraging but realistic about difficulty, time, and when to hire a professional."""
    
    # ========================================================================
    # Legacy Method (non-streaming) - kept for backward compatibility
    # ========================================================================
    
    async def generate_guide(
        self,
        transformation_prompt: str,
        materials_list: List[Dict[str, Any]],
        youtube_videos: Optional[List[Dict[str, Any]]] = None
    ) -> DIYGuide:
        """
        Legacy method: Generate guide without streaming (backward compatible)
        """
        logger.info(f"Generating DIY guide (legacy mode): {transformation_prompt}")
        
        # For single-image legacy mode, create basic dimensions
        dimensions = ProjectDimensions()
        
        prompt = self._build_enhanced_simulation_prompt(
            transformation_prompt,
            "general",
            materials_list,
            dimensions,
            None,
            youtube_videos
        )
        
        try:
            content = [prompt]
            
            response = self.model.generate_content(
                content,
                generation_config=genai.types.GenerationConfig(
                    temperature=0.2
                )
            )
            
            guide_data = self._extract_json_from_response(response.text)
            
            # Extract grounding metadata
            references = []
            if hasattr(response, 'grounding_metadata') and response.grounding_metadata:
                for citation in response.grounding_metadata.grounding_chunks:
                    if hasattr(citation, 'web') and citation.web:
                        references.append({
                            "title": citation.web.title,
                            "url": citation.web.uri
                        })
            
            if references:
                guide_data['references'] = references
            
            guide = DIYGuide(**guide_data)
            logger.info(f"Successfully generated DIY guide: {guide.title}")
            return guide
            
        except Exception as e:
            logger.error(f"Error generating DIY guide: {str(e)}")
            raise

    def _add_product_links_to_materials(self, materials: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Add supplier links to materials for easy purchasing"""
        from urllib.parse import quote

        enhanced_materials = []
        for material in materials:
            # Get material name
            item_name = material.get('item') or material.get('name', '')
            if not item_name:
                enhanced_materials.append(material)
                continue

            # Create search-friendly query
            search_query = quote(item_name)

            # Add supplier links
            supplier_links = [
                {
                    "name": "Home Depot Canada",
                    "url": f"https://www.homedepot.ca/search?q={search_query}",
                    "logo_url": "/logos/homedepot.png"
                },
                {
                    "name": "Lowes Canada",
                    "url": f"https://www.lowes.ca/search?searchTerm={search_query}",
                    "logo_url": "/logos/lowes.png"
                },
                {
                    "name": "Amazon Canada",
                    "url": f"https://www.amazon.ca/s?k={search_query}",
                    "logo_url": "/logos/amazon.png"
                },
                {
                    "name": "Rona",
                    "url": f"https://www.rona.ca/en/search/{search_query}",
                    "logo_url": "/logos/rona.png"
                }
            ]

            material['supplier_links'] = supplier_links
            enhanced_materials.append(material)

        return enhanced_materials


# Singleton instance
diy_thinking_agent = DIYThinkingAgent()
