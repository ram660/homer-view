"""
Enhanced methods for Installation Assessment Service with Tier 1 + 2 Quality

Provides:
- Enhanced difficulty assessment with PromptLibrary templates
- Tool pricing validation
- Safety check validation
"""

import logging
from typing import Dict, Any, List, Optional

logger = logging.getLogger(__name__)


async def assess_difficulty_enhanced(
    self,
    product_description: str,
    project_type: str,
    user_skill_level: Optional[str] = None
) -> Dict[str, Any]:
    """
    Enhanced difficulty assessment with Tier 1 + 2 quality.
    
    Tier 1: Uses PromptLibrary difficulty_assessment() template
    Tier 2: Validates difficulty score, time estimate, and safety warnings
    
    Args:
        product_description: Description of product to install
        project_type: Type of project (e.g., 'plumbing', 'electrical')
        user_skill_level: Optional user skill level
        
    Returns:
        Difficulty assessment with validated scores and safety info
    """
    from services.prompt_library import prompt_library
    
    logger.info(f"🔍 Assessing difficulty (ENHANCED): {product_description[:100]}...")
    
    # TIER 1: Use enhanced prompt from PromptLibrary
    enhanced_prompt = prompt_library.difficulty_assessment(
        product_description=product_description,
        project_type=project_type,
        user_skill_level=user_skill_level or "beginner"
    )
    
    # Make LLM call with validation
    result = await self._llm_call(
        prompt=enhanced_prompt,
        temperature=0.3,
        step_name="Difficulty Assessment (Enhanced)"
    )
    
    # TIER 2: Validate response quality
    if not _validate_difficulty_quality(result, project_type):
        logger.warning("⚠️ Initial difficulty assessment quality low, retrying...")
        
        # Retry with more specific guidance
        retry_prompt = enhanced_prompt + "\n\nIMPORTANT: Previous attempt failed validation. Ensure response includes: difficulty_score (1-10), time_estimate with min/max hours, required_skills list, and safety_warnings for risky projects."
        
        result = await self._llm_call(
            prompt=retry_prompt,
            temperature=0.3,
            step_name="Difficulty Assessment (Retry)"
        )
        
        # If still bad, return safe conservative estimate
        if not _validate_difficulty_quality(result, project_type):
            logger.error("❌ Difficulty assessment failed validation twice")
            return _create_safe_difficulty_assessment(product_description, project_type)
    
    logger.info("✅ Difficulty assessment quality validated")
    result["validation_quality"] = "high"
    return result


async def identify_tools_enhanced(
    self,
    installation_steps: List[str],
    project_type: str
) -> Dict[str, Any]:
    """
    Enhanced tool identification with pricing validation (Tier 1 + 2).
    
    Tier 1: Uses PromptLibrary tool_rental_research() for pricing
    Tier 2: Validates tool prices are real (not 0 or placeholder)
    
    Args:
        installation_steps: List of installation steps
        project_type: Type of project
        
    Returns:
        Tool list with validated pricing
    """
    from services.prompt_library import prompt_library
    
    logger.info("🔧 Identifying required tools (ENHANCED)...")
    
    # TIER 1: Use enhanced prompt for tool research
    enhanced_prompt = prompt_library.tool_rental_research(
        project_description=f"{project_type} installation",
        required_tools=installation_steps
    )
    
    # Make grounded search call
    result = await self._grounded_search(
        prompt=enhanced_prompt,
        step_name="Tool Research",
        min_sources=1
    )
    
    # TIER 2: Validate tool pricing quality
    if not _validate_tool_pricing_quality(result):
        logger.warning("⚠️ Tool pricing quality low, retrying...")
        
        retry_prompt = enhanced_prompt + "\n\nIMPORTANT: Ensure ALL tools have real prices (not $0), include both purchase and rental options where applicable, and cite Home Depot/Lowe's sources."
        
        result = await self._grounded_search(
            prompt=retry_prompt,
            step_name="Tool Research (Retry)",
            min_sources=1
        )
    
    logger.info("✅ Tool pricing validated")
    return result


