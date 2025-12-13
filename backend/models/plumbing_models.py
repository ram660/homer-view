"""
Pydantic models for PlumbingDiagnosticAgent.
Defines data structures for sessions, diagnosis, repair guides, and safety assessments.
"""

from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
from enum import Enum


class ProblemType(str, Enum):
    """Common plumbing problem categories."""
    CLOG = "clog"
    LEAK = "leak"
    BROKEN_FIXTURE = "broken_fixture"
    RUNNING_TOILET = "running_toilet"
    LOW_PRESSURE = "low_pressure"
    NOISY_PIPES = "noisy_pipes"
    INSTALLATION = "installation"
    OTHER = "other"


class RiskLevel(str, Enum):
    """Safety risk assessment levels."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class FixtureType(str, Enum):
    """Types of plumbing fixtures."""
    KITCHEN_SINK = "kitchen_sink"
    BATHROOM_SINK = "bathroom_sink"
    TOILET = "toilet"
    BATHTUB = "bathtub"
    SHOWER = "shower"
    FAUCET = "faucet"
    WATER_HEATER = "water_heater"
    GARBAGE_DISPOSAL = "garbage_disposal"
    DISHWASHER = "dishwasher"
    WASHING_MACHINE = "washing_machine"
    PIPE = "pipe"
    VALVE = "valve"
    DRAIN = "drain"
    OTHER = "other"


class ImageData(BaseModel):
    """Uploaded image with analysis metadata."""
    image_id: str
    image_bytes: Optional[bytes] = None
    image_url: Optional[str] = None
    uploaded_at: datetime
    analysis_result: Optional[Dict[str, Any]] = None
    components_identified: List[str] = []


class Message(BaseModel):
    """Conversation message."""
    role: str  # "user" or "assistant"
    content: str
    images: List[str] = []  # Image IDs
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class UserContext(BaseModel):
    """User information collected during conversation."""
    skill_level: Optional[str] = None  # "beginner", "intermediate", "advanced"
    house_age: Optional[int] = None
    house_type: Optional[str] = None  # "house", "apartment", "condo"
    location: Optional[str] = None
    tools_available: List[str] = []
    previous_attempts: List[str] = []
    budget_constraint: Optional[str] = None


class ComponentIdentification(BaseModel):
    """Identified plumbing component from image."""
    component_type: str  # "P-trap", "shut-off valve", "faucet cartridge"
    material: Optional[str] = None  # "PVC", "copper", "galvanized"
    condition: Optional[str] = None  # "good", "corroded", "damaged"
    confidence: float  # 0.0-1.0
    bounding_box: Optional[Dict[str, int]] = None  # {"x": 0, "y": 0, "width": 0, "height": 0}


class DiagnosisResult(BaseModel):
    """Result of plumbing problem diagnosis."""
    problem_type: ProblemType
    fixture_type: Optional[FixtureType] = None
    severity: int = Field(ge=1, le=10)  # 1=minor, 10=critical
    components_identified: List[ComponentIdentification] = []
    likely_cause: str
    diy_feasible: bool
    confidence: float = Field(ge=0.0, le=1.0)
    notes: Optional[str] = None


class RepairStep(BaseModel):
    """Individual repair instruction step."""
    step_number: int
    instruction: str
    safety_warning: Optional[str] = None
    tool_required: Optional[str] = None
    image_reference: Optional[str] = None  # Reference to uploaded image
    estimated_time_minutes: Optional[int] = None


class Tool(BaseModel):
    """Tool required for repair."""
    name: str
    required: bool = True  # vs optional/alternative
    estimated_cost: Optional[float] = None
    rental_option: bool = False
    home_depot_url: Optional[str] = None
    lowes_url: Optional[str] = None


class Material(BaseModel):
    """Material/part required for repair."""
    name: str
    quantity: str  # "1", "2 feet", "as needed"
    estimated_cost: Optional[float] = None
    alternatives: List[str] = []
    home_depot_url: Optional[str] = None
    lowes_url: Optional[str] = None


class YouTubeVideo(BaseModel):
    """Recommended YouTube tutorial."""
    title: str
    url: str
    channel: str
    duration_minutes: int
    views: int
    relevance_score: float  # 0.0-1.0
    thumbnail_url: Optional[str] = None


class RepairGuide(BaseModel):
    """Complete repair guidance package."""
    title: str
    summary: str
    steps: List[RepairStep]
    tools_needed: List[Tool]
    materials_needed: List[Material]
    youtube_tutorials: List[YouTubeVideo] = []
    time_estimate_minutes: int
    difficulty: int = Field(ge=1, le=10)  # 1=very easy, 10=expert only
    cost_estimate_low: Optional[float] = None
    cost_estimate_high: Optional[float] = None
    safety_warnings: List[str] = []
    success_criteria: Optional[str] = None
    troubleshooting_tips: List[str] = []


class SafetyAssessment(BaseModel):
    """Safety risk assessment for repair."""
    risk_level: RiskLevel
    hazards: List[str] = []  # "gas_line", "electrical", "structural", "asbestos"
    requires_professional: bool
    emergency_actions: List[str] = []  # For active emergencies
    ppe_required: List[str] = []  # "gloves", "goggles", "respirator"
    warnings: List[str] = []
    when_to_call_pro: Optional[str] = None


class PlumbingSession(BaseModel):
    """Complete plumbing diagnostic conversation session."""
    session_id: str
    user_id: str
    messages: List[Message] = []
    images: List[ImageData] = []
    diagnosis: Optional[DiagnosisResult] = None
    repair_guide: Optional[RepairGuide] = None
    safety_assessment: Optional[SafetyAssessment] = None
    user_context: UserContext = Field(default_factory=UserContext)
    current_state: str = "active"  # "active", "diagnosed", "repair_provided", "completed"
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }
