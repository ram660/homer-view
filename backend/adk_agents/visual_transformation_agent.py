"""
Visual Transformation Agent - Uses Gemini 2.5 Flash Image (Nano Banana) for photorealistic transformations.

Based on Nano Banana Hackathon winning techniques:
- Subject Consistency (from RoomRecast, AnimaBanana)
- In-painting (from The Banana Board)
- Material Physics Rendering (from Nano Banana Pro research)
"""

import logging
from typing import List, Dict, Any, Optional, Union
from io import BytesIO
from PIL import Image

from prompt_configs.prompts_config import PROMPTS
# Import enhanced models for comprehensive analysis
from models.image_analysis_models import ImageAnalysisResponse
# Import context caching service
from services.context_cache_service import get_context_cache_service

logger = logging.getLogger(__name__)


# Material Physics Prompt Library (from research)
MATERIAL_PROMPTS = {
    "wood_oak_matte": "Wide-plank European White Oak with matte oil finish. Visible wire-brushed grain texture. Desaturated warm tones. Low reflectivity.",
    "wood_walnut": "Rich walnut hardwood, hand-scraped texture, medium gloss finish, deep brown with natural color variation",
    "marble_honed_carrara": "Honed Carrara Marble. Soft, diffuse reflection. Subsurface scattering visible on edges. Grey veining with high frequency detail.",
    "marble_polished": "Polished marble with sharp, distinct reflections. Low surface roughness, high specularity. Mirror-like finish.",
    "granite_polished": "Polished granite countertop. Specular reflection. Visible crystalline structure. Deep colors with flecks.",
    "quartz_engineered": "Engineered quartz, uniform pattern, slight sheen, consistent color, minimal veining",
    "brass_unlacquered": "Unlacquered Brass fixture. Living finish with slight patina. Warm, specular highlights. Brushed texture.",
    "brass_polished": "Polished brass hardware, mirror-like finish, bright warm gold tones, high reflection",
    "chrome_polished": "Polished chrome finish, cool metallic sheen, sharp reflections, minimal surface texture",
    "matte_black": "Matte black powder-coated finish, no reflections, deep uniform color, soft texture",
    "velvet_navy": "Navy blue performance velvet. Anisotropic reflection (sheen changes with angle). Deep ambient occlusion in the tufting.",
    "linen_natural": "Natural linen fabric, textured weave visible, soft drape, warm neutral tones, slight wrinkles",
    "leather_cognac": "Cognac brown leather, natural grain texture, slight sheen, rich warm tones, soft patina",
    "glass_frameless": "Frameless tempered glass. Slight green tint on edges (iron content). Sharp refraction of background. Surface condensation near top.",
    "tile_subway_glossy": "White ceramic subway tile, 3x6 inch, beveled edge, glossy finish, clean grout lines",
    "tile_porcelain_matte": "Large format porcelain tile, matte finish, minimal variation, thin grout lines",
    "concrete_polished": "Polished concrete flooring, slight aggregate visible, cool grey tones, subtle sheen",
    "paint_matte_white": "Matte white paint, flat finish, no sheen, uniform coverage, soft surface",
    "paint_eggshell": "Eggshell paint finish, slight sheen, washable surface, subtle texture reflection"
}


# Lighting Architecture Presets (from research)
LIGHTING_PRESETS = {
    "real_estate": "Interior real estate photography. High Dynamic Range (HDR). Balanced exposure between interior and exterior window views. All interior lights turned on. Neutral white balance (5000K).",
    "golden_hour": "Cinematic Golden Hour lighting. Low sun angle entering from West-facing windows. Long, dramatic hard shadows stretching across the floor. Warm 2700K ambient fill light.",
    "evening_ambient": "Evening interior lighting. Warm ambient glow from table lamps and floor lamps. Soft shadows. Cozy 2700K color temperature.",
    "construction": "Flat, even task lighting. No shadows. High contrast. 6000K cool white light. Optimized for clarity and inspection.",
    "natural_diffuse": "Soft natural daylight, overcast sky, diffused through windows, no harsh shadows, 6500K color temperature",
    "modern_minimal": "Clean modern lighting, recessed ceiling lights, under-cabinet LEDs, 4000K neutral white, balanced illumination"
}


