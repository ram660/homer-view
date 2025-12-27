"""
Enhanced methods for Design Ideas Service with Tier 1 + 2 Quality

Provides:
- Enhanced comparison with PromptLibrary templates
- Score validation and consistency checks
- Recommendation quality validation
"""

import logging
from typing import Dict, Any, List, Optional

logger = logging.getLogger(__name__)


async def compare_options_enhanced(
    self,
    options: List[Dict[str, Any]],
    comparison_type: str = "design",
    user_preferences: Optional[Dict[str, Any]] = None
) -> Dict[str, Any]:
    """
    Enhanced option comparison with Tier 1 + 2 quality.
    
    Tier 1: Uses PromptLibrary comparison_criteria() template
    Tier 2: Validates scores, recommendations, and decision matrix
    
    Args:
        options: List of options to compare
        comparison_type: Type of comparison (design/material/method/tool/product)
        user_preferences: Optional user preferences
        
    Returns:
        Comparison results with validated scores and recommendation
    """
    from services.prompt_library import prompt_library
    
    logger.info(f"🔍 Comparing {len(options)} options (ENHANCED, type={comparison_type})...")
    
    # TIER 1: Use enhanced prompt from PromptLibrary
    enhanced_prompt = prompt_library.comparison_criteria(
        options=options,
        comparison_type=comparison_type,
        user_preferences=user_preferences or {}
    )
    
    # Make grounded search with validation
    result = await self._grounded_search(
        prompt=enhanced_prompt,
        step_name=f"{comparison_type.title()} Comparison",
        min_sources=1  # At least 1 source for comparisons
    )
    
    # TIER 2: Validate response quality
    if not _validate_comparison_quality(result, options, comparison_type):
        logger.warning("⚠️ Initial comparison quality low, retrying...")
        
        # Retry with more specific guidance
        retry_prompt = enhanced_prompt + f"\n\nIMPORTANT: Previous attempt failed validation. Ensure ALL {len(options)} options have complete scores (1-10) for all criteria, include reasoning, and provide clear top pick recommendation."
        
        result = await self._grounded_search(
            prompt=retry_prompt,
            step_name=f"{comparison_type.title()} Comparison (Retry)",
            min_sources=1
        )
        
        # If still bad, return simplified comparison
        if not _validate_comparison_quality(result, options, comparison_type):
            logger.error("❌ Comparison failed validation twice")
            return _create_fallback_comparison(options, comparison_type)
    
    logger.info("✅ Comparison quality validated")
    result["validation_quality"] = "high"
    return result


def _validate_comparison_quality(
    result: Dict[str, Any],
    options: List[Dict[str, Any]],
    comparison_type: str
) -> bool:
    """
    Validate comparison response quality (TIER 2).
    
    Checks:
    1. All options have scores
    2. Scores are in valid range (1-10)
    3. Has recommendation with reasoning
    4. Decision matrix populated
    
    Returns:
        True if quality is acceptable, False otherwise
    """
    if not isinstance(result, dict):
        logger.warning("⚠️ Result is not a dictionary")
        return False
    
    # Check for scored options
    scored_options = result.get("scored_options", [])
    if len(scored_options) != len(options):
        logger.warning(f"⚠️ Option count mismatch: expected {len(options)}, got {len(scored_options)}")
        return False
    
    # Check each option has valid scores
    for option in scored_options:
        scores = option.get("scores", {})
        if not scores:
            logger.warning(f"⚠️ Option {option.get('name', 'unknown')} has no scores")
            return False
        
        # Check all scores are in valid range
        for criterion, score in scores.items():
            if not isinstance(score, (int, float)) or not (1 <= score <= 10):
                logger.warning(f"⚠️ Invalid score for {criterion}: {score}")
                return False
    
    # Check for recommendation
    recommendation = result.get("recommendation", {})
    if not recommendation.get("top_pick"):
        logger.warning("⚠️ No top pick recommendation")
        return False
    
    if not recommendation.get("reasoning"):
        logger.warning("⚠️ No reasoning provided for recommendation")
        return False
    
    # Check for decision matrix
    decision_matrix = result.get("decision_matrix", {})
    if not decision_matrix:
        logger.warning("⚠️ No decision matrix provided")
        # Don't fail on this, just warn
    
    logger.info(f"✓ Comparison validated: {len(scored_options)} options, all scores valid")
    return True


def _create_fallback_comparison(
    options: List[Dict[str, Any]],
    comparison_type: str
) -> Dict[str, Any]:
    """Create safe fallback comparison when validation fails."""
    return {
        "scored_options": [
            {
                "name": opt.get("name", f"Option {i+1}"),
                "scores": {"overall": 5},
                "total_score": 5,
                "reasoning": "Unable to fully analyze. Please review details manually."
            }
            for i, opt in enumerate(options)
        ],
        "recommendation": {
            "top_pick": options[0].get("name", "Option 1"),
            "reasoning": "Unable to provide detailed comparison. Recommend manual review of all options.",
            "confidence": "low"
        },
        "decision_matrix": {},
        "validation_quality": "low",
        "error": "Comparison quality validation failed"
    }
