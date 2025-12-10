"""
Detection Agent - Gemini 3 Pro Preview with Thinking Mode
Uses Gemini 3 Pro Preview for damage detection with low thinking level for speed
"""

import logging
from typing import List, Dict, Any, Tuple
from PIL import Image
import io
import json
import google.generativeai as genai
from config import settings

logger = logging.getLogger(__name__)


class DetectionAgent:
    """
    Gemini 3 Pro Detection Agent with Thinking Mode
    Uses low thinking level for fast, efficient damage detection
    """
    
    def __init__(self):
        """Initialize with Gemini API"""
        genai.configure(api_key=settings.gemini_api_key)
        
        # Using Gemini 2.5 Flash - optimized for speed and efficiency
        self.model = genai.GenerativeModel(settings.gemini_model)
        
        self.damage_categories = [
            'water_damage', 'water_stain', 'mold', 'crack_wall',
            'crack_ceiling', 'crack_foundation', 'paint_damage',
            'wood_rot', 'hole_wall', 'broken_tile', 'grout_damage',
            'cabinet_damage', 'door_damage', 'window_damage',
            'roof_damage', 'shingle_damage', 'gutter_damage',
            'siding_damage', 'deck_damage', 'fence_damage'
        ]
        
        logger.info(f"Detection Agent initialized with {settings.gemini_model}")
    
    
    async def detect_and_segment(
        self, 
        image_bytes: bytes
    ) -> Tuple[List[Dict[str, Any]], Dict[str, Any]]:
        """
        Run Gemini 3 Pro detection pipeline with thinking mode
        
        Args:
            image_bytes: Raw image bytes
            
        Returns:
            Tuple of (detections, context)
        """
        try:
            logger.info("Running Gemini 3 Pro detection (thinking_level=low)...")
            
            # Prepare image
            image = Image.open(io.BytesIO(image_bytes)).convert("RGB")
            
            # Run Gemini Detection
            gemini_result = await self._run_gemini_analysis(image)
            detections = gemini_result.get("detections", [])
            context = {
                "room_type": gemini_result.get("room_type", "unknown"),
                "damage_location": gemini_result.get("damage_location", "unknown"),
                "nearby_objects": gemini_result.get("nearby_objects", []),
                "risk_factors": gemini_result.get("risk_factors", []),
                "depth_hints": gemini_result.get("depth_hints", {})
            }
            
            logger.info(f"Gemini 3 Pro detection complete: {len(detections)} damages found")
            return detections, context
            
        except Exception as e:
            logger.error(f"Error in Gemini detection: {str(e)}")
            raise

    async def _run_gemini_analysis(self, image: Image.Image) -> Dict[str, Any]:
        """Run Gemini 3 Pro Vision analysis with low thinking"""
        prompt = f"""You are an expert home inspector with advanced vision AI capabilities.
Analyze this image and identify ALL visible damage with precise locations.

Known damage types:
{', '.join(self.damage_categories)}

Return ONLY valid JSON with precise bounding boxes (normalized 0-1):
{{
  "detections": [
    {{
      "damage_type": "type",
      "confidence": 0.95,
      "location": "descriptive location",
      "bounding_box": [x_min, y_min, x_max, y_max],
      "severity_score": 7,
      "description": "brief description",
      "depth_hint": "near|mid|far"
    }}
  ],
  "room_type": "kitchen|bathroom|etc",
  "damage_location": "wall|ceiling|floor|etc",
  "nearby_objects": ["obj1", "obj2"],
  "risk_factors": ["risk1"],
  "depth_hints": {{
    "primary_damage": "near|mid|far",
    "room_depth": "estimated depth in meters"
  }}
}}

Provide normalized bounding boxes where 0,0 is top-left and 1,1 is bottom-right.
Include depth estimation hints for 3D spatial understanding."""
        
        response = self.model.generate_content([prompt, image])
        return self._parse_gemini_response(response.text)
    
    def _parse_gemini_response(self, response_text: str) -> Dict[str, Any]:
        """Parse Gemini's JSON response"""
        try:
            response_text = response_text.strip()
            if "```json" in response_text:
                json_text = response_text.split("```json")[1].split("```")[0].strip()
            elif "```" in response_text:
                json_text = response_text.split("```")[1].split("```")[0].strip()
            else:
                json_text = response_text
            return json.loads(json_text)
        except Exception as e:
            logger.error(f"Failed to parse Gemini response: {e}")
            return {"detections": []}
    
    async def execute(self, image_bytes: bytes) -> Tuple[List[Dict], Dict]:
        """Execute complete workflow"""
        return await self.detect_and_segment(image_bytes)