# Camera/Viewpoint Definitions (from research)
CAMERA_PRESETS = {
    "eye_level": "Eye-level perspective, camera height at 5'6\", horizon line central",
    "two_point": "Two-point perspective with vertical lines remaining parallel (Z-axis straight), professional architectural photography",
    "wide_angle": "Wide-angle 16mm lens, expanded field of view, slight barrel distortion for spacious feel",
    "detail_macro": "Macro 100mm f/2.8, shallow depth of field, sharp focus on foreground subject, background bokeh",
    "top_down": "Top-down plan view, orthographic projection from zenith, layout verification perspective"
}


class VisualTransformationAgent:
    """
    Agent for generating photorealistic room transformations using Gemini 2.5 Flash Image.
    
    Capabilities:
    - Before/After renovations
    - Style transfer
    - In-painting (change specific elements)
    - Product placement (digital twin staging)
    """
    
    def __init__(self, gemini_image_client, use_context_caching: bool = True):
        """
        Initialize with Gemini 2.5 Flash Image client.
        
        Args:
            gemini_image_client: Configured Gemini client for image generation
            use_context_caching: Enable context caching for 97% cost reduction (default: True)
        """
        self.client = gemini_image_client
        self.model_name = "gemini-2.5-flash-image"
        self.use_context_caching = use_context_caching
        self.cache_service = get_context_cache_service(gemini_image_client) if use_context_caching else None
        self._analysis_cache_key: Optional[str] = None
        
        logger.info(f"VisualTransformationAgent initialized with {self.model_name}" + 
                   (" (context caching enabled)" if use_context_caching else ""))
    
    async def generate_transformation(
        self,
        original_image: bytes,
        style_prompt: str,
        preserve_constraints: List[str] = None,
        change_targets: List[str] = None,
        lighting_preset: str = "real_estate",
        camera_preset: str = "eye_level",
        execution_logger = None
    ) -> Dict[str, Any]:
        """
        Generate photorealistic transformation of a room with comprehensive metadata.
        
        Args:
            original_image: Original room photo (bytes)
            style_prompt: Design style (e.g., "Modern Farmhouse", "Industrial Loft")
            preserve_constraints: Elements to keep (e.g., ["room_geometry", "windows"])
            change_targets: Elements to modify (e.g., ["cabinetry", "flooring"])
            lighting_preset: Lighting setup key from LIGHTING_PRESETS
            camera_preset: Camera setup key from CAMERA_PRESETS
            execution_logger: Optional logger for tracing
            
        Returns:
            Dict with:
                - image_bytes: Generated image
                - spatial_analysis: Room dimensions and spatial data
                - detected_objects: Objects identified in original image
                - materials_detected: Materials identified in original
                - colors_detected: Color palette from original
                - transformation_metadata: What changed and why
        """
        preserve_constraints = preserve_constraints or [
            "room_geometry", "wall_positions", "window_locations", "door_locations",
            "ceiling_height", "floor_area", "architectural_features", "room_dimensions"
        ]
        change_targets = change_targets or ["surface_finishes", "furniture_style", "decor_elements"]
        
        # Step 1: Analyze original image for spatial data and detected elements
        logger.info("📊 Analyzing original image...")
        analysis_data = await self._analyze_original_image(original_image, execution_logger)
        
        # Step 2: Build advanced prompt with strict dimension preservation
        prompt = self._build_transformation_prompt(
            style_prompt=style_prompt,
            preserve=preserve_constraints,
            change=change_targets,
            lighting=LIGHTING_PRESETS.get(lighting_preset, LIGHTING_PRESETS["real_estate"]),
            camera=CAMERA_PRESETS.get(camera_preset, CAMERA_PRESETS["eye_level"]),
            spatial_context=analysis_data.get("spatial_analysis", {})
        )
        
        if execution_logger:
            execution_logger.log_prompt("Visual Transformation", prompt, model=self.model_name)
        
        try:
            from google.genai import types
            
            logger.info(f"🎨 Generating transformation with {self.model_name}...")

            contents = [
                types.Part.from_bytes(data=original_image, mime_type="image/jpeg"),
                types.Part.from_text(text=prompt),
            ]

            def _make_config(include_modalities: bool) -> types.GenerateContentConfig:
                config_kwargs: Dict[str, Any] = {
                    "temperature": 0.3,  # Very low for strict dimension preservation
                    "safety_settings": [
                        {"category": "HARM_CATEGORY_DANGEROUS_CONTENT", "threshold": "BLOCK_NONE"},
                        {"category": "HARM_CATEGORY_HARASSMENT", "threshold": "BLOCK_NONE"},
                        {"category": "HARM_CATEGORY_HATE_SPEECH", "threshold": "BLOCK_NONE"},
                        {"category": "HARM_CATEGORY_SEXUALLY_EXPLICIT", "threshold": "BLOCK_NONE"},
                    ],
                }
                if include_modalities:
                    config_kwargs["response_modalities"] = ["IMAGE"]
                return types.GenerateContentConfig(**config_kwargs)

            try:
                response = self.client.models.generate_content(
                    model=self.model_name,
                    contents=contents,
                    config=_make_config(include_modalities=True),
                )
            except Exception as api_error:
                # Some backend API versions reject `responseModalities`.
                msg = str(api_error)
                if "responseModalities" in msg and "generation_config" in msg:
                    logger.warning(
                        "Gemini API rejected response_modalities; retrying without it. "
                        "Consider using a v1beta client for image models."
                    )
                    response = self.client.models.generate_content(
                        model=self.model_name,
                        contents=contents,
                        config=_make_config(include_modalities=False),
                    )
                else:
                    raise
            
            # Extract image from response
            generated_image = self._extract_image_from_response(response)
            
            if execution_logger:
                execution_logger.log_step("Image Generation", {
                    "model": self.model_name,
                    "style": style_prompt,
                    "size_bytes": len(generated_image) if generated_image else 0
                })
            
            logger.info(f"✅ Transformation generated ({len(generated_image)} bytes)")
            
            # Step 3: Generate transformation metadata (materials, products, tutorials)
            logger.info("📝 Generating transformation metadata...")
            transformation_metadata = await self._generate_transformation_metadata(
                style_prompt=style_prompt,
                change_targets=change_targets,
                spatial_analysis=analysis_data.get("spatial_analysis", {}),
                execution_logger=execution_logger
            )
            
            return {
                "image_bytes": generated_image,
                "spatial_analysis": analysis_data.get("spatial_analysis", {}),
                "detected_objects": analysis_data.get("detected_objects", []),
                "materials_detected": analysis_data.get("materials_detected", []),
                "colors_detected": analysis_data.get("colors_detected", []),
                "transformation_metadata": transformation_metadata
            }
            
        except Exception as e:
            logger.error(f"Transformation failed: {e}", exc_info=True)
            if execution_logger:
                execution_logger.log_error("Image Generation Failed", str(e))
            return None
    
    def _build_transformation_prompt(
        self,
        style_prompt: str,
        preserve: List[str],
        change: List[str],
        lighting: str,
        camera: str,
        spatial_context: Dict[str, Any] = None
    ) -> str:
        """
        Build structured transformation prompt following research guidelines.
        
        Format: [Dimension Lock] + [Camera] + [Preserve] + [Change] + [Lighting] + [Quality] + [Negative]
        """
        preserve_text = "\n".join([f"- {item}" for item in preserve])
        change_text = "\n".join([f"- {item}" for item in change])
        
        # Add spatial context if available
        dimension_text = ""
        if spatial_context and spatial_context.get("dimensions"):
            dims = spatial_context["dimensions"]
            dimension_text = f"""
DIMENSION LOCK (maintain these exact measurements):
- Room dimensions: {dims.get('width_m', 'N/A')}m × {dims.get('length_m', 'N/A')}m
- Ceiling height: {dims.get('ceiling_height_m', 'N/A')}m
- Floor area: {dims.get('area_sqm', 'N/A')}m²
- Output image MUST maintain the exact same pixel dimensions as the input image
- All walls, windows, doors, and structural elements MUST stay in their exact positions
"""
        else:
            dimension_text = """
DIMENSION LOCK:
- Output image MUST be the EXACT same pixel dimensions as the input image
- Room geometry MUST remain identical to input (same walls, ceiling, floor boundaries)
- All architectural features MUST stay in their exact positions and proportions
"""
        
        prompt = f"""
{dimension_text}
{camera}

PRESERVE (keep exactly as shown in the image):
{preserve_text}

CHANGE ONLY (apply {style_prompt} style to these elements only):
{change_text}

{lighting}

QUALITY REQUIREMENTS:
- Photorealistic, interior design magazine quality
- 4K resolution, sharp focus
- Professional color grading
- Accurate material physics (reflections, shadows, textures)
- Seamless blending at all edges
- Natural lighting behavior for time of day

NEGATIVE CONSTRAINTS:
- No room dimension changes
- No wall movement or removal
- No ceiling height changes
- No window/door repositioning
- No curved walls (unless in original)
- No floating furniture
- No impossible physics
- No structural element removal
- No distorted perspective
- No fish-eye effect
- No blurry textures
- No watermarks
- No inconsistent scale
- No extra objects not specified

CRITICAL: Maintain the exact room geometry and spatial layout from the input image.
Only apply aesthetic changes to the specified surfaces.
The output image dimensions must exactly match the input image dimensions.
"""
        return prompt
    
    async def _analyze_original_image(
        self, 
        image_bytes: bytes, 
        execution_logger=None,
        use_enhanced_model: bool = False
    ) -> Union[Dict[str, Any], ImageAnalysisResponse]:
        """
        Analyze the original image using comprehensive 580-line enhanced prompt.
        
        Uses PROMPTS.visual_transformation.image_analysis for 500+ field extraction:
        - Spatial dimensions with multi-image cross-referencing
        - Object inventory (30-50+ objects with 15+ attributes each)
        - Material catalog (10-20+ materials with paint color matches)
        - Color palette (7 dominant colors with Benjamin Moore/Sherwin Williams matches)
        - Comprehensive lighting analysis (natural + artificial)
        - Style/design analysis with trend assessment
        - Functional assessment (workflow, ergonomics, storage)
        - Renovation opportunities (quick wins, medium, major, layout changes)
        - Market positioning analysis
        
        Args:
            image_bytes: Image to analyze
            execution_logger: Optional logger
            use_enhanced_model: If True, returns ImageAnalysisResponse (500+ fields),
                              If False, returns legacy Dict format
        """
        try:
            from google.genai import types
            from prompt_configs.prompts_config import PROMPTS
            
            # Use centralized enhanced prompt (580 lines, 500+ fields)
            analysis_prompt = PROMPTS.visual_transformation.image_analysis.format(
                room_type="general",  # Can be detected or passed as parameter
                project_type="transformation"
            )
            
            # Use context caching if enabled (97% cost reduction)
            if self.use_context_caching and self.cache_service:
                # Create cache on first call
                if not self._analysis_cache_key:
                    self._analysis_cache_key = await self.cache_service.create_cache(
                        prompt=analysis_prompt,
                        model="gemini-2.5-flash",
                        ttl_seconds=3600  # 1 hour cache
                    )
                    logger.info(f"📦 Created image analysis cache: {self._analysis_cache_key}")
                
                # Generate with cache
                logger.info(f"🎯 Using cached image analysis (97% cost reduction)")
                response = await self.cache_service.generate_with_cache(
                    cache_name=self._analysis_cache_key,
                    image_data=image_bytes,
                    temperature=0.2,
                    max_output_tokens=8192
                )
            else:
                # Call Gemini API without caching (full cost)
                logger.info(f"🔍 Analyzing image without cache (full cost)...")
                response = self.client.models.generate_content(
                    model="gemini-2.5-flash",  # Use vision model for analysis
                    contents=[
                        types.Part.from_bytes(data=image_bytes, mime_type="image/jpeg"),
                        types.Part.from_text(text=analysis_prompt)
                    ],
                    config=types.GenerateContentConfig(
                        temperature=0.2
                    )
                )
            
            # Parse JSON response
            import json
            response_text = response.text.strip()
            # Remove markdown code fences if present
            if response_text.startswith("```json"):
                response_text = response_text[7:]
            if response_text.startswith("```"):
                response_text = response_text[3:]
            if response_text.endswith("```"):
                response_text = response_text[:-3]
            
            # If enhanced model requested, parse with ImageAnalysisResponse
            if use_enhanced_model:
                try:
                    enhanced_result = ImageAnalysisResponse.model_validate_json(response_text.strip())
                    logger.info(f"✅ Enhanced image analysis: {len(str(enhanced_result.model_dump()))} chars")
                    if execution_logger:
                        execution_logger.log_step("Image Analysis (Enhanced)", {
                            "objects": len(enhanced_result.object_inventory),
                            "materials": len(enhanced_result.material_catalog),
                            "colors": len(enhanced_result.color_palette.dominant_colors)
                        })
                    return enhanced_result
                except Exception as e:
                    logger.warning(f"Enhanced model parsing failed: {e}, using legacy format")
            
            # Legacy format (for backward compatibility)
            analysis_data = json.loads(response_text.strip())
            
            if execution_logger:
                execution_logger.log_step("Image Analysis", analysis_data)
            
            logger.info(f"✅ Image analysis complete: {analysis_data.get('spatial_analysis', {}).get('room_type', 'unknown')} room")
            return analysis_data
            
        except Exception as e:
            logger.error(f"Image analysis failed: {e}", exc_info=True)
            return {
                "spatial_analysis": {},
                "detected_objects": [],
                "materials_detected": [],
                "colors_detected": [],
                "architectural_features": []
            }
    
    async def _generate_transformation_metadata(
        self,
        style_prompt: str,
        change_targets: List[str],
        spatial_analysis: Dict[str, Any],
        execution_logger=None
    ) -> Dict[str, Any]:
        """
        Generate comprehensive transformation metadata including materials, products, and tutorials.
        """
        try:
            from google.genai import types
            
            room_type = spatial_analysis.get("room_type", "room")
            dimensions = spatial_analysis.get("dimensions", {})
            area_sqm = dimensions.get("area_sqm", 20)

            metadata_prompt = f"""
Generate detailed renovation planning metadata for transforming a {room_type} to {style_prompt} style.

Room specifications:
- Type: {room_type}
- Area: {area_sqm}m²
- Change targets: {', '.join(change_targets)}

IMPORTANT:
- Do NOT invent specific product SKUs, brand names, or exact live prices.
- Provide reasonable *estimates* for costs and labor, but keep them clearly as estimates.
- Return ONLY valid JSON, no markdown.

Return this schema (field names must match exactly):

{{
    "changes_detected": [
        {{"category": "<walls|flooring|ceiling|fixtures|cabinets|appliances|furniture>", "item": "<what>", "from": "<before>", "to": "<after>"}}
    ],
    "materials_needed": [
        {{
            "material": "<name>",
            "quantity": <number>,
            "unit": "<sqm|linear_m|pieces|liters>",
            "cost_per_unit": <number>,
            "total_cost": <number>,
            "category": "<flooring|paint|hardware|etc>",
            "supplier_suggestions": ["Home Depot Canada", "Rona", "Lowe's Canada", "Local supplier"]
        }}
    ],
    "labor_breakdown": [
        {{
            "trade": "<carpenter|electrician|plumber|painter|tile setter|handyman>",
            "task": "<description>",
            "hours": <number>,
            "rate_per_hour": <number>,
            "total_cost": <number>,
            "complexity": "<low|medium|high>"
        }}
    ],
    "timeline": {{
        "total_weeks": <number>,
        "phases": [
            {{"phase": "<demolition|prep|installation|finishing>", "duration_days": <number>, "description": "<details>", "dependencies": ["<optional>"]}}
        ]
    }},
    "cost_summary": {{
        "materials_total": <number>,
        "labor_total": <number>,
        "permits_fees": <number>,
        "contingency": <number>,
        "total_min": <number>,
        "total_max": <number>,
        "most_likely": <number>
    }},
    "contractor_types_needed": ["<general contractor>", "<electrician>", "<plumber>", "<painter>", "<tile setter>", "<cabinet installer>", "<countertop fabricator>"],
    "difficulty_level": "<DIY Possible|Professional Recommended|Professional Required>",
    "key_considerations": ["<important notes>"],
    "money_saving_tips": ["<tips>"],
    "upgrade_opportunities": ["<upgrades>"],
    "roi_estimate": "<optional string>"
}}
"""
            
            response = self.client.models.generate_content(
                model="gemini-2.5-flash",
                contents=[types.Part.from_text(text=metadata_prompt)],
                config=types.GenerateContentConfig(
                    temperature=0.3
                )
            )
            
            # Parse JSON response
            import json
            response_text = response.text.strip()
            if response_text.startswith("```json"):
                response_text = response_text[7:]
            if response_text.startswith("```"):
                response_text = response_text[3:]
            if response_text.endswith("```"):
                response_text = response_text[:-3]
            
            metadata = json.loads(response_text.strip())

            # Enrich with real-world links (no invented SKUs/prices)
            try:
                from services.youtube_service import youtube_service

                materials = [m.get("material", "") for m in metadata.get("materials_needed", [])[:3]]
                videos = await youtube_service.search_tutorial_videos(
                    transformation_prompt=f"{style_prompt} {room_type} renovation",
                    materials=materials,
                    max_results=5,
                )
                metadata["tutorial_videos"] = videos
            except Exception as e:
                logger.warning(f"Could not fetch YouTube tutorials: {e}")
                metadata["tutorial_videos"] = []

            try:
                from services.product_search_service import product_search_service

                product_links = await product_search_service.search_product_links(
                    materials_needed=metadata.get("materials_needed", []),
                    location="Vancouver, BC",
                )
                metadata["product_links"] = product_links
            except Exception as e:
                logger.warning(f"Could not fetch product links: {e}")
                metadata["product_links"] = {}
            
            if execution_logger:
                execution_logger.log_step("Transformation Metadata", metadata)
            
            logger.info("✅ Transformation metadata generated")
            return metadata
            
        except Exception as e:
            logger.error(f"Metadata generation failed: {e}", exc_info=True)
            return {
                "changes_detected": [],
                "materials_needed": [],
                "labor_breakdown": [],
                "timeline": {"total_weeks": 0, "phases": []},
                "cost_summary": {
                    "materials_total": 0,
                    "labor_total": 0,
                    "permits_fees": 0,
                    "contingency": 0,
                    "total_min": 0,
                    "total_max": 0,
                    "most_likely": 0,
                },
                "contractor_types_needed": [],
                "tutorial_videos": [],
                "product_links": {},
                "difficulty_level": "unknown",
                "key_considerations": [],
                "money_saving_tips": [],
                "upgrade_opportunities": [],
                "roi_estimate": ""
            }
    
    def _extract_image_from_response(self, response) -> Optional[bytes]:
        """Extract image bytes from Gemini response."""
        try:
            # Nano Banana returns image in response.candidates[0].content.parts[0].inline_data
            for candidate in response.candidates:
                for part in candidate.content.parts:
                    if hasattr(part, 'inline_data') and part.inline_data:
                        return part.inline_data.data
            
            logger.warning("No image found in response")
            return None
            
        except Exception as e:
            logger.error(f"Failed to extract image: {e}")
            return None
    
    async def inpaint_element(
        self,
        image: bytes,
        element_description: str,
        replacement_material: str,
        execution_logger = None
    ) -> bytes:
        """
        Replace a specific element (e.g., floor, cabinets) while preserving everything else.
        
        Args:
            image: Original room photo
            element_description: What to change (e.g., "floor", "backsplash", "cabinets")
            replacement_material: Material key from MATERIAL_PROMPTS or custom description
            execution_logger: Optional logger
            
        Returns:
            Modified image bytes
        """
        material_desc = MATERIAL_PROMPTS.get(replacement_material, replacement_material)
        
        prompt = f"""
{CAMERA_PRESETS["eye_level"]}

PRESERVE: Everything in the image EXCEPT the {element_description}.
Maintain exact room geometry, lighting conditions, and all other surfaces.

CHANGE: Replace the {element_description} ONLY with {material_desc}.

CRITICAL CONSTRAINTS:
- Do NOT move walls, windows, or doors
- Do NOT change furniture positions
- Do NOT alter the overall lighting
- Ensure seamless edge blending where {element_description} meets other surfaces
- Respect existing shadows and light reflections
- Maintain photorealistic quality

{LIGHTING_PRESETS["real_estate"]}

NEGATIVE: No structural changes, no perspective distortion, no blurry edges.
"""
        
        if execution_logger:
            execution_logger.log_prompt("In-Painting", prompt, model=self.model_name)
        
        try:
            from google.genai import types
            
            contents = [
                types.Part.from_bytes(data=image, mime_type="image/jpeg"),
                types.Part.from_text(text=prompt),
            ]

            def _make_config(include_modalities: bool) -> types.GenerateContentConfig:
                config_kwargs: Dict[str, Any] = {"temperature": 0.3}
                if include_modalities:
                    config_kwargs["response_modalities"] = ["IMAGE"]
                return types.GenerateContentConfig(**config_kwargs)

            try:
                response = self.client.models.generate_content(
                    model=self.model_name,
                    contents=contents,
                    config=_make_config(include_modalities=True),
                )
            except Exception as api_error:
                msg = str(api_error)
                if "responseModalities" in msg and "generation_config" in msg:
                    logger.warning(
                        "Gemini API rejected response_modalities; retrying without it. "
                        "Consider using a v1beta client for image models."
                    )
                    response = self.client.models.generate_content(
                        model=self.model_name,
                        contents=contents,
                        config=_make_config(include_modalities=False),
                    )
                else:
                    raise
            
            return self._extract_image_from_response(response)
            
        except Exception as e:
            logger.error(f"In-painting failed: {e}", exc_info=True)
            return None
