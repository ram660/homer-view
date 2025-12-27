"""
Unified Tool System for HomeView AI ADK Agents

All tools that agents can use are defined here with proper docstrings
for ADK to understand when and how to use them.
"""

import logging
import base64
from typing import Dict, List, Any, Optional
from PIL import Image
from io import BytesIO
import google.generativeai as genai
from config import settings
from utils.json_parser import extract_json_from_response

logger = logging.getLogger(__name__)

# Configure Gemini
genai.configure(api_key=settings.gemini_api_key)


def image_analysis_tool(image_base64: str, analysis_type: str = "general") -> Dict[str, Any]:
    """
    Analyze an image using Gemini Vision to extract information.
    
    This tool can:
    - Detect room type, materials, and features
    - Extract dimensions using reference objects
    - Identify design styles and colors
    - Detect structural elements
    
    Args:
        image_base64: Base64-encoded image string
        analysis_type: Type of analysis - "general", "dimensions", "materials", "style"
    
    Returns:
        Dictionary containing analysis results with detected features
    """
    try:
        logger.info(f"🔍 Image Analysis Tool: {analysis_type}")
        
        # Decode image
        image_data = base64.b64decode(image_base64)
        image = Image.open(BytesIO(image_data))
        
        # Create analysis prompt based on type
        prompts = {
            "general": """Analyze this image and provide:
1. Room type (kitchen, bathroom, living room, etc.)
2. Main materials visible (wood, tile, paint, etc.)
3. Key features and elements
4. Overall condition
5. Design style (modern, traditional, rustic, etc.)

Return as JSON: {"room_type": "", "materials": [], "features": [], "condition": "", "style": ""}""",
            
            "dimensions": """Analyze this image to extract dimensions:
1. Identify reference objects (doors=80", outlets=4.25", tiles, etc.)
2. Estimate room dimensions (length, width, height)
3. Calculate areas
4. Provide confidence score

Return as JSON: {"dimensions": {"length_m": 0, "width_m": 0, "height_m": 0}, "confidence": 0.0, "reference_objects": []}""",
            
            "materials": """Identify all materials in this image:
1. Flooring material
2. Wall material
3. Ceiling material
4. Fixtures and fittings
5. Estimated quantities

Return as JSON: {"materials": [{"name": "", "location": "", "estimated_area_sqm": 0}]}""",
            
            "style": """Analyze the design style:
1. Overall style (modern, traditional, industrial, etc.)
2. Color palette
3. Design elements
4. Era/period

Return as JSON: {"style": "", "colors": [], "elements": [], "era": ""}"""
        }
        
        prompt = prompts.get(analysis_type, prompts["general"])
        
        # Use Gemini 2.5 Flash for vision
        model = genai.GenerativeModel('gemini-2.5-flash')
        response = model.generate_content([prompt, image])

        # Parse JSON response using shared utility
        result = extract_json_from_response(response.text, fallback_schema={})

        logger.info(f"✅ Image analysis complete: {analysis_type}")
        return {"status": "success", "analysis": result}
        
    except Exception as e:
        logger.error(f"❌ Image analysis failed: {str(e)}")
        return {"status": "error", "error_message": str(e)}


def damage_assessment_tool(image_base64: str) -> Dict[str, Any]:
    """
    Assess damage in an image - UNIFIED detection and analysis.
    
    This tool combines damage detection and expert analysis:
    - Detects all types of damage (water, structural, electrical, etc.)
    - Assesses severity (1-10 scale)
    - Identifies safety concerns
    - Provides DIY feasibility assessment
    - Estimates repair costs
    - Recommends immediate actions
    
    Args:
        image_base64: Base64-encoded image string
    
    Returns:
        Dictionary with damage detections, analysis, and recommendations
    """
    try:
        logger.info("🔍 Damage Assessment Tool: Starting unified assessment")
        
        # Decode image
        image_data = base64.b64decode(image_base64)
        image = Image.open(BytesIO(image_data))
        
        # Unified damage assessment prompt
        prompt = """You are an expert home inspector. Analyze this image for ANY damage or issues.

DETECT AND ANALYZE:
1. All visible damage (water, cracks, mold, electrical, structural, etc.)
2. Severity of each issue (1-10 scale)
3. Safety concerns and urgency
4. DIY feasibility vs professional required
5. Estimated repair costs (CAD, Vancouver area)
6. Immediate actions needed

Return ONLY valid JSON:
{
  "detections": [
    {
      "damage_type": "water_damage|crack|mold|electrical|structural|etc",
      "location": "descriptive location",
      "severity_score": 7,
      "confidence": 0.95,
      "description": "detailed description"
    }
  ],
  "overall_severity": "minor|moderate|severe|critical",
  "safety_concerns": ["concern1", "concern2"],
  "diy_feasible": true,
  "professional_required": false,
  "estimated_cost_cad": {"min": 500, "max": 1500},
  "immediate_actions": ["action1", "action2"],
  "urgency_score": 7,
  "recommended_timeline": "immediate|within_week|within_month|routine"
}"""
        
        # Use Gemini 2.5 Flash
        model = genai.GenerativeModel('gemini-2.5-flash')
        response = model.generate_content([prompt, image])

        # Parse JSON using shared utility
        result = extract_json_from_response(response.text, fallback_schema={
            "detections": [],
            "overall_severity": "unknown",
            "safety_concerns": [],
            "diy_feasible": False,
            "professional_required": True
        })

        logger.info(f"✅ Damage assessment complete: {len(result.get('detections', []))} issues found")
        return {"status": "success", **result}
        
    except Exception as e:
        logger.error(f"❌ Damage assessment failed: {str(e)}")
        return {"status": "error", "error_message": str(e)}


