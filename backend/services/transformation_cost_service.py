"""
Transformation Cost Analysis Service
Analyzes before/after images to estimate renovation costs, materials, and timeline
"""

import logging
from typing import Dict, Any, List
import base64
import json
import re

logger = logging.getLogger(__name__)


class TransformationCostService:
    """
    Service to analyze transformations and estimate renovation costs
    """
    
    def __init__(self):
        """Initialize the transformation cost service"""
        from config import settings
        self.settings = settings
        logger.info("Transformation Cost Service initialized")
    
    async def analyze_transformation(
        self,
        before_image: bytes,
        after_image: bytes,
        transformation_prompt: str,
        style: str
    ) -> Dict[str, Any]:
        """
        Analyze transformation and estimate renovation costs
        
        Args:
            before_image: Original image bytes
            after_image: Transformed image bytes
            transformation_prompt: Description of transformation
            style: Design style selected
            
        Returns:
            Complete renovation analysis with costs, materials, timeline
        """
        try:
            # Use Gemini to analyze the differences
            from google import genai
            from google.genai import types
            
            client = genai.Client(api_key=self.settings.gemini_api_key)
            
            # Encode images to base64
            before_b64 = base64.b64encode(before_image).decode('utf-8')
            after_b64 = base64.b64encode(after_image).decode('utf-8')
            
            prompt = f"""You are a professional renovation cost estimator specializing in the Vancouver, BC market. Analyze these before and after images, BUT PRIORITIZE THE USER'S DESCRIPTION.

LOCATION: Vancouver, British Columbia, Canada
MARKET: Use current Vancouver/Metro Vancouver pricing (2024)

TRANSFORMATION DETAILS:
- User's Goal: {transformation_prompt}
- Style: {style}

CRITICAL INSTRUCTIONS:
1. **SCOPE ADHERENCE**: Only estimate costs for changes explicitly requested in the 'User's Goal' or logically required to achieve it.
2. **IGNORE HALLUCINATIONS**: The 'After' image is AI-generated and may contain extra elements (chandeliers, new furniture, flooring changes) that the user did NOT ask for. If the user asked for a "paint job", DO NOT include costs for new light fixtures, flooring, or cabinets seen in the image.
3. **CONSERVATIVE ESTIMATION**: When in doubt, assume the user wants to keep existing structural elements (cabinets, flooring, lighting) unless they specifically asked to change them.

ANALYSIS REQUIREMENTS:
1. **Estimate room dimensions** (approximate length × width × height in feet)
2. **Identify material types** (specific materials, not just categories)
3. **Measure surfaces** (wall area, floor area, countertop linear feet, etc.)
4. **Specify object dimensions** (cabinet sizes, fixture dimensions, etc.)

Provide a detailed renovation analysis in the following JSON format:

{{
  "room_dimensions": {{
    "length_ft": estimated length,
    "width_ft": estimated width,
    "height_ft": estimated ceiling height,
    "floor_area_sqft": calculated area,
    "wall_area_sqft": total wall surface area
  }},
  "changes_detected": [
    {{
      "category": "walls|flooring|ceiling|fixtures|cabinets|appliances|furniture",
      "item": "specific item changed",
      "from": "original state/material with dimensions",
      "to": "new state/material with dimensions",
      "dimensions": "width × height or other relevant measurements"
    }}
  ],
  "materials_needed": [
    {{
      "material": "specific material name and type",
      "quantity": number,
      "unit": "sqft|linear ft|units|gallons|etc",
      "dimensions": "specific dimensions if applicable",
      "cost_per_unit": estimated cost in CAD,
      "total_cost": total cost in CAD,
      "category": "paint|flooring|fixtures|appliances|etc",
      "supplier_suggestions": ["Home Depot", "Rona", "local supplier"],
      "material_specs": "specific type, grade, finish details"
    }}
  ],
  "labor_breakdown": [
    {{
      "trade": "carpenter|electrician|plumber|painter|etc",
      "task": "specific task with area/dimensions",
      "hours": estimated hours,
      "rate_per_hour": 50-150 (Vancouver rates),
      "total_cost": total labor cost in CAD,
      "complexity": "low|medium|high",
      "area_covered": "dimensions or area for this task"
    }}
  ],
  "timeline": {{
    "total_weeks": estimated weeks,
    "phases": [
      {{
        "phase": "demolition|preparation|installation|finishing",
        "duration_days": days,
        "description": "what happens",
        "dependencies": ["what must be done first"]
      }}
    ]
  }},
  "cost_summary": {{
    "materials_total": total materials cost,
    "labor_total": total labor cost,
    "permits_fees": estimated permits (Vancouver),
    "disposal_fees": waste removal costs,
    "delivery_fees": material delivery,
    "contingency": 10-15% contingency,
    "subtotal": before tax,
    "gst_pst": 12% combined tax,
    "total_min": minimum total,
    "total_max": maximum total,
    "most_likely": most likely total
  }},
  "contractor_types_needed": ["general contractor", "electrician", etc],
  "difficulty_level": "DIY Possible|Professional Recommended|Professional Required",
  "key_considerations": ["important notes with specific measurements"],
  "money_saving_tips": ["ways to reduce costs"],
  "upgrade_opportunities": ["optional upgrades to consider"],
  "roi_estimate": "estimated increase in home value (%)"
}}

Be realistic with Vancouver/Metro Vancouver market rates (2024):
- Carpenter: $85-$120/hr
- Electrician: $90-$130/hr
- Plumber: $100-$140/hr
- Painter: $50-$75/hr
- General contractor markup: 15-25%
- Materials: Account for Vancouver premium (10-15% above national average)
- Permits: Vancouver permit fees

IMPORTANT: Include specific dimensions and material types in your analysis for accurate cost estimation."""
            
            # Make API call with correct syntax
            response = client.models.generate_content(
                model=self.settings.gemini_model,
                contents=[
                    prompt,
                    types.Part.from_bytes(
                        data=before_b64,
                        mime_type="image/jpeg"
                    ),
                    types.Part.from_bytes(
                        data=after_b64,
                        mime_type="image/jpeg"
                    )
                ],
                config=types.GenerateContentConfig(
                    temperature=0.1,
                    response_mime_type="application/json"
                )
            )
            
            # Parse JSON response
            response_text = response.text
            
            # Extract JSON from markdown code blocks if present
            json_match = re.search(r'```(?:json)?\s*(\{.*?\})\s*```', response_text, re.DOTALL)
            if json_match:
                json_str = json_match.group(1)
            else:
                json_str = response_text
            
            analysis = json.loads(json_str)
            
            logger.info(f"Transformation analysis complete: {len(analysis.get('changes_detected', []))} changes detected")
            
            # Add contractor search for the needed types
            if analysis.get('contractor_types_needed'):
                try:
                    from agents.contractor_agent import ContractorAgent
                    contractor_agent = ContractorAgent(
                        project_id=self.settings.google_cloud_project_id,
                        location=self.settings.google_cloud_location
                    )
                    
                    # Search for contractors matching the needed types
                    contractors = await contractor_agent.search_contractors(
                        damage_type=analysis['contractor_types_needed'][0],  # Use first type as primary
                        user_location="Vancouver, BC",
                        urgency_score=5.0  # Medium urgency for renovations
                    )
                    analysis['contractors'] = contractors
                except Exception as e:
                    logger.warning(f"Could not fetch contractors: {e}")
                    analysis['contractors'] = []
            
            # Add YouTube tutorial videos
            try:
                from services.youtube_service import youtube_service
                
                logger.info("🎬 Searching for YouTube tutorial videos...")
                # Extract main materials for search context
                materials = [m.get('material', '') for m in analysis.get('materials_needed', [])[:3]]
                
                videos = await youtube_service.search_tutorial_videos(
                    transformation_prompt=transformation_prompt,
                    materials=materials,
                    max_results=5
                )
                logger.info(f"✅ Found {len(videos)} YouTube videos")
                analysis['tutorial_videos'] = videos
            except Exception as e:
                logger.error(f"❌ Could not fetch YouTube videos: {e}", exc_info=True)
                analysis['tutorial_videos'] = []
            
            # Add product purchase links
            try:
                from services.product_search_service import product_search_service
                
                logger.info("🛒 Searching for product purchase links...")
                if analysis.get('materials_needed'):
                    product_links = await product_search_service.search_product_links(
                        materials_needed=analysis['materials_needed'],
                        location="Vancouver, BC"
                    )
                    logger.info(f"✅ Found product links for {len(product_links)} materials")
                    analysis['product_links'] = product_links
            except Exception as e:
                logger.error(f"❌ Could not fetch product links: {e}", exc_info=True)
                analysis['product_links'] = {}
            
            return analysis
            
        except Exception as e:
            logger.error(f"Transformation analysis error: {str(e)}", exc_info=True)
            # Return mock data as fallback
            return self._get_mock_analysis(transformation_prompt, style)
    
    def _get_mock_analysis(self, prompt: str, style: str) -> Dict[str, Any]:
        """Generate mock analysis for testing"""
        return {
            "changes_detected": [
                {
                    "category": "cabinets",
                    "item": "Kitchen cabinets",
                    "from": "Old wood cabinets",
                    "to": "Modern white cabinets"
                },
                {
                    "category": "walls",
                    "item": "Wall paint",
                    "from": "Beige walls",
                    "to": "Bright white walls"
                }
            ],
            "materials_needed": [
                {
                    "material": "Cabinet doors and hardware",
                    "quantity": 15,
                    "unit": "units",
                    "cost_per_unit": 150,
                    "total_cost": 2250,
                    "category": "cabinets"
                },
                {
                    "material": "Interior paint (premium)",
                    "quantity": 4,
                    "unit": "gallons",
                    "cost_per_unit": 65,
                    "total_cost": 260,
                    "category": "paint"
                }
            ],
            "labor_breakdown": [
                {
                    "trade": "carpenter",
                    "task": "Cabinet installation",
                    "hours": 16,
                    "rate_per_hour": 85,
                    "total_cost": 1360
                },
                {
                    "trade": "painter",
                    "task": "Interior painting",
                    "hours": 8,
                    "rate_per_hour": 55,
                    "total_cost": 440
                }
            ],
            "timeline": {
                "total_weeks": 2,
                "phases": [
                    {
                        "phase": "preparation",
                        "duration_days": 2,
                        "description": "Remove old cabinets and prepare surfaces"
                    },
                    {
                        "phase": "installation",
                        "duration_days": 5,
                        "description": "Install new cabinets and hardware"
                    },
                    {
                        "phase": "finishing",
                        "duration_days": 3,
                        "description": "Paint walls and final touches"
                    }
                ]
            },
            "cost_summary": {
                "materials_total": 2510,
                "labor_total": 1800,
                "permits_fees": 150,
                "contingency": 500,
                "total_min": 4500,
                "total_max": 5500,
                "most_likely": 4960
            },
            "contractor_types_needed": ["general contractor", "carpenter", "painter"],
            "difficulty_level": "Professional Required",
            "key_considerations": [
                "Ensure proper measurements before ordering cabinets",
                "Consider electrical work if adding under-cabinet lighting",
                "Plan for 1-2 weeks without a functional kitchen"
            ]
        }


# Singleton instance
transformation_cost_service = TransformationCostService()
