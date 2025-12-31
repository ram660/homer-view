"""
Enhanced Prompt Parameters Model

Unified parameter model for all prompt generation modes.
Replaces ad-hoc kwargs with structured, validated parameters.
"""

from enum import Enum
from typing import Optional, List
from pydantic import BaseModel, Field, field_validator


class SkillLevel(str, Enum):
    """User skill level for DIY projects"""
    BEGINNER = "beginner"
    INTERMEDIATE = "intermediate"
    ADVANCED = "advanced"
    PROFESSIONAL = "professional"


class BudgetTier(str, Enum):
    """Budget consciousness level"""
    BUDGET = "budget"           # Cost-effective, economical materials
    MID_RANGE = "mid_range"     # Balanced cost/quality
    PREMIUM = "premium"          # High-end, luxury materials
    UNSPECIFIED = "unspecified"  # No budget preference


class SafetyLevel(str, Enum):
    """Safety annotation intensity"""
    MINIMAL = "minimal"     # Basic safety only
    STANDARD = "standard"   # Standard safety labels
    MAXIMUM = "maximum"     # Comprehensive safety warnings


class UrgencyLevel(str, Enum):
    """Project urgency/timeline"""
    IMMEDIATE = "immediate"     # Emergency, needs fixing now
    URGENT = "urgent"           # Should fix soon (days)
    PLANNING = "planning"       # Future project, planning phase
    ROUTINE = "routine"         # Regular maintenance


class CostConcernLevel(str, Enum):
    """How cost-sensitive is the user"""
    HIGH = "high"       # Very budget-conscious
    MEDIUM = "medium"   # Moderate cost awareness
    LOW = "low"         # Cost is not primary concern


class PromptParameters(BaseModel):
    """
    Unified parameters for all prompt generation.
    
    These parameters allow context-aware, user-centric prompt generation
    that adapts to skill level, budget, safety needs, and project type.
    """
    
    # User Context
    skill_level: SkillLevel = Field(
        default=SkillLevel.INTERMEDIATE,
        description="User's DIY skill level"
    )
    
    budget_tier: BudgetTier = Field(
        default=BudgetTier.UNSPECIFIED,
        description="Budget consciousness"
    )
    
    cost_concern_level: CostConcernLevel = Field(
        default=CostConcernLevel.MEDIUM,
        description="How cost-sensitive the user is"
    )
    
    urgency_level: UrgencyLevel = Field(
        default=UrgencyLevel.PLANNING,
        description="Project timeline urgency"
    )
    
    # Generation Modes
    safety_level: SafetyLevel = Field(
        default=SafetyLevel.STANDARD,
        description="Safety annotation intensity"
    )
    
    comparison_mode: bool = Field(
        default=False,
        description="Generate side-by-side comparison view"
    )
    
    validation_mode: bool = Field(
        default=False,
        description="Assessment/diagnostic mode with issue annotations"
    )
    
    show_alternatives: bool = Field(
        default=False,
        description="Show multiple design/material alternatives"
    )
    
    # Image Generation Settings
    use_search_grounding: bool = Field(
        default=True,
        description="Use Google search grounding for accuracy"
    )
    
    emphasize_safety: bool = Field(
        default=False,
        description="Extra emphasis on safety warnings"
    )
    
    show_measurements: bool = Field(
        default=True,
        description="Include dimension labels in images"
    )
    
    show_tool_labels: bool = Field(
        default=True,
        description="Label tools in assembly/repair images"
    )
    
    # Project Context
    project_complexity: Optional[str] = Field(
        default=None,
        description="simple|moderate|complex - from dataset analysis"
    )
    
    diy_feasibility: Optional[str] = Field(
        default=None,
        description="diy_friendly|moderate_skill|professional_recommended"
    )
    
    seasonal_relevance: Optional[str] = Field(
        default=None,
        description="winter|summer|year_round"
    )
    
    # Cache and Session
    cache_id: Optional[str] = Field(
        default=None,
        description="Context cache identifier for material consistency"
    )
    
    session_id: Optional[str] = Field(
        default=None,
        description="User session ID"
    )
    
    # Additional Context
    user_question: Optional[str] = Field(
        default=None,
        description="Original user question for context"
    )
    
    detected_category: Optional[str] = Field(
        default=None,
        description="Auto-detected category: plumbing, hvac, electrical, etc."
    )
    
    @field_validator('budget_tier')
    @classmethod
    def budget_safety_check(cls, v, info):
        """Ensure budget tier doesn't compromise safety"""
        if v == BudgetTier.BUDGET and info.data.get('safety_level') == SafetyLevel.MINIMAL:
            raise ValueError("Budget tier 'budget' cannot use 'minimal' safety level")
        return v
    
    @field_validator('comparison_mode', 'validation_mode')
    @classmethod
    def mode_exclusivity(cls, v, info):
        """Comparison and validation modes are mutually exclusive"""
        if info.field_name == 'comparison_mode' and v:
            if info.data.get('validation_mode'):
                raise ValueError("Cannot enable both comparison_mode and validation_mode")
        if info.field_name == 'validation_mode' and v:
            if info.data.get('comparison_mode'):
                raise ValueError("Cannot enable both validation_mode and comparison_mode")
        return v
    
    def is_high_risk(self) -> bool:
        """Check if this is a high-risk project requiring extra safety"""
        return (
            self.urgency_level == UrgencyLevel.IMMEDIATE or
            self.safety_level == SafetyLevel.MAXIMUM or
            self.emphasize_safety or
            self.detected_category in ["electrical", "plumbing", "hvac", "structural"]
        )
    
    def requires_professional(self) -> bool:
        """Check if project likely needs professional help"""
        return (
            self.skill_level == SkillLevel.BEGINNER and
            self.project_complexity == "complex"
        ) or self.diy_feasibility == "professional_recommended"
    
    def get_material_preference(self) -> str:
        """Get material selection preference string for prompts"""
        if self.budget_tier == BudgetTier.BUDGET:
            return "economical, cost-effective, budget-friendly materials"
        elif self.budget_tier == BudgetTier.PREMIUM:
            return "high-end, premium, luxury materials"
        elif self.budget_tier == BudgetTier.MID_RANGE:
            return "mid-range, balanced cost and quality materials"
        return "standard materials appropriate for the project"
    
    def get_complexity_modifier(self) -> str:
        """Get complexity modifier for image detail level"""
        if self.skill_level == SkillLevel.BEGINNER:
            return "extremely detailed, step-by-step breakdown, beginner-friendly"
        elif self.skill_level == SkillLevel.ADVANCED:
            return "concise, professional-level detail"
        return "clear, moderately detailed"
    
    class Config:
        use_enum_values = True
