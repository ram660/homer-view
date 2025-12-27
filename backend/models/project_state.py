"""
ADK-Compatible Project State Models

These Pydantic models define the strict schema for HomeView AI's persistent state
managed by Firestore. They enforce type safety and validation for the entire
renovation project lifecycle.

Based on Google ADK best practices for state management.
"""

from typing import List, Dict, Optional, Literal, Any
from pydantic import BaseModel, Field, validator
from datetime import datetime
from enum import Enum


# ============================================================================
# Enumerations
# ============================================================================

class ProjectPhase(str, Enum):
    """Linear progression of renovation project phases"""
    INTAKE = "INTAKE"
    COMPLIANCE = "COMPLIANCE"
    DESIGN = "DESIGN"
    SOURCING = "SOURCING"
    EXECUTION = "EXECUTION"
    COMPLETED = "COMPLETED"


class SeverityLevel(str, Enum):
    """Risk severity levels"""
    LOW = "low"
    MODERATE = "moderate"
    HIGH = "high"
    CRITICAL = "critical"


# ============================================================================
# Sub-Models
# ============================================================================

class RoomDimensions(BaseModel):
    """Spatial measurements extracted from images or user input"""
    
    room_length_ft: Optional[float] = Field(None, description="Room length in feet")
    room_width_ft: Optional[float] = Field(None, description="Room width in feet")
    ceiling_height_ft: Optional[float] = Field(8.0, description="Ceiling height in feet")
    total_area_sqft: Optional[float] = Field(None, description="Total floor area")
    
    # Measurement metadata
    measurement_method: str = Field("visual_estimation", description="How dimensions were obtained")
    confidence_score: float = Field(0.5, ge=0.0, le=1.0, description="Confidence in measurements")
    reference_objects: List[str] = Field(default_factory=list, description="Objects used for scale reference")
    notes: Optional[str] = None
    
    @validator('total_area_sqft', always=True)
    def calculate_area(cls, v, values):
        """Auto-calculate area if not provided"""
        if v is None and values.get('room_length_ft') and values.get('room_width_ft'):
            return values['room_length_ft'] * values['room_width_ft']
        return v


class MaterialSpec(BaseModel):
    """Individual material item in Bill of Materials"""

    category: str = Field(..., description="Material category (e.g., 'Flooring', 'Paint')")
    item_name: str = Field(..., description="Specific product name")
    sku: Optional[str] = Field(None, description="Product SKU if known")

    # Quantity
    quantity_needed: float = Field(..., description="Amount needed")
    unit: str = Field("piece", description="Unit of measurement (sqft, gallon, piece)")
    waste_factor: float = Field(0.10, ge=0.0, le=0.5, description="Waste percentage (default 10%)")

    # Pricing
    unit_price_cad: Optional[float] = Field(None, description="Price per unit in CAD")
    total_cost_cad: Optional[float] = Field(None, description="Total cost including waste")

    # Vendor
    vendor_name: Optional[str] = None
    vendor_agent_id: Optional[str] = Field(None, description="A2A agent ID for automated ordering")

    # Alternatives
    alternatives: List[str] = Field(default_factory=list, description="Alternative materials")

    # Code Execution (NEW - Day 5-6)
    calculation_code: Optional[str] = Field(None, description="Python code used to calculate quantity (if code execution was used)")
    
    @validator('total_cost_cad', always=True)
    def calculate_total(cls, v, values):
        """Auto-calculate total cost"""
        if v is None and values.get('unit_price_cad') and values.get('quantity_needed'):
            base = values['unit_price_cad'] * values['quantity_needed']
            return base * (1 + values.get('waste_factor', 0.10))
        return v


class ComplianceFinding(BaseModel):
    """Building code or permit requirement"""
    
    finding_id: str = Field(..., description="Unique identifier")
    code_reference: str = Field(..., description="Building code citation (e.g., 'BC Building Code 2024 9.10.15')")
    requirement: str = Field(..., description="What the code requires")
    
    # Applicability
    applies_to_project: bool = Field(True, description="Whether this applies to current project")
    reason: str = Field(..., description="Why this code applies or doesn't apply")
    
    # Risk
    severity: SeverityLevel = Field(SeverityLevel.MODERATE)
    consequences: str = Field(..., description="What happens if violated")
    
    # Citation
    source_url: Optional[str] = Field(None, description="URL to authoritative source")
    confidence_score: float = Field(0.8, ge=0.0, le=1.0)
    
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class SafetyHazard(BaseModel):
    """Identified safety concern"""
    
    hazard_id: str
    hazard_type: str = Field(..., description="Type of hazard (asbestos, electrical, structural)")
    severity: SeverityLevel
    
    location: str = Field(..., description="Where the hazard is located")
    description: str = Field(..., description="Detailed hazard description")
    
    immediate_action_required: bool = Field(False)
    immediate_action: Optional[str] = None
    requires_professional: bool = Field(True, description="Must hire licensed professional")
    
    estimated_risk_level: float = Field(5.0, ge=0.0, le=10.0)


