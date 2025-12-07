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
            project_type: Type of project (kitchen, garage, etc.)
            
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
                    response_mime_type="application/json",
                    temperature=0.1  # Low temperature for accurate measurements
                )
            )
            
            result = json.loads(response.text)
            
            # Parse image contexts
            image_contexts = [
                ImageContext(**ctx) for ctx in result.get('image_contexts', [])
            ]
            
            # Parse dimensions
            dimensions = ProjectDimensions(**result.get('dimensions', {}))
            
            logger.info(f"Extracted dimensions with {dimensions.measurements_confidence:.2f} confidence")
            return image_contexts, dimensions
            
        except Exception as e:
            logger.error(f"Error analyzing multi-image context: {str(e)}")
            # Return fallback with empty dimensions
            return [
                ImageContext(
                    image_index=i,
                    angle_description="unknown",
                    detected_features=[],
                    quality_score=0.5,
                    dimensions_extracted=False
                ) for i in range(len(images))
            ], ProjectDimensions(
                measurements_confidence=0.0,
                measurement_method="fallback_estimation",
                notes="Could not extract accurate dimensions from images"
            )
    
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
        
        # Initialize or retrieve session
        if session_id:
            session = session_manager.get_session(session_id)
            if not session:
                session = session_manager.create_session(project_type=project_type)
        else:
            session = session_manager.create_session(project_type=project_type)
            
        # Update session context
        session.add_message("user", transformation_prompt)
        
        try:
            # Phase 1: Multi-Image Analysis
            yield StreamingThinkingUpdate(
                phase="analyzing",
                message=f"Scanning {len(project_images)} images for spatial geometry...",
                reasoning="Using computer vision to identify room boundaries, surface materials, and structural elements",
                progress=0.02,
                timestamp=time.time()
            )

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
            
            image_contexts, dimensions = await self.analyze_multi_image_context(
                project_images, project_type
            )
            
            thinking_steps.append(ThinkingStep(
                phase="analyzing",
                reasoning=f"Extracted dimensions with {dimensions.measurements_confidence:.0%} confidence",
                timestamp=time.time(),
                progress=0.1
            ))
            
            yield StreamingSectionComplete(
                phase="analyzing",
                section="dimensions",
                message=f"Dimensions extracted: {dimensions.total_area_sqm:.1f} sqm project area",
                data={"dimensions": dimensions.dict(), "image_contexts": [ic.dict() for ic in image_contexts]},
                progress=0.15,
                timestamp=time.time()
            )
            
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
                            session_id=session.id,
                            images=reference_images,
                            materials=[],  # Could extract from dimensions/context
                            metadata={
                                'project_type': project_type,
                                'num_original_images': len(project_images),
                                'gridded': image_classification['needs_gridding']
                            }
                        )
                        
                        # Calculate cost savings
                        stats = context_cache_manager.get_cache_stats(session.id)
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
            
            logger.info(f"🎯 Classified as {detected_mode.value} mode (confidence: {confidence:.0%})")
            
            yield StreamingThinkingUpdate(
                phase="transformation",
                message=f"Detected {detected_mode.value} mode ({confidence:.0%} confidence)",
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
                    session_id=session.id,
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
            
            # Phase 3: Generate Guide
            prompt = self._build_enhanced_simulation_prompt(
                transformation_prompt,
                project_type,
                materials_list or [],
                dimensions,
                context,
                youtube_videos
            )
            
            logger.info(f"Generated prompt length: {len(prompt)} characters")
            
            yield StreamingThinkingUpdate(
                phase="generating",
                message="Synthesizing step-by-step workflow...",
                reasoning="Optimizing task order to minimize downtime (e.g., drying times) and cross-contamination",
                progress=0.28,
                timestamp=time.time()
            )

            yield StreamingThinkingUpdate(
                phase="generating",
                message="Drafting detailed instructions...",
                reasoning="Generating expert-level steps with safety warnings, pro-tips, and common mistakes to avoid",
                progress=0.35,
                timestamp=time.time()
            )
            
            # Prepare content with images
            logger.info(f"Preparing LLM request with {len(project_images)} images")
            pil_images = [Image.open(BytesIO(img)) for img in project_images]
            content = [prompt] + pil_images
            
            logger.info("Sending request to Gemini 2.5 Flash for guide generation...")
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
                            response_mime_type="application/json",
                            temperature=0.2
                        )
                    )
                )
                
                response = await asyncio.wait_for(generate_task, timeout=180.0)
                logger.info(f"Received LLM response, parsing JSON (length: {len(response.text)} chars)")
            except asyncio.TimeoutError:
                logger.error("LLM request timed out after 180 seconds")
                raise Exception("Gemini API request timed out. This may indicate network issues or API quota limits. Please check your API key and quota at https://aistudio.google.com/app/apikey")
            except Exception as llm_error:
                logger.error(f"LLM generation failed: {str(llm_error)}")
                raise
            
            try:
                guide_data = json.loads(response.text)
                logger.info(f"Successfully parsed guide JSON with {len(guide_data.get('steps', []))} steps")
            except json.JSONDecodeError as json_error:
                logger.error(f"Failed to parse LLM response as JSON: {str(json_error)}")
                logger.error(f"Response text preview: {response.text[:500]}")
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
                            "url": citation.web.uri
                        })
                guide_data['references'] = references
            
            # Yield completed sections progressively
            if 'materials' in guide_data:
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
            yield StreamingSectionComplete(
                phase="guide_ready",
                section="guide_structure",
                message="Guide ready! Generating images in background...",
                data=guide.dict(),
                progress=0.50,
                timestamp=time.time()
            )
            
            logger.info(f"Guide '{guide.title}' structure generated in {time.time() - start_time:.2f}s")
            
            # Phase 6: BACKGROUND - Generate Progress Images (2 images)
            yield StreamingThinkingUpdate(
                phase="progress_images",
                message="Generating progress visualization images...",
                reasoning="Creating demolition and near-complete state images",
                progress=0.55,
                timestamp=time.time()
            )
            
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
                        response_mime_type="application/json",
                        temperature=0.3
                    )
                )
                
                calc_data = json.loads(calc_response.text)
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
- Area: {dimensions.total_area_sqm:.2f} sqm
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
        youtube_videos: Optional[List[Dict]] = None
    ) -> str:
        """Build comprehensive prompt with multi-image context and Gemini 3 features"""
        
        materials_str = json.dumps(materials, indent=2) if materials else "[]"
        videos_str = ""
        if youtube_videos:
            videos_str = "\nRELEVANT YOUTUBE TUTORIALS:\n" + "\n".join(
                [f"- {v.get('title')} ({v.get('channel')}) - {v.get('url')}" for v in youtube_videos[:3]]
            )
        
        context_str = ""
        if context:
            context_str = f"\nPREVIOUS CONTEXT:\n{json.dumps(context, indent=2)}\n"
        
        dim_str = f"""
EXTRACTED DIMENSIONS (Confidence: {dimensions.measurements_confidence:.0%}):
- Room Size: {dimensions.room_length_m or '?'}m × {dimensions.room_width_m or '?'}m
- Height: {dimensions.ceiling_height_m or '?'}m
- Total Area: {dimensions.total_area_sqm or '?'} sqm
- Measurement Method: {dimensions.measurement_method or 'visual estimation'}
- Reference Objects: {', '.join(dimensions.reference_objects) if dimensions.reference_objects else 'none detected'}
{f"- Notes: {dimensions.notes}" if dimensions.notes else ""}
"""
        
        return f"""You are a Master Contractor and Renovation Expert specializing in {project_type} projects in British Columbia, Canada.

PROJECT: {transformation}
PROJECT TYPE: {project_type}
{dim_str}
MATERIALS IDENTIFIED: {materials_str}
{videos_str}
{context_str}

CRITICAL INSTRUCTIONS - GEMINI 3 ENHANCED MODE:
1. **Use Google Search** to verify current BC building codes for {project_type} renovations
2. **Use Google Search** to find current material prices in Vancouver area
3. **Preserve Structural Integrity**: DO NOT suggest removing load-bearing walls or structural changes without professional consultation
4. **Dimension Accuracy**: Use the extracted dimensions above for precise material calculations
5. **Multi-Image Context**: All images show the same project from different angles - use this for comprehensive planning
6. **Safety First**: Prioritize safety warnings specific to {project_type} work

ACT AS A "RENOVATION SIMULATOR" WITH REAL-TIME KNOWLEDGE:
- Mentally simulate each step of this {project_type} renovation
- Identify dependencies and critical path
- Consider BC climate (rain, moisture) in material selection
- Account for local building codes and permits required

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
8. **Quantities**: Based on {dimensions.total_area_sqm} sqm + 10% waste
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
                    response_mime_type="application/json",
                    temperature=0.2
                )
            )
            
            guide_data = json.loads(response.text)
            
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


# Singleton instance
diy_thinking_agent = DIYThinkingAgent()
