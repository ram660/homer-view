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
from config import settings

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
        
        logger.info("Image Generation Service initialized (Nano Banana Pro + Nano Banana)")
    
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
                'thought_summary': None,
                'grounding_citations': []
            }
            
            for part in response.parts:
                if hasattr(part, 'inline_data') and part.inline_data:
                    # Image generated
                    image_data = part.inline_data.data
                    results['generated_images'].append(image_data)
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
