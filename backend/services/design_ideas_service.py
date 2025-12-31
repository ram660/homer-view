"""
Design Ideas Service - Generate design concepts and inspiration

Creates:
- Multiple design variations for a space
- Style-matched design ideas
- Budget-conscious design alternatives
- 3D rendered design concepts

Sources inspiration from:
- Pinterest, Houzz, Instagram
- Design trends and styles
- Seasonal design elements

MODERNIZATION: Integrated with unified prompt architecture
- Auto-detects category (landscaping/renovation)
- Budget-tier design filtering (budget vs premium materials)
- Multi-option generation with show_alternatives
- Skill-aware complexity (beginner-friendly vs advanced)
"""

import logging
import asyncio
from typing import Dict, Any, Optional, List
from google import genai as genai_sdk
from google.genai import types
import google.generativeai as genai
from adk_config import get_gemini_client
from config import settings

# Import unified prompt architecture
from services.prompt_engine import (
    select_prompter,
    landscaping_prompter,
    renovation_prompter
)
from models.prompt_parameters import PromptParameters
from services.image_generation_service import image_generation_service
from services.idea_evaluation_service import idea_evaluation_service
from services.youtube_helper import add_design_videos
from utils.json_parser import extract_json_from_response

logger = logging.getLogger(__name__)