class DesignArtifact(BaseModel):
    """Generated or uploaded visual asset"""
    
    artifact_id: str = Field(..., description="Unique ID for this artifact")
    artifact_type: Literal["photo", "rendering", "blueprint", "material_swatch"]
    
    # Storage
    gcs_uri: Optional[str] = Field(None, description="Google Cloud Storage URI")
    base64_data: Optional[str] = Field(None, description="Base64-encoded data (for small images)")
    
    # Metadata
    caption: Optional[str] = None
    generated_by_agent: Optional[str] = Field(None, description="Which agent created this")
    generation_timestamp: datetime = Field(default_factory=datetime.utcnow)
    
    # Association
    associated_step: Optional[int] = Field(None, description="DIY guide step number")
    tags: List[str] = Field(default_factory=list)


class PurchaseOrder(BaseModel):
    """Pending or completed material purchase"""
    
    order_id: str
    materials: List[MaterialSpec]
    
    # Costs
    subtotal_cad: float
    tax_cad: float
    shipping_cad: float = 0.0
    total_cad: float
    
    # Status
    requires_hitl_approval: bool = Field(True, description="Needs human approval")
    approved: bool = Field(False)
    approved_by: Optional[str] = None
    approved_at: Optional[datetime] = None
    
    # Vendor
    vendor_name: str
    estimated_delivery_date: Optional[str] = None


# ============================================================================
# Top-Level Project State
# ============================================================================

class ProjectState(BaseModel):
    """
    Complete state of a renovation project.
    
    This is the "Source of Truth" persisted to Firestore.
    All agents read and write to this state.
    """
    
    # Identifiers
    project_id: str = Field(..., description="Unique project identifier")
    session_id: str = Field(..., description="ADK session ID")
    user_id: str = Field(..., description="User identifier")
    
    # Phase Management
    current_phase: ProjectPhase = Field(ProjectPhase.INTAKE)
    phase_history: List[Dict[str, datetime]] = Field(default_factory=list)
    
    # Project Metadata
    project_type: str = Field(..., description="Room type (kitchen, bathroom, etc.)")
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    
    # User Inputs
    user_prompt: str = Field(..., description="Original user request")
    budget_cap_cad: Optional[float] = None
    timeline_days: Optional[int] = None
    zip_code: Optional[str] = None
    
    # Spatial Analysis
    dimensions: Optional[RoomDimensions] = None
    
    # Compliance
    compliance_findings: List[ComplianceFinding] = Field(default_factory=list)
    permits_required: bool = False
    permit_details: Optional[str] = None
    
    # Safety
    safety_hazards: List[SafetyHazard] = Field(default_factory=list)
    project_suitable_for_diy: bool = Field(True)
    suitability_notes: Optional[str] = None
    
    # Design
    design_artifacts: List[DesignArtifact] = Field(default_factory=list)
    selected_design_id: Optional[str] = None
    
    # Materials & Sourcing
    bill_of_materials: List[MaterialSpec] = Field(default_factory=list)
    purchase_orders: List[PurchaseOrder] = Field(default_factory=list)
    
    # Cost Tracking
    estimated_cost_diy_cad: Optional[float] = None
    estimated_cost_professional_cad: Optional[float] = None
    committed_spend_cad: float = 0.0
    
    # Execution
    diy_guide_id: Optional[str] = Field(None, description="Reference to generated DIY guide")
    current_step: int = 0
    steps_completed: List[int] = Field(default_factory=list)
    
    # Agent Metadata
    agent_reasoning_log: List[Dict] = Field(default_factory=list, description="Chain-of-thought history")
    
    class Config:
        """Pydantic configuration"""
        use_enum_values = True
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }
    
    def advance_phase(self, new_phase: ProjectPhase) -> None:
        """Transition to next phase with validation"""
        phase_order = list(ProjectPhase)
        
        if phase_order.index(new_phase) <= phase_order.index(self.current_phase):
            raise ValueError(f"Cannot move backwards from {self.current_phase} to {new_phase}")
        
        self.phase_history.append({
            "from": self.current_phase.value,
            "to": new_phase.value,
            "timestamp": datetime.utcnow().isoformat()
        })
        self.current_phase = new_phase
        self.updated_at = datetime.utcnow()
    
    def log_agent_action(self, agent_name: str, action: str, data: Optional[Dict] = None) -> None:
        """Record agent decision for observability"""
        self.agent_reasoning_log.append({
            "timestamp": datetime.utcnow().isoformat(),
            "agent": agent_name,
            "action": action,
            "data": data or {}
        })
        self.updated_at = datetime.utcnow()
    
    def get_remaining_budget(self) -> float:
        """Calculate how much budget is left"""
        if self.budget_cap_cad is None:
            return float('inf')
        return self.budget_cap_cad - self.committed_spend_cad


