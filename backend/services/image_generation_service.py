"""
Image Generation Service - Gemini API with Imagen 3
Handles room transformations and design variations using Gemini API image generation
"""

import logging
from typing import List, Dict, Any, Optional
from PIL import Image
import io
import base64
from google import genai
from google.genai import types
from google.cloud import storage
import uuid
import datetime
from datetime import timedelta
from config import settings
import google.generativeai as old_genai

# Advanced Prompt Engine
from services.prompt_engine import (
    prompt_classifier,
    DIYAssemblyPrompter,
    RenovationPrompter,
    TechnicalRepairPrompter,
    LandscapingPrompter
)
from services.context_cache_manager import context_cache_manager
from services.search_grounding_service import search_grounding_service
from models.prompt_models import PromptMode, GuideMetadata, SafetyLabel

# Import upscaling service for quality enhancement
try:
    from services.image_upscaling_service import get_upscaling_service
    UPSCALING_AVAILABLE = True
except ImportError:
    UPSCALING_AVAILABLE = False
    logger.warning("Image upscaling service not available (opencv not installed)")

logger = logging.getLogger(__name__)


class ImageGenerationService:
    """
    Service for generating images using Gemini API:
    - imagen-3.0-generate-001: Text-to-image generation
    - imagen-3.0-capability-001: Image editing capabilities
    """
    
    def __init__(self):
        """Initialize with Gemini API"""
        # Initialize Gemini client
        self.client = genai.Client(api_key=settings.gemini_api_key)
        
        # Initialize upscaling service if available
        if UPSCALING_AVAILABLE:
            try:
                self.upscaling_service = get_upscaling_service()
                logger.info("✅ Gemini API + Image Upscaling initialized")
            except Exception as e:
                logger.warning(f"Failed to initialize upscaling: {e}")
                self.upscaling_service = None
        else:
            self.upscaling_service = None
            logger.info("✅ Gemini API client initialized (upscaling disabled)")
        
        # Also initialize old genai for backward compatibility with text models
        old_genai.configure(api_key=settings.gemini_api_key)
        
        # Pro model for complex, high-res generation
        self.model_pro = old_genai.GenerativeModel(settings.gemini_image_model_pro)
        
        # Fast model for quick generations
        self.model_fast = old_genai.GenerativeModel(
            settings.gemini_image_model_fast
        )
        
        # Initialize mode-specific prompters
        self.prompters = {
            PromptMode.DIY_ASSEMBLY: DIYAssemblyPrompter(),
            PromptMode.RENOVATION: RenovationPrompter(),
            PromptMode.TECHNICAL_REPAIR: TechnicalRepairPrompter(),
            PromptMode.LANDSCAPING: LandscapingPrompter()
        }
        
        logger.info("Image Generation Service initialized (Nano Banana Pro + Advanced Prompt Engine)")

        self.storage_client = None
        self.bucket = None
        if settings.gcp_bucket_name:
            try:
                self.storage_client = storage.Client(project=settings.gcp_project_id)
                self.bucket = self.storage_client.bucket(settings.gcp_bucket_name)
                logger.info(f"GCS Storage initialized: {settings.gcp_bucket_name}")
            except Exception as e:
                logger.warning(f"Failed to initialize GCS client: {e}")
        
        # Path to logo for watermarking
        import os
        self.logo_path = os.path.join(os.path.dirname(__file__), '..', 'static', 'logo.png')
        logger.info(f"Logo path for watermarking: {self.logo_path}")
    
    def add_logo_watermark(self, image_bytes: bytes, logo_opacity: float = 0.7) -> bytes:
        """
        Add HomerView.AI logo watermark to bottom-right corner of image.
        
        Args:
            image_bytes: Original image bytes
            logo_opacity: Opacity of logo (0.0 to 1.0), default 0.7
            
        Returns:
            Image bytes with watermark added
        """
        try:
            import os
            from PIL import Image, ImageDraw
            
            # Check if logo exists
            if not os.path.exists(self.logo_path):
                logger.warning(f"Logo not found at {self.logo_path}, skipping watermark")
                return image_bytes
            
            # Open images
            image = Image.open(io.BytesIO(image_bytes))
            logo = Image.open(self.logo_path)
            
            # Convert to RGBA for transparency
            if image.mode != 'RGBA':
                image = image.convert('RGBA')
            if logo.mode != 'RGBA':
                logo = logo.convert('RGBA')
            
            # Calculate logo size (10% of image width, maintain aspect ratio)
            img_width, img_height = image.size
            logo_width = int(img_width * 0.10)  # 10% of image width
            logo_aspect = logo.size[1] / logo.size[0]
            logo_height = int(logo_width * logo_aspect)
            
            # Resize logo
            logo_resized = logo.resize((logo_width, logo_height), Image.Resampling.LANCZOS)
            
            # Apply opacity to logo
            logo_with_opacity = logo_resized.copy()
            alpha = logo_with_opacity.split()[3]  # Get alpha channel
            alpha = alpha.point(lambda p: int(p * logo_opacity))  # Reduce opacity
            logo_with_opacity.putalpha(alpha)
            
            # Calculate position (bottom-right corner with 20px padding)
            padding = 20
            position = (
                img_width - logo_width - padding,
                img_height - logo_height - padding
            )
            
            # Create a transparent layer for compositing
            watermark_layer = Image.new('RGBA', image.size, (0, 0, 0, 0))
            watermark_layer.paste(logo_with_opacity, position, logo_with_opacity)
            
            # Composite the watermark onto the image
            watermarked = Image.alpha_composite(image, watermark_layer)
            
            # Convert back to RGB if original was RGB
            if image_bytes[:4] == b'\xff\xd8\xff\xe0':  # JPEG signature
                watermarked = watermarked.convert('RGB')
            
            # Save to bytes
            output = io.BytesIO()
            format = 'PNG' if image_bytes[:8] == b'\x89PNG\r\n\x1a\n' else 'JPEG'
            watermarked.save(output, format=format, quality=95)
            watermarked_bytes = output.getvalue()
            
            logger.info(f"✅ Added logo watermark ({logo_width}x{logo_height} at {logo_opacity:.0%} opacity)")
            return watermarked_bytes
            
        except Exception as e:
            logger.warning(f"Failed to add watermark: {e}, returning original image")
            return image_bytes


    async def upload_to_gcs(self, image_bytes: bytes, destination_blob_name: str, content_type: str = "image/png") -> Optional[str]:
        """Uploads image bytes to GCS and returns signed URL."""
        if not self.storage_client or not self.bucket:
            logger.warning("GCS not configured, skipping upload")
            return None
            
        try:
            blob = self.bucket.blob(destination_blob_name)
            blob.upload_from_string(image_bytes, content_type=content_type)
            
            # Generate signed URL (valid for configured days)
            expiration = timedelta(days=settings.gcs_signed_url_expiration_days)
            signed_url = blob.generate_signed_url(
                version="v4",
                expiration=expiration,
                method="GET"
            )
            
            logger.info(f"✅ Uploaded to GCS: {destination_blob_name}")
            logger.info(f"🔗 Signed URL expires in {settings.gcs_signed_url_expiration_days} days")
            return signed_url
            
        except Exception as e:
            logger.error(f"Failed to upload to GCS: {e}")
            return None

    def encode_image_to_base64(self, image_bytes: bytes) -> str:
        """Encode image bytes to base64 data URI."""
        encoded = base64.b64encode(image_bytes).decode('utf-8')
        return f"data:image/png;base64,{encoded}"
    
    async def save_image(self, image_bytes: bytes, prefix: str = "generated", add_watermark: bool = True) -> Dict[str, str]:
        """
        Save image using configured strategy (auto/base64/gcs).
        
        Args:
            image_bytes: Image data
            prefix: Filename prefix
            add_watermark: Whether to add logo watermark (default: True)
        """
        # Add watermark if enabled
        if add_watermark:
            image_bytes = self.add_logo_watermark(image_bytes)
        
        filename = f"{prefix}_{uuid.uuid4()}.png"
        image_size_kb = len(image_bytes) / 1024
        
        logger.info(f"📊 Image size: {image_size_kb:.1f}KB")
        
        # Determine storage strategy
        strategy = settings.image_storage_strategy
        use_gcs = False
        
        if strategy == "gcs":
            use_gcs = True
        elif strategy == "base64":
            use_gcs = False
        elif strategy == "auto":
            # Auto: use GCS for large images if available, base64 for small ones
            use_gcs = image_size_kb > settings.image_base64_max_size_kb and self.bucket is not None
        
        # Try GCS first if configured
        if use_gcs and self.bucket:
            logger.info(f"💾 Uploading to GCS (strategy: {strategy})")
            gcs_url = await self.upload_to_gcs(image_bytes, f"generated_images/{filename}")
            if gcs_url:
                return {"url": gcs_url, "filename": filename, "storage": "gcs"}
            else:
                logger.warning("⚠️ GCS upload failed, falling back to base64")
        
        # Fallback to base64
        logger.info(f"💾 Using base64 encoding (strategy: {strategy})")
        base64_url = self.encode_image_to_base64(image_bytes)
        return {"url": base64_url, "filename": filename, "storage": "base64"}
    
    async def generate_room_transformation(
        self,
        input_image_bytes: bytes,
        transformation_prompt: str,
        style: Optional[str] = None,
        creativity: float = 0.7,
        seed: Optional[int] = None,
        resolution: str = "2048x2048",
        reference_images: Optional[List[bytes]] = None,
        use_grounding: bool = True
    ) -> Dict[str, Any]:
        """
        Generate professional room transformation using Nano Banana Pro
        
        Args:
            input_image_bytes: Original room image
            transformation_prompt: Description of desired transformation
            style: Style preferences
            resolution: Output resolution (up to 4096x4096)
            reference_images: Optional reference images (up to 14)
            use_grounding: Use Google Search for real-world accuracy
            
        Returns:
            Generated images with metadata and thought process
        """
        try:
            logger.info(f"Generating transformation: {transformation_prompt}")
            
            # Prepare input
            original_image = Image.open(io.BytesIO(input_image_bytes))
            
            # Build prompt
            full_prompt = self._build_transformation_prompt(
                transformation_prompt, 
                style, 
                resolution
            )
            
            # Prepare content parts
            content_parts = [full_prompt, original_image]
            
            # Add reference images if provided (Gemini 3 Pro Image supports up to 14)
            if reference_images:
                for ref_img_bytes in reference_images[:14]:
                    ref_img = Image.open(io.BytesIO(ref_img_bytes))
                    content_parts.append(ref_img)
            
            # Generate with Nano Banana Pro
            # Note: `seed` is accepted for API compatibility but may not be supported
            # by the underlying model client.
            generation_config = old_genai.types.GenerationConfig(
                temperature=max(0.0, min(1.0, float(creativity)))
            )
            response = self.model_pro.generate_content(
                content_parts,
                generation_config=generation_config,
            )
            
            # Extract generated images and metadata
            results = {
                'generated_images': [],
                'image_urls': [],
                'thought_summary': None,
                'grounding_citations': []
            }
            
            for part in response.parts:
                if hasattr(part, 'inline_data') and part.inline_data:
                    # Image generated
                    image_data = part.inline_data.data
                    results['generated_images'].append(image_data)
                    
                    # Save image
                    save_result = await self.save_image(image_data, prefix="transformation")
                    if save_result.get("url"):
                        results['image_urls'].append(save_result["url"])
                        logger.info(f"💾 Saved via {save_result['storage']}: {save_result['filename']}")
                elif hasattr(part, 'text') and part.text:
                    results['thought_summary'] = part.text
            
            # Get grounding metadata if available
            if hasattr(response, 'grounding_metadata') and response.grounding_metadata:
                try:
                    citations = [
                        attr.web.uri
                        for attr in response.grounding_metadata.grounding_attributions
                        if hasattr(attr, 'web') and hasattr(attr.web, 'uri')
                    ]
                    results['grounding_citations'] = citations
                except Exception as e:
                    logger.warning(f"Could not extract grounding citations: {e}")
            
            logger.info(f"Generated {len(results['generated_images'])} images")
            return results
            
        except Exception as e:
            logger.error(f"Error in room transformation: {str(e)}")
            raise
    
    async def generate_design_variation(
        self,
        input_image_bytes: bytes,
        variation_prompt: str,
        count: int = 1
    ) -> List[bytes]:
        """
        Generate quick design variations using Nano Banana (fast)
        
        Args:
            input_image_bytes: Original image
            variation_prompt: Variation description
            count: Number of variations (batch generation)
            
        Returns:
            List of generated image bytes
        """
        try:
            logger.info(f"Generating {count} quick variations")
            
            original_image = Image.open(io.BytesIO(input_image_bytes))
            
            prompt = f"""Create a design variation based on this image.
Variation: {variation_prompt}
Keep the overall layout but modify as requested.
Output: 1024x1024 image"""
            
            # For multiple variations, call multiple times (or use batch if available)
            variations = []
            for i in range(count):
                response = self.model_fast.generate_content([prompt, original_image])
                
                for part in response.parts:
                    if hasattr(part, 'inline_data') and part.inline_data:
                        variations.append(part.inline_data.data)
                        break
            
            logger.info(f"Generated {len(variations)} variations")
            return variations
            
        except Exception as e:
            logger.error(f"Error in variation generation: {str(e)}")
            raise
    
    async def generate_with_mode(
        self,
        description: str,
        input_image_bytes: Optional[bytes] = None,
        session_id: Optional[str] = None,
        context: Optional[Dict[str, Any]] = None,
        mode: Optional[PromptMode] = None,
        cache_id: Optional[str] = None,
        use_grounding: bool = True,
        resolution: str = "2048x2048"
    ) -> Dict[str, Any]:
        """
        Generate images using advanced prompt engine with mode classification.
        
        Args:
            description: User's request/transformation description
            input_image_bytes: Optional input image
            session_id: Session for context caching
            context: Additional context (dimensions, materials, etc.)
            mode: Optional override for prompt mode
            cache_id: Optional cached context reference
            use_grounding: Enable search grounding
            resolution: Output resolution
            
        Returns:
            Dict with generated images, metadata, and guide info
        """
        try:
            # 1. Classify prompt mode (if not provided)
            if mode is None:
                images_list = [input_image_bytes] if input_image_bytes else None
                mode, confidence = prompt_classifier.classify(
                    description,
                    images=images_list,
                    context=context
                )
                logger.info(f"Classified as {mode.value} mode (confidence: {(confidence or 0):.0%})")
            else:
                confidence = 1.0
            
            # 2. Get appropriate prompter
            prompter = self.prompters[mode]
            
            # 3. Build prompt template
            if mode == PromptMode.DIY_ASSEMBLY:
                template = prompter.build_prompt(
                    description=description,
                    context=context
                )
            elif mode == PromptMode.RENOVATION:
                template = prompter.build_prompt(
                    description=description,
                    context=context,
                    preserve_elements=context.get("preserve") if context else None,
                    change_elements=context.get("change") if context else None
                )
            elif mode == PromptMode.TECHNICAL_REPAIR:
                category = context.get("category", "general") if context else "general"
                template = prompter.build_prompt(
                    description=description,
                    context=context,
                    category=category,
                    use_search_grounding=use_grounding
                )
            elif mode == PromptMode.LANDSCAPING:
                template = prompter.build_prompt(
                    description=description,
                    context=context,
                    season=context.get("season") if context else None,
                    usda_zone=context.get("usda_zone") if context else None,
                    use_search_grounding=use_grounding
                )
            
            # 4. Add safety labels if applicable
            safety_labels = None
            if mode in [PromptMode.TECHNICAL_REPAIR, PromptMode.DIY_ASSEMBLY]:
                instructions = [description]
                if context and "instructions" in context:
                    instructions.extend(context["instructions"])
                
                category = context.get("category", "general") if context else "general"
                safety_labels = prompter.build_safety_labels(instructions, category)
                logger.info(f"Generated {len(safety_labels)} safety labels")
            
            # 5. Compile full prompt
            full_prompt = prompter.compile_full_prompt(
                template,
                safety_labels=safety_labels,
                cache_id=cache_id
            )
            
            logger.info(f"Generated prompt ({len(full_prompt)} chars): {full_prompt[:100]}...")
            
            # 6. Prepare content for Gemini
            content_parts = [full_prompt]
            if input_image_bytes:
                input_image = Image.open(io.BytesIO(input_image_bytes))
                content_parts.append(input_image)
            
            # 7. Generate with appropriate model
            use_pro_model = mode in [PromptMode.TECHNICAL_REPAIR, PromptMode.RENOVATION]
            model = self.model_pro if use_pro_model else self.model_fast
            
            response = model.generate_content(content_parts)
            
            # 8. Extract results
            results = {
                'generated_images': [],
                'image_urls': [],
                'mode': mode.value,
                'confidence': confidence,
                'metadata': self._build_metadata(mode, safety_labels, context, prompter),
                'thought_summary': None
            }
            
            for part in response.parts:
                if hasattr(part, 'inline_data') and part.inline_data:
                    image_data = part.inline_data.data
                    results['generated_images'].append(image_data)
                    
                    # Save image
                    save_result = await self.save_image(image_data, prefix=mode.value)
                    if save_result.get("url"):
                        results['image_urls'].append(save_result["url"])
                        logger.info(f"💾 Saved via {save_result['storage']}: {save_result['filename']}")
                elif hasattr(part, 'text') and part.text:
                    results['thought_summary'] = part.text
            
            logger.info(f"Generated {len(results['generated_images'])} images using {mode.value} mode")
            return results
            
        except Exception as e:
            logger.error(f"Error in generate_with_mode: {str(e)}")
            raise
    
    def _build_metadata(
        self,
        mode: PromptMode,
        safety_labels: Optional[List[SafetyLabel]],
        context: Optional[Dict],
        prompter: Any
    ) -> Dict[str, Any]:
        """Build guide metadata"""
        
        metadata = {
            "prompt_mode": mode.value,
            "safety_warnings": [],
            "requires_human_review": False
        }
        
        # Add safety warnings
        if safety_labels:
            metadata["safety_warnings"] = [
                f"{label.signal_word}: {label.hazard_description}"
                for label in safety_labels
            ]
        
        # Check if requires human review
        if mode == PromptMode.TECHNICAL_REPAIR:
            category = context.get("category", "general") if context else "general"
            metadata["requires_human_review"] = prompter.requires_human_review(category)
        
        # Add context hints
        if context:
            if "tools_depicted" in context:
                metadata["tools_depicted"] = context["tools_depicted"]
            if "parts_list" in context:
                metadata["parts_list"] = context["parts_list"]
        
        return metadata
    
    def _build_transformation_prompt(
        self,
        transformation_description: str,
        style: str = None,
        resolution: str = "2048x2048"
    ) -> str:
        """Build comprehensive transformation prompt with STRICT preservation constraints"""
        
        style_guidance = f" in {style} style" if style else ""
        
        
        prompt = f"""Transform this room image: {transformation_description}{style_guidance}.

🚫 CRITICAL RULES - ABSOLUTELY NO VIOLATIONS:

1. EXACT ROOM DIMENSIONS:
   - Keep EXACT same room size (do NOT expand or add floor space)
   - Maintain EXACT wall positions and angles
   - Keep EXACT ceiling height
   - Preserve room shape and layout EXACTLY

2. NO STRUCTURAL CHANGES:
   - Window locations, sizes, quantities = UNCHANGED
   - Door locations, sizes, quantities = UNCHANGED
   - Built-ins, cabinets, fixtures = SAME positions
   - Floor plan = IDENTICAL layout

3. FURNITURE STRICT RULES:
   - Count existing furniture pieces
   - Show SAME NUMBER of furniture pieces (not more, not less)
   - If 1 chair exists, show 1 chair (NOT 2 or 3)
   - If 1 sofa exists, show 1 sofa in same general location
   - DO NOT add extra seating, tables, or furniture
   - Replace existing pieces only with similar-sized alternatives

4. CAMERA & PERSPECTIVE:
   - Keep EXACT same viewing angle
   - Same perspective and framing
   - Do NOT change room appearance through camera tricks

✅ ONLY THESE CHANGES ALLOWED:
- Paint colors on walls
- Cabinet finishes and colors
- Countertop materials
- Flooring materials (same layout)
- Window treatments (curtains, blinds)
- Light fixture styles (same positions)
- Fabric/upholstery on existing furniture
- Artwork and decorative accessories within existing space

❌ FORBIDDEN - WILL CAUSE ERRORS:
- Adding square footage
- Expanding room boundaries
- Adding furniture that wasn't there
- Creating extra chairs/sofas/tables
- Making room look bigger
- Changing furniture count
- Moving walls or windows
- Altering room shape

VERIFICATION CHECKLIST:
□ Room size = exactly same
□ Furniture count = exactly same
□ No extra space created
□ No new furniture added
□ Walls in same positions
□ Windows/doors unchanged

Resolution: {resolution}
Quality: Maximum realism
Style: {style_guidance if style else "Maintain existing style"}

Generate transformation that strictly follows ALL preservation rules. Focus ONLY on interior finishes and design within the exact existing space."""
        
        return prompt
    
    async def generate_masked_edit(
        self,
        input_image_bytes: bytes,
        mask_bytes: bytes,
        edit_prompt: str,
        creativity: float = 0.7,
        seed: Optional[int] = None,
        resolution: str = "2048x2048"
    ) -> Dict[str, Any]:
        """
        Generate image with mask-based inpainting.
        
        Args:
            input_image_bytes: Original image
            mask_bytes: PNG mask (white = edit, black = preserve)
            edit_prompt: Description of desired edits
            creativity: Temperature (0-1)
            seed: Optional seed for reproducibility
            resolution: Output resolution
            
        Returns:
            Dict with generated_images list and metadata
        """
        try:
            logger.info(f"Mask-based edit: {edit_prompt[:50]}...")
            
            # Load images
            from PIL import Image
            import io
            
            input_image = Image.open(io.BytesIO(input_image_bytes))
            mask_image = Image.open(io.BytesIO(mask_bytes))
            
            # Build enhanced prompt for masked editing
            full_prompt = f"""Professional interior design photo editing with masked region.

EDIT INSTRUCTIONS for masked area:
{edit_prompt}

REQUIREMENTS:
- Edit ONLY the white/bright areas of the mask
- Preserve black/dark areas of the mask completely unchanged
- Seamlessly blend edited regions with preserved areas
- Match lighting, perspective, and photographic style
- Maintain spatial relationships and proportions
- High-quality, photorealistic result

Resolution: {resolution}
Temperature: {creativity}"""
            
            if seed is not None:
                full_prompt += f"\nSeed: {seed}"
            
            # Use Gemini API for mask-based editing
            logger.info("Calling Gemini 2.5 Flash Image for mask-based edit...")
            
            try:
                # For mask-based editing, provide input image and mask together
                # The API interprets white areas of mask as regions to edit
                contents = [full_prompt, input_image, mask_image]
                
                response = self.client.models.generate_content(
                    model="gemini-2.5-flash-image",
                    contents=contents,
                    config=types.GenerateContentConfig(
                        response_modalities=['IMAGE'],
                        image_config=types.ImageConfig(
                            aspect_ratio="1:1"
                        )
                    )
                )
                
                # Extract image from response
                generated_image_bytes = None
                for part in response.parts:
                    if part.inline_data is not None:
                        # inline_data.data is already bytes
                        generated_image_bytes = part.inline_data.data
                        break
                
                if generated_image_bytes is None:
                    raise Exception("No image found in response")
                
                logger.info("Mask-based edit successful!")
                
            except Exception as api_error:
                logger.warning(f"Gemini API failed: {api_error}, using placeholder")
                generated_image_bytes = await self._generate_placeholder_image(edit_prompt)
            
            return {
                "generated_images": [generated_image_bytes],
                "seed": seed,
                "creativity": creativity,
                "prompt": edit_prompt
            }
            
        except Exception as e:
            logger.error(f"Masked edit failed: {str(e)}", exc_info=True)
            raise
    
    async def generate_with_references(
        self,
        input_image_bytes: bytes,
        reference_images: List[bytes],
        transformation_prompt: str,
        creativity: float = 0.7,
        seed: Optional[int] = None,
        resolution: str = "2048x2048"
    ) -> Dict[str, Any]:
        """
        Generate transformation with reference image guidance.
        
        Args:
            input_image_bytes: Original image to transform
            reference_images: List of reference images (max 2)
            transformation_prompt: Transformation description
            creativity: Temperature (0-1)
            seed: Optional seed
            resolution: Output resolution
            
        Returns:
            Dict with generated_images and metadata
        """
        try:
            logger.info(f"Reference-guided transform: {len(reference_images)} refs")
            
            from PIL import Image
            import io
            
            input_image = Image.open(io.BytesIO(input_image_bytes))
            ref_pil_images = [Image.open(io.BytesIO(ref)) for ref in reference_images[:2]]
            
            # Build prompt with reference guidance
            full_prompt = f"""Transform the input image using the style and design elements from the reference images.

INPUT IMAGE: The room/space to transform
REFERENCE IMAGES: Examples of desired style, materials, colors, and design approach

TRANSFORMATION:
{transformation_prompt}

REQUIREMENTS:
- Apply the visual style, color palette, and design language from reference images
- Maintain the spatial structure and layout of the input image
- Blend elements seamlessly
- Match lighting quality and photographic style
- Professional, high-quality result

Resolution: {resolution}
Creativity: {creativity}"""
            
            if seed is not None:
                full_prompt += f"\nSeed: {seed}"
            
            # Use Gemini API for reference-guided transformation
            logger.info("Calling Gemini 2.5 Flash Image for reference-guided transformation...")
            
            try:
                # Combine input image with reference images in contents
                contents = [full_prompt, input_image] + ref_pil_images
                
                response = self.client.models.generate_content(
                    model="gemini-2.5-flash-image",
                    contents=contents,
                    config=types.GenerateContentConfig(
                        response_modalities=['IMAGE'],
                        image_config=types.ImageConfig(
                            aspect_ratio="1:1"
                        )
                    )
                )
                
                # Extract image from response
                generated_image_bytes = None
                for part in response.parts:
                    if part.inline_data is not None:
                        # inline_data.data is already bytes
                        generated_image_bytes = part.inline_data.data
                        break
                
                if generated_image_bytes is None:
                    raise Exception("No image found in response")
                
                logger.info("Reference-guided transformation successful!")
                
            except Exception as api_error:
                logger.warning(f"Gemini API failed: {api_error}, using placeholder")
                generated_image_bytes = await self._generate_placeholder_image(transformation_prompt)
            
            return {
                "generated_images": [generated_image_bytes],
                "seed": seed,
                "creativity": creativity,
                "reference_count": len(reference_images)
            }
            
        except Exception as e:
            logger.error(f"Reference-guided generation failed: {str(e)}", exc_info=True)
            raise
    
    async def generate_from_text_and_references(
        self,
        text_prompt: str,
        reference_images: List[bytes],
        creativity: float = 0.7,
        seed: Optional[int] = None,
        resolution: str = "1024x1024"
    ) -> Dict[str, Any]:
        """
        Generate image from text with reference image guidance.
        
        Args:
            text_prompt: Text description
            reference_images: Reference images for style
            creativity: Temperature
            seed: Optional seed
            resolution: Output resolution
            
        Returns:
            Dict with generated_images
        """
        try:
            logger.info(f"Text + refs generation: {len(reference_images)} refs")
            
            from PIL import Image
            import io
            
            ref_pil_images = [Image.open(io.BytesIO(ref)) for ref in reference_images[:2]]
            
            full_prompt = f"""Create a professional interior design photograph based on the text description and reference images.

TEXT DESCRIPTION:
{text_prompt}

REFERENCE IMAGES: Use these for style, color palette, and design approach

REQUIREMENTS:
- Follow the text description for room type, elements, and layout
- Apply visual style and design language from reference images
- Professional photography quality
- Photorealistic rendering

Resolution: {resolution}
Creativity: {creativity}"""
            
            if seed is not None:
                full_prompt += f"\nSeed: {seed}"
            
            # Use Gemini API for text+refs generation
            logger.info("Calling Gemini 2.5 Flash Image for text+refs generation...")
            
            try:
                # Build contents list with prompt and reference images
                contents = [full_prompt] + ref_pil_images
                
                response = self.client.models.generate_content(
                    model="gemini-2.5-flash-image",
                    contents=contents,
                    config=types.GenerateContentConfig(
                        response_modalities=['IMAGE'],
                        image_config=types.ImageConfig(
                            aspect_ratio="1:1"
                        )
                    )
                )
                
                # Extract image from response
                generated_image_bytes = None
                for part in response.parts:
                    if part.inline_data is not None:
                        # inline_data.data is already bytes
                        generated_image_bytes = part.inline_data.data
                        break
                
                if generated_image_bytes is None:
                    raise Exception("No image found in response")
                
                logger.info("Text+refs generation successful!")
                
            except Exception as api_error:
                logger.warning(f"Gemini API failed: {api_error}, using placeholder")
                generated_image_bytes = await self._generate_placeholder_image(text_prompt)
            
            return {
                "generated_images": [generated_image_bytes],
                "seed": seed,
                "creativity": creativity
            }
            
        except Exception as e:
            logger.error(f"Text+refs generation failed: {str(e)}", exc_info=True)
            raise
    
    async def generate_from_text(
        self,
        text_prompt: str,
        creativity: float = 0.7,
        seed: Optional[int] = None,
        resolution: str = "1024x1024"
    ) -> Dict[str, Any]:
        """
        Generate image from text prompt only.
        
        Args:
            text_prompt: Text description
            creativity: Temperature
            seed: Optional seed
            resolution: Output resolution
            
        Returns:
            Dict with generated_images
        """
        try:
            logger.info(f"Text-to-image: {text_prompt[:50]}...")
            
            full_prompt = f"""{text_prompt}

Resolution: {resolution}
Quality: High-definition, photorealistic
Style: Professional interior photography"""
            
            if seed is not None:
                full_prompt += f"\nSeed: {seed}"
            
            # Use Gemini API for text-to-image
            logger.info(f"Calling Gemini 2.5 Flash Image for text-to-image: {text_prompt[:50]}...")
            
            try:
                response = self.client.models.generate_content(
                    model="gemini-2.5-flash-image",
                    contents=[full_prompt],
                    config=types.GenerateContentConfig(
                        response_modalities=['IMAGE'],
                        image_config=types.ImageConfig(
                            aspect_ratio="1:1"
                        )
                    )
                )
                
                # Extract image from response.parts
                generated_image_bytes = None
                for part in response.parts:
                    if part.inline_data is not None:
                        # inline_data.data is already bytes
                        generated_image_bytes = part.inline_data.data
                        break
                
                if generated_image_bytes is None:
                    raise Exception("No image found in response")
                
                logger.info(f"Image generated successfully! Size: {len(generated_image_bytes)} bytes")
                
            except Exception as api_error:
                logger.warning(f"Gemini 2.5 Flash Image API failed: {api_error}, using placeholder")
                generated_image_bytes = await self._generate_placeholder_image(text_prompt)
            
            return {
                "generated_images": [generated_image_bytes],
                "seed": seed,
                "creativity": creativity
            }
            
        except Exception as e:
            logger.error(f"Text-to-image failed: {str(e)}", exc_info=True)
            raise
    
    async def _extract_image_from_response(self, response) -> bytes:
        """
        Extract image bytes from Gemini response.
        
        Note: This is a placeholder - actual API may differ.
        Update with correct Gemini image extraction method.
        """
        try:
            # Placeholder for actual image extraction
            # The real implementation depends on Gemini's image generation API response format
            
            # If response has image data directly
            if hasattr(response, 'image_bytes'):
                return response.image_bytes
            
            # If response contains parts with image data
            if hasattr(response, 'parts'):
                for part in response.parts:
                    if hasattr(part, 'inline_data') and part.inline_data.mime_type.startswith('image/'):
                        return part.inline_data.data
            
            # Fallback: generate placeholder image
            logger.warning("Could not extract image from response, generating placeholder")
            return await self._generate_placeholder_image("Placeholder")
            
        except Exception as e:
            logger.error(f"Image extraction failed: {str(e)}")
            raise
    
    async def _generate_placeholder_image(self, prompt_text: str) -> bytes:
        """Generate a placeholder image with text overlay."""
        from PIL import Image, ImageDraw, ImageFont
        import io
        
        img = Image.new('RGB', (1024, 1024), color='#f0f0f0')
        draw = ImageDraw.Draw(img)
        
        # Draw prompt text
        text_lines = [
            "AI Design Preview",
            "",
            f"Prompt: {prompt_text[:50]}...",
            "",
            "(Placeholder - Gemini Image API pending)"
        ]
        
        y_offset = 400
        for line in text_lines:
            bbox = draw.textbbox((0, 0), line)
            text_width = bbox[2] - bbox[0]
            draw.text(
                ((1024 - text_width) / 2, y_offset),
                line,
                fill='#666666'
            )
            y_offset += 40
        
        buf = io.BytesIO()
        img.save(buf, format='PNG')
        return buf.getvalue()


# Singleton instance
image_generation_service = ImageGenerationService()
