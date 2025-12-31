"""
Prompt Selector - Context-Aware Prompter Routing

Intelligently routes user queries to the appropriate prompter based on:
- Question category detection (plumbing, hvac, electrical, etc.)
- Mode detection (installation, repair, validation, comparison)
- Context extraction (budget concerns, urgency, skill level)
"""

import re
import logging
from typing import Dict, Any, Optional, Tuple
from models.prompt_parameters import (
    PromptParameters,
    SkillLevel,
    BudgetTier,
    SafetyLevel,
    UrgencyLevel,
    CostConcernLevel
)

logger = logging.getLogger(__name__)


class PromptSelector:
    """
    Context-aware prompter selection and parameter extraction.
    
    Analyzes user questions to:
    1. Detect category (plumbing, hvac, electrical, landscaping, renovation, diy_assembly)
    2. Detect mode (normal, validation, comparison)
    3. Extract contextual parameters (skill, budget, urgency, safety concerns)
    4. Route to appropriate prompter with optimized parameters
    """
    
    # Category detection keywords (from dataset analysis)
    CATEGORY_KEYWORDS = {
        "plumbing": [
            "pipe", "plumbing", "faucet", "sink", "drain", "leak", "water",
            "toilet", "shower", "bathtub", "sewer", "pex", "copper pipe",
            "valve", "fixture", "water heater", "pressure", "hot water"
        ],
        "hvac": [
            "hvac", "heating", "cooling", "air conditioner", "furnace",
             "thermostat", "duct", "vents", "ac unit", "heat pump",
            "air filter", "condenser", "blower", "temperature", "airflow"
        ],
        "electrical": [
            "electrical", "wiring", "outlet", "switch", "circuit breaker",
            "panel", "gfci", "voltage", "amp", "wire", "junction box",
            "light fixture", "dimmer", "ceiling fan", "power"
        ],
        "landscaping": [
            "landscaping", "garden", "lawn", "grass", "plants", "trees",
            "shrubs", "mulch", "irrigation", "sprinkler", "yard", "outdoor",
            "soil", "fertilizer", "seeds", "flower bed"
        ],
        "renovation": [
            "renovation", "remodel", "room", "walls", "ceiling", "floor",
            "kitchen", "bathroom", "paint", "drywall", "flooring",
            "cabinets", "countertop", "tile", "before and after"
        ],
        "diy_assembly": [
            "assemble", "assembly", "install", "ikea", "furniture",
            "shelving", "bookcase", "desk", "instructions", "parts",
            "hardware", "screws", "tools"
        ],
        "technical_repair": [
            "repair", "fix", "broken", "replace", "troubleshoot",
            "not working", "issue", "problem", "malfunctioning"
        ]
    }
    
    # Validation mode keywords (from dataset: 163 validation-seeking conversations)
    VALIDATION_KEYWORDS = [
        "is this normal", "should i worry", "is this safe", "is this okay",
        "is this correct", "does this look right", "is this bad",
        "should this", "is it okay", "validate", "check my", "inspect",
        "is this dangerous", "assess", "evaluate this"
    ]
    
    # Budget concern keywords (from dataset: 119 cost-concerned conversations)
    BUDGET_KEYWORDS = {
        "high": [
            "cheap", "cheapest", "budget", "save money", "affordable",
            "low cost", "inexpensive", "economical", "don't want to spend"
        ],
        "medium": [
            "reasonable", "fair price", "mid-range", "moderate cost"
        ],
        "low": [
            "premium", "high quality", "best", "top of the line",
            "doesn't matter cost", "luxury", "high-end"
        ]
    }
    
    # Urgency keywords (from dataset analysis)
    URGENCY_KEYWORDS = {
        "immediate": [
            "emergency", "urgent", "asap", "immediately", "right now",
            "flooding", "leaking badly", "smoke", "danger"
        ],
        "urgent": [
            "soon", "this week", "quickly", "fast", "need help"
        ],
        "planning": [
            "planning", "future", "eventually", "thinking about",
            "considering", "down the road"
        ]
    }
    
    # Skill level indicators
    SKILL_INDICATORS = {
        "beginner": [
            "beginner", "never done", "first time", "novice", "new to",
            "don't know how", "no experience"
        ],
        "intermediate": [
            "some experience", "done this before", "intermediate",
            "moderately skilled", "handy"
        ],
        "advanced": [
            "experienced", "advanced", "professional", "expert",
            "done many times"
        ]
    }
    
    @classmethod
    def select_prompter_and_params(
        cls,
        user_question: str,
        context: Optional[Dict[str, Any]] = None
    ) -> Tuple[str, PromptParameters]:
        """
        Analyze user question and select appropriate prompter with parameters.
        
        Args:
            user_question: The user's question or description
            context: Optional additional context (images, metadata, etc.)
            
        Returns:
            Tuple of (prompter_name, parameters)
            prompter_name: "plumbing", "hvac", "electrical", "landscaping",
                          "renovation", "diy_assembly", "technical_repair", "validation"
            parameters: Fully configured PromptParameters
        """
        question_lower = user_question.lower()
        
        # 1. Detect category
        category = cls._detect_category(question_lower)
        logger.info(f"📌 Detected category: {category}")
        
        # 2. Detect mode (validation vs normal)
        validation_mode = cls._detect_validation_mode(question_lower)
        
        # 3. Extract parameters
        skill_level = cls._detect_skill_level(question_lower, context)
        budget_tier = cls._detect_budget_tier(question_lower, context)
        urgency_level = cls._detect_urgency(question_lower)
        cost_concern = cls._detect_cost_concern(question_lower)
        
        # 4. Safety emphasis detection
        emphasize_safety = cls._should_emphasize_safety(category, urgency_level, validation_mode)
        
        # 5. Build parameters
        parameters = PromptParameters(
            skill_level=skill_level,
            budget_tier=budget_tier,
            cost_concern_level=cost_concern,
            urgency_level=urgency_level,
            validation_mode=validation_mode,
            use_search_grounding=True,  # Always use for accuracy
            emphasize_safety=emphasize_safety,
            user_question=user_question,
            detected_category=category
        )
        
        # 6. Select prompter (validation prompter overrides if validation mode)
        if validation_mode:
            prompter_name = "validation"
            logger.info("🔍 Routing to ValidationPrompter (validation mode detected)")
        else:
            prompter_name = category
            logger.info(f"🎯 Routing to {category.title()}Prompter")
        
        logger.info(f"📊 Parameters: skill={skill_level.value}, budget={budget_tier.value}, urgency={urgency_level.value}")
        
        return prompter_name, parameters
    
    @classmethod
    def _detect_category(cls, question_lower: str) -> str:
        """Detect primary category from question."""
        scores = {}
        
        for category, keywords in cls.CATEGORY_KEYWORDS.items():
            score = sum(1 for keyword in keywords if keyword in question_lower)
            scores[category] = score
        
        # Get highest scoring category
        if scores:
            max_category = max(scores, key=scores.get)
            if scores[max_category] > 0:
                return max_category
        
        # Fallback: technical_repair for general questions
        return "technical_repair"
    
    @classmethod
    def _detect_validation_mode(cls, question_lower: str) -> bool:
        """Detect if user is asking for validation/assessment."""
        return any(keyword in question_lower for keyword in cls.VALIDATION_KEYWORDS)
    
    @classmethod
    def _detect_skill_level(
        cls,
        question_lower: str,
        context: Optional[Dict[str, Any]]
    ) -> SkillLevel:
        """Detect user skill level from question or context."""
        # Check context first
        if context and "user_skill_level" in context:
            skill_map = {
                "beginner": SkillLevel.BEGINNER,
                "intermediate": SkillLevel.INTERMEDIATE,
                "advanced": SkillLevel.ADVANCED,
                "professional": SkillLevel.PROFESSIONAL
            }
            return skill_map.get(context["user_skill_level"].lower(), SkillLevel.INTERMEDIATE)
        
        # Detect from question
        for level, indicators in cls.SKILL_INDICATORS.items():
            if any(indicator in question_lower for indicator in indicators):
                return SkillLevel(level)
        
        # Default: intermediate
        return SkillLevel.INTERMEDIATE
    
    @classmethod
    def _detect_budget_tier(
        cls,
        question_lower: str,
        context: Optional[Dict[str, Any]]
    ) -> BudgetTier:
        """Detect budget consciousness from question."""
        for tier, keywords in cls.BUDGET_KEYWORDS.items():
            if any(keyword in question_lower for keyword in keywords):
                if tier == "high":
                    return BudgetTier.BUDGET
                elif tier == "low":
                    return BudgetTier.PREMIUM
                else:
                    return BudgetTier.MID_RANGE
        
        return BudgetTier.UNSPECIFIED
    
    @classmethod
    def _detect_urgency(cls, question_lower: str) -> UrgencyLevel:
        """Detect project urgency from question."""
        for level, keywords in cls.URGENCY_KEYWORDS.items():
            if any(keyword in question_lower for keyword in keywords):
                return UrgencyLevel(level)
        
        return UrgencyLevel.ROUTINE
    
    @classmethod
    def _detect_cost_concern(cls, question_lower: str) -> CostConcernLevel:
        """Detect how cost-sensitive the user is."""
        high_concern_count = sum(
            1 for keyword in cls.BUDGET_KEYWORDS["high"]
            if keyword in question_lower
        )
        
        if high_concern_count >= 2:
            return CostConcernLevel.HIGH
        elif high_concern_count == 1:
            return CostConcernLevel.MEDIUM
        
        return CostConcernLevel.LOW
    
    @classmethod
    def _should_emphasize_safety(
        cls,
        category: str,
        urgency: UrgencyLevel,
        validation_mode: bool
    ) -> bool:
        """Determine if safety should be emphasized."""
        # Always emphasize for high-risk categories
        high_risk_categories = ["electrical", "plumbing", "hvac", "technical_repair"]
        
        if category in high_risk_categories:
            return True
        
        # Emphasize for urgent situations
        if urgency == UrgencyLevel.IMMEDIATE:
            return True
        
        # Emphasize in validation mode (user is checking something)
        if validation_mode:
            return True
        
        return False
    
    @classmethod
    def get_prompter_instance(cls, prompter_name: str):
        """
        Get the actual prompter instance for a given name.
        
        Args:
            prompter_name: Name returned from select_prompter_and_params
            
        Returns:
            Prompter instance
        """
        # Lazy imports to avoid circular dependencies
        from .plumbing_prompter import plumbing_prompter
        from .hvac_prompter import hvac_prompter
        from .validation_prompter import validation_prompter
        from .diy_assembly_prompter import DIYAssemblyPrompter
        from .renovation_prompter import RenovationPrompter
        from .landscaping_prompter import LandscapingPrompter
        from .technical_repair_prompter import TechnicalRepairPrompter
        
        prompter_map = {
            "plumbing": plumbing_prompter,
            "hvac": hvac_prompter,
            "validation": validation_prompter,
            "diy_assembly": DIYAssemblyPrompter(),
            "renovation": RenovationPrompter(),
            "landscaping": LandscapingPrompter(),
            "technical_repair": TechnicalRepairPrompter(),
            "electrical": TechnicalRepairPrompter()  # Electrical uses technical repair
        }
        
        return prompter_map.get(prompter_name, TechnicalRepairPrompter())


# Convenience function for easy usage
def select_prompter(user_question: str, context: Optional[Dict[str, Any]] = None):
    """
    Convenience function to select prompter and get instance with parameters.
    
    Usage:
        prompter, params = select_prompter("How do I fix my leaking faucet?")
        template = prompter.build_prompt("Replace faucet washer", parameters=params)
    
    Returns:
        Tuple of (prompter_instance, parameters)
    """
    prompter_name, params = PromptSelector.select_prompter_and_params(user_question, context)
    prompter = PromptSelector.get_prompter_instance(prompter_name)
    return prompter, params
