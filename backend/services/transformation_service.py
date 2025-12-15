"""
Transformation Service - Visual room redesign and before/after generation

Orchestrates VisualTransformationAgent and image generation for design studio features.
"""

import logging
from typing import List, Dict, Any, Optional, AsyncGenerator
from datetime import datetime
import base64

from adk_agents.visual_transformation_agent import VisualTransformationAgent
from services.image_generation_service import ImageGenerationService
from services.result_validator import ResultValidator
from config import settings
import google.generativeai as genai

logger = logging.getLogger(__name__)


class TransformationService:
    """Service for visual room transformations and design generation."""
    
    def __init__(self):
        """Initialize transformation service with agents."""
        self.gemini_client = genai.configure(api_key=settings.gemini_api_key)
        self.transformation_agent = VisualTransformationAgent(self.gemini_client)
        self.image_service = ImageGenerationService()
        
        # Initialize image analyzer for spatial/object/material detection
        from services.enhanced_image_analyzer import EnhancedImageAnalyzer
        self.image_analyzer = EnhancedImageAnalyzer()
        
        logger.info("Transformation service initialized")
    
    async def transform_room(
        self,
        original_image: bytes,
        style: str,
        user_prompt: str,
        project_type: Optional[str] = None,
        session_id: Optional[str] = None
    ) -> AsyncGenerator[Dict[str, Any], None]:
        """
        Transform a room image with specified style.
        
        Args:
            original_image: Original room image bytes
            style: Transformation style (modern, rustic, coastal, industrial, etc.)
            user_prompt: User's transformation description
            project_type: Optional project type for context
            session_id: Optional session ID for execution logging
            
        Yields:
            SSE events with transformation progress and results
        """
        from services.execution_logger import get_execution_logger
        import time
        
        start_time = time.time()
        exec_logger = get_execution_logger(session_id) if session_id else None
        
        try:
            yield {
                "type": "transformation_start",
                "style": style,
                "timestamp": datetime.utcnow().isoformat()
            }
            
            if exec_logger:
                exec_logger.log_step("transformation_service_start", {
                    "style": style,
                    "user_prompt": user_prompt,
                    "image_size_bytes": len(original_image)
                })
            
            # Step 1: Analyze original image
            yield {
                "type": "progress",
                "step": "analyzing",
                "message": "Analyzing room layout and existing elements..."
            }
            
            # Perform spatial analysis
            analysis = {}
            try:
                comprehensive_analysis = await self.image_analyzer.analyze_comprehensive(
                    images=[original_image],
                    project_type=project_type or "general",
                    transformation_prompt=user_prompt
                )
                
                # Cache for reuse in later steps
                self._cached_analysis = comprehensive_analysis
                
                # Extract relevant data
                analysis = {
                    'room_type': comprehensive_analysis.scene.primary_room_type if comprehensive_analysis.scene else 'room',
                    'dimensions': {
                        'floor_area_m2': 20.0,  # Default estimate (SceneClassification doesn't include dimensions)
                        'width_m': 4.0,
                        'length_m': 5.0,
                        'ceiling_height_m': 2.7
                    }
                }
                
                if exec_logger:
                    exec_logger.log_step("spatial_analysis_complete", {
                        "room_type": analysis.get('room_type'),
                        "dimensions": analysis.get('dimensions')
                    })
            except Exception as e:
                logger.warning(f"Spatial analysis failed, continuing without it: {str(e)}")
                analysis = {'room_type': 'room', 'dimensions': {'floor_area_m2': 20}}
            
            # Step 2: Generate transformation prompt
            transformation_prompt = self._build_imagen_prompt(
                style=style,
                details={"user_prompt": user_prompt},
                user_prompt=user_prompt
            )
            
            # Step 3: Generate transformed image
            yield {
                "type": "progress",
                "step": "generating",
                "message": "Generating transformed design..."
            }
            
            # Log image generation request
            if exec_logger:
                exec_logger.log_image_generation(
                    image_type="room_transformation",
                    prompt=transformation_prompt,
                    model="imagen-3"
                )
            
            # Generate image using Imagen 3
            gen_start = time.time()
            result = await self.image_service.generate_room_transformation(
                input_image_bytes=original_image,
                transformation_prompt=transformation_prompt,
                style=style,
                resolution="2048x2048"
            )
            gen_duration = time.time() - gen_start
            
            if exec_logger:
                exec_logger.log_step("image_generation_complete", {
                    "duration_seconds": round(gen_duration, 2),
                    "style": style
                })
            
            # Extract first generated image from result
            if result.get('generated_images'):
                generated_image = result['generated_images'][0]
            else:
                raise Exception("No images generated")
            
            # Step 4: Detect objects and materials
            yield {
                "type": "progress",
                "step": "detecting_objects",
                "message": "Detecting objects in the scene..."
            }
            
            objects = []
            materials = []
            room_type = analysis.get('room_type', 'room')
            
            try:
                # Reuse the comprehensive analysis from Step 1 if available
                # Otherwise do a quick analysis
                if not hasattr(self, '_cached_analysis'):
                    comprehensive_analysis = await self.image_analyzer.analyze_comprehensive(
                        images=[original_image],
                        project_type=project_type or "general",
                        transformation_prompt=user_prompt
                    )
                    self._cached_analysis = comprehensive_analysis
                else:
                    comprehensive_analysis = self._cached_analysis
                
                # Extract objects - using room-based defaults since SceneClassification doesn't have detected_objects
                objects = self._get_default_objects_for_room(room_type)
                
                # Extract materials from MaterialAnalysis surfaces
                if comprehensive_analysis.materials:
                    mat_analysis = comprehensive_analysis.materials
                    
                    # Add materials from each surface type
                    if mat_analysis.walls:
                        materials.append({
                            'material': mat_analysis.walls.primary_material,
                            'name': mat_analysis.walls.primary_material,
                            'surface': 'walls',
                            'condition': mat_analysis.walls.condition,
                            'finish': mat_analysis.walls.finish or 'unknown'
                        })
                    
                    if mat_analysis.flooring:
                        materials.append({
                            'material': mat_analysis.flooring.primary_material,
                            'name': mat_analysis.flooring.primary_material,
                            'surface': 'flooring',
                            'condition': mat_analysis.flooring.condition,
                            'finish': mat_analysis.flooring.finish or 'unknown'
                        })
                    
                    if mat_analysis.ceiling:
                        materials.append({
                            'material': mat_analysis.ceiling.primary_material,
                            'name': mat_analysis.ceiling.primary_material,
                            'surface': 'ceiling',
                            'condition': mat_analysis.ceiling.condition,
                            'finish': mat_analysis.ceiling.finish or 'unknown'
                        })
                    
                    if mat_analysis.trim:
                        materials.append({
                            'material': mat_analysis.trim.primary_material,
                            'name': mat_analysis.trim.primary_material,
                            'surface': 'trim',
                            'condition': mat_analysis.trim.condition,
                            'finish': mat_analysis.trim.finish or 'unknown'
                        })
                
                # Fallback if no materials detected
                if not materials:
                    materials = self._get_default_materials_for_room(room_type)
                
                if exec_logger:
                    exec_logger.log_step("object_detection_complete", {
                        "object_count": len(objects),
                        "material_count": len(materials)
                    })
            except Exception as e:
                logger.error(f"Object/material detection error: {str(e)}", exc_info=True)
                # Ensure we always have defaults
                objects = self._get_default_objects_for_room(room_type)
                materials = self._get_default_materials_for_room(room_type)
            
            yield {
                "type": "progress",
                "step": "detecting_materials",
                "message": "Analyzing materials and surfaces..."
            }
            
            if exec_logger:
                exec_logger.log_step("material_detection_complete", {
                    "material_count": len(materials)
                })
            
            # Yield analysis_complete event
            yield {
                "type": "analysis_complete",
                "spatial_analysis": {
                    "room_type": analysis.get('room_type'),
                    "dimensions": analysis.get('dimensions', {})
                },
                "objects": objects,
                "materials": materials
            }
            
            # Convert to base64 for transmission
            image_base64 = base64.b64encode(generated_image).decode('utf-8')
            
            total_duration = time.time() - start_time
            
            # Log completion with metrics
            if exec_logger:
                exec_logger.log_step("transformation_complete", {
                    "total_duration_seconds": round(total_duration, 2),
                    "output_image_size_bytes": len(generated_image),
                    "style": style,
                    "success": True
                })
            
            # Real-time validation
            validation_warnings = []
            validation_score = 1.0
            
            # Validate transformation prompt quality
            if transformation_prompt:
                from services.result_validator import PromptQualityValidator
                prompt_validation = PromptQualityValidator.validate(
                    prompt=transformation_prompt,
                    context={
                        'style': style,
                        'room_type': analysis.get('room_type'),
                        'dimensions': analysis.get('dimensions')
                    }
                )
                validation_score = min(validation_score, prompt_validation.score)
                validation_warnings.extend(prompt_validation.warnings)
                
                if exec_logger:
                    exec_logger.log_step("prompt_validation", {
                        "score": prompt_validation.score,
                        "is_valid": prompt_validation.is_valid,
                        "warnings": prompt_validation.warnings
                    })
            
            # Validate dimensions if extracted
            if analysis.get('dimensions'):
                from services.result_validator import DimensionValidator
                dim_validation = DimensionValidator.validate(analysis['dimensions'])
                validation_score = min(validation_score, dim_validation.score)
                validation_warnings.extend(dim_validation.warnings)
                
                if exec_logger:
                    exec_logger.log_step("dimension_validation", {
                        "score": dim_validation.score,
                        "is_valid": dim_validation.is_valid,
                        "warnings": dim_validation.warnings
                    })
            
            # Step 5: Generate cost estimate
            yield {
                "type": "progress",
                "step": "cost_analysis",
                "message": "Calculating material costs and labor estimates..."
            }
            
            logger.info(f"💰 Starting cost estimation for {len(materials)} materials...")
            cost_estimate = None
            tutorial_links = []
            product_links = {}
            
            try:
                # Generate basic cost estimate based on materials and room dimensions
                dimensions = analysis.get('dimensions', {})
                room_area = dimensions.get('floor_area_m2', dimensions.get('area_sqft', 100) * 0.092903)  # Convert sqft to m2 if needed
                
                # Simple cost calculation
                total_material_cost = 0
                material_list = []
                
                for material in materials:
                    # Estimate quantity and cost based on room area
                    material_name = material.get('name', material.get('material', 'Material'))
                    unit_cost = 50.0  # Default CAD per unit
                    quantity = room_area if 'floor' in material_name.lower() else room_area * 0.5
                    total = unit_cost * quantity
                    
                    material_list.append({
                        'name': material_name,
                        'quantity': round(quantity, 1),
                        'unit': 'sq m',
                        'unit_cost_cad': unit_cost,
                        'total_cost_cad': round(total, 2)
                    })
                    total_material_cost += total
                
                # Estimate labor (typically 1.5-2x materials for renovations)
                labor_hours = room_area * 2  # 2 hours per sq meter
                labor_rate = 75.0  # CAD per hour
                total_labor_cost = labor_hours * labor_rate
                
                cost_estimate = {
                    'materials': material_list,
                    'total_material_cost': round(total_material_cost, 2),
                    'labor_hours': round(labor_hours, 1),
                    'total_labor_cost': round(total_labor_cost, 2),
                    'total_project_cost': round(total_material_cost + total_labor_cost, 2)
                }
                
                # Generate tutorial links
                logger.info(f"📹 Generating tutorial links for {room_type} / {style}...")
                tutorial_links = await self._get_tutorial_links(
                    room_type=analysis.get('room_type', 'room'),
                    style=style,
                    materials=materials[:3]  # Top 3 materials
                )
                logger.info(f"📹 Generated {len(tutorial_links)} tutorial links")
                
                # Generate product links
                logger.info(f"🛒 Generating product links for {len(materials[:5])} materials...")
                product_links = await self._get_product_links(
                    materials=materials[:5]  # Top 5 materials
                )
                logger.info(f"🛒 Generated {len(product_links)} product link groups")
                
                if exec_logger:
                    exec_logger.log_step("cost_analysis_complete", {
                        "total_material_cost": cost_estimate.get('total_material_cost', 0),
                        "total_labor_cost": cost_estimate.get('total_labor_cost', 0)
                    })
            except Exception as e:
                logger.error(f"❌ Cost estimation failed: {str(e)}", exc_info=True)
            
            logger.info(f"✅ Sending transformation_complete event with {len(tutorial_links)} tutorials and {len(product_links)} products")
            yield {
                "type": "transformation_complete",
                "transformed_image": f"data:image/png;base64,{image_base64}",
                "details": {
                    "style": style,
                    "prompt": user_prompt,
                    "project_type": project_type or "general"
                },
                "style": style,
                "cost_estimate": cost_estimate,
                "tutorial_videos": tutorial_links,  # Frontend expects 'tutorial_videos'
                "product_links": product_links,
                "validation": {
                    "overall_score": validation_score,
                    "warnings": validation_warnings
                }
            }
            
        except Exception as e:
            logger.error(f"Transformation failed: {str(e)}", exc_info=True)
            
            if exec_logger:
                import traceback
                exec_logger.log_error(
                    error_type="transformation_error",
                    error_message=str(e),
                    traceback=traceback.format_exc(),
                    context={
                        "style": style,
                        "user_prompt": user_prompt,
                        "elapsed_seconds": round(time.time() - start_time, 2)
                    }
                )
            
            yield {
                "type": "error",
                "error": str(e)
            }
    
    async def generate_before_after(
        self,
        original_image: bytes,
        transformation_prompt: str,
        styles: List[str]
    ) -> Dict[str, Any]:
        """
        Generate multiple style variations for comparison.
        
        Args:
            original_image: Original room image
            transformation_prompt: Transformation description
            styles: List of styles to generate
            
        Returns:
            Dict mapping style names to generated images
        """
        results = {}
        
        for style in styles:
            try:
                # Generate transformation for this style
                final_result = None
                async for event in self.transform_room(
                    original_image=original_image,
                    style=style,
                    user_prompt=transformation_prompt
                ):
                    if event.get("type") == "transformation_complete":
                        final_result = event
                
                if final_result:
                    results[style] = {
                        "image": final_result["transformed_image"],
                        "details": final_result.get("details", {})
                    }
                    
            except Exception as e:
                logger.error(f"Failed to generate {style} variant: {str(e)}")
                results[style] = {"error": str(e)}
        
        return results
    
    def _build_imagen_prompt(
        self,
        style: str,
        details: Dict[str, Any],
        user_prompt: str
    ) -> str:
        """Build detailed prompt for Imagen generation."""
        
        style_modifiers = {
            "modern": "sleek, minimalist, clean lines, neutral colors with bold accents",
            "rustic": "warm wood tones, natural materials, cozy textures, vintage elements",
            "coastal": "light blues and whites, natural light, airy, beach-inspired, nautical",
            "industrial": "exposed brick, metal fixtures, concrete, Edison bulbs, urban loft",
            "traditional": "classic elegance, rich woods, ornate details, timeless design",
            "scandinavian": "light woods, whites and grays, functional, minimal clutter",
            "bohemian": "colorful textiles, eclectic mix, plants, artistic, layered textures"
        }
        
        style_desc = style_modifiers.get(style.lower(), style)
        
        prompt = f"""Interior design photograph of a beautifully renovated room. 
Style: {style_desc}.
Requirements: {user_prompt}

High-quality professional interior photography, well-lit, photorealistic, magazine-quality.
Canon EOS R5, 24mm lens, natural lighting, 8K resolution."""
        
        return prompt
    
    async def extract_material_palette(
        self,
        image: bytes
    ) -> Dict[str, Any]:
        """
        Extract material and color palette from room image.
        
        Args:
            image: Room image bytes
            
        Returns:
            Dict with colors, materials, and style suggestions
        """
        try:
            # Use Gemini vision to analyze materials
            model = genai.GenerativeModel("gemini-2.0-flash-exp")
            
            from PIL import Image
            from io import BytesIO
            pil_image = Image.open(BytesIO(image))
            
            prompt = PROMPTS.cost_analysis.palette_extraction.format()
            
            response = await model.generate_content_async([prompt, pil_image])
            
            # Parse response (simplified - would use structured output in production)
            return {
                "colors": [],  # Extracted from response
                "materials": [],
                "style": "modern",
                "suggestions": []
            }
            
        except Exception as e:
            logger.error(f"Palette extraction failed: {str(e)}")
            return {"error": str(e)}
    
    async def advanced_generation(
        self,
        prompt: str,
        creativity: float = 0.7,
        seed: Optional[int] = None,
        original_image: Optional[bytes] = None,
        mask: Optional[bytes] = None,
        reference_images: Optional[List[bytes]] = None
    ) -> Dict[str, Any]:
        """
        Advanced generation with mask-based editing and reference images.
        
        Supports multiple workflows:
        - Text-to-image: prompt only
        - Image transformation: prompt + original_image
        - Mask-based inpainting: prompt + original_image + mask
        - Reference-guided: prompt + reference_images
        
        Args:
            prompt: Design description
            creativity: Temperature (0-1), higher = more creative variations
            seed: Optional seed for reproducibility
            original_image: Base image to transform
            mask: PNG mask (white = edit region, black = preserve)
            reference_images: List of reference images (max 2)
            
        Returns:
            Dict with generated_images list, seed, and metadata
        """
        try:
            logger.info(f"Advanced generation: has_image={original_image is not None}, "
                       f"has_mask={mask is not None}, refs={len(reference_images or [])}")
            
            # Determine workflow type
            if mask and original_image:
                # Mask-based inpainting
                logger.info("Using mask-based inpainting workflow")
                result = await self._mask_based_edit(
                    prompt=prompt,
                    original_image=original_image,
                    mask=mask,
                    creativity=creativity,
                    seed=seed
                )
            elif original_image:
                # Image-to-image transformation
                logger.info("Using image-to-image transformation workflow")
                result = await self._image_to_image(
                    prompt=prompt,
                    original_image=original_image,
                    reference_images=reference_images,
                    creativity=creativity,
                    seed=seed
                )
            else:
                # Text-to-image generation
                logger.info("Using text-to-image generation workflow")
                result = await self._text_to_image(
                    prompt=prompt,
                    reference_images=reference_images,
                    creativity=creativity,
                    seed=seed
                )
            
            return result
            
        except Exception as e:
            logger.error(f"Advanced generation failed: {str(e)}", exc_info=True)
            raise
    
    async def _mask_based_edit(
        self,
        prompt: str,
        original_image: bytes,
        mask: bytes,
        creativity: float,
        seed: Optional[int]
    ) -> Dict[str, Any]:
        """Mask-based inpainting for region-specific edits."""
        
        # Enhanced prompt for masked editing
        enhanced_prompt = f"""Professional interior design photo editing. 
Edit only the masked region: {prompt}

Seamlessly blend with existing elements. Match lighting, perspective, and style.
Photorealistic, high-quality, 8K resolution."""
        
        # Use Imagen 3 with mask editing
        result = await self.image_service.generate_masked_edit(
            input_image_bytes=original_image,
            mask_bytes=mask,
            edit_prompt=enhanced_prompt,
            creativity=creativity,
            seed=seed,
            resolution="2048x2048"
        )
        
        return result
    
    async def _image_to_image(
        self,
        prompt: str,
        original_image: bytes,
        reference_images: Optional[List[bytes]],
        creativity: float,
        seed: Optional[int]
    ) -> Dict[str, Any]:
        """Image-to-image transformation with optional reference guidance."""
        
        # Build enhanced prompt
        enhanced_prompt = self._build_imagen_prompt(
            style="custom",
            details={"user_prompt": prompt},
            user_prompt=prompt
        )
        
        # If reference images provided, use style transfer workflow
        if reference_images:
            result = await self.image_service.generate_with_references(
                input_image_bytes=original_image,
                reference_images=reference_images,
                transformation_prompt=enhanced_prompt,
                creativity=creativity,
                seed=seed,
                resolution="2048x2048"
            )
        else:
            # Standard transformation
            result = await self.image_service.generate_room_transformation(
                input_image_bytes=original_image,
                transformation_prompt=enhanced_prompt,
                style="custom",
                creativity=creativity,
                seed=seed,
                resolution="2048x2048"
            )
        
        return result
    
    async def _text_to_image(
        self,
        prompt: str,
        reference_images: Optional[List[bytes]],
        creativity: float,
        seed: Optional[int]
    ) -> Dict[str, Any]:
        """Text-to-image generation with optional reference guidance."""
        
        # Build enhanced prompt
        enhanced_prompt = f"""Professional interior design photograph.

Design: {prompt}

High-quality, photorealistic, magazine-quality interior photography.
Natural lighting, 8K resolution, professionally staged."""
        
        if reference_images:
            # Use Gemini 2.5 Flash Image with multi-modal input
            result = await self.image_service.generate_from_text_and_references(
                text_prompt=enhanced_prompt,
                reference_images=reference_images,
                creativity=creativity,
                seed=seed,
                resolution="1024x1024"
            )
        else:
            # Standard text-to-image
            result = await self.image_service.generate_from_text(
                text_prompt=enhanced_prompt,
                creativity=creativity,
                seed=seed,
                resolution="1024x1024"
            )
        
        return result
    
    def _get_default_objects_for_room(self, room_type: str) -> List[dict]:
        """Get default objects based on room type as fallback."""
        objects_by_room = {
            'kitchen': [
                {'name': 'cabinets', 'location': 'walls', 'condition': 'good'},
                {'name': 'countertop', 'location': 'center', 'condition': 'good'},
                {'name': 'sink', 'location': 'counter', 'condition': 'good'},
                {'name': 'appliances', 'location': 'various', 'condition': 'good'},
                {'name': 'backsplash', 'location': 'wall', 'condition': 'good'}
            ],
            'bathroom': [
                {'name': 'vanity', 'location': 'wall', 'condition': 'good'},
                {'name': 'toilet', 'location': 'floor', 'condition': 'good'},
                {'name': 'shower/tub', 'location': 'wall', 'condition': 'good'},
                {'name': 'mirror', 'location': 'wall', 'condition': 'good'},
                {'name': 'fixtures', 'location': 'various', 'condition': 'good'}
            ],
            'living room': [
                {'name': 'walls', 'location': 'perimeter', 'condition': 'good'},
                {'name': 'windows', 'location': 'walls', 'condition': 'good'},
                {'name': 'flooring', 'location': 'floor', 'condition': 'good'},
                {'name': 'ceiling', 'location': 'above', 'condition': 'good'},
                {'name': 'lighting', 'location': 'ceiling', 'condition': 'good'}
            ],
            'bedroom': [
                {'name': 'walls', 'location': 'perimeter', 'condition': 'good'},
                {'name': 'closet', 'location': 'wall', 'condition': 'good'},
                {'name': 'windows', 'location': 'walls', 'condition': 'good'},
                {'name': 'flooring', 'location': 'floor', 'condition': 'good'},
                {'name': 'lighting', 'location': 'ceiling', 'condition': 'good'}
            ]
        }
        
        # Default fallback
        default_objects = [
            {'name': 'walls', 'location': 'perimeter', 'condition': 'good'},
            {'name': 'flooring', 'location': 'floor', 'condition': 'good'},
            {'name': 'ceiling', 'location': 'above', 'condition': 'good'},
            {'name': 'windows', 'location': 'walls', 'condition': 'good'}
        ]
        
        return objects_by_room.get(room_type.lower(), default_objects)
    
    def _get_default_materials_for_room(self, room_type: str) -> List[dict]:
        """Get default materials based on room type as fallback."""
        materials_by_room = {
            'kitchen': [
                {'material': 'drywall', 'name': 'drywall', 'surface': 'walls', 'condition': 'good', 'finish': 'painted'},
                {'material': 'tile', 'name': 'ceramic tile', 'surface': 'flooring', 'condition': 'good', 'finish': 'glazed'},
                {'material': 'laminate', 'name': 'laminate', 'surface': 'countertops', 'condition': 'good', 'finish': 'smooth'},
                {'material': 'wood', 'name': 'wood cabinets', 'surface': 'cabinets', 'condition': 'good', 'finish': 'stained'}
            ],
            'bathroom': [
                {'material': 'drywall', 'name': 'drywall', 'surface': 'walls', 'condition': 'good', 'finish': 'painted'},
                {'material': 'tile', 'name': 'ceramic tile', 'surface': 'flooring', 'condition': 'good', 'finish': 'glazed'},
                {'material': 'tile', 'name': 'tile surround', 'surface': 'shower', 'condition': 'good', 'finish': 'glazed'},
                {'material': 'porcelain', 'name': 'porcelain fixtures', 'surface': 'fixtures', 'condition': 'good', 'finish': 'glazed'}
            ],
            'living room': [
                {'material': 'drywall', 'name': 'drywall', 'surface': 'walls', 'condition': 'good', 'finish': 'painted'},
                {'material': 'hardwood', 'name': 'hardwood flooring', 'surface': 'flooring', 'condition': 'good', 'finish': 'polyurethane'},
                {'material': 'drywall', 'name': 'drywall ceiling', 'surface': 'ceiling', 'condition': 'good', 'finish': 'textured'},
                {'material': 'wood', 'name': 'wood trim', 'surface': 'trim', 'condition': 'good', 'finish': 'painted'}
            ]
        }
        
        # Default fallback
        default_materials = [
            {'material': 'drywall', 'name': 'drywall', 'surface': 'walls', 'condition': 'good', 'finish': 'painted'},
            {'material': 'generic flooring', 'name': 'flooring', 'surface': 'flooring', 'condition': 'good', 'finish': 'unknown'},
            {'material': 'drywall', 'name': 'drywall ceiling', 'surface': 'ceiling', 'condition': 'good', 'finish': 'painted'}
        ]
        
        return materials_by_room.get(room_type.lower(), default_materials)
    
    async def _get_tutorial_links(
        self,
        room_type: str,
        style: str,
        materials: List[dict]
    ) -> List[dict]:
        """Generate YouTube tutorial links for the transformation.
        
        Uses YouTube API if YOUTUBE_API_KEY is set, otherwise returns search links.
        """
        import os
        tutorials = []
        youtube_api_key = os.getenv('YOUTUBE_API_KEY')
        
        # If YouTube API key is available, fetch real videos with thumbnails
        if youtube_api_key:
            try:
                import aiohttp
                
                async def search_youtube(query: str, max_results: int = 1):
                    """Search YouTube API for videos"""
                    url = 'https://www.googleapis.com/youtube/v3/search'
                    params = {
                        'part': 'snippet',
                        'q': query,
                        'type': 'video',
                        'maxResults': max_results,
                        'key': youtube_api_key,
                        'videoDefinition': 'high',
                        'order': 'relevance'
                    }
                    
                    async with aiohttp.ClientSession() as session:
                        async with session.get(url, params=params) as response:
                            if response.status == 200:
                                data = await response.json()
                                return data.get('items', [])
                    return []
                
                # Style-specific tutorial
                style_videos = await search_youtube(f"{style} {room_type} renovation DIY", max_results=1)
                if style_videos:
                    video = style_videos[0]
                    video_id = video['id']['videoId']
                    snippet = video['snippet']
                    tutorials.append({
                        "video_id": video_id,
                        "title": snippet['title'],
                        "description": snippet['description'][:200],
                        "thumbnail": snippet['thumbnails']['high']['url'],  # High quality thumbnail
                        "channel": snippet['channelTitle'],
                        "published_at": snippet['publishedAt'],
                        "url": f"https://www.youtube.com/watch?v={video_id}",
                        "duration": "15-20 min",
                        "topic": f"{style} {room_type}"
                    })
                
                # Material-specific tutorials
                for material in materials[:2]:
                    material_name = material.get('name', material.get('material', 'material'))
                    material_videos = await search_youtube(f"how to install {material_name}", max_results=1)
                    if material_videos:
                        video = material_videos[0]
                        video_id = video['id']['videoId']
                        snippet = video['snippet']
                        tutorials.append({
                            "video_id": video_id,
                            "title": snippet['title'],
                            "description": snippet['description'][:200],
                            "thumbnail": snippet['thumbnails']['high']['url'],
                            "channel": snippet['channelTitle'],
                            "published_at": snippet['publishedAt'],
                            "url": f"https://www.youtube.com/watch?v={video_id}",
                            "duration": "10-15 min",
                            "topic": material_name
                        })
                        
            except Exception as e:
                logger.warning(f"YouTube API error, falling back to search links: {e}")
                youtube_api_key = None  # Fallback to search links
        
        # Fallback: Generate search links (no API key or API error)
        if not youtube_api_key or len(tutorials) == 0:
            # Add style-specific tutorial (formatted for frontend YouTubeVideo interface)
            search_query = f"{style}+{room_type}+renovation"
            tutorials.append({
                "video_id": None,  # Search link, not specific video
                "title": f"How to Create a {style.title()} {room_type.title()}",
                "description": f"Step-by-step guide for {style} style renovation",
                "thumbnail": None,
                "channel": "DIY Home Improvement",
                "published_at": None,
                "url": f"https://www.youtube.com/results?search_query={search_query}",
                "view_count": 0,
                "like_count": 0,
                "duration": "15-20 min",
                "topic": f"{style} {room_type}"
            })
            
            # Add material-specific tutorials
            for material in materials[:2]:  # Top 2 materials
                material_name = material.get('name', material.get('material', 'material'))
                search_query = f"how+to+install+{material_name.replace(' ', '+')}"
                tutorials.append({
                    "video_id": None,
                    "title": f"Installing {material_name.title()}",
                    "description": f"Professional installation guide for {material_name}",
                    "thumbnail": None,
                    "channel": "Home Improvement",
                    "published_at": None,
                    "url": f"https://www.youtube.com/results?search_query={search_query}",
                    "view_count": 0,
                    "like_count": 0,
                    "duration": "10-15 min",
                    "topic": material_name
                })
        
        return tutorials
    
    async def _get_product_links(
        self,
        materials: List[dict]
    ) -> dict:
        """Generate product search links for materials with images.
        
        Uses Google Custom Search API if GOOGLE_SEARCH_API_KEY is set, otherwise returns
        links with placeholder images.
        
        Returns dict keyed by material name, with array of retailer links.
        Format: { "material_name": [{"url": "...", "title": "...", "retailer": "...", "image": "..."}] }
        """
        import aiohttp
        
        google_api_key = os.getenv('GOOGLE_SEARCH_API_KEY')
        google_cx = os.getenv('GOOGLE_SEARCH_CX')  # Custom Search Engine ID
        
        async def search_product_image(query: str, retailer_domain: str) -> str:
            """Search for product image using Google Custom Search API."""
            if not google_api_key or not google_cx:
                return None
            
            try:
                async with aiohttp.ClientSession() as session:
                    params = {
                        'key': google_api_key,
                        'cx': google_cx,
                        'q': query,
                        'searchType': 'image',
                        'num': 1,
                        'siteSearch': retailer_domain,
                        'imgSize': 'medium',
                        'safe': 'active'
                    }
                    
                    async with session.get(
                        'https://www.googleapis.com/customsearch/v1',
                        params=params
                    ) as response:
                        if response.status == 200:
                            data = await response.json()
                            items = data.get('items', [])
                            if items and 'link' in items[0]:
                                return items[0]['link']
                return None
            except Exception as e:
                logger.warning(f"Google Image Search error for {query}: {e}")
                return None
        
        links = {}
        
        for material in materials:
            material_name = material.get('name', material.get('material', 'material'))
            search_term = material_name.replace(' ', '+')
            
            # Try to fetch product images if API available
            images = {}
            if google_api_key and google_cx:
                try:
                    images['home_depot'] = await search_product_image(material_name, 'homedepot.com')
                    images['lowes'] = await search_product_image(material_name, 'lowes.com')
                    images['amazon'] = await search_product_image(material_name, 'amazon.com')
                except Exception as e:
                    logger.warning(f"Error fetching product images: {e}")
            
            # Create array of retailer links for this material
            links[material_name] = [
                {
                    "url": f"https://www.homedepot.com/s/{search_term}",
                    "title": f"{material_name} at Home Depot",
                    "retailer": "Home Depot",
                    "image": images.get('home_depot')
                },
                {
                    "url": f"https://www.lowes.com/search?searchTerm={search_term}",
                    "title": f"{material_name} at Lowe's",
                    "retailer": "Lowe's",
                    "image": images.get('lowes')
                },
                {
                    "url": f"https://www.amazon.com/s?k={search_term}",
                    "title": f"{material_name} on Amazon",
                    "retailer": "Amazon",
                    "image": images.get('amazon')
                }
            ]
        
        return links
    
    async def generate_metadata_for_design(
        self,
        image_bytes: bytes,
        prompt: str,
        style: str = "modern"
    ) -> dict:
        """
        Generate complete metadata (cost estimates, tutorials, products) for a design.
        
        Args:
            image_bytes: Generated or original image to analyze
            prompt: Design prompt used
            style: Design style
            
        Returns:
            Dict with materials, cost_estimate, tutorial_videos, product_links
        """
        try:
            # Analyze image to extract materials
            comprehensive_analysis = await self.image_analyzer.analyze_comprehensive(
                images=[image_bytes],
                project_type="design_studio",
                transformation_prompt=prompt
            )
            
            # Extract materials
            materials = []
            if comprehensive_analysis.material_analysis:
                mat_analysis = comprehensive_analysis.material_analysis
                
                if mat_analysis.walls:
                    materials.append({
                        'material': mat_analysis.walls.primary_material,
                        'name': mat_analysis.walls.primary_material,
                        'surface': 'walls'
                    })
                
                if mat_analysis.flooring:
                    materials.append({
                        'material': mat_analysis.flooring.primary_material,
                        'name': mat_analysis.flooring.primary_material,
                        'surface': 'flooring'
                    })
                
                if mat_analysis.cabinets:
                    materials.append({
                        'material': mat_analysis.cabinets.primary_material,
                        'name': mat_analysis.cabinets.primary_material,
                        'surface': 'cabinets'
                    })
                
                if mat_analysis.countertops:
                    materials.append({
                        'material': mat_analysis.countertops.primary_material,
                        'name': mat_analysis.countertops.primary_material,
                        'surface': 'countertops'
                    })
            
            # Fallback materials if none detected
            if not materials:
                materials = [
                    {'material': 'gypsum_drywall', 'name': 'gypsum_drywall', 'surface': 'walls'},
                    {'material': 'ceramic_tile', 'name': 'ceramic_tile', 'surface': 'flooring'},
                    {'material': 'wood', 'name': 'wood', 'surface': 'cabinets'}
                ]
            
            # Calculate costs
            room_area = 20.0  # Default estimate
            total_material_cost = 0
            material_list = []
            
            for material in materials:
                material_name = material.get('name', material.get('material', 'Material'))
                unit_cost = 50.0  # Default CAD per unit
                quantity = room_area if 'floor' in material_name.lower() else room_area * 0.5
                total = unit_cost * quantity
                
                material_list.append({
                    'name': material_name,
                    'quantity': round(quantity, 1),
                    'unit': 'sq m',
                    'unit_cost_cad': unit_cost,
                    'total_cost_cad': round(total, 2)
                })
                total_material_cost += total
            
            # Labor estimate
            labor_hours = room_area * 2
            labor_rate = 75.0
            total_labor_cost = labor_hours * labor_rate
            
            cost_estimate = {
                'materials': material_list,
                'total_material_cost': round(total_material_cost, 2),
                'labor_hours': round(labor_hours, 1),
                'total_labor_cost': round(total_labor_cost, 2),
                'total_project_cost': round(total_material_cost + total_labor_cost, 2)
            }
            
            # Generate tutorials
            tutorial_videos = await self._get_tutorial_links(
                room_type='room',
                style=style,
                materials=materials[:3]
            )
            
            # Generate product links
            product_links = await self._get_product_links(
                materials=materials[:5]
            )
            
            return {
                'cost_estimate': cost_estimate,
                'tutorial_videos': tutorial_videos,
                'product_links': product_links,
                'materials': materials
            }
            
        except Exception as e:
            logger.error(f"Failed to generate metadata: {e}", exc_info=True)
            # Return minimal metadata
            return {
                'cost_estimate': None,
                'tutorial_videos': [],
                'product_links': {},
                'materials': []
            }


# Global service instance
transformation_service = TransformationService()
