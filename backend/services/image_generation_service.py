"""
Image Generation Service - Gemini Nano Banana Pro & Nano Banana
Handles room transformations and design variations using Gemini image models
"""

import logging
from typing import List, Dict, Any, Optional
from PIL import Image
import io
import base64
import google.generativeai as genai
from google.cloud import storage
import uuid
import datetime
from datetime import timedelta
from config import settings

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

logger = logging.getLogger(__name__)


class ImageGenerationService:
    """
    Service for generating images using Gemini models:
    - Nano Banana Pro (gemini-3-pro-image-preview): 4K, complex, grounded
    - Nano Banana (gemini-2.5-flash-image): 1K, fast
    """
    
    def __init__(self):
        """Initialize with Gemini API"""
        genai.configure(api_key=settings.gemini_api_key)
        
        # Pro model for complex, high-res generation
        # Note: Google Search grounding not yet available in current version
        self.model_pro = genai.GenerativeModel(settings.gemini_image_model_pro)
        
        # Fast model for quick generations
        self.model_fast = genai.GenerativeModel(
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
    
    async def save_image(self, image_bytes: bytes, prefix: str = "generated") -> Dict[str, str]:
        """Save image using configured strategy (auto/base64/gcs)."""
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
            response = self.model_pro.generate_content(content_parts)
            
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
        """Build comprehensive transformation prompt with strict preservation constraints"""
        
        style_guidance = f" in {style} style" if style else ""
        
        prompt = f"""Transform this room image: {transformation_description}{style_guidance}.

❌ ABSOLUTELY NO CHANGES TO:
1. Room dimensions (length, width, height)
2. Window locations, sizes, and quantities
3. Door locations, sizes, and quantities  
4. Ceiling height and structure
5. Floor plan layout
6. Wall positions and angles
7. Furniture placement (unless explicitly requested)
8. Camera perspective and viewing angle

✅ ONLY CHANGE (if requested):
- Surface colors (walls, cabinets, furniture)
- Surface materials (paint, tile, countertops)
- Surface textures and patterns
- Lighting fixture styles (not positions)
- Decorative elements (curtains, art, accessories)

Resolution: {resolution}
Quality: Maximum detail and realism

Generate the transformation following ALL preservation rules strictly."""
        
        return prompt


# Singleton instance
image_generation_service = ImageGenerationService()