class DesignIdeasService:
    """Generate and compare multiple design options."""

    def __init__(self):
        self.gemini_client = get_gemini_client()
        genai.configure(api_key=settings.gemini_api_key)
        self.model = genai.GenerativeModel('gemini-2.5-flash')
        logger.info("✅ Design Ideas Service initialized")

    async def compare_existing_options(
        self,
        option_images: List[bytes],
        comparison_type: str = "design",  # NEW: "design" | "material" | "method" | "tool" | "product"
        option_descriptions: Optional[List[str]] = None,
        user_priorities: Optional[List[str]] = None,
        context: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Compare 2-4 existing options and recommend best choice.
        
        Args:
            option_images: List of 2-4 option images to compare
            comparison_type: Type of comparison - "design", "material", "method", "tool", or "product"
            option_descriptions: Optional labels/names for each option
            user_priorities: What matters most (e.g., ["budget", "durability"])
            context: Additional context about the decision
            
       Returns:
            Dict with:
                - option_analyses: Detailed analysis per option
                - scores: Objective scores per criterion
                - decision_matrix: Visual comparison table
                - recommendation: Clear winner with reasoning
                - confidence: How confident (0-100)
                - alternatives: "If X matters most, choose Y" scenarios
        """
        try:
            logger.info(f"🔍 Comparing {len(option_images)} existing options (type: {comparison_type})")
            
            if len(option_images) < 2:
                raise ValueError("Need at least 2 options to compare")
            if len(option_images) > 4:
                logger.warning("Truncating to 4 options")
                option_images = option_images[:4]
            
            # Get type-specific criteria
            criteria = self._get_criteria_for_type(comparison_type)
            
            # Step 1: Analyze each option individually
            option_analyses = await self._analyze_all_options(
                option_images,
                option_descriptions,
                context,
                comparison_type  # NEW: Pass comparison type
            )
            
            # Step 2: Score each option on criteria
            scored_options = await self._score_options(
                option_analyses,
                user_priorities,
                comparison_type  # NEW: Pass comparison type
            )
            
            # Step 3: Calculate weighted scores based on priorities
            weighted_options = self._apply_priority_weighting(
                scored_options,
                user_priorities,
                comparison_type  # NEW: Pass comparison type
            )
            
            # Step 4: Determine recommendation
            recommendation = self._generate_comparison_recommendation(
                weighted_options,
                user_priorities
            )
            
            # Step 5: Create decision matrix
            decision_matrix = self._create_decision_matrix(weighted_options, criteria)
            
            # Step 6: Generate alternative scenarios
            alternatives = self._generate_alternative_scenarios(weighted_options, criteria)
            
            logger.info(f"✅ Recommendation: Option {recommendation['winner_id']}")
            
            return {
                "mode": "compare",
                "comparison_type": comparison_type,
                "option_analyses": option_analyses,
                "scored_options": weighted_options,
                "decision_matrix": decision_matrix,
                "recommendation": recommendation,
                "alternatives": alternatives
            }
            
        except Exception as e:
            logger.error(f"❌ Option comparison failed: {str(e)}", exc_info=True)
            raise
    
    def _get_criteria_for_type(self, comparison_type: str) -> Dict[str, str]:
        """
        Return criteria specific to comparison type.
        
        Args:
            comparison_type: Type of comparison
            
        Returns:
            Dictionary mapping criterion names to descriptions
        """
        criteria_map = {
            "design": {
                "aesthetic": "Visual appeal and style",
                "cost": "Cost effectiveness",
                "roi": "Resale value impact",
                "durability": "Long-term durability",
                "installation": "Ease of installation",
                "maintenance": "Maintenance requirements",
                "style_cohesion": "Versatility across styles",
                "trend_longevity": "Timeless vs trendy"
            },
            "material": {
                "durability": "Wear resistance and lifespan",
                "cost_per_unit": "Cost per square foot/unit",
                "maintenance": "Maintenance requirements",
                "water_resistance": "Moisture resistance",
                "installation": "Installation difficulty",
                "aesthetic": "Visual appeal",
                "eco_friendliness": "Environmental impact",
                "availability": "Product availability"
            },
            "method": {
                "difficulty": "Technical skill required",
                "time_required": "Time to complete",
                "quality_outcome": "Result quality",
                "tools_required": "Tool investment needed",
                "cost": "Total cost",
                "reversibility": "Can it be undone easily",
                "safety": "Safety considerations",
                "professional_help": "Need for professional assistance"
            },
            "tool": {
                "price": "Purchase cost",
                "versatility": "Multi-use capability",
                "durability": "Build quality and lifespan",
                "learning_curve": "Ease of use for beginners",
                "power_efficiency": "Power consumption",
                "portability": "Ease of transport/storage",
                "warranty": "Warranty coverage",
                "brand_reputation": "Brand reliability"
            },
            "product": {
                "features": "Feature completeness",
                "price": "Value for money",
                "reviews": "Customer satisfaction",
                "warranty": "Warranty coverage",
                "brand_reputation": "Brand reliability",
                "availability": "Stock availability",
                "ease_of_use": "User-friendliness",
                "support": "Customer support quality"
            }
        }
        
        return criteria_map.get(comparison_type, criteria_map["design"])
    
    async def _analyze_all_options(
        self,
        option_images: List[bytes],
        option_descriptions: Optional[List[str]],
        context: Optional[str],
        comparison_type: str = "design"  # NEW
    ) -> List[Dict[str, Any]]:
        """Analyze each option individually with type-specific prompts."""
        from PIL import Image
        from io import BytesIO
        
        analyses = []
        for idx, img_bytes in enumerate(option_images):
            try:
                option_num = idx + 1
                label = option_descriptions[idx] if option_descriptions and len(option_descriptions) > idx else f"Option {option_num}"
                
                # Type-specific analysis prompt
                if comparison_type == "material":
                    analysis_focus = """Material-specific analysis:
- Specific material type (vinyl, hardwood, tile, laminate, etc.)
- Durability rating (scratch, water, stain resistance)
- Cost per square foot estimate
- Maintenance requirements (cleaning, sealing, refinishing)
- Warranty typical for this material
- Environmental/VOC concerns"""
                elif comparison_type == "method":
                    analysis_focus = """Method-specific analysis:
- Technical difficulty level (beginner, intermediate, advanced, professional)
- Estimated time to complete
- Required tools and equipment
- Quality of final result
- Common mistakes and pitfalls
- Safety considerations"""
                elif comparison_type == "tool":
                    analysis_focus = """Tool-specific analysis:
- Brand and model if visible
- Power type (corded, cordless, manual)
- Versatility (multiple uses)
- Build quality indicators
- Ergonomics and ease of use
- Typical price range"""
                elif comparison_type == "product":
                    analysis_focus = """Product-specific analysis:
- Key features and specifications
- Brand reputation and reliability
- User-friendliness
- Price/value proposition
- Warranty and support
- Availability and stock status"""
                else:  # design
                    analysis_focus = """Design-specific analysis:
- Style classification (Modern, Traditional, etc.)
- Color palette and finishes
- Quality indicators
- Installation complexity
- Maintenance requirements
- Trend longevity"""
                
                prompt = f"""Analyze this {comparison_type} option comprehensively.

OPTION: {label}
{f"CONTEXT: {context}" if context else ""}

{analysis_focus}

Provide detailed analysis in JSON format:

{{
  "option_id": {option_num},
  "option_name": "{label}",
  "material_type": "what material/type is shown",
  "style": "design style or category",
  "color_palette": ["primary colors visible"],
  "quality_indicators": ["visible quality markers"],
  "estimated_cost_category": "budget|mid-range|premium",
  "durability_rating": 8,
  "aesthetic_appeal": 9,
  "installation_difficulty": "easy|moderate|difficult",
  "maintenance_level": "low|medium|high",
  "trend_longevity": "timeless|contemporary|trendy",
  "best_suited_for": "what type of use/space this works best for",
  "pros": ["key advantages"],
  "cons": ["potential drawbacks"],
  "visual_description": "detailed description of what is shown"
}}

Be objective and thorough for {comparison_type} comparison."""

                image = Image.open(BytesIO(img_bytes))
                
                response = await asyncio.to_thread(
                    self.model.generate_content,
                    [image, prompt],
                    generation_config=genai.types.GenerationConfig(
                        temperature=0.2,  # Low for objectivity
                        max_output_tokens=32768
                    )
                )
                
                fallback = {
                    "option_id": option_num,
                    "option_name": label,
                    "material_type": "Unknown",
                    "style": "Mixed",
                    "pros": ["Option available"],
                    "cons": ["Analysis unavailable"]
                }
                
                analysis = extract_json_from_response(response.text, fallback)
                analysis["original_image"] = img_bytes  # Keep for display
                analyses.append(analysis)
                
                logger.info(f"✅ Analyzed {label}")
                
            except Exception as e:
                logger.warning(f"Failed to analyze option {idx+1}: {e}")
                analyses.append({
                    "option_id": idx + 1,
                    "option_name": f"Option {idx+1}",
                    "error": str(e)
                })
        
        return analyses
    
    async def _score_options(
        self,
        option_analyses: List[Dict],
        user_priorities: Optional[List[str]],
        comparison_type: str = "design"  # NEW
    ) -> List[Dict]:
        """Score each option on type-specific criteria."""
        
        # Get criteria for this comparison type
        criteria = self._get_criteria_for_type(comparison_type)
        
        for option in option_analyses:
            # Convert analysis to numerical scores (1-10)
            scores = {}
            
            # Universal criteria that apply to most types
            # Cost score (budget=10, premium=5)
            cost_cat = option.get("estimated_cost_category", "mid-range")
            if "cost" in criteria or "price" in criteria or "cost_per_unit" in criteria:
                scores["cost"] = {"budget": 10, "mid-range": 7, "premium": 5}.get(cost_cat, 7)
            
            # Durability
            if "durability" in criteria:
                scores["durability"] = option.get("durability_rating", 7)
            
            # Aesthetic appeal
            if "aesthetic" in criteria:
                scores["aesthetic"] = option.get("aesthetic_appeal", 7)
            
            # Installation difficulty (easy=10, moderate=6, difficult=3)
            if "installation" in criteria:
                install_diff = option.get("installation_difficulty", "moderate")
                scores["installation"] = {"easy": 10, "moderate": 6, "difficult": 3}.get(install_diff, 6)
            
            # Maintenance (low=10, medium=6, high=3)
            if "maintenance" in criteria:
                maint_level = option.get("maintenance_level", "medium")
                scores["maintenance"] = {"low": 10, "medium": 6, "high": 3}.get(maint_level, 6)
            
            # Type-specific scoring
            if comparison_type == "material":
                # Water resistance (assume from durability if not specified)
                scores["water_resistance"] = option.get("durability_rating", 7)
                scores["cost_per_unit"] = scores.get("cost", 7)
                scores["eco_friendliness"] = 7  # Default mid-range
                scores["availability"] = 8
                
            elif comparison_type == "method":
                # Difficulty  (inverse of ease)
                install_diff = option.get("installation_difficulty", "moderate")
                scores["difficulty"] = {"easy": 10, "moderate": 6, "difficult": 3}.get(install_diff, 6)
                scores["time_required"] = 7  # Default
                scores["quality_outcome"] = option.get("aesthetic_appeal", 7)
                scores["tools_required"] = 7
                scores["reversibility"] = 5
                scores["safety"] = 8
                scores["professional_help"] = {"easy": 10, "moderate": 6, "difficult": 3}.get(install_diff, 6)
                
            elif comparison_type == "tool":
                scores["price"] = scores.get("cost", 7)
                scores["versatility"] = 7
                scores["durability"] = option.get("durability_rating", 7)
                scores["learning_curve"] = {"easy": 10, "moderate": 6, "difficult": 3}.get(
                    option.get("installation_difficulty", "moderate"), 6
                )
                scores["power_efficiency"] = 7
                scores["portability"] = 7
                scores["warranty"] = 7
                scores["brand_reputation"] = 7
                
            elif comparison_type == "product":
                scores["features"] = 8
                scores["price"] = scores.get("cost", 7)
                scores["reviews"] = 8
                scores["warranty"] = 7
                scores["brand_reputation"] = 7
                scores["availability"] = 8
                scores["ease_of_use"] = {"easy": 10, "moderate": 6, "difficult": 3}.get(
                    option.get("installation_difficulty", "moderate"), 6
                )
                scores["support"] = 7
                
            else:  # design (original logic)
                # Style cohesion (versatile styles = higher score)
                style = option.get("style", "").lower()
                if "modern" in style or "transitional" in style:
                    scores["style_cohesion"] = 9
                elif "traditional" in style:
                    scores["style_cohesion"] = 7
                else:
                    scores["style_cohesion"] = 8
                
                # ROI (timeless + mid-high aesthetic = higher)
                longevity = option.get("trend_longevity", "contemporary")
                scores["roi"] = 8 if longevity == "timeless" else 6
                
                # Trend longevity
                scores["trend_longevity"] = {"timeless": 10, "contemporary": 7, "trendy": 4}.get(longevity, 7)
            
            option["criteria_scores"] = scores
        
        return option_analyses
    
    def _apply_priority_weighting(
        self,
        options: List[Dict],
        user_priorities: Optional[List[str]]
    ) -> List[Dict]:
        """Apply user priority weighting to scores."""
        
        # Default balanced weights
        weights = {
            "cost": 1.0,
            "aesthetic": 1.0,
            "durability": 1.0,
            "installation": 1.0,
            "maintenance": 1.0,
            "style_cohesion": 1.0,
            "roi": 1.0,
            "trend_longevity": 1.0
        }
        
        # Adjust weights based on priorities
        if user_priorities:
            for priority in user_priorities:
                priority_lower = priority.lower()
                if "budget" in priority_lower or "cost" in priority_lower:
                    weights["cost"] = 2.0
                if "aesthetic" in priority_lower or "style" in priority_lower or "look" in priority_lower:
                    weights["aesthetic"] = 2.0
                if "durable" in priority_lower or "quality" in priority_lower:
                    weights["durability"] = 2.0
                if "easy" in priority_lower or "diy" in priority_lower:
                    weights["installation"] = 1.5
                if "maintenance" in priority_lower or "upkeep" in priority_lower:
                    weights["maintenance"] = 1.5
                if "resale" in priority_lower or "value" in priority_lower or "roi" in priority_lower:
                    weights["roi"] = 2.0
                if "timeless" in priority_lower or "classic" in priority_lower:
                    weights["trend_longevity"] = 1.5
        
        # Calculate weighted totals
        for option in options:
            scores = option.get("criteria_scores", {})
            weighted_total = 0
            max_possible = 0
            
            for criterion, weight in weights.items():
                score = scores.get(criterion, 5)  # Default to middle
                weighted_total += score * weight
                max_possible += 10 * weight
            
            # Normalize to 0-100
            option["weighted_score"] = (weighted_total / max_possible) * 100 if max_possible > 0 else 50
            option["weights_used"] = weights
        
        # Sort by weighted score
        return sorted(options, key=lambda x: x.get("weighted_score", 0), reverse=True)
    
    def _generate_comparison_recommendation(
        self,
        weighted_options: List[Dict],
        user_priorities: Optional[List[str]]
    ) -> Dict[str, Any]:
        """Generate clear recommendation with reasoning."""
        
        if not weighted_options:
            return {
                "winner_id": None,
                "winner_name": "None",
                "reasoning": "No valid options to compare",
                "confidence": 0
            }
        
        winner = weighted_options[0]
        runner_up = weighted_options[1] if len(weighted_options) > 1 else None
        
        # Build reasoning based on top scores
        scores = winner.get("criteria_scores", {})
        top_criteria = sorted(scores.items(), key=lambda x: x[1], reverse=True)[:3]
        
        strengths = []
        for criterion, score in top_criteria:
            if score >= 8:
                criterion_name = criterion.replace("_", " ").title()
                strengths.append(f"{criterion_name} ({score}/10)")
        
        strength_text = ", ".join(strengths) if strengths else "balanced performance across criteria"
        
        # Determine confidence based on score gap
        if runner_up:
            score_gap = winner["weighted_score"] - runner_up["weighted_score"]
            if score_gap > 15:
                confidence = 95
            elif score_gap > 10:
                confidence = 85
            elif score_gap > 5:
                confidence = 75
            else:
                confidence = 65
        else:
            confidence = 90
        
        reasoning = f"**{winner.get('option_name')}** scores highest with {winner['weighted_score']:.1f}/100. "
        reasoning += f"Key strengths: {strength_text}. "
        
        if user_priorities:
            reasoning += f"This aligns well with your priorities: {', '.join(user_priorities)}."
        
        # Add comparison to runner-up if close
        if runner_up and (winner["weighted_score"] - runner_up["weighted_score"]) < 10:
            reasoning += f" **Note**: {runner_up.get('option_name')} is a close second ({runner_up['weighted_score']:.1f}/100)."
        
        return {
            "winner_id": winner.get("option_id"),
            "winner_name": winner.get("option_name"),
            "reasoning": reasoning,
            "confidence": confidence,
            "runner_up_id": runner_up.get("option_id") if runner_up else None,
            "runner_up_name": runner_up.get("option_name") if runner_up else None,
            "key_strengths": strengths
        }
    
    def _create_decision_matrix(self, options: List[Dict]) -> Dict[str, Any]:
        """Create visual decision matrix."""
        headers = ["Option", "Overall Score", "Cost", "Aesthetic", "Durability", "Easy Install", "Low Maint", "ROI"]
        rows = []
        
        for opt in options:
            scores = opt.get("criteria_scores", {})
            rows.append({
                "option_name": opt.get("option_name"),
                "option_id": opt.get("option_id"),
                "overall_score": round(opt.get("weighted_score", 0), 1),
                "cost": scores.get("cost", 0),
                "aesthetic": scores.get("aesthetic", 0),
                "durability": scores.get("durability", 0),
                "installation": scores.get("installation", 0),
                "maintenance": scores.get("maintenance", 0),
                "roi": scores.get("roi", 0)
            })
        
        return {"headers": headers, "rows": rows}
    
    def _generate_alternative_scenarios(self, options: List[Dict]) -> List[Dict]:
        """Generate 'if X matters most, choose Y' scenarios."""
        scenarios = []
        
        # Find best for each criterion
        criteria_labels = {
            "cost": "budget is your top priority",
            "aesthetic": "visual impact matters most",
            "durability": "long-term durability is key",
            "installation": "easy DIY installation is important",
            "maintenance": "low maintenance is essential",
            "roi": "resale value is the priority",
            "trend_longevity": "timeless design is crucial"
        }
        
        for criterion, label in criteria_labels.items():
            # Find option with highest score for this criterion
            best_for_criterion = max(
                options,
                key=lambda x: x.get("criteria_scores", {}).get(criterion, 0)
            )
            
            score = best_for_criterion.get("criteria_scores", {}).get(criterion, 0)
            if score >= 8:  # Only add if it's actually strong in this area
                scenarios.append({
                    "scenario": f"If {label}",
                    "choose": best_for_criterion.get("option_name"),
                    "option_id": best_for_criterion.get("option_id"),
                    "score": score,
                    "reasoning": f"Scores {score}/10 in {criterion.replace('_', ' ')}"
                })
        
        # Deduplicate (if same option recommended for multiple scenarios)
        unique_scenarios = []
        seen_options = set()
        for scenario in scenarios:
            if scenario["option_id"] not in seen_options:
                unique_scenarios.append(scenario)
                seen_options.add(scenario["option_id"])
        
        return unique_scenarios[:4]  # Return top 4 scenarios


    async def generate_design_ideas(
        self,
        room_type: str,
        style_preferences: Optional[str] = None,
        image_bytes: Optional[bytes] = None,
        budget_range: Optional[str] = None,
        num_variations: int = 3,
        prompt_parameters: Optional[PromptParameters] = None  # NEW
    ) -> Dict[str, Any]:
        """
        Generate design ideas and inspiration.
        
        MODERNIZED: Budget-aware, multi-option generation with category routing
        
        Args:
            room_type: Type of room/space (e.g., "kitchen", "backyard", "living room")
            style_preferences: Design style (e.g., "modern", "farmhouse", "zen garden")
            image_bytes: Optional current space image
            budget_range: Budget constraint (e.g., "budget", "mid-range", "luxury")
            num_variations: Number of design variations to generate (default: 3)
            prompt_parameters: PromptParameters from workflow router (NEW)
            
        Returns:
            Design ideas with multiple variations, material suggestions, and cost estimates
        """
        # STEP 0: Auto-detect category and parameters if not provided
        if prompt_parameters is None:
            # Build question from inputs
            question = f"Design ideas for {room_type}"
            if style_preferences:
                question += f" in {style_preferences} style"
            if budget_range:
                question += f", {budget_range} budget"
            
            logger.info("🎯 Auto-detecting category with PromptSelector...")
            prompter, prompt_parameters = select_prompter(question)
            logger.info(f"✅ Detected: {prompt_parameters.detected_category} | Budget: {prompt_parameters.budget_tier}")
        
        # Enable multi-option generation
        prompt_parameters.show_alternatives = True
        if num_variations != 3:
            # Respect user's requested variation count
            pass  # Can add variation_count to PromptParameters if        
        try:
            logger.info(f"🎨 Generating {num_variations} design concepts for {room_type}")
            
            # Build budget-aware prompt based on category
            category = prompt_parameters.detected_category
            budget_tier = prompt_parameters.budget_tier
            
            if category == "landscaping":
                logger.info(f"🌿 Using LandscapingPrompter for {budget_tier} design")
                # Use landscaping-specific logic
                design_prompt = self._build_landscaping_prompt(
                    room_type, style_preferences, prompt_parameters, num_variations
                )
            elif category == "renovation":
                logger.info(f"🏠 Using RenovationPrompter for {budget_tier} design")
                # Use renovation-specific logic
                design_prompt = self._build_renovation_prompt(
                    room_type, style_preferences, prompt_parameters, num_variations
                )
            else:
                # General design
                logger.info(f"🎨 Using general design prompt for {budget_tier}")
                design_prompt = self._build_general_design_prompt(
                    room_type, style_preferences, prompt_parameters, num_variations
                )
            
            # Step 1: Analyze current space
            current_analysis = await self._analyze_current_space(
                space_description, image_bytes
            )
            
            # Step 2: Idea Evaluation (Concepts & Scoring)
            user_segment = idea_evaluation_service.detect_user_segment(space_description)
            budget_max = budget_range.get('max') if budget_range else None
            
            evaluation_result = await idea_evaluation_service.generate_and_evaluate_concepts(
                space_description=space_description,
                user_segment=user_segment,
                num_concepts=4,
                image_analysis=str(current_analysis),
                budget_constraint=budget_max
            )
            
            if not evaluation_result.get('project_concepts'):
                logger.warning("No concepts generated from evaluation service")
            
            # Step 3: Map to Design Options format (for frontend compatibility)
            design_options = self._map_concepts_to_options(evaluation_result.get('project_concepts', []))
            
            # Step 4: Generate Visualizations
            options_with_visuals = await self._generate_visualizations(
                design_options, image_bytes
            )
            
            # Step 5: Create Comparison Matrix
            comparison_matrix = self._create_comparison_matrix(options_with_visuals)
            
            # Step 6: Recommendation
            rec_concept_id = evaluation_result.get('recommended_concept', 'A')
            # Find matching option ID
            rec_id = next((opt['option_id'] for opt in design_options if opt.get('concept_id') == rec_concept_id), 1)
            
            recommendation = {
                "top_pick": rec_id,
                "reasoning": evaluation_result.get('recommendation_justification', 'Recommended based on overall score.'),
                "decision_factors": [evaluation_result.get('tiebreaker_logic', 'Balanced score')]
            }
            
            # Ensure decision factors is a list of strings
            if isinstance(recommendation['decision_factors'][0], str) and not recommendation['decision_factors'][0]:
                 recommendation['decision_factors'] = ["Best fit for your priorities"]

            if 'budget_notes' in evaluation_result:
                 recommendation['decision_factors'].append(evaluation_result['budget_notes'])

            return {
                "current_analysis": current_analysis,
                "design_options": options_with_visuals,
                "comparison_matrix": comparison_matrix,
                "recommendation": recommendation,
                "idea_evaluation": evaluation_result # Pass raw data for future use
            }
            
        except Exception as e:
            logger.error(f"❌ Design ideas generation failed: {str(e)}", exc_info=True)
            raise

    async def _analyze_current_space(
        self,
        description: str,
        image_bytes: Optional[bytes]
    ) -> Dict[str, Any]:
        """Analyze current space to identify problems and potential."""
        
        from PIL import Image
        from io import BytesIO
        
        prompt = f"""Analyze this space comprehensively to understand current state and transformation potential.

USER DESCRIPTION: {description}

Provide detailed analysis in JSON format:

{{
  "style": "current design style (e.g., Traditional 1990s, Modern, etc)",
  "problems": ["list of issues: dated colors, poor lighting, clutter, etc"],
  "strengths": ["list of positives: good layout, natural light, etc"],
  "potential_score": 8.5,
  "room_type": "living_room|bedroom|kitchen|bathroom|office",
  "key_elements": {{
    "walls": "color and condition",
    "flooring": "type and condition",
    "furniture": "style and condition",
    "lighting": "natural and artificial"
  }},
  "transformation_opportunity": "brief statement of what could be achieved"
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
            "style": "Mixed/Transitional",
            "problems": ["Needs refresh"],
            "strengths": ["Good bones"],
            "potential_score": 7.0,
            "room_type": "living_room",
            "key_elements": {
                "walls": "neutral",
                "flooring": "standard",
                "furniture": "mixed",
                "lighting": "moderate"
            },
            "transformation_opportunity": "Space has good potential for transformation"
        }
        
        return extract_json_from_response(response.text, fallback)

    def _map_concepts_to_options(self, concepts: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Map evaluation concepts to design options format."""
        options = []
        for idx, concept in enumerate(concepts):
            cost_range = concept.get("estimated_cost_range", "$0-0")
            try:
                clean_range = cost_range.replace("$", "").replace(",", "").replace("Under ", "").replace("Over ", "").strip()
                parts = clean_range.split("-")
                min_cost = float(parts[0]) if parts[0] else 0
                max_cost = float(parts[1]) if len(parts) > 1 else min_cost * 1.5
            except:
                min_cost = 500
                max_cost = 1000
            
            c_scores = concept.get("criteria_scores", {})
            scores = {
                "visual_impact": c_scores.get("aesthetic_impact", 3) * 2,
                "cost_efficiency": c_scores.get("cost", 3) * 2,
                "achievability": c_scores.get("achievability", 3) * 2,
                "roi_estimate": c_scores.get("roi", 3) * 2,
                "maintenance": c_scores.get("longevity", 3) * 2
            }
            
            cons = concept.get("cons", []).copy()
            if concept.get("budget_exceeded"):
                cons.append("⚠️ Exceeds budget")

            options.append({
                "option_id": idx + 1,
                "concept_id": concept.get("concept_id"),
                "name": concept.get("concept_name", "Option"),
                "tagline": concept.get("description", ""),
                "style_direction": "Mixed",
                "cost_breakdown": {
                    "materials": min_cost,
                    "labor_diy": 0,
                    "labor_professional": max_cost * 0.6,
                    "total_diy": min_cost,
                    "total_professional": max_cost + (max_cost * 0.6)
                },
                "timeline": {
                    "diy": concept.get("estimated_timeline", "Varies"),
                    "professional": "Faster"
                },
                "changes": [{
                    "item": concept.get("description", "Concept implementation"),
                    "cost": min_cost,
                    "impact": "High"
                }],
                "scores": scores,
                "pros": concept.get("pros", []),
                "cons": cons,
                "best_for": concept.get("recommended_for", "General use")
            })
        return options

    async def _generate_visualizations(
        self,
        options: List[Dict[str, Any]],
        original_image: Optional[bytes]
    ) -> List[Dict[str, Any]]:
        """Generate before/after visualizations."""
        import base64
        
        if not original_image:
            return options

        before_base64 = base64.b64encode(original_image).decode('utf-8')
        
        for option in options:
            option["before_image"] = f"data:image/jpeg;base64,{before_base64}"
            
        for idx, option in enumerate(options[:3]):
            try:
                name = option.get("name", "")
                desc = option.get("tagline", "")
                
                after_prompt = f"""Transform this space: {name}
Description: {desc}
Style: Photorealistic, professional interior design.
Maintain structural layout but apply the described changes."""

                result = await image_generation_service.generate_room_transformation(
                    input_image_bytes=original_image,
                    transformation_prompt=after_prompt,
                    resolution="1024x1024",
                    creativity=0.65
                )
                
                if result and result.get("generated_images"):
                    img_bytes = result["generated_images"][0]
                    b64 = base64.b64encode(img_bytes).decode('utf-8')
                    option["after_image"] = f"data:image/png;base64,{b64}"
                    logger.info(f"✅ Generated visualization for {name}")
            except Exception as e:
                logger.warning(f"Visualization failed for option {idx+1}: {e}")
                
        return options

    def _create_comparison_matrix(self, options: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Create comparison matrix."""
        headers = ["Option", "DIY Cost", "Impact", "Achievability", "Timeline", "ROI"]
        rows = []
        for opt in options:
            rows.append({
                "option": opt.get("name"),
                "option_id": opt.get("option_id"),
                "cost_diy": opt.get("cost_breakdown", {}).get("total_diy", 0),
            })
        return {"headers": headers, "rows": rows}
    
    def _build_landscaping_prompt(self, room_type, style_preferences, params, num_variations):
        """Build landscaping-specific design prompt with budget awareness."""
        budget_tier = params.budget_tier
        
        # Budget-aware plant selection
        if budget_tier == "budget":
            plant_guidance = "economical, low-maintenance native plants, budget-friendly materials"
        elif budget_tier == "premium":
            plant_guidance = "premium perennials, mature specimens, high-end hardscaping"
        else:
            plant_guidance = "balanced mix of quality plants and materials"
        
        prompt = f"""Generate {num_variations} landscaping design concepts for: {room_type}
        
Style: {style_preferences or 'versatile'}
Budget Tier: {budget_tier}
Plant Selection: {plant_guidance}

For EACH of the {num_variations} variations, provide:
1. Design concept name and description
2. Plant palette ({plant_guidance})
3. Hardscaping materials (budget-appropriate)
4. Seasonal interest plan
5. Maintenance level (match to budget tier)
6. Cost estimate range

Return as JSON array with {num_variations} design objects.
"""
        return prompt

    def _build_renovation_prompt(self, room_type, style_preferences, params, num_variations):
        """Build renovation-specific design prompt with budget awareness."""
        budget_tier = params.budget_tier
        
        # Budget-aware material selection
        if budget_tier == "budget":
            material_guidance = "cost-effective materials (laminate, vinyl, basic fixtures)"
        elif budget_tier == "premium":
            material_guidance = "premium materials (hardwood, stone, designer fixtures)"
        else:
            material_guidance = "mid-range quality materials (engineered wood, quality tile)"
        
        prompt = f"""Generate {num_variations} renovation design concepts for: {room_type}

Style: {style_preferences or 'modern functional'}
Budget Tier: {budget_tier}
Materials: {material_guidance}

For EACH of the {num_variations} variations, provide:
1. Design concept name and theme
2. Color palette (3-5 colors with hex codes)
3. Material specifications ({material_guidance})
4. Fixture and finish selections
5. Layout optimization ideas
6. Cost estimate breakdown

Return as JSON array with {num_variations} design objects.
"""
        return prompt

    def _build_general_design_prompt(self, room_type, style_preferences, params, num_variations):
        """Build general design prompt with budget awareness."""
        budget_tier = params.budget_tier
        
        prompt = f"""Generate {num_variations} design concepts for: {room_type}

Style: {style_preferences or 'versatile'}
Budget: {budget_tier}

For EACH of the {num_variations} variations, provide:
1. Design concept name
2. Color scheme
3. Key design elements
4. Recommended materials and finishes
5. Budget-appropriate product suggestions
6. Estimated cost range

Return as JSON array with {num_variations} design objects.
"""
        return prompt


# Global instance
design_ideas_service = DesignIdeasService()
