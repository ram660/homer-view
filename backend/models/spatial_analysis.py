"""
Pydantic models for Gemini 2.5 Flash spatial analysis responses.
Enforces structured JSON output for dimensions, coordinates, and hazards.
"""

from pydantic import BaseModel, Field
from typing import List, Optional, Tuple


class RoomGeometry(BaseModel):
    """Structured response for dimension extraction using reference objects."""
    
    reference_object_detected: bool = Field(
        description="Whether a reference object (paper, door) was detected"
    )
    reference_object_type: Optional[str] = Field(
        default=None,
        description="Type of reference (e.g., 'letter_paper_8.5x11in', 'standard_door_80in')"
    )
    reference_box_coords: Optional[List[int]] = Field(
        default=None,
        description="Normalized coordinates [ymin, xmin, ymax, xmax] in 0-1000 scale"
    )
    
    floor_corners: Optional[List[List[int]]] = Field(
        default=None,
        description="Array of [y, x] coordinates for visible floor-wall junctions"
    )
    
    wall_length_pixels: Optional[int] = Field(
        default=None,
        description="Pixel width of the back wall"
    )
    reference_pixels: Optional[int] = Field(
        default=None,
        description="Pixel width of the reference object"
    )
    
    estimated_width_ft: Optional[float] = Field(
        default=None,
        description="Calculated real-world width in feet"
    )
    estimated_length_ft: Optional[float] = Field(
        default=None,
        description="Calculated real-world length in feet"
    )
    estimated_height_ft: Optional[float] = Field(
        default=8.0,
        description="Ceiling height (standard 8ft unless otherwise visible)"
    )
    
    total_area_sqft: Optional[float] = Field(
        default=None,
        description="Calculated floor area (width × length)"
    )
    
    confidence_score: float = Field(
        ge=0.0, le=1.0,
        description="Confidence in measurements: 0.9-1.0 (multiple refs), 0.7-0.9 (single ref), <0.7 (estimated)"
    )
    
    reasoning: str = Field(
        description="Explanation of how dimensions were derived"
    )
    
    limitations: Optional[str] = Field(
        default=None,
        description="Any measurement limitations or uncertainties"
    )


class HazardDetection(BaseModel):
    """Individual safety hazard with evidence and severity."""
    
    hazard_type: str = Field(
        description="Category: asbestos, lead_paint, electrical, structural, mold, gas, other"
    )
    location: str = Field(
        default="unknown",
        description="Specific location in room (e.g., 'northwest corner ceiling', 'behind sink')"
    )
    visual_evidence: Optional[str] = Field(
        default="Not specified",
        description="Specific visual markers observed (e.g., 'popcorn texture on ceiling', 'exposed wire ends')"
    )
    severity: str = Field(
        default="MODERATE",
        description="CRITICAL, HIGH, MODERATE, or LOW"
    )
    confidence: Optional[float] = Field(
        default=0.7,
        description="Confidence in this detection (0.0-1.0)"
    )
    requires_professional: bool = Field(
        default=False,
        description="Whether professional assessment/remediation is required"
    )
    immediate_action: Optional[str] = Field(
        default="Assess before proceeding",
        description="Recommended immediate action"
    )
    estimated_risk_level: Optional[float] = Field(
        default=5.0,
        description="Risk score 0-10"
    )


class SafetyHazardsResponse(BaseModel):
    """Complete hazard detection response with multiple hazards."""
    
    hazards: List[HazardDetection] = Field(
        default_factory=list,
        description="Array of all detected safety hazards"
    )
    overall_assessment: Optional[str] = Field(
        default="Assessment pending",
        description="Summary of safety status"
    )
    diy_suitable: bool = Field(
        default=True,
        description="Whether project is suitable for DIY given detected hazards"
    )
    reasoning: Optional[str] = Field(
        default="No specific hazards detected",
        description="Explanation of suitability determination"
    )


class ConditionRating(BaseModel):
    """Quantitative assessment of room condition."""
    
    surface_condition_score: int = Field(
        ge=1, le=10,
        description="Walls/floors/ceiling condition (1=poor, 10=excellent)"
    )
    fixture_age_years: Optional[int] = Field(
        default=None,
        description="Estimated age of existing fixtures"
    )
    fixture_condition_score: int = Field(
        ge=1, le=10,
        description="Fixture wear/functionality (1=poor, 10=excellent)"
    )
    
    prep_work_hours: float = Field(
        description="Estimated hours for surface preparation"
    )
    demolition_items: List[str] = Field(
        default_factory=list,
        description="Items requiring removal"
    )
    
    underlying_issues: List[str] = Field(
        default_factory=list,
        description="Moisture, structural, or hidden problems"
    )
    
    overall_condition: str = Field(
        description="Summary assessment (excellent/good/fair/poor)"
    )
    renovation_scope: str = Field(
        description="Light refresh / Moderate renovation / Major overhaul"
    )


class DIYStep(BaseModel):
    """Single step in DIY guide with all necessary details."""
    
    step_number: int = Field(ge=1)
    title: str = Field(description="Clear, actionable title (e.g., 'Prepare Cabinets for Refinishing')")
    
    description: str = Field(
        description="Detailed 2-3 sentence description of what to do and why"
    )
    
    estimated_time_minutes: int = Field(
        ge=0,
        default=30,
        description="Estimated time for this step in minutes"
    )
    
    difficulty: str = Field(
        description="easy, medium, or hard"
    )
    
    tools: List[str] = Field(
        default_factory=list,
        description="Specific tools needed for THIS step"
    )
    
    materials: List[str] = Field(
        default_factory=list,
        description="Materials consumed in THIS step"
    )
    
    safety_notes: Optional[str] = Field(
        default=None,
        description="Safety warnings specific to this step"
    )
    
    pro_tip: Optional[str] = Field(
        default=None,
        description="Expert advice or common mistakes to avoid"
    )
    
    verification: Optional[str] = Field(
        default=None,
        description="How to verify this step was done correctly"
    )


class DIYGuideSteps(BaseModel):
    """Complete set of steps for a DIY project."""
    
    steps: List[DIYStep] = Field(
        default_factory=list,
        description="Array of 5-10 actionable steps"
    )
    
    total_time_estimate_hours: Optional[float] = Field(
        default=4.0,
        description="Sum of all step times"
    )
    
    overall_difficulty: Optional[str] = Field(
        default="medium",
        description="easy, medium, or hard based on most difficult step"
    )
    
    critical_success_factors: List[str] = Field(
        default_factory=list,
        description="Top 3 things that determine success/failure"
    )