# ============================================================================
# User-Driven Feature Models (Based on 953 Customer Interviews)
# ============================================================================

class UrgencyLevel(str, Enum):
    """Urgency classification based on customer research"""
    IMMEDIATE = "immediate"      # Safety hazard - call now
    HOURS_24 = "24_hours"        # Worsening fast - book today
    THIS_WEEK = "this_week"      # Manageable - schedule soon
    PLANNING = "planning"        # Non-urgent - take time


class SafetyCategory(str, Enum):
    """Safety hazard categories"""
    ELECTRICAL = "electrical"
    STRUCTURAL = "structural"
    WATER = "water"
    FIRE = "fire"
    HEALTH = "health"
    NONE = "none"


class UrgencyAssessment(BaseModel):
    """
    Urgency triage assessment result.
    
    Addresses customer pain point: "Do I need to call immediately or can this wait?"
    Based on analysis of 953 customer conversations.
    """
    urgency_level: UrgencyLevel
    safety_category: SafetyCategory
    safety_concern: bool
    
    reasoning: str
    immediate_action: str
    can_wait_because: Optional[str] = None
    
    cost_estimate: Dict[str, str]  # emergency_call, scheduled, savings_by_waiting
    red_flags: List[str] = Field(default_factory=list)
    safe_to_diy: bool = False
    
    grounded_sources: List[Dict[str, str]] = Field(default_factory=list)
    assessed_at: datetime = Field(default_factory=datetime.utcnow)
    
    class Config:
        use_enum_values = True


class DIYFeasibility(BaseModel):
    """
    DIY feasibility assessment (for DIY Enthusiast persona).
    
    Addresses: "Watched 5 YouTube videos, still don't know if I can DIY"
    """
    difficulty_score: int = Field(ge=1, le=10, description="1=easy, 10=expert-only")
    recommended_path: str  # "Full DIY" | "DIY with pro consult" | "Hire pro"
    
    skill_requirements: List[Dict[str, str]]  # [{"skill": "electrical", "level": "intermediate"}]
    tools_needed: List[Dict[str, Any]]  # [{"tool": "circular saw", "cost": "$150", "rental": "$35/day"}]
    
    time_estimate: Dict[str, str]  # {"beginner": "8-12 hours", "intermediate": "4-6 hours"}
    risk_factors: List[str]  # ["Electrical work requires permit"]
    learning_resources: List[Dict[str, str]] = Field(default_factory=list)
    
    confidence_score: float = Field(ge=0.0, le=1.0, default=0.0)


class CostTransparency(BaseModel):
    """
    Cost breakdown with market comparison (for Cost Validator persona).
    
    Addresses: "Am I being overcharged? Is $3,500 fair?"
    """
    your_quote: Dict[str, str]  # {"materials": "$1,200", "labor": "$2,000", "total": "$3,500"}
    
    market_comparison: Dict[str, str]  # {"low_end": "$2,800", "mid_range": "$3,500"}
    price_breakdown_per_unit: str  # "$29/sqft (market avg: $25-35/sqft)"
    
    red_flags: List[str] = Field(default_factory=list)  # ["Labor rate 30% above market"]
    trust_score: float = Field(ge=0.0, le=1.0, default=0.0)
    
    savings_opportunities: List[Dict[str, str]] = Field(default_factory=list)
    grounded_sources: List[Dict[str, str]] = Field(default_factory=list)

