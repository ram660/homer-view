"""
Space Filler Service - Intelligent space optimization with product recommendations

Analyzes empty or underutilized spaces using Deep Research taxonomy and 
provides actionable solutions with real product shopping lists.
"""

import logging
import asyncio
from typing import Dict, Any, Optional, List
from google import genai as genai_sdk
from google.genai import types
import google.generativeai as genai
from config import settings
from adk_config import get_gemini_client
from services.image_generation_service import image_generation_service
from services.canadian_product_search import canadian_product_search_service
from services.youtube_helper import add_youtube_videos
from utils.json_parser import extract_json_from_response
from prompts import space_fillers

logger = logging.getLogger(__name__)


class SpaceFillerService:
    """Intelligent space optimization with product recommendations."""

    def __init__(self):
        self.gemini_client = get_gemini_client()
        genai.configure(api_key=settings.gemini_api_key)
        self.model = genai.GenerativeModel('gemini-2.5-flash')
        logger.info("✅ Space Filler Service initialized")

    async def fill_space(
        self,
        space_description: str,
        image_bytes: Optional[bytes] = None,
        budget_max: Optional[float] = None,
        preferences: Optional[str] = None,
        urgency: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Analyze space and generate solutions with product recommendations.
        """
        try:
            logger.info(f"🏠 Analyzing space: {space_description[:100]}")
            
            # Step 1: Analyze the space with Taxonomy
            space_analysis = await self._analyze_space(
                space_description, image_bytes, budget_max, preferences
            )
            
            # Step 2: Generate solutions using Concept Matrix
            solutions = await self._generate_solutions(
                space_analysis, space_description, budget_max, preferences
            )
            
            # Step 3: Find products for each solution (BOM)
            solutions_with_products = await self._find_products_for_solutions(
                solutions, budget_max
            )
            
            # Step 4: Generate visual previews
            solutions_final = await self._generate_visual_previews(
                solutions_with_products, space_analysis, image_bytes
            )
            
            # Step 5: Create shopping summary
            shopping_summary = self._create_shopping_summary(solutions_final)
            
            result = {
                "space_analysis": space_analysis,
                "solutions": solutions_final,
                "shopping_summary": shopping_summary
            }
            
            # Add YouTube furniture arrangement/space filling tutorial videos
            try:
                space_type = space_analysis.get('taxonomy_category', 'room')
                query = f"{space_type} furniture arrangement layout ideas"
                logger.info(f"🎥 Adding tutorial videos for space filling")
                result = await add_youtube_videos(result, query, max_results=3)
            except Exception as e:
                logger.warning(f"Failed to add YouTube videos: {e}")
            
            return result
            
        except Exception as e:
            logger.error(f"❌ Space filling failed: {str(e)}", exc_info=True)
            raise

    async def _analyze_space(
        self,
        description: str,
        image_bytes: Optional[bytes],
        budget: Optional[float],
        preferences: Optional[str]
    ) -> Dict[str, Any]:
        """Analyze space using Deep Research taxonomy."""
        
        from PIL import Image
        from io import BytesIO
        
        base_prompt = space_fillers.get_taxonomy_prompt(description, budget)
        
        # Extend prompt to include dimension estimation and physical attributes
        prompt = f"""{base_prompt}

IMPORTANT: You must also estimate the physical dimensions of the space based on visual cues or standard sizes (e.g. door height=80", stair tread=10").
Add a "dimensions" key to the JSON response:
{{
  "taxonomy_category": "...",
  "subtype": "...",
  "user_segment": "...",
  "intent": "...",
  "dimensions": {{
    "width": "e.g. 4 ft",
    "depth": "e.g. 2 ft",
    "height": "e.g. 8 ft",
    "usable_area_sqft": 8.0
  }},
  "lighting": "bright|moderate|dim",
  "style_context": "modern|traditional|etc",
  "opportunity_score": 0-10
}}"""

        content_parts = [prompt]
        if image_bytes:
            image = Image.open(BytesIO(image_bytes))
            content_parts.insert(0, image)
        
        response = await asyncio.to_thread(
            self.model.generate_content,
            content_parts,
            generation_config=genai.types.GenerationConfig(
                temperature=0.3,
                max_output_tokens=32768  # Increased to 32K to prevent JSON truncation
            )
        )
        
        fallback = {
            "taxonomy_category": "General",
            "subtype": "Unspecified",
            "user_segment": "HOMEOWNER",
            "intent": "IDEATION",
            "dimensions": {"width": "unknown", "depth": "unknown"},
            "hazards": []
        }
        
        return extract_json_from_response(response.text, fallback)

    async def _generate_solutions(
        self,
        space_analysis: Dict[str, Any],
        description: str,
        budget: Optional[float],
        preferences: Optional[str]
    ) -> List[Dict[str, Any]]:
        """Generate solutions using Concept Matrix."""
        
        prompt = space_fillers.get_concept_generation_prompt(
            space_analysis, description, budget
        )
        
        if preferences:
            prompt += f"\n\nAdditional User Preferences: {preferences}"

        response = await asyncio.to_thread(
            self.gemini_client.models.generate_content,
            model=settings.gemini_model,
            contents=prompt,
            config={'temperature': 0.1, 'max_output_tokens': 32768}  # Increased to 32K to prevent JSON truncation
        )
        
        result = extract_json_from_response(response.text, {"concepts": [], "recommendation": "A"})
        concepts = result.get("concepts", [])
        rec_id_str = str(result.get("recommendation", "A")).strip()
        
        # Map concepts to Solution format
        solutions = []
        for idx, concept in enumerate(concepts):
            # Check if recommended (match ID or index)
            c_id = str(concept.get("concept_id", "")).strip()
            is_rec = (c_id == rec_id_str)
            
            # Default to first if recommendation mapping fails
            if idx == 0 and not any(str(c.get("concept_id", "")).strip() == rec_id_str for c in concepts):
                is_rec = True

            solutions.append({
                "solution_id": idx + 1,
                "title": concept.get("name"),
                "description": concept.get("description"),
                "estimated_cost": self._parse_cost(concept.get("estimated_cost")),
                "difficulty": concept.get("complexity", "L2"),
                "roi": concept.get("roi"),
                "achievability_score": concept.get("achievability_score"),
                "product_types_needed": concept.get("products_needed", []),
                "best_for": concept.get("best_for"),
                "pros": [str(concept.get("roi")) + " ROI", concept.get("best_for")],
                "is_recommended": is_rec
            })
            
        if not solutions:
            # Fallback
            solutions = [{
                "solution_id": 1,
                "title": "Standard Storage",
                "description": "Simple shelving solution",
                "estimated_cost": 200,
                "difficulty": "L1",
                "product_types_needed": ["shelf", "baskets"],
                "is_recommended": True
            }]
            
        return solutions[:5]

    async def _find_products_for_solutions(
        self,
        solutions: List[Dict[str, Any]],
        budget_max: Optional[float]
    ) -> List[Dict[str, Any]]:
        """Find actual products (BOM)."""
        
        for solution in solutions:
            # Only generate detailed BOM (Product Search) for the recommended solution
            # to meet response time target (<7s).
            if not solution.get("is_recommended", False):
                solution["products"] = []
                solution["total_items"] = 0
                continue

            product_types = solution.get("product_types_needed", [])
            est_cost = solution.get("estimated_cost", 500)
            
            # Simple budget allocation
            budget_per_item = (budget_max or est_cost) / max(len(product_types), 1)
            
            all_products = []
            
            # Limit to top 3 product types to save time/calls
            for p_type in product_types[:3]:
                try:
                    search_result = canadian_product_search_service.search_canadian_products(
                        item_name=p_type,
                        quantity=1,
                        unit="each"
                    )
                    
                    products = search_result.get("products", []) if isinstance(search_result, dict) else []
                    if products:
                        all_products.extend(products[:1]) # Top 1 match
                except Exception as e:
                    logger.warning(f"Product search error for {p_type}: {e}")
            
            solution["products"] = all_products
            solution["total_items"] = len(all_products)
            
            if all_products:
                solution["actual_cost"] = sum(p.get("price", 0) for p in all_products)
                
        return solutions

    async def _generate_visual_previews(
        self,
        solutions: List[Dict[str, Any]],
        space_analysis: Dict[str, Any],
        original_image: Optional[bytes]
    ) -> List[Dict[str, Any]]:
        """Generate visual previews."""
        
        # Limit to top 2 solutions
        for idx, solution in enumerate(solutions[:2]):
            if not original_image:
                continue
            
            try:
                prompt = f"""Transform this space: {solution['title']}
Description: {solution['description']}
Style: Photorealistic.
Keep layout, add these items."""

                result = await image_generation_service.generate_room_transformation(
                    input_image_bytes=original_image,
                    transformation_prompt=prompt,
                    resolution="1024x1024",
                    creativity=0.65
                )
                
                if result and result.get("generated_images"):
                    import base64
                    b64 = base64.b64encode(result["generated_images"][0]).decode('utf-8')
                    solution["visual_preview"] = f"data:image/png;base64,{b64}"
                    logger.info(f"✅ Preview generated for {solution['title']}")
            except Exception as e:
                logger.warning(f"Preview failed for {idx+1}: {e}")
                
        return solutions

    def _create_shopping_summary(self, solutions: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Create shopping summary."""
        # Find recommended id from the flag set during generation
        rec_id = next((s["solution_id"] for s in solutions if s.get("is_recommended")), 1)
        
        costs = [s.get("actual_cost") or s.get("estimated_cost", 0) for s in solutions]
        if not costs: costs = [0]
        
        return {
            "total_solutions": len(solutions),
            "price_range": {"low": min(costs), "high": max(costs)},
            "recommended_solution": rec_id
        }

    def _parse_cost(self, cost_str: Any) -> float:
        """Parse cost string to float."""
        try:
            if isinstance(cost_str, (int, float)):
                return float(cost_str)
            clean = str(cost_str).replace("$", "").replace(",", "").split("-")[0]
            return float(clean)
        except:
            return 500.0

# Global instance
space_filler_service = SpaceFillerService()