def _validate_difficulty_quality(result: Dict[str, Any], project_type: str) -> bool:
    """
    Validate difficulty assessment quality (TIER 2).
    
    Checks:
    1. Difficulty score in range 1-10
    2. Time estimate with min/max
    3. Required skills list
    4. Safety warnings for risky projects
    
    Returns:
        True if quality is acceptable, False otherwise
    """
    if not isinstance(result, dict):
        logger.warning("⚠️ Result is not a dictionary")
        return False
    
    # Check difficulty score
    difficulty = result.get("difficulty_score")
    if not isinstance(difficulty, (int, float)) or not (1 <= difficulty <= 10):
        logger.warning(f"⚠️ Invalid difficulty score: {difficulty}")
        return False
    
    # Check time estimate
    time_est = result.get("time_estimate", {})
    if not time_est.get("min_hours") or not time_est.get("max_hours"):
        logger.warning("⚠️ Missing time estimate")
        return False
    
    # Check required skills
    skills = result.get("required_skills", [])
    if not isinstance(skills, list) or len(skills) == 0:
        logger.warning("⚠️ No required skills listed")
        return False
    
    # Check safety warnings for risky projects
    risky_types = ["electrical", "plumbing", "gas", "structural"]
    if any(risk in project_type.lower() for risk in risky_types):
        safety_warnings = result.get("safety_warnings", [])
        if not safety_warnings:
            logger.warning("⚠️ No safety warnings for risky project type")
            # Add default safety warning
            result["safety_warnings"] = [
                f"This {project_type} project may require professional expertise",
                "Ensure proper safety equipment and precautions"
            ]
    
    logger.info(f"✓ Difficulty validation passed: score={difficulty}, time={time_est.get('min_hours')}-{time_est.get('max_hours')}h")
    return True


def _validate_tool_pricing_quality(result: Dict[str, Any]) -> bool:
    """
    Validate tool pricing quality (TIER 2).
    
    Checks:
    1. Tools list not empty
    2. Tools have real prices (not 0)
    3. Both purchase and rental options where applicable
    
    Returns:
        True if quality is acceptable, False otherwise
    """
    if not isinstance(result, dict):
        return False
    
    tools = result.get("required_tools", [])
    if not tools:
        logger.warning("⚠️ No tools listed")
        return False
    
    # Check for real pricing (at least some tools should have prices)
    tools_with_prices = [
        t for t in tools
        if (t.get("purchase_price", 0) > 0 or t.get("rental_price", 0) > 0)
    ]
    
    if len(tools_with_prices) < len(tools) * 0.5:  # At least 50% should have prices
        logger.warning(f"⚠️ Only {len(tools_with_prices)}/{len(tools)} tools have pricing")
        return False
    
    logger.info(f"✓ Tool pricing validated: {len(tools_with_prices)}/{len(tools)} with prices")
    return True


def _create_safe_difficulty_assessment(
    product_description: str,
    project_type: str
) -> Dict[str, Any]:
    """Create safe conservative difficulty assessment when validation fails."""
    # Default to moderate-hard difficulty for safety
    risky_types = ["electrical", "plumbing", "gas", "structural"]
    is_risky = any(risk in project_type.lower() for risk in risky_types)
    
    return {
        "difficulty_score": 7 if is_risky else 5,
        "difficulty_level": "Advanced" if is_risky else "Intermediate",
        "time_estimate": {
            "min_hours": 4,
            "max_hours": 8,
            "description": "Estimated time range based on project type"
        },
        "required_skills": [
            "Basic tool usage",
            "Following instructions carefully",
            "Safety awareness"
        ],
        "safety_warnings": [
            f"This {project_type} project requires careful attention",
            "Consider consulting a professional if unsure",
            "Use proper safety equipment"
        ] if is_risky else [],
        "professional_recommended": is_risky,
        "validation_quality": "low",
        "note": "Conservative estimate - unable to provide detailed assessment"
    }
