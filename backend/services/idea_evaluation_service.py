"""
Idea Evaluation Service - Multi-alternative decision analysis

Generates multiple project concepts and evaluates them using weighted
decision matrices based on user segment priorities.
"""

import logging
import asyncio
from typing import Dict, Any, Optional, List, Tuple
from adk_config import get_gemini_client
from config import settings
from utils.json_parser import extract_json_from_response
from prompts import idea_generation

logger = logging.getLogger(__name__)


class IdeaEvaluationService:
    """Service for generating and evaluating multiple project concepts."""

    def __init__(self):
        self.gemini_client = get_gemini_client()
        logger.info("✅ Idea Evaluation Service initialized")

    async def generate_and_evaluate_concepts(
        self,
        space_description: str,
        user_segment: str = "HOMEOWNER",
        num_concepts: int = 3,
        image_analysis: Optional[str] = None,
        budget_constraint: Optional[float] = None
    ) -> Dict[str, Any]:
        """
        Generate multiple project concepts and evaluate using decision matrix.

        Args:
            space_description: Description of space/problem
            user_segment: DIY_ENTHUSIAST | HOMEOWNER | CONTRACTOR
            num_concepts: Number of concepts to generate (3-5)
            image_analysis: Optional image analysis results
            budget_constraint: Optional budget limit

        Returns:
            Dict with concepts, scores, and recommendation
        """
        try:
            logger.info(f"🎯 Generating {num_concepts} concepts for {user_segment}")

            # Step 1: Generate concepts
            concepts = await self._generate_concepts(
                space_description, user_segment, num_concepts, image_analysis
            )

            if not concepts:
                logger.warning("No concepts generated")
                return self._get_fallback_response("Failed to generate concepts")

            # Step 2: Score each concept
            scored_concepts = await self._score_concepts(concepts)

            # Step 3: Calculate weighted scores
            weights = idea_generation.get_segment_weights(user_segment)
            evaluated_concepts = self._apply_weighted_scoring(scored_concepts, weights)

            # Step 4: Apply budget filter if provided
            if budget_constraint:
                evaluated_concepts = self._filter_by_budget(evaluated_concepts, budget_constraint)

            # Step 5: Rank and recommend
            ranked_concepts = self._rank_concepts(evaluated_concepts, user_segment)

            # Step 6: Generate recommendation
            recommendation = self._generate_recommendation(
                ranked_concepts, user_segment, budget_constraint
            )

            logger.info(f"✅ Recommended: {recommendation['recommended_concept']}")

            return {
                "user_segment": user_segment,
                "evaluation_criteria_weights": weights,
                "project_concepts": ranked_concepts,
                "recommended_concept": recommendation["recommended_concept"],
                "recommendation_justification": recommendation["justification"],
                "tiebreaker_logic": recommendation.get("tiebreaker_used"),
                "budget_notes": recommendation.get("budget_notes")
            }

        except Exception as e:
            logger.error(f"❌ Idea evaluation failed: {str(e)}", exc_info=True)
            return self._get_fallback_response(str(e))

    async def _generate_concepts(
        self,
        space_description: str,
        user_segment: str,
        num_concepts: int,
        image_analysis: Optional[str]
    ) -> List[Dict[str, Any]]:
        """Generate project concepts using AI."""
        
        prompt = idea_generation.get_concept_generation_prompt(
            space_description, user_segment, num_concepts, image_analysis
        )

        response = await asyncio.to_thread(
            self.gemini_client.models.generate_content,
            model=settings.gemini_model,
            contents=prompt,
            config={'temperature': 0.1, 'max_output_tokens': 32768}  # Increased to 32K to prevent JSON truncation
        )

        fallback = []
        concepts_data = extract_json_from_response(response.text, fallback)

        # Handle both array and object responses
        if isinstance(concepts_data, list):
            return concepts_data
        elif isinstance(concepts_data, dict) and 'concepts' in concepts_data:
            return concepts_data['concepts']
        else:
            logger.warning("Unexpected concept format, returning as single item")
            return [concepts_data] if concepts_data else []

    async def _score_concepts(self, concepts: List[Dict]) -> List[Dict]:
        """Score each concept on evaluation criteria."""
        scored_concepts = []

        for concept in concepts:
            try:
                # Generate scoring prompt
                concept_json = str(concept)
                prompt = idea_generation.get_scoring_prompt(concept_json)

                # Get scores from AI
                response = await asyncio.to_thread(
                    self.gemini_client.models.generate_content,
                    model=settings.gemini_model,
                    contents=prompt,
                    config={'temperature': 0.1, 'max_output_tokens': 32768}  # Increased to 32K to prevent JSON truncation
                )

                scores = extract_json_from_response(response.text, {})

                # Get pros/cons analysis
                pros_cons = await self._get_pros_cons(concept_json, str(scores))

                # Merge into concept
                concept["criteria_scores"] = scores
                concept["pros"] = pros_cons.get("pros", [])
                concept["cons"] = pros_cons.get("cons", [])
                concept["recommended_for"] = pros_cons.get("recommended_for", "")

                scored_concepts.append(concept)

            except Exception as e:
                logger.warning(f"Failed to score concept {concept.get('concept_id')}: {e}")
                # Add default scores
                concept["criteria_scores"] = self._get_default_scores()
                scored_concepts.append(concept)

        return scored_concepts

    async def _get_pros_cons(self, concept_json: str, scores_json: str) -> Dict:
        """Get pros/cons analysis for a concept."""
        try:
            prompt = idea_generation.get_pros_cons_prompt(concept_json, scores_json)

            response = await asyncio.to_thread(
                self.gemini_client.models.generate_content,
                model=settings.gemini_model,
                contents=prompt,
                config={'temperature': 0.1, 'max_output_tokens': 32768}  # Increased to 32K to prevent JSON truncation
            )

            return extract_json_from_response(response.text, {
                "pros": ["Evaluated concept"],
                "cons": ["Analysis pending"],
                "recommended_for": "General use"
            })

        except Exception as e:
            logger.warning(f"Pros/cons analysis failed: {e}")
            return {
                "pros": ["Concept generated"],
                "cons": ["Detailed analysis unavailable"],
                "recommended_for": "Review carefully"
            }

    def _apply_weighted_scoring(
        self, concepts: List[Dict], weights: Dict[str, int]
    ) -> List[Dict]:
        """Calculate weighted total scores for concepts."""
        
        for concept in concepts:
            scores = concept.get("criteria_scores", {})
            weighted_total = 0
            
            for criterion, weight in weights.items():
                score = scores.get(criterion, 3)  # Default to middle score
                weighted_total += score * weight
            
            concept["weighted_total_score"] = weighted_total

        return concepts

    def _rank_concepts(self, concepts: List[Dict], user_segment: str) -> List[Dict]:
        """Rank concepts by weighted score (descending)."""
        return sorted(
            concepts,
            key=lambda x: x.get("weighted_total_score", 0),
            reverse=True
        )

    def _generate_recommendation(
        self,
        ranked_concepts: List[Dict],
        user_segment: str,
        budget_constraint: Optional[float]
    ) -> Dict[str, Any]:
        """Generate recommendation with justification."""
        
        if not ranked_concepts:
            return {
                "recommended_concept": None,
                "justification": "No viable concepts generated"
            }

        top_concept = ranked_concepts[0]
        recommended_id = top_concept.get("concept_id", "A")

        # Check for ties (within 10 points)
        tiebreaker_used = None
        if len(ranked_concepts) > 1:
            top_score = top_concept.get("weighted_total_score", 0)
            second_score = ranked_concepts[1].get("weighted_total_score", 0)
            
            if abs(top_score - second_score) <= 10:
                # Apply tiebreaker
                if user_segment == "DIY_ENTHUSIAST":
                    # Prioritize achievability
                    tiebreaker_used = "Achievability (DIY priority)"
                    top_concept = max(
                        ranked_concepts[:2],
                        key=lambda x: x.get("criteria_scores", {}).get("achievability", 0)
                    )
                elif user_segment == "HOMEOWNER":
                    # Prioritize ROI
                    tiebreaker_used = "ROI (Homeowner priority)"
                    top_concept = max(
                        ranked_concepts[:2],
                        key=lambda x: x.get("criteria_scores", {}).get("roi", 0)
                    )
                else:  # CONTRACTOR
                    # Prioritize longevity + ROI
                    tiebreaker_used = "ROI + Longevity (Contractor priority)"
                    top_concept = max(
                        ranked_concepts[:2],
                        key=lambda x: (
                            x.get("criteria_scores", {}).get("roi", 0) +
                            x.get("criteria_scores", {}).get("longevity", 0)
                        )
                    )
                
                recommended_id = top_concept.get("concept_id", "A")

        # Build justification
        justification = self._build_justification(top_concept, user_segment)

        result = {
            "recommended_concept": recommended_id,
            "justification": justification
        }

        if tiebreaker_used:
            result["tiebreaker_used"] = tiebreaker_used

        if budget_constraint:
            result["budget_notes"] = self._get_budget_notes(
                ranked_concepts, budget_constraint
            )

        return result

    def _build_justification(self, concept: Dict, user_segment: str) -> str:
        """Build recommendation justification text."""
        
        name = concept.get("concept_name", "Selected concept")
        scores = concept.get("criteria_scores", {})
        
        # Identify strengths based on segment priorities
        segment_data = idea_generation.USER_SEGMENTS.get(
            user_segment, idea_generation.USER_SEGMENTS["HOMEOWNER"]
        )
        weights = segment_data["weights"]
        
        # Find top 2 scoring criteria
        score_pairs = [(criterion, scores.get(criterion, 0)) for criterion in weights.keys()]
        top_criteria = sorted(score_pairs, key=lambda x: x[1], reverse=True)[:2]
        
        strengths = []
        for criterion, score in top_criteria:
            if score >= 4:
                criterion_name = idea_generation.EVALUATION_CRITERIA[criterion]["name"]
                strengths.append(criterion_name.lower())
        
        if strengths:
            strength_text = " and ".join(strengths)
            return f"{name} offers the best balance of {strength_text} for a {segment_data['name'].lower()}, making it the most suitable choice based on your priorities."
        else:
            return f"{name} provides the best overall value based on your segment priorities."

    def _filter_by_budget(
        self, concepts: List[Dict], budget_limit: float
    ) -> List[Dict]:
        """Filter concepts that exceed budget."""
        filtered = []
        
        for concept in concepts:
            # Parse cost range
            cost_range = concept.get("estimated_cost_range", "$0-0")
            try:
                # Extract high end of range
                high_cost = self._parse_cost_high(cost_range)
                
                if high_cost <= budget_limit:
                    filtered.append(concept)
                else:
                    concept["budget_exceeded"] = True
                    filtered.append(concept)  # Keep but flag it
                    
            except:
                # Can't parse, keep it
                filtered.append(concept)
        
        return filtered

    def _parse_cost_high(self, cost_range: str) -> float:
        """Parse high end of cost range string."""
        # Remove $ and commas
        clean = cost_range.replace("$", "").replace(",", "")
        
        # Split on dash or hyphen
        parts = clean.split("-")
        if len(parts) >= 2:
            return float(parts[1])
        else:
            return float(parts[0])

    def _get_budget_notes(
        self, concepts: List[Dict], budget_limit: float
    ) -> str:
        """Generate budget-related notes."""
        within_budget = [c for c in concepts if not c.get("budget_exceeded")]
        over_budget = [c for c in concepts if c.get("budget_exceeded")]
        
        if not within_budget:
            return f"All concepts exceed budget of ${budget_limit:,.0f}. Consider phased approach or increasing budget."
        
        if over_budget:
            return f"{len(within_budget)} concept(s) within budget of ${budget_limit:,.0f}. {len(over_budget)} concept(s) require higher budget."
        
        return f"All concepts within budget of ${budget_limit:,.0f}."

    def _get_default_scores(self) -> Dict[str, int]:
        """Get default middle scores."""
        return {
            "cost": 3,
            "roi": 3,
            "achievability": 3,
            "disruption": 3,
            "permit_complexity": 3,
            "longevity": 3,
            "aesthetic_impact": 3
        }

    def _get_fallback_response(self, error_msg: str) -> Dict[str, Any]:
        """Get fallback response on error."""
        return {
            "user_segment": "HOMEOWNER",
            "evaluation_criteria_weights": idea_generation.get_segment_weights("HOMEOWNER"),
            "project_concepts": [],
            "recommended_concept": None,
            "recommendation_justification": f"Unable to generate concepts: {error_msg}",
            "error": error_msg
        }

    def detect_user_segment(self, query_text: str) -> str:
        """
        Detect user segment from query language.
        
        Args:
            query_text: User's original query/request
            
        Returns:
            User segment: DIY_ENTHUSIAST | HOMEOWNER | CONTRACTOR
        """
        query_lower = query_text.lower()
        
        # DIY indicators
        diy_keywords = ["diy", "myself", "i can", "weekend project", "quick fix", 
                        "budget", "cheap", "learn", "tutorial"]
        
        # Contractor indicators
        contractor_keywords = ["client", "customer", "profit", "efficiency", 
                              "crew", "subcontractor", "bid", "estimate"]
        
        # Homeowner indicators (default)
        homeowner_keywords = ["resale", "home value", "long-term", "investment",
                             "warranty", "professional quality"]
        
        # Score each segment
        diy_score = sum(1 for kw in diy_keywords if kw in query_lower)
        contractor_score = sum(1 for kw in contractor_keywords if kw in query_lower)
        homeowner_score = sum(1 for kw in homeowner_keywords if kw in query_lower)
        
        if contractor_score > diy_score and contractor_score > homeowner_score:
            return "CONTRACTOR"
        elif diy_score > homeowner_score:
            return "DIY_ENTHUSIAST"
        else:
            return "HOMEOWNER"  # Default

    def get_stage_gates_for_concept(self, concept: Dict) -> List[Dict]:
        """
        Get customized stage-gate framework for selected concept.
        
        Args:
            concept: Selected project concept
            
        Returns:
            List of stage gates with tasks and criteria
        """
        gates_template = idea_generation.get_stage_gates()
        
        # Customize based on concept complexity and permit requirements
        gates = []
        complexity = concept.get("complexity_level", "L2")
        permit_required = concept.get("permit_required", False)
        
        for gate_key, gate_data in gates_template.items():
            gate = gate_data.copy()
            
            # Adjust durations based on complexity
            if "L4" in complexity or "L5" in complexity:
                # Increase durations for complex projects
                gate["typical_duration"] = self._scale_duration(
                    gate["typical_duration"], 1.5
                )
            
            # Skip permit gates if not needed
            if gate_key == "PROCUREMENT" and not permit_required:
                gate["tasks"] = [t for t in gate["tasks"] if "permit" not in t.lower()]
            
            gates.append(gate)
        
        return gates

    def _scale_duration(self, duration_str: str, multiplier: float) -> str:
        """Scale duration string by multiplier."""
        # Simple implementation - you could make this more sophisticated
        try:
            # Extract number
            import re
            numbers = re.findall(r'\d+', duration_str)
            if numbers:
                original = int(numbers[0])
                scaled = int(original * multiplier)
                return duration_str.replace(str(original), str(scaled), 1)
        except:
            pass
        
        return duration_str


# Singleton instance
idea_evaluation_service = IdeaEvaluationService()
