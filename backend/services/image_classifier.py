"""
Image Classification Service for Multi-Image DIY Guide Generation

Automatically classifies uploaded customer images into semantic roles to enable
intelligent multi-reference image generation with Gemini.
"""

from typing import List, Dict, Optional
from google import genai
from PIL import Image
import io
import logging
import json
import re

logger = logging.getLogger(__name__)


class ImageClassifier:
    """
    Classifies customer-uploaded images into semantic roles for optimal utilization.
    
    Roles:
    - WIDE_ROOM: Best for room dimensions, overall layout
    - CORNER_ANGLE: Specific wall/corner views
    - DETAIL_CLOSEUP: Material/fixture details
    - MATERIAL_REFERENCE: Desired finishes/swatches
    """
    
    CLASSIFICATION_PROMPT = """
Analyze this image and classify it into ONE category:

A. WIDE_ROOM
   - Shows most of a room with wide-angle view
   - Multiple walls visible (2-4 walls)
   - Good for understanding overall layout and room dimensions
   - Typically shows floor, walls, and ceiling
   - Examples: whole room shot, corner showing 2 walls

B. CORNER_ANGLE  
   - Shows 1-2 specific walls or a corner section
   - Focused on particular area of room
   - Good for detailed view of specific location
   - Examples: single wall view, alcove, window wall

C. DETAIL_CLOSEUP
   - Focused on specific surface, material, or fixture
   - Macro/close-up shot showing texture and condition
   - Limited spatial context, zoomed in
   - Examples: floor texture, countertop surface, cabinet finish

D. MATERIAL_REFERENCE
   - Product photo, swatch, or inspiration image
   - NOT a photo of the actual room being renovated
   - Often professional product photography
   - Examples: flooring sample, paint chip, desired cabinet style

Additionally, rate 0-10:
- **dimension_score**: How suitable for room dimension measurements?
  * 10 = Perfect wide shot, straight-on, multiple reference objects
  * 5 = Partial room view, some usable dimensions
  * 0 = Close-up with no spatial context
  
- **quality_score**: Overall image quality?
  * 10 = Excellent lighting, sharp focus, proper composition
  * 5 = Adequate quality, some issues
  * 0 = Blurry, dark, or unusable

- **confidence**: How confident are you in this classification? (0-10)

Return ONLY valid JSON (no markdown):
{
  "category": "A"|"B"|"C"|"D",
  "dimension_score": 0-10,
  "quality_score": 0-10,
  "confidence": 0-10,
  "reasoning": "1-2 sentence explanation"
}
"""
    
    def __init__(self, gemini_client: genai.Client):
        """
        Initialize classifier with Gemini client.
        
        Args:
            gemini_client: Initialized google.genai.Client
        """
        self.client = gemini_client
        self.model_name = "gemini-2.5-flash"  # Fast model for classification
        logger.info(f"ImageClassifier initialized with {self.model_name}")
    
    async def classify_image(self, image: bytes, image_index: int = 0) -> Dict:
        """
        Classify a single image into semantic role.
        
        Args:
            image: Image bytes (JPEG/PNG)
            image_index: Index in upload sequence (for logging)
            
        Returns:
            {
                "category": str,  # "wide_room" | "corner_angle" | "detail_closeup" | "material_reference"
                "dimension_score": int (0-10),
                "quality_score": int (0-10),
                "confidence": int (0-10),
                "reasoning": str,
                "index": int
            }
        """
        try:
            logger.info(f"📸 Classifying image {image_index}...")
            
            # Convert bytes to PIL Image for Gemini
            pil_image = Image.open(io.BytesIO(image))
            
            # Call Gemini for classification
            response = await self.client.aio.models.generate_content(
                model=self.model_name,
                contents=[self.CLASSIFICATION_PROMPT, pil_image]
            )
            
            # Extract and parse JSON response
            result = self._parse_classification_response(response.text)
            result["index"] = image_index
            
            # Map letter codes to names
            category_map = {
                "A": "wide_room",
                "B": "corner_angle", 
                "C": "detail_closeup",
                "D": "material_reference"
            }
            result["category"] = category_map.get(result["category"], "unknown")
            
            logger.info(
                f"✅ Image {image_index}: {result['category']} "
                f"(dim:{result['dimension_score']}/10, quality:{result['quality_score']}/10, "
                f"conf:{result['confidence']}/10)"
            )
            
            return result
            
        except Exception as e:
            logger.error(f"❌ Error classifying image {image_index}: {e}")
            # Return safe default
            return {
                "category": "unknown",
                "dimension_score": 5,
                "quality_score": 5,
                "confidence": 0,
                "reasoning": f"Classification failed: {str(e)}",
                "index": image_index
            }
    
    def _parse_classification_response(self, response_text: str) -> Dict:
        """
        Parse JSON from Gemini response, handling markdown code blocks.
        
        Args:
            response_text: Raw response from Gemini
            
        Returns:
            Parsed classification dict
        """
        try:
            # Remove markdown code blocks if present
            cleaned = response_text.strip()
            if cleaned.startswith("```"):
                # Extract content between ```json and ```
                match = re.search(r'```(?:json)?\s*(\{.*?\})\s*```', cleaned, re.DOTALL)
                if match:
                    cleaned = match.group(1)
                else:
                    # Try to find any JSON object
                    match = re.search(r'\{.*\}', cleaned, re.DOTALL)
                    if match:
                        cleaned = match.group(0)
            
            # Parse JSON
            result = json.loads(cleaned)
            
            # Validate required fields
            required = ["category", "dimension_score", "quality_score", "confidence", "reasoning"]
            for field in required:
                if field not in result:
                    raise ValueError(f"Missing required field: {field}")
            
            return result
            
        except Exception as e:
            logger.warning(f"⚠️ Failed to parse classification JSON: {e}")
            logger.debug(f"Raw response: {response_text[:200]}...")
            # Return safe default
            return {
                "category": "B",  # Default to corner_angle
                "dimension_score": 5,
                "quality_score": 5,
                "confidence": 3,
                "reasoning": "Parse error, using default"
            }
    
    async def classify_all(
        self, 
        images: List[bytes]
    ) -> Dict[str, any]:
        """
        Classify all uploaded images and organize by role.
        
        Args:
            images: List of image bytes
            
        Returns:
            {
                "wide_room": [indices],
                "corners": [indices],
                "details": [indices],
                "materials": [indices],
                "primary_geometry": [best_index],
                "dimension_scores": [scores],
                "quality_scores": [scores],
                "classifications": [full classification dicts]
            }
        """
        logger.info(f"🔍 Classifying {len(images)} images...")
        
        # Classify each image
        classifications = []
        for idx, img in enumerate(images):
            result = await self.classify_image(img, idx)
            classifications.append(result)
        
        # Organize by role
        roles = {
            "wide_room": [],
            "corners": [],
            "details": [],
            "materials": [],
            "dimension_scores": [],
            "quality_scores": [],
            "classifications": classifications
        }
        
        for c in classifications:
            roles["dimension_scores"].append(c["dimension_score"])
            roles["quality_scores"].append(c["quality_score"])
            
            category = c["category"]
            if category == "wide_room":
                roles["wide_room"].append(c["index"])
            elif category == "corner_angle":
                roles["corners"].append(c["index"])
            elif category == "detail_closeup":
                roles["details"].append(c["index"])
            elif category == "material_reference":
                roles["materials"].append(c["index"])
        
        # Select best image for primary geometry (dimensions)
        best_idx = self._select_best_for_dimensions(classifications)
        roles["primary_geometry"] = [best_idx]
        
        logger.info(f"📊 Classification complete:")
        logger.info(f"  - Wide room: {len(roles['wide_room'])} images")
        logger.info(f"  - Corners: {len(roles['corners'])} images")
        logger.info(f"  - Details: {len(roles['details'])} images")
        logger.info(f"  - Materials: {len(roles['materials'])} images")
        logger.info(f"  - Best for dimensions: Image {best_idx}")
        
        return roles
    
    def _select_best_for_dimensions(self, classifications: List[Dict]) -> int:
        """
        Select the best image for room dimension extraction.
        
        Prioritizes:
        1. WIDE_ROOM category images
        2. High dimension_score
        3. High confidence
        4. High quality_score
        
        Args:
            classifications: List of classification results
            
        Returns:
            Index of best image
        """
        if not classifications:
            return 0
        
        # Filter to wide_room images if any
        wide_rooms = [c for c in classifications if c["category"] == "wide_room"]
        candidates = wide_rooms if wide_rooms else classifications
        
        # Score each candidate
        def composite_score(c):
            return (
                c["dimension_score"] * 2.0 +  # Double weight on dimension suitability
                c["confidence"] * 1.0 +
                c["quality_score"] * 0.5
            )
        
        best = max(candidates, key=composite_score)
        logger.info(
            f"🏆 Best image for dimensions: #{best['index']} "
            f"(score: {composite_score(best):.1f}, category: {best['category']})"
        )
        
        return best["index"]
    
    def get_role_summary(self, roles: Dict) -> str:
        """
        Generate human-readable summary of image roles.
        
        Args:
            roles: Result from classify_all()
            
        Returns:
            Formatted summary string
        """
        summary = []
        summary.append(f"📸 Classified {len(roles['classifications'])} images:")
        
        if roles['wide_room']:
            summary.append(f"  ✅ {len(roles['wide_room'])} wide room shot(s)")
        if roles['corners']:
            summary.append(f"  ✅ {len(roles['corners'])} corner/angle view(s)")
        if roles['details']:
            summary.append(f"  ✅ {len(roles['details'])} detail closeup(s)")
        if roles['materials']:
            summary.append(f"  ✅ {len(roles['materials'])} material reference(s)")
        
        summary.append(f"  🎯 Using image #{roles['primary_geometry'][0]} for room dimensions")
        
        return "\n".join(summary)


if __name__ == "__main__":
    # Test helper
    import asyncio
    from adk_config import get_gemini_client
    
    async def test_classifier():
        """Test classification with sample image."""
        client = get_gemini_client()
        classifier = ImageClassifier(client)
        
        # This would need actual test images
        print("ImageClassifier initialized successfully")
        print("Use classifier.classify_all(images) to classify customer uploads")
    
    asyncio.run(test_classifier())
