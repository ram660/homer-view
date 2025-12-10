"""
Enhanced Image Analysis Models
Comprehensive data structures for deep image analysis
"""

from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from enum import Enum
from datetime import datetime


# Enums
class DamageType(str, Enum):
    DRYWALL_HOLE = "drywall_hole"
    WATER_DAMAGE = "water_damage"
    CRACK = "crack"
    PEELING_PAINT = "peeling_paint"
    MOLD = "mold"
    STRUCTURAL = "structural"
    ELECTRICAL = "electrical"
    PLUMBING = "plumbing"
    OTHER = "other"


class UrgencyLevel(str, Enum):
    IMMEDIATE = "immediate"
    WITHIN_WEEK = "within_week"
    WITHIN_MONTH = "within_month"
    COSMETIC = "cosmetic"


class RepairComplexity(str, Enum):
    SIMPLE = "simple"
    MODERATE = "moderate"
    COMPLEX = "complex"
    PROFESSIONAL_REQUIRED = "professional_required"


class HazardSeverity(str, Enum):
    LOW = "low"
    MODERATE = "moderate"
    HIGH = "high"
    CRITICAL = "critical"


class RiskLevel(str, Enum):
    NONE_VISIBLE = "none_visible"
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


# Scene Classification
class SceneClassification(BaseModel):
    """Enhanced scene understanding"""
    primary_room_type: str = Field(..., description="Main room type (kitchen, bathroom, etc.)")
    sub_type: Optional[str] = Field(None, description="Specific layout (galley kitchen, etc.)")
    era_indicators: Optional[str] = Field(None, description="Construction era based on materials/style")
    style: Optional[str] = Field(None, description="Design style (modern, traditional, etc.)")
    current_condition: str = Field(..., description="Overall maintenance condition")
    condition_score: float = Field(..., description="Condition rating 0-10", ge=0, le=10)
    occupancy_status: str = Field(..., description="Occupied, vacant, or under renovation")
    lighting_quality: str = Field(..., description="Image lighting assessment")
    image_quality_score: float = Field(..., description="Photo quality 0-1", ge=0, le=1)
    photographer_skill_level: str = Field(..., description="Professional, amateur, casual")
    confidence: float = Field(..., description="Classification confidence 0-1", ge=0, le=1)


# Damage Assessment
class DamageLocation(BaseModel):
    """Precise damage location"""
    wall: Optional[str] = Field(None, description="Wall identifier (north, south, etc.)")
    height_from_floor_cm: Optional[float] = Field(None, description="Height in cm")
    width_from_left_cm: Optional[float] = Field(None, description="Width from left edge in cm")
    estimated_area_sqcm: Optional[float] = Field(None, description="Damage area in square cm")


class DamageItem(BaseModel):
    """Individual damage instance"""
    damage_id: str = Field(..., description="Unique damage identifier")
    type: DamageType = Field(..., description="Type of damage")
    severity: float = Field(..., description="Severity score 1-10", ge=1, le=10)
    location: DamageLocation = Field(..., description="Precise location")
    likely_cause: str = Field(..., description="Probable cause of damage")
    urgency: UrgencyLevel = Field(..., description="Repair urgency")
    repair_complexity: RepairComplexity = Field(..., description="Complexity level")
    estimated_repair_time_hours: float = Field(..., description="Estimated repair time")
    active_deterioration: bool = Field(..., description="Is damage actively worsening")
    safety_concern: bool = Field(..., description="Is there a safety risk")
    description: str = Field(..., description="Detailed damage description")
    confidence: float = Field(..., description="Assessment confidence 0-1", ge=0, le=1)


class DamageAssessment(BaseModel):
    """Comprehensive damage analysis"""
    damages: List[DamageItem] = Field(default_factory=list, description="List of identified damages")
    total_damaged_area_sqm: float = Field(0.0, description="Total damaged area")
    overall_severity_score: float = Field(0.0, description="Overall severity 0-10", ge=0, le=10)
    requires_immediate_attention: bool = Field(False, description="Needs immediate action")
    moisture_indicators: List[str] = Field(default_factory=list, description="Signs of moisture")
    structural_concerns: bool = Field(False, description="Structural integrity concerns")
    confidence: float = Field(..., description="Overall assessment confidence 0-1", ge=0, le=1)


