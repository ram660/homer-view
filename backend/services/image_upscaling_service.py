"""
Image Upscaling Service - Automatic quality enhancement for all images.

Detects blurry uploads and upscales all images to ensure high quality output.
Uses AI-powered enhancement via Gemini for best results.
"""

import logging
import base64
import io
from typing import Tuple, Optional
from PIL import Image
import cv2
import numpy as np
from google import genai
from google.genai import types
import os

logger = logging.getLogger(__name__)


class ImageUpscalingService:
    """Service for detecting and enhancing image quality."""

    def __init__(self):
        """Initialize the upscaling service with Gemini client."""
        self.client = genai.Client(api_key=os.getenv('GEMINI_API_KEY'))
        self.blur_threshold = 100.0  # Variance of Laplacian threshold
        self.target_resolution = 2048  # Target minimum resolution
        logger.info("✅ Image Upscaling Service initialized")

    def detect_blur(self, image_bytes: bytes) -> Tuple[float, bool]:
        """
        Detect if an image is blurry using variance of Laplacian.
        
        Args:
            image_bytes: Image as bytes
            
        Returns:
            Tuple of (blur_score, is_blurry)
            - blur_score: Higher = sharper, Lower = blurrier
            - is_blurry: True if image needs enhancement
        """
        try:
            # Convert bytes to numpy array
            nparr = np.frombuffer(image_bytes, np.uint8)
            img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
            
            if img is None:
                logger.warning("Failed to decode image for blur detection")
                return 0.0, False
            
            # Convert to grayscale
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            
            # Calculate Laplacian variance
            laplacian_var = cv2.Laplacian(gray, cv2.CV_64F).var()
            
            is_blurry = laplacian_var < self.blur_threshold
            
            logger.info(f"Blur detection: score={laplacian_var:.2f}, blurry={is_blurry}")
            return laplacian_var, is_blurry
            
        except Exception as e:
            logger.error(f"Blur detection failed: {e}")
            return 0.0, False

    def get_image_resolution(self, image_bytes: bytes) -> Tuple[int, int]:
        """Get image width and height."""
        try:
            img = Image.open(io.BytesIO(image_bytes))
            return img.size
        except Exception as e:
            logger.error(f"Failed to get image resolution: {e}")
            return (0, 0)

    def needs_upscaling(self, image_bytes: bytes) -> Tuple[bool, str]:
        """
        Check if image needs upscaling.
        
        Returns:
            Tuple of (needs_upscale, reason)
        """
        try:
            width, height = self.get_image_resolution(image_bytes)
            blur_score, is_blurry = self.detect_blur(image_bytes)
            
            # Check resolution
            if width < self.target_resolution or height < self.target_resolution:
                return True, f"Low resolution ({width}x{height})"
            
            # Check blur
            if is_blurry:
                return True, f"Blurry (score: {blur_score:.1f})"
            
            return False, "Good quality"
            
        except Exception as e:
            logger.error(f"Quality check failed: {e}")
            return False, "Check failed"

    async def upscale_with_gemini(
        self,
        image_bytes: bytes,
        target_size: int = 2048
    ) -> Optional[bytes]:
        """
        Upscale and enhance image using Gemini's edit capabilities.
        
        Args:
            image_bytes: Original image bytes
            target_size: Target resolution (default 2048x2048)
            
        Returns:
            Enhanced image bytes or None if failed
        """
        try:
            logger.info(f"🔍 Upscaling image with Gemini to {target_size}x{target_size}")
            
            # Convert to base64
            image_b64 = base64.b64encode(image_bytes).decode('utf-8')
            
            # Create enhancement prompt
            prompt = f"""Enhance and upscale this image to exactly {target_size}x{target_size} resolution.

REQUIREMENTS:
1. Increase resolution to {target_size}x{target_size} pixels
2. Enhance sharpness and clarity
3. Reduce blur and noise
4. Improve color accuracy
5. Maintain all original content and composition
6. Do NOT add new elements or change the scene
7. Focus on quality enhancement only

Output: High-quality {target_size}x{target_size} image with enhanced details."""

            # Use Gemini to enhance
            response = self.client.models.generate_content(
                model='gemini-2.0-flash-exp',
                contents=[
                    types.Content(
                        role='user',
                        parts=[
                            types.Part.from_bytes(
                                data=image_bytes,
                                mime_type='image/jpeg'
                            ),
                            types.Part.from_text(text=prompt)
                        ]
                    )
                ],
                config=types.GenerateContentConfig(
                    temperature=0.4,
                    candidate_count=1,
                    response_modalities=['IMAGE']
                )
            )
            
            # Extract enhanced image
            if response and response.candidates:
                for part in response.candidates[0].content.parts:
                    if hasattr(part, 'inline_data') and part.inline_data:
                        enhanced_bytes = part.inline_data.data
                        
                        # Verify size
                        width, height = self.get_image_resolution(enhanced_bytes)
                        logger.info(f"✅ Upscaled to {width}x{height}")
                        
                        return enhanced_bytes
            
            logger.warning("No enhanced image in Gemini response")
            return None
            
        except Exception as e:
            logger.error(f"Gemini upscaling failed: {e}", exc_info=True)
            return None

    def traditional_upscale(
        self,
        image_bytes: bytes,
        scale_factor: int = 2
    ) -> Optional[bytes]:
        """
        Fallback upscaling using traditional algorithms (Lanczos).
        
        Args:
            image_bytes: Original image
            scale_factor: Multiplier for dimensions
            
        Returns:
            Upscaled image bytes
        """
        try:
            img = Image.open(io.BytesIO(image_bytes))
            width, height = img.size
            
            new_width = width * scale_factor
            new_height = height * scale_factor
            
            # Use high-quality Lanczos resampling
            upscaled = img.resize((new_width, new_height), Image.Resampling.LANCZOS)
            
            # Save to bytes
            output = io.BytesIO()
            upscaled.save(output, format='PNG', optimize=True)
            output.seek(0)
            
            logger.info(f"✅ Traditional upscale: {width}x{height} → {new_width}x{new_height}")
            return output.getvalue()
            
        except Exception as e:
            logger.error(f"Traditional upscaling failed: {e}")
            return None

    async def enhance_image(
        self,
        image_bytes: bytes,
        force: bool = False
    ) -> Tuple[bytes, bool, str]:
        """
        Main entry point: detect quality issues and enhance if needed.
        
        Args:
            image_bytes: Original image
            force: Force enhancement even if quality seems OK
            
        Returns:
            Tuple of (enhanced_bytes, was_enhanced, reason)
        """
        try:
            # Check if enhancement needed
            needs_enhance, reason = self.needs_upscaling(image_bytes)
            
            if not needs_enhance and not force:
                logger.info(f"✅ Image quality OK: {reason}")
                return image_bytes, False, reason
            
            logger.info(f"🔧 Enhancing image: {reason}")
            
            # Try AI upscaling first
            enhanced = await self.upscale_with_gemini(image_bytes)
            
            if enhanced:
                # Verify improvement
                new_width, new_height = self.get_image_resolution(enhanced)
                if new_width >= self.target_resolution and new_height >= self.target_resolution:
                    return enhanced, True, f"AI-enhanced to {new_width}x{new_height}"
            
            # Fallback to traditional upscaling
            logger.info("⚠️ AI upscaling failed, using traditional method")
            width, height = self.get_image_resolution(image_bytes)
            scale_factor = max(2, int(np.ceil(self.target_resolution / max(width, height))))
            
            enhanced = self.traditional_upscale(image_bytes, scale_factor)
            
            if enhanced:
                new_width, new_height = self.get_image_resolution(enhanced)
                return enhanced, True, f"Upscaled to {new_width}x{new_height}"
            
            # If all fails, return original
            logger.warning("All enhancement methods failed, returning original")
            return image_bytes, False, "Enhancement failed"
            
        except Exception as e:
            logger.error(f"Image enhancement failed: {e}", exc_info=True)
            return image_bytes, False, f"Error: {str(e)}"


# Global singleton instance
_upscaling_service = None

def get_upscaling_service() -> ImageUpscalingService:
    """Get or create the global upscaling service instance."""
    global _upscaling_service
    if _upscaling_service is None:
        _upscaling_service = ImageUpscalingService()
    return _upscaling_service
