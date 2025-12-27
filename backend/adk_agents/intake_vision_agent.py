"""
Intake & Vision Agent (Spoke 1)

Multimodal LlmAgent that analyzes user images and extracts structured renovation requirements.

Based on Google ADK patterns:
- LlmAgent for flexible reasoning
- before_model_callback for artifact injection
- Gemini 2.5 Flash multimodal vision

This replaces the monolithic image analysis in the old diy_thinking_agent.py
"""

import logging
import base64
from typing import List, Dict, Any, Optional, Union
from io import BytesIO
from PIL import Image

from prompt_configs.prompts_config import PROMPTS
from models.project_state import ProjectState, RoomDimensions, SafetyHazard, SeverityLevel
from models.diy_guide import ImageContext
# Import enhanced models for comprehensive analysis
from models.enhanced_prompts_models import DimensionExtractionResponse, HazardDetectionResponse
from models.image_analysis_models import ImageAnalysisResponse
# Import context caching service
from services.context_cache_service import get_context_cache_service

logger = logging.getLogger(__name__)


class IntakeVisionAgent:
    """
    First agent in the workflow - analyzes uploaded images and user prompt
    to extract a structured RenovationBrief.
    
    Responsibilities:
    - Visual analysis of room photos
    - Dimension extraction using reference objects
    - Safety hazard identification (asbestos, lead, structural issues)
    - Material & condition assessment
    - Persist RenovationBrief to ProjectState
    """
    
    def __init__(self, gemini_client, use_context_caching: bool = True):
        """
        Initialize with Gemini client for vision capabilities.
        
        Args:
            gemini_client: Configured Google GenAI client (from adk_config)
            use_context_caching: Enable context caching for 97% cost reduction (default: True)
        """
        self.name = "IntakeVisionAgent"
        self.client = gemini_client
        self.use_context_caching = use_context_caching
        self.cache_service = get_context_cache_service(gemini_client) if use_context_caching else None
        self._dimension_cache_key: Optional[str] = None
        self._hazard_cache_key: Optional[str] = None
        self.model_name = "gemini-2.5-flash"
        
        logger.info(f"{self.name} initialized with {self.model_name}")
    
    async def run(
        self,
        project_state: ProjectState,
        images: List[bytes],
        user_prompt: str,
        execution_logger = None
    ) -> Dict[str, Any]:
        """
        Analyze images and extract renovation requirements.
        
        Args:
            project_state: Current project state
            images: List of uploaded image bytes
            user_prompt: User's renovation description
            
        Returns:
            Analysis results to be merged into ProjectState
        """
        logger.info(f"🔍 {self.name} analyzing {len(images)} images for {project_state.project_type}")
        
        project_state.log_agent_action(
            agent_name=self.name,
            action="start_analysis",
            data={"num_images": len(images), "prompt_length": len(user_prompt)}
        )
        
        try:
            # NEW: Step 0: Classify Images (if multiple)
            image_roles = None
            best_image_idx = 0
            if len(images) > 1:
                from services.image_classifier import ImageClassifier
                classifier = ImageClassifier(self.client)
                image_roles = await classifier.classify_all(images)
                best_image_idx = image_roles["primary_geometry"][0]
                logger.info(f"📊 {classifier.get_role_summary(image_roles)}")
            
            # Step 1: Dimension Extraction (use best image)
            best_image = images[best_image_idx]
            dimensions = await self._extract_dimensions([best_image], project_state.project_type, execution_logger)
            
            # Step 2: Safety Hazard Detection
            hazards = await self._detect_safety_hazards(images, project_state.project_type, execution_logger)
            
            # Step 3: Material & Condition Assessment
            condition_report = await self._assess_condition(images, user_prompt, execution_logger)
            
            # Step 4: Determine Project Suitability
            is_suitable = await self._check_suitability(hazards, condition_report)
            
            # NEW: Step 5: Material Identification (from detail shots if available)
            detected_materials = {}
            if image_roles and image_roles["details"]:
                detected_materials = await self._identify_materials_from_details(
                    [images[i] for i in image_roles["details"]],
                    project_state.project_type,
                    execution_logger
                )
            
            # Compile results
            results = {
                "dimensions": dimensions,
                "safety_hazards": hazards,
                "condition_notes": condition_report,
                "project_suitable_for_diy": is_suitable,
                "suitability_notes": self._generate_suitability_notes(hazards),
                "image_roles": image_roles,  # NEW: Store classification results
                "detected_materials": detected_materials,  # NEW: Materials from detail shots
                "all_images": images  # NEW: Store all images for step generation
            }
            
            return results
            
        except Exception as e:
            logger.error(f"Error in vision analysis: {e}")
            project_state.log_agent_action(
                agent_name=self.name,
                action="analysis_error",
                data={"error": str(e)}
            )
            return {}
    
    async def _extract_dimensions(
        self,
        images: List[bytes],
        project_type: str,
        execution_logger = None,
        use_enhanced_model: bool = False
    ) -> Union[RoomDimensions, DimensionExtractionResponse, None]:
        """
        Extract room dimensions using reference objects (doors, outlets, tiles).
        
        Uses Gemini's spatial understanding to identify standard objects
        and calculate proportional measurements.
        
        Args:
            images: List of image bytes
            project_type: Type of project
            execution_logger: Optional logger
            use_enhanced_model: If True, returns DimensionExtractionResponse (50+ fields),
                              If False, returns legacy RoomDimensions
        """
        prompt = self._build_dimension_prompt(project_type, len(images))
        
        if execution_logger:
            execution_logger.log_prompt("Dimension Extraction", prompt, model=self.model_name)
        
        try:
            from PIL import Image
            from io import BytesIO
            from models.spatial_analysis import RoomGeometry
            
            pil_images = [Image.open(BytesIO(img_bytes)) for img_bytes in images]
            
            # Use context caching if enabled (cost reduction via implicit/explicit caching)
            if self.use_context_caching and self.cache_service:
                # Create cache on first call
                if not self._dimension_cache_key:
                    self._dimension_cache_key = await self.cache_service.create_cache(
                        prompt=prompt,
                        model="models/gemini-2.5-flash",  # Use models/ prefix
                        ttl_seconds=3600  # 1 hour cache
                    )
                    logger.info(f"📦 Created dimension extraction cache: {self._dimension_cache_key}")

                # Generate with cache (97% reduction if explicit, automatic if implicit)
                logger.info(f"🎯 Using cached dimension extraction")
                response = await self.cache_service.generate_with_cache(
                    cache_name=self._dimension_cache_key,
                    image_data=images[0],  # First image for context
                    temperature=0.2,
                    max_output_tokens=4096
                )
            else:
                # Call Gemini API without caching (full cost)
                logger.info(f"🔍 Calling Gemini Vision API for dimension extraction (no cache)...")
                response = self.client.models.generate_content(
                    model="gemini-2.5-flash",
                    contents=[prompt] + pil_images,
                )
            
            if execution_logger:
                execution_logger.log_llm_response("Dimension Extraction", response.text, model=self.model_name)
            
            logger.info(f"✅ Gemini response received: {response.text[:200]}...")
            
            # Extract JSON from markdown code blocks if present
            from utils.json_parser import extract_json_from_response
            
            json_data = extract_json_from_response(response.text)
            
            # If enhanced model requested, try to parse with DimensionExtractionResponse
            if use_enhanced_model:
                try:
                    if json_data:
                        enhanced_result = DimensionExtractionResponse.model_validate(json_data)
                        logger.info(f"📐 Enhanced dimension analysis: {len(str(enhanced_result.model_dump()))} chars")
                        return enhanced_result
                    else:
                        logger.warning("No JSON for enhanced model, falling back to legacy")
                except Exception as e:
                    logger.warning(f"Enhanced model parsing failed: {e}, using legacy format")
            
            # Validate with Pydantic (legacy RoomGeometry)
            try:
                if json_data:
                    geometry = RoomGeometry.model_validate(json_data)
                else:
                    raise ValueError("No JSON extracted from response")
                
                if geometry.confidence_score >= 0.5:
                    # Use parsed dimensions from Gemini
                    dimensions = RoomDimensions(
                        room_length_ft=geometry.estimated_length_ft or 12.0,
                        room_width_ft=geometry.estimated_width_ft or 10.0,
                        ceiling_height_ft=geometry.estimated_height_ft or 8.0,
                        total_area_sqft=geometry.total_area_sqft or 120.0,
                        measurement_method=f"ai_vision_analysis_{geometry.reference_object_type}" if geometry.reference_object_type else "ai_vision_estimated",
                        confidence_score=geometry.confidence_score,
                        reference_objects=[geometry.reference_object_type] if geometry.reference_object_detected else ["estimated"],
                        notes=geometry.reasoning[:200] if geometry.reasoning else ""
                    )
                    logger.info(f"📐 Parsed dimensions: {dimensions.total_area_sqft:.1f} sqft (confidence: {dimensions.confidence_score:.0%})")
                else:
                    # Low confidence - use reasonable defaults
                    logger.warning(f"Low confidence ({geometry.confidence_score:.0%}), using defaults")
                    dimensions = RoomDimensions(
                        room_length_ft=12.0,
                        room_width_ft=10.0,
                        ceiling_height_ft=8.0,
                        total_area_sqft=120.0,
                        measurement_method="ai_vision_analysis_estimated",
                        confidence_score=geometry.confidence_score,
                        reference_objects=["estimated_from_context"],
                        notes=geometry.limitations if geometry.limitations else "Unable to extract precise measurements"
                    )
                
            except Exception as parse_error:
                logger.warning(f"Pydantic validation failed: {parse_error}")
                # Fallback to defaults
                dimensions = RoomDimensions(
                    room_length_ft=12.0,
                    room_width_ft=10.0,
                    ceiling_height_ft=8.0,
                    total_area_sqft=120.0,
                    measurement_method="ai_vision_analysis_fallback",
                    confidence_score=0.5,
                    reference_objects=["fallback"],
                    notes="Validation error, using typical room size"
                )
            
            logger.debug(f"Dimensions: {dimensions.total_area_sqft} sqft ({dimensions.confidence_score:.0%} confidence)")
            return dimensions
            
        except Exception as e:
            logger.warning(f"Dimension extraction failed: {e}", exc_info=True)
            return None
    
    async def _detect_safety_hazards(
        self,
        images: List[bytes],
        project_type: str,
        execution_logger = None
    ) -> List[SafetyHazard]:
        """
        Identify ALL safety hazards in uploaded images using evidence-based analysis.
        """
        prompt = PROMPTS.intake_vision.hazard_detection.format(
            project_type=project_type
        )
        
        if execution_logger:
            execution_logger.log_prompt("Hazard Detection", prompt, model=self.model_name)
        
        try:
            from PIL import Image
            from io import BytesIO
            from models.spatial_analysis import SafetyHazardsResponse, HazardDetection
            
            pil_images = [Image.open(BytesIO(img_bytes)) for img_bytes in images]
            
            # Use context caching if enabled (cost reduction via implicit/explicit caching)
            if self.use_context_caching and self.cache_service:
                # Create cache on first call
                if not self._hazard_cache_key:
                    self._hazard_cache_key = await self.cache_service.create_cache(
                        prompt=prompt,
                        model="models/gemini-2.5-flash",  # Use models/ prefix
                        ttl_seconds=3600  # 1 hour cache
                    )
                    logger.info(f"📦 Created hazard detection cache: {self._hazard_cache_key}")

                # Generate with cache (97% reduction if explicit, automatic if implicit)
                logger.info(f"🎯 Using cached hazard detection")
                response = await self.cache_service.generate_with_cache(
                    cache_name=self._hazard_cache_key,
                    image_data=images[0],  # First image for context
                    temperature=0.2,
                    max_output_tokens=4096
                )
            else:
                # Call Gemini API without caching (full cost)
                logger.info(f"🔍 Calling Gemini Vision API for hazard detection (no cache)...")
                response = self.client.models.generate_content(
                    model="gemini-2.5-flash",
                    contents=[prompt] + pil_images,
                )
            
            if execution_logger:
                execution_logger.log_llm_response("Hazard Detection", response.text, model=self.model_name)
            
            logger.info(f"✅ Gemini hazard analysis completed")
            
            # Extract JSON from markdown code blocks if present
            from utils.json_parser import extract_json_from_response
            
            json_data = extract_json_from_response(response.text)
            
            # Validate with Pydantic
            try:
                if json_data:
                    hazard_response = SafetyHazardsResponse.model_validate(json_data)
                else:
                    raise ValueError("No JSON extracted from response")
                
                # Convert to SafetyHazard objects
                hazards = []
                severity_map = {
                    "CRITICAL": SeverityLevel.CRITICAL,
                    "HIGH": SeverityLevel.HIGH,
                    "MODERATE": SeverityLevel.MODERATE,
                    "LOW": SeverityLevel.LOW
                }
                
                for idx, h in enumerate(hazard_response.hazards):
                    hazards.append(SafetyHazard(
                        hazard_id=f"haz_ai_{idx+1:03d}",
                        hazard_type=h.hazard_type,
                        severity=severity_map.get(h.severity, SeverityLevel.MODERATE),
                        location=h.location,
                        description=h.visual_evidence,
                        immediate_action_required=h.severity == "CRITICAL",
                        immediate_action=h.immediate_action,
                        requires_professional=h.requires_professional,
                        estimated_risk_level=h.estimated_risk_level
                    ))
                
                logger.info(f"📋 Detected {len(hazards)} safety hazards")
                return hazards
                
            except Exception as parse_error:
                logger.warning(f"Pydantic validation failed: {parse_error}")
                return []
            
        except Exception as e:
            logger.warning(f"Hazard detection failed: {e}", exc_info=True)
            return []
    
    async def _assess_condition(
        self,
        images: List[bytes],
        user_prompt: str,
        execution_logger = None
    ) -> str:
        """
        Generate a comprehensive condition assessment using enhanced 410-line prompt.
        
        Uses PROMPTS.intake_vision.condition_assessment (enhanced prompt)
        
        Returns:
            Text description of current condition
        """
        from prompt_configs.prompts_config import PROMPTS
        
        prompt = PROMPTS.intake_vision.condition_assessment.format(
            user_prompt=user_prompt,
            room_type="general",  # Can be passed as parameter if available
            project_type="renovation"  # Can be passed as parameter if available
        )
        
        if execution_logger:
            execution_logger.log_prompt("Condition Assessment", prompt, model=self.model_name)
        
        try:
            from PIL import Image
            from io import BytesIO
            
            pil_images = [Image.open(BytesIO(img_bytes)) for img_bytes in images]
            
            logger.info(f"🔍 Calling Gemini Vision API for condition assessment...")
            response = self.client.models.generate_content(
                model="gemini-2.5-flash",
                contents=[prompt] + pil_images
            )
            
            if execution_logger:
                execution_logger.log_llm_response("Condition Assessment", response.text, model=self.model_name)
            
            logger.info(f"✅ Gemini condition assessment completed")
            return response.text
            
        except Exception as e:
            logger.warning(f"Condition assessment failed: {e}")
            return "Unable to assess condition from provided images."
    
    async def _check_suitability(
        self,
        hazards: List[SafetyHazard],
        condition_report: str
    ) -> bool:
        """
        Determine if project is suitable for DIY.
        
        Rules:
        - Any CRITICAL hazard = not suitable
        - More than 2 HIGH hazards = not suitable
        - Asbestos/lead detected = not suitable
        - Otherwise = suitable with warnings
        """
        for hazard in hazards:
            if hazard.severity == SeverityLevel.CRITICAL:
                return False
            
            if hazard.hazard_type in ["asbestos", "lead_paint", "structural_failure"]:
                return False
        
        high_hazards = [h for h in hazards if h.severity == SeverityLevel.HIGH]
        if len(high_hazards) > 2:
            return False
        
        return True
    
    def _generate_suitability_notes(self, hazards: List[SafetyHazard]) -> Optional[str]:
        """Generate human-readable suitability notes"""
        if not hazards:
            return "No safety concerns identified. Project appears suitable for DIY."
        
        notes = []
        for hazard in hazards:
            if hazard.requires_professional:
                notes.append(f"⚠️ {hazard.hazard_type}: {hazard.immediate_action}")
        
        if notes:
            return "CAUTION: " + " | ".join(notes)
        
        return "Minor safety concerns noted. Proceed with caution."
    
    def _build_dimension_prompt(self, project_type: str, num_images: int) -> str:
        """
        Build the enhanced spatial analysis prompt using centralized config.
        
        Uses PROMPTS.intake_vision.dimension_extraction (340-line enhanced prompt)
        """
        from prompt_configs.prompts_config import PROMPTS
        
        return PROMPTS.intake_vision.dimension_extraction.format(
            room_type=project_type,
            project_type=project_type
        )

    async def _identify_materials_from_details(
        self,
        detail_images: List[bytes],
        project_type: str,
        execution_logger = None
    ) -> Dict[str, any]:
        """
        Identify existing materials from close-up detail shots.
        
        Args:
            detail_images: List of detail/closeup image bytes
            project_type: Type of project (kitchen, bathroom, etc.)
            execution_logger: Optional execution logger
            
        Returns:
            Dict of detected materials by category
        """
        if not detail_images:
            return {}
        
        prompt = f"""
Analyze these {len(detail_images)} close-up detail images of a {project_type}.

Identify the existing materials and their condition:

1. **Floor Material**: Type, pattern, color, condition
2. **Wall Finish**: Type (paint/wallpaper/tile), color, sheen, condition
3. **Cabinets** (if visible): Material, finish, color, style
4. **Countertops** (if visible): Material type, color, edge profile
5. **Fixtures** (if visible): Material and finish

For each material found, provide:
- Material type (be specific: "12x12 ceramic tile" not just "tile")
- Color description
- Condition (excellent/good/fair/poor)
- Notable features or damage

Return JSON:
{{
  "floor": {{"type": "...", "color": "...", "condition": "..."}},
  "walls": {{"finish": "...", "color": "...", "condition": "..."}},
  "cabinets": {{"material": "...", "finish": "...", "style": "..."}},
  "countertop": {{"material": "...", "color": "..."}},
  "fixtures": {{"descriptions": ["..."]}}
}}

Only include categories visible in the images. Return "null" for unseen items.
"""
        
        if execution_logger:
            execution_logger.log_prompt("Material Identification", prompt, model=self.model_name)
        
        try:
            from PIL import Image
            from io import BytesIO
            
            pil_images = [Image.open(BytesIO(img_bytes)) for img_bytes in detail_images]
            
            logger.info(f"🔍 Identifying materials from {len(detail_images)} detail images...")
            response = self.client.models.generate_content(
                model="gemini-2.5-flash",
                contents=[prompt] + pil_images,
            )
            
            if execution_logger:
                execution_logger.log_llm_response("Material Identification", response.text, model=self.model_name)
            
            # Parse JSON response
            from utils.json_parser import extract_json_from_response
            materials = extract_json_from_response(response.text)
            
            if materials:
                logger.info(f"✅ Identified materials: {list(materials.keys())}")
                return materials
            else:
                logger.warning("⚠️ No materials identified from detail shots")
                return {}
                
        except Exception as e:
            logger.error(f"❌ Error identifying materials: {e}")
            return {}
    
    # ========================================================================
    # STUDIO-SPECIFIC METHODS (Virtual Staging, Segmentation, etc.)
    # ========================================================================
    
    async def detect_furniture(
        self,
        image: bytes,
        room_type: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        Detect all furniture items in an image for virtual staging workflows.
        
        Returns list of furniture with bounding boxes, dimensions, style, condition.
        Used for: Virtual staging, furniture removal, furniture finder.
        """
        logger.info(f"🪑 Detecting furniture in {room_type or 'unknown room'}")
        
        prompt = f"""Analyze this image and detect ALL furniture items.

For each item, provide:
1. Item name (e.g., "sofa", "coffee table", "armchair")
2. Approximate dimensions in meters (width x depth x height)
3. Location in room (e.g., "against left wall", "center", "near window")
4. Style (modern, traditional, rustic, etc.)
5. Condition (excellent, good, fair, poor)
6. Color/material description
7. Estimated value (low, medium, high)

Room type: {room_type or "unknown"}

Return as JSON array:
[
  {{
    "item": "sectional sofa",
    "dimensions_m": {{"width": 2.8, "depth": 1.6, "height": 0.85}},
    "location": "against left wall",
    "style": "modern",
    "condition": "good",
    "color": "gray fabric",
    "value_tier": "medium"
  }},
  ...
]"""

        try:
            # Convert image bytes to Gemini format
            import base64
            image_b64 = base64.b64encode(image).decode('utf-8')
            
            response = await self.client.generate_content([
                prompt,
                {"mime_type": "image/jpeg", "data": image_b64}
            ])
            
            from utils.json_parser import extract_json_from_response
            furniture_list = extract_json_from_response(response.text)
            
            logger.info(f"✅ Detected {len(furniture_list)} furniture items")
            return furniture_list
            
        except Exception as e:
            logger.error(f"❌ Furniture detection failed: {e}")
            return []
    
    async def analyze_empty_space(
        self,
        image: bytes,
        room_type: str
    ) -> Dict[str, Any]:
        """
        Analyze an empty room for virtual staging.
        
        Returns spatial data needed to generate appropriate furniture placement.
        """
        logger.info(f"📏 Analyzing empty space for {room_type} staging")
        
        prompt = f"""Analyze this empty {room_type} for virtual staging.

Provide:
1. Room dimensions (estimate using reference objects)
2. Empty wall spaces (suitable for furniture placement)
3. Natural light sources (windows, direction)
4. Existing architectural features (fireplace, built-ins, etc.)
5. Flooring type and condition
6. Wall color and finish
7. Style hints from existing finishes
8. Recommended furniture layout zones

Return as JSON:
{{
  "dimensions": {{
    "length_m": 4.2,
    "width_m": 3.8,
    "ceiling_height_m": 2.7,
    "floor_area_m2": 16.0
  }},
  "empty_walls": [
    {{"position": "north wall", "length_m": 4.2, "suitable_for": "sofa or media console"}},
    {{"position": "east wall", "length_m": 3.8, "suitable_for": "accent chair or bookshelf"}}
  ],
  "lighting": {{
    "natural_light": "large window on south wall",
    "quality": "abundant",
    "direction": "south-facing"
  }},
  "features": ["crown molding", "hardwood floors"],
  "flooring": {{"type": "hardwood", "color": "medium oak", "condition": "good"}},
  "walls": {{"color": "off-white", "finish": "matte"}},
  "style_hints": "traditional architectural details suggest classic or transitional style",
  "recommended_zones": [
    {{"zone": "main seating", "location": "north wall", "furniture": "sofa + coffee table"}},
    {{"zone": "accent seating", "location": "corner", "furniture": "armchair + side table"}}
  ]
}}"""

        try:
            import base64
            image_b64 = base64.b64encode(image).decode('utf-8')
            
            response = await self.client.generate_content([
                prompt,
                {"mime_type": "image/jpeg", "data": image_b64}
            ])
            
            from utils.json_parser import extract_json_from_response
            empty_space_data = extract_json_from_response(response.text)
            
            logger.info(f"✅ Empty space analysis complete: {empty_space_data.get('dimensions', {})}")
            return empty_space_data
            
        except Exception as e:
            logger.error(f"❌ Empty space analysis failed: {e}")
            return {}
    
    async def generate_segmentation_mask(
        self,
        image: bytes,
        target_objects: List[str]
    ) -> bytes:
        """
        Generate segmentation mask for specific objects (for Nano Banana inpainting).
        
        Uses Gemini Vision to identify object boundaries, then creates binary mask.
        White (255) = areas to edit, Black (0) = areas to preserve.
        
        Args:
            image: Original image bytes
            target_objects: List of objects to segment (e.g., ["sofa", "coffee table"])
            
        Returns:
            Binary mask image (PNG bytes)
        """
        logger.info(f"🎭 Generating segmentation mask for: {target_objects}")
        
        prompt = f"""Identify the EXACT pixel boundaries of these objects in the image:
{', '.join(target_objects)}

For each object, provide:
1. Bounding box coordinates (x, y, width, height) as percentage of image
2. Rough shape outline points (for better mask accuracy)

Return as JSON:
{{
  "objects": [
    {{
      "name": "sofa",
      "bbox": {{"x_pct": 10, "y_pct": 40, "width_pct": 60, "height_pct": 45}},
      "shape_type": "rectangular"  // or "curved", "complex"
    }}
  ],
  "image_width": 1920,
  "image_height": 1080
}}"""

        try:
            import base64
            from PIL import Image, ImageDraw
            import io
            
            image_b64 = base64.b64encode(image).decode('utf-8')
            
            response = await self.client.generate_content([
                prompt,
                {"mime_type": "image/jpeg", "data": image_b64}
            ])
            
            from utils.json_parser import extract_json_from_response
            mask_data = extract_json_from_response(response.text)
            
            # Create binary mask
            img = Image.open(io.BytesIO(image))
            mask_img = Image.new('L', img.size, 0)  # Start with black (preserve)
            draw = ImageDraw.Draw(mask_img)
            
            # Draw white rectangles for each target object
            for obj in mask_data.get("objects", []):
                bbox = obj["bbox"]
                x1 = int(bbox["x_pct"] / 100 * img.width)
                y1 = int(bbox["y_pct"] / 100 * img.height)
                x2 = x1 + int(bbox["width_pct"] / 100 * img.width)
                y2 = y1 + int(bbox["height_pct"] / 100 * img.height)
                
                draw.rectangle([x1, y1, x2, y2], fill=255)  # White = edit
            
            # Convert mask to bytes
            mask_bytes = io.BytesIO()
            mask_img.save(mask_bytes, format='PNG')
            mask_bytes = mask_bytes.getvalue()
            
            logger.info(f"✅ Segmentation mask generated ({len(target_objects)} objects)")
            return mask_bytes
            
        except Exception as e:
            logger.error(f"❌ Segmentation mask generation failed: {e}")
            # Return empty mask (all black = preserve everything)
            from PIL import Image
            import io
            img = Image.open(io.BytesIO(image))
            mask_img = Image.new('L', img.size, 0)
            mask_bytes = io.BytesIO()
            mask_img.save(mask_bytes, format='PNG')
            return mask_bytes.getvalue()
    
    async def identify_furniture_in_generated_image(
        self,
        staged_image: bytes,
        room_type: str
    ) -> List[Dict[str, Any]]:
        """
        Identify furniture items in a virtually staged image (for furniture finder).
        
        Used after Nano Banana generates a staged room, to find purchasable matches.
        """
        logger.info(f"🔍 Identifying furniture in generated staging for {room_type}")
        
        prompt = f"""This is a virtually staged {room_type}. Identify all furniture items shown.

For each item, provide detailed specifications for product matching:
1. Item type (sofa, chair, table, etc.)
2. Style (modern, mid-century, traditional, etc.)
3. Approximate dimensions (W x D x H in inches)
4. Color/finish
5. Material (fabric, leather, wood, metal, etc.)
6. Key features (e.g., "tufted back", "tapered legs", "brass hardware")
7. Price tier estimate (budget, mid-range, luxury)

This will be used to find real purchasable products that match.

Return as JSON array with detailed specs."""

        try:
            import base64
            image_b64 = base64.b64encode(staged_image).decode('utf-8')
            
            response = await self.client.generate_content([
                prompt,
                {"mime_type": "image/jpeg", "data": image_b64}
            ])
            
            from utils.json_parser import extract_json_from_response
            furniture_specs = extract_json_from_response(response.text)
            
            logger.info(f"✅ Identified {len(furniture_specs)} furniture items for matching")
            return furniture_specs
            
        except Exception as e:
            logger.error(f"❌ Furniture identification failed: {e}")
            return []


# ============================================================================
# Testing
# ============================================================================

if __name__ == "__main__":
    import asyncio
    from models.project_state import ProjectState, ProjectPhase
    
    async def test_intake_agent():
        """Test the Intake & Vision Agent"""
        
        # Mock project state
        project = ProjectState(
            project_id="test-intake",
            session_id="session-intake",
            user_id="user-test",
            project_type="kitchen",
            user_prompt="Remodel my outdated kitchen with modern finishes",
            current_phase=ProjectPhase.INTAKE
        )
        
        # Mock images (in reality these would be actual image bytes)
        mock_images = [b"image1", b"image2"]
        
        # Initialize agent (client would be from adk_config in production)
        agent = IntakeVisionAgent(gemini_client=None)  # Mock client
        
        # Run analysis
        results = await agent.run(
            project_state=project,
            images=mock_images,
            user_prompt="Remodel kitchen"
        )
        
        print("Intake Analysis Results:")
        print(f"  Dimensions: {results['dimensions']}")
        print(f"  Hazards: {len(results['safety_hazards'])}")
        print(f"  Suitable for DIY: {results['project_suitable_for_diy']}")
        print(f"  Notes: {results['suitability_notes']}")
    
    asyncio.run(test_intake_agent())