# Material Analysis
class MaterialSurface(BaseModel):
    """Material details for a surface"""
    primary_material: str = Field(..., description="Main material type")
    thickness_estimate_mm: Optional[float] = Field(None, description="Estimated thickness in mm")
    condition: str = Field(..., description="Current condition")
    finish: Optional[str] = Field(None, description="Surface finish type")
    color_hex: Optional[str] = Field(None, description="Color in hex format")
    texture: Optional[str] = Field(None, description="Surface texture")
    age_estimate_years: Optional[int] = Field(None, description="Estimated age in years")
    replacement_needed: bool = Field(False, description="Needs full replacement")
    patch_repair_feasible: bool = Field(True, description="Can be patched/repaired")
    confidence: float = Field(..., description="Identification confidence 0-1", ge=0, le=1)


class HazardousMaterialRisk(BaseModel):
    """Hazardous material assessment"""
    asbestos: RiskLevel = Field(..., description="Asbestos risk level")
    lead_paint: RiskLevel = Field(..., description="Lead paint risk level")
    mold: RiskLevel = Field(..., description="Mold risk level")
    notes: str = Field(..., description="Risk assessment notes")


class MaterialAnalysis(BaseModel):
    """Comprehensive material composition"""
    walls: Optional[MaterialSurface] = Field(None, description="Wall materials")
    flooring: Optional[MaterialSurface] = Field(None, description="Flooring materials")
    ceiling: Optional[MaterialSurface] = Field(None, description="Ceiling materials")
    trim: Optional[MaterialSurface] = Field(None, description="Trim materials")
    hazardous_materials_risk: HazardousMaterialRisk = Field(..., description="Hazardous material risks")
    confidence: float = Field(..., description="Overall material analysis confidence 0-1", ge=0, le=1)


# Safety Hazards
class SafetyHazard(BaseModel):
    """Individual safety hazard"""
    hazard_id: str = Field(..., description="Unique hazard identifier")
    type: str = Field(..., description="Hazard type")
    severity: HazardSeverity = Field(..., description="Severity level")
    location: str = Field(..., description="Hazard location")
    description: str = Field(..., description="Detailed hazard description")
    immediate_action: str = Field(..., description="Immediate action required")
    requires_professional: bool = Field(..., description="Needs professional intervention")
    estimated_risk_level: float = Field(..., description="Risk score 1-10", ge=1, le=10)


class SafetyWarning(BaseModel):
    """Safety warning item"""
    type: str = Field(..., description="Warning type")
    severity: HazardSeverity = Field(..., description="Severity level")
    indicators: List[str] = Field(default_factory=list, description="Warning indicators")
    recommendation: str = Field(..., description="Recommended action")
    estimated_risk_level: float = Field(..., description="Risk score 1-10", ge=1, le=10)


class SafetyHazards(BaseModel):
    """Comprehensive safety assessment"""
    critical_hazards: List[SafetyHazard] = Field(default_factory=list, description="Critical hazards")
    warnings: List[SafetyWarning] = Field(default_factory=list, description="Safety warnings")
    protective_equipment_required: List[str] = Field(default_factory=list, description="Required PPE")
    worksite_preparations: List[str] = Field(default_factory=list, description="Site prep steps")
    overall_risk_level: HazardSeverity = Field(HazardSeverity.LOW, description="Overall risk")
    confidence: float = Field(..., description="Safety assessment confidence 0-1", ge=0, le=1)


# Structural Analysis
class LoadBearingIndicators(BaseModel):
    """Load-bearing assessment"""
    is_likely_load_bearing: bool = Field(..., description="Likely load-bearing wall")
    confidence: float = Field(..., description="Assessment confidence 0-1", ge=0, le=1)
    reasoning: List[str] = Field(default_factory=list, description="Assessment reasoning")


class StudsDetected(BaseModel):
    """Stud detection"""
    visible: bool = Field(..., description="Studs visible")
    estimated_spacing_cm: Optional[float] = Field(None, description="Stud spacing in cm")
    material: Optional[str] = Field(None, description="Stud material")