def cost_estimation_tool(
    project_description: str,
    materials: List[Dict[str, Any]],
    location: str = "Vancouver, BC"
) -> Dict[str, Any]:
    """
    Estimate costs for a home improvement project.

    Provides detailed cost breakdown including:
    - Material costs with supplier links
    - Tool costs (purchase vs rental)
    - Labor costs (if hiring professionals)
    - Total project cost
    - DIY vs Professional comparison

    Args:
        project_description: Description of the project
        materials: List of materials needed
        location: Location for pricing (default: Vancouver, BC)

    Returns:
        Dictionary with detailed cost breakdown
    """
    try:
        logger.info(f"💰 Cost Estimation Tool: {project_description}")

        # Use Gemini with Google Search grounding for real pricing
        model = genai.GenerativeModel(
            'gemini-2.5-flash',
            tools='google_search_retrieval'
        )

        materials_str = "\n".join([f"- {m.get('name', m.get('material', 'Unknown'))}: {m.get('quantity', 'TBD')}" for m in materials])

        prompt = f"""Estimate costs for this home improvement project in {location}:

PROJECT: {project_description}

MATERIALS NEEDED:
{materials_str}

Provide detailed cost breakdown with REAL current prices from Home Depot, Lowe's, or local Vancouver suppliers.

Return as JSON:
{{
  "materials": [
    {{
      "name": "material name",
      "quantity": "amount",
      "unit_price_cad": 50.00,
      "total_price_cad": 200.00,
      "supplier": "Home Depot",
      "product_link": "url"
    }}
  ],
  "tools": [
    {{
      "name": "tool name",
      "purchase_price_cad": 150.00,
      "rental_price_cad": 25.00,
      "rental_period": "per day",
      "recommendation": "rent|buy"
    }}
  ],
  "labor_cost_cad": {{
    "professional_min": 500,
    "professional_max": 1500,
    "estimated_hours": 8
  }},
  "total_diy_cost_cad": 800,
  "total_professional_cost_cad": 2300,
  "savings_cad": 1500,
  "confidence": 0.85
}}"""

        response = model.generate_content(prompt)

        # Parse JSON using shared utility
        result = extract_json_from_response(response.text, fallback_schema={
            "materials": [],
            "labor_hours": 0,
            "total_diy_cost_cad": 0,
            "total_professional_cost_cad": 0,
            "savings_cad": 0,
            "confidence": 0.0
        })

        logger.info(f"✅ Cost estimation complete: ${result.get('total_diy_cost_cad', 0)} CAD")
        return {"status": "success", **result}

    except Exception as e:
        logger.error(f"❌ Cost estimation failed: {str(e)}")
        return {"status": "error", "error_message": str(e)}


def product_search_tool(query: str, category: str = "general") -> Dict[str, Any]:
    """
    Search for products and materials with real links and pricing.

    Searches major retailers for:
    - Building materials
    - Tools and equipment
    - Fixtures and fittings
    - Paint and finishes

    Args:
        query: Search query (e.g., "oak hardwood flooring")
        category: Product category for better results

    Returns:
        Dictionary with product listings, prices, and links
    """
    try:
        logger.info(f"🛒 Product Search Tool: {query}")

        # Use Gemini with Google Search
        model = genai.GenerativeModel(
            'gemini-2.5-flash',
            tools='google_search_retrieval'
        )

        prompt = f"""Search for "{query}" in category "{category}" from Vancouver/BC suppliers.

Find REAL products from:
- Home Depot Canada
- Lowe's Canada
- RONA
- Local Vancouver suppliers

Return as JSON:
{{
  "products": [
    {{
      "name": "product name",
      "brand": "brand",
      "price_cad": 50.00,
      "unit": "per sqft|each|box",
      "supplier": "Home Depot",
      "product_url": "real url",
      "in_stock": true,
      "rating": 4.5,
      "reviews": 120
    }}
  ]
}}"""

        response = model.generate_content(prompt)

        # Parse JSON using shared utility
        result = extract_json_from_response(response.text, fallback_schema={"products": []})

        logger.info(f"✅ Product search complete: {len(result.get('products', []))} products found")
        return {"status": "success", **result}

    except Exception as e:
        logger.error(f"❌ Product search failed: {str(e)}")
        return {"status": "error", "error_message": str(e)}


def youtube_search_tool(query: str, project_type: str = "general") -> Dict[str, Any]:
    """
    Search for relevant YouTube tutorial videos.

    Finds high-quality DIY tutorial videos for:
    - Step-by-step instructions
    - Tool usage demonstrations
    - Safety tips
    - Professional techniques

    Args:
        query: Search query (e.g., "how to install hardwood flooring")
        project_type: Type of project for better results

    Returns:
        Dictionary with video listings including titles, channels, and links
    """
    try:
        logger.info(f"🎬 YouTube Search Tool: {query}")

        # Use existing YouTube service
        from services.youtube_service import youtube_service

        # Search for videos
        videos = youtube_service.search_tutorial_videos(
            transformation_prompt=query,
            materials=[project_type],
            max_results=5
        )

        logger.info(f"✅ YouTube search complete: {len(videos)} videos found")
        return {"status": "success", "videos": videos}

    except Exception as e:
        logger.error(f"❌ YouTube search failed: {str(e)}")
        return {"status": "error", "error_message": str(e)}