class StructuralAnalysis(BaseModel):
    """Structural assessment"""
    wall_type: str = Field(..., description="Wall type (partition, load-bearing, etc.)")
    load_bearing_indicators: LoadBearingIndicators = Field(..., description="Load-bearing assessment")
    studs_detected: StudsDetected = Field(..., description="Stud detection")
    structural_concerns: List[str] = Field(default_factory=list, description="Structural concerns")
    blocking_required: bool = Field(False, description="Blocking required for repair")
    engineer_consultation_recommended: bool = Field(False, description="Engineer needed")
    confidence: float = Field(..., description="Structural analysis confidence 0-1", ge=0, le=1)


# Cost Pre-Estimation
class CostRange(BaseModel):
    """Cost range estimate"""
    min: float = Field(..., description="Minimum cost in CAD")
    typical: float = Field(..., description="Typical cost in CAD")
    max: float = Field(..., description="Maximum cost in CAD")
    confidence: float = Field(..., description="Estimate confidence 0-1", ge=0, le=1)
    based_on: str = Field(..., description="Basis for estimate")


class CostPreEstimation(BaseModel):
    """Early cost estimation"""
    materials_estimate_cad: CostRange = Field(..., description="Materials cost range")
    tools_estimate_cad: Dict[str, Any] = Field(..., description="Tools cost scenarios")
    total_diy_estimate_cad: CostRange = Field(..., description="Total DIY cost range")
    professional_estimate_cad: Dict[str, Any] = Field(..., description="Professional cost breakdown")
    savings_potential_cad: float = Field(..., description="Potential savings")
    value_assessment: str = Field(..., description="Value assessment")
    cost_risk_factors: List[str] = Field(default_factory=list, description="Cost risk factors")


# Skill Level Assessment
class SkillBreakdown(BaseModel):
    """Skill requirements breakdown"""
    measurement_accuracy: float = Field(..., description="Measurement skill 1-10", ge=1, le=10)
    tool_proficiency: float = Field(..., description="Tool skill 1-10", ge=1, le=10)
    material_knowledge: float = Field(..., description="Material knowledge 1-10", ge=1, le=10)
    physical_difficulty: float = Field(..., description="Physical difficulty 1-10", ge=1, le=10)
    safety_awareness: float = Field(..., description="Safety awareness needed 1-10", ge=1, le=10)
    troubleshooting: float = Field(..., description="Troubleshooting skill 1-10", ge=1, le=10)


class TimeCommitment(BaseModel):
    """Project time requirements"""
    total_hours: float = Field(..., description="Total project hours")
    spread_over_days: int = Field(..., description="Days to complete")
    active_work_hours: float = Field(..., description="Active work hours")


class SkillLevelAssessment(BaseModel):
    """Skill level assessment"""
    required_skill_level: float = Field(..., description="Required skill 1-10", ge=1, le=10)
    skill_breakdown: SkillBreakdown = Field(..., description="Skill breakdown")
    suitable_for_diy: bool = Field(..., description="Suitable for DIY")
    recommended_experience: str = Field(..., description="Recommended experience")
    time_commitment: TimeCommitment = Field(..., description="Time requirements")
    difficulty_factors: List[str] = Field(default_factory=list, description="Difficulty factors")
    learning_curve: str = Field(..., description="Learning curve assessment")
    mistake_consequences: str = Field(..., description="Consequence of mistakes")
    professional_recommendation: str = Field(..., description="Professional recommendation")


# Aggregate Model
class EnhancedImageAnalysis(BaseModel):
    """Complete enhanced image analysis"""
    image_id: str = Field(..., description="Image identifier")
    analysis_timestamp: str = Field(default_factory=lambda: datetime.now().isoformat(), description="Analysis time as ISO string")
    
    # Core analyses
    scene: Optional[SceneClassification] = Field(None, description="Scene classification")
    damage: Optional[DamageAssessment] = Field(None, description="Damage assessment")
    materials: Optional[MaterialAnalysis] = Field(None, description="Material analysis")
    safety: Optional[SafetyHazards] = Field(None, description="Safety hazards")
    structural: Optional[StructuralAnalysis] = Field(None, description="Structural analysis")
    cost: Optional[CostPreEstimation] = Field(None, description="Cost pre-estimation")
    skill: Optional[SkillLevelAssessment] = Field(None, description="Skill assessment")
    
    # Metadata
    total_analysis_time_seconds: float = Field(..., description="Total analysis time")
    overall_confidence_score: float = Field(..., description="Weighted average confidence 0-1", ge=0, le=1)
    analysis_version: str = Field("1.0", description="Analysis version")
