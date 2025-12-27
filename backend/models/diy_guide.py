from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field
from datetime import datetime
from .youtube_video import YouTubeVideo

# ============================================================================
# Gemini 3 Enhanced Models - Multi-Image, Dimensions, Thinking Process
# ============================================================================

class ProjectDimensions(BaseModel):
    """Extracted dimensions from multi-image analysis"""
    room_length_m: Optional[float] = Field(None, description="Room length in meters")
    room_width_m: Optional[float] = Field(None, description="Room width in meters")
    ceiling_height_m: Optional[float] = Field(None, description="Ceiling height in meters")
    wall_areas_sqm: Optional[Dict[str, float]] = Field(None, description="Wall areas by name (e.g., 'north_wall': 15.5)")
    total_area_sqm: Optional[float] = Field(None, description="Total project area in square meters")
    measurements_confidence: float = Field(0.0, description="Confidence score 0-1 for dimension accuracy")
    measurement_method: str = Field("proportional_analysis", description="Method used: proportional_analysis, reference_object, user_provided")
    reference_objects: Optional[List[str]] = Field(None, description="Objects used for scale (e.g., 'standard_door', 'outlet')")
    notes: Optional[str] = Field(None, description="Additional measurement notes or warnings")

class ImageContext(BaseModel):
    """Context for each image in multi-image analysis"""
    image_index: int = Field(..., description="Index of image in the uploaded array")
    angle_description: str = Field(..., description="View angle: front, side, top, detail, overview")
    detected_features: List[str] = Field(default_factory=list, description="Key features detected in this image")
    spatial_reference: Optional[str] = Field(None, description="Spatial relationship to other images")
    quality_score: float = Field(1.0, description="Image quality 0-1 for analysis reliability")
    dimensions_extracted: bool = Field(False, description="Whether dimensions were extracted from this image")

class ThinkingStep(BaseModel):
    """Represents one step in the AI's chain-of-thought process"""
    phase: str = Field(..., description="Phase: analyzing, researching, calculating, generating, verifying")
    reasoning: str = Field(..., description="What the AI is thinking/doing")
    timestamp: float = Field(..., description="Unix timestamp when this thought occurred")
    progress: float = Field(0.0, description="Overall progress 0-1")
    sources_consulted: Optional[List[str]] = Field(None, description="URLs or references checked during this step")
    confidence: Optional[float] = Field(None, description="Confidence in this reasoning step")

class GeneratedUIComponent(BaseModel):
    """Dynamically generated UI component (Gemini 3 Generative UI)"""
    component_type: str = Field(..., description="calculator, timeline, checklist, comparison, interactive_diagram")
    title: str = Field(..., description="Component title")
    html_code: str = Field(..., description="Generated HTML/CSS code")
    javascript_code: Optional[str] = Field(None, description="Generated JavaScript for interactivity")
    description: str = Field(..., description="What this component does")
    inputs: Optional[Dict[str, Any]] = Field(None, description="Expected inputs and defaults")
    output_format: Optional[str] = Field(None, description="What output this component produces")

class SafetyHazard(BaseModel):
    type: str = Field(..., description="Type of hazard (chemical, physical, electrical, etc.)")
    description: str = Field(..., description="Detailed description of the hazard")
    severity: str = Field(..., description="Severity level: low, medium, high, critical")
    precautions: List[str] = Field(..., description="List of precautions to take")
    coordinates: Optional[List[int]] = Field(None, description="[x, y, w, h] bounding box if localized in image")

class Tool(BaseModel):
    name: str
    purpose: Optional[str] = None  # Optional since LLM might not always include it
    is_essential: Optional[bool] = True  # Default to True, handle edge cases
    rental_option: Optional[str] = None
    
    @classmethod
    def model_validate(cls, obj):
        """Custom validation to handle LLM outputs for is_essential"""
        if isinstance(obj, dict) and 'is_essential' in obj:
            val = obj['is_essential']
            if isinstance(val, str):
                # Try to parse string responses
                if val.lower() in ['yes', 'true', 'essential', 'required']:
                    obj['is_essential'] = True
                elif val.lower() in ['no', 'false', 'optional', 'not essential']:
                    obj['is_essential'] = False
                else:
                    # For ambiguous responses like "depends on...", default to True
                    obj['is_essential'] = True
        return super().model_validate(obj)

class SupplierLink(BaseModel):
    name: str  # "Home Depot Canada"
    url: str  # Direct product URL
    price: Optional[float] = None
    in_stock: bool = False
    logo_url: Optional[str] = None

class PriceSource(BaseModel):
    retailer: str
    url: str
    price: float
    timestamp: str  # ISO format

class Material(BaseModel):
    """Material item with pricing and sourcing"""
    item: str
    quantity: str
    purpose: Optional[str] = None  # Optional since LLM might not always include it
    estimated_cost: Optional[float] = None  # LLM estimate (fallback)

    # Real-time pricing (NEW - Phase 3)
    actual_price_range: Optional[Dict[str, float]] = None  # {min, max, avg}
    supplier_links: List[SupplierLink] = []  # Buy now links
    price_sources: List[PriceSource] = []  # Price verification

    # Code Execution (NEW - Gemini-Native MVP)
    calculation_code: Optional[str] = None  # Python code used for calculation
    calculation_result: Optional[str] = None  # Execution result
    calculation_method: Optional[str] = None  # "code_execution" or "llm_estimate"
    
    @classmethod
    def __get_validators__(cls):
        yield cls.validate_material
    
    @classmethod
    def validate_material(cls, v):
        """Allow string inputs and convert them to Material format"""
        if isinstance(v, str):
            # Convert string to Material dict
            return cls(
                item=v,
                quantity="As needed",
                purpose="For the project"
            )
        elif isinstance(v, dict):
            return cls(**v)
        return v
    
    last_price_update: Optional[str] = None  # ISO timestamp
    availability: str = "Unknown"  # "Available", "Limited", "Out of Stock"

# NEW: Professional DIY Guide Standards

class ToolItem(BaseModel):
    """Tool with rental/alternative options"""
    name: str
    required: bool = True
    alternative: Optional[str] = Field(None, description="Alternative tool if primary not available")
    can_rent: bool = False
    rental_cost_per_day: Optional[float] = None
    purchase_cost_range: Optional[str] = Field(None, description="e.g., '$300-800'")
    recommendation: Optional[str] = Field(None, description="e.g., 'Rent unless doing multiple projects'")

class SafetyGear(BaseModel):
    """Safety equipment item"""
    name: str
    required: bool = True
    note: Optional[str] = Field(None, description="When/why needed")

class ThingsYouNeed(BaseModel):
    """Complete materials, tools, and safety gear needed BEFORE starting"""
    materials: List[Material]
    tools: List[ToolItem]
    safety_equipment: List[SafetyGear]
    estimated_total_cost: Optional[float] = None

class CodeRequirement(BaseModel):
    """Building code requirement"""
    code_reference: str = Field(..., description="e.g., 'NEC 210.8' or 'IRC P2713'")
    requirement: str = Field(..., description="What the code requires")
    why_it_matters: str = Field(..., description="Safety/legal reason")

class Step(BaseModel):
    step_number: int
    title: str = Field(..., description="Action-oriented title like 'Install Tack Strips' not 'Installing'")
    estimated_time_minutes: int
    difficulty: str = Field(..., description="easy, medium, hard, expert")
    instructions: List[str] = Field(..., description="NUMBERED sub-steps (not bullets) - 3-6 per step")
    why_it_matters: str
    safety_warnings: List[str]
    tools_needed: List[str]
    materials_needed: Optional[List[str]] = Field(default_factory=list, description="Materials needed for this specific step")
    common_mistakes: List[str]
    pro_tips: List[str]
    
    # NEW PROFESSIONAL STANDARDS
    visual_checkpoint: Optional[str] = Field(None, description="What success looks like before moving to next step")
    code_requirements: Optional[List[CodeRequirement]] = Field(default_factory=list, description="Building codes relevant to this step")
    image_descriptions: Optional[List[str]] = Field(default_factory=list, description="Describe what images should show for this step")
    
    # Existing fields
    visual_cue: Optional[str] = Field(None, description="Description of what the result should look like")
    image_prompt: Optional[str] = Field(None, description="Prompt to generate the progress image for this step")
    generated_image_url: Optional[str] = Field(None, description="URL/base64 of generated step visualization")
    video_tutorial_url: Optional[str] = Field(None, description="Relevant YouTube tutorial for this step")
    interactive_component: Optional[GeneratedUIComponent] = Field(None, description="Generated UI component for this step")

class DIYGuide(BaseModel):
    """Complete DIY guide with Gemini 3 enhancements"""
    title: str
    summary: str
    project_type: str = Field("general", description="kitchen, garage, basement, bathroom, exterior, etc.")
    total_time_minutes: int
    difficulty_level: int = Field(..., description="1-10 scale")
    estimated_cost_diy: float
    estimated_cost_professional: float
    
    # Multi-image context
    source_images: Optional[List[ImageContext]] = Field(None, description="Context for each uploaded image")
    dimensions: Optional[ProjectDimensions] = Field(None, description="Extracted project dimensions")
    
    # Before/After Transformation (NEW)
    transformation_before_image: Optional[str] = Field(None, description="Original uploaded image (base64)")
    transformation_after_image: Optional[str] = Field(None, description="AI-generated transformation showing completed project (base64)")
    transformation_prompt: Optional[str] = Field(None, description="Description of transformation applied")
    
    # Progress Visualization Images (NEW)
    progress_images: Optional[List[Dict[str, Any]]] = Field(None, description="Mid-way renovation progress images showing demolition, in-progress, near-complete states")
    
    # Safety
    safety_overview: List[SafetyHazard]
    required_ppe: List[str]
    
    # Materials and tools (backwards compatibility)
    tools: List[Tool] = Field(default_factory=list)
    materials: List[Material] = Field(default_factory=list)
    
    # NEW: Things You Need (shown FIRST, before steps)
    things_you_need: Optional[ThingsYouNeed] = None
    
    # NEW: Professional Guidance
    when_to_call_professional: Optional[List[str]] = Field(default_factory=list, description="Situations requiring licensed pro")
    permits_required: bool = False
    permit_details: Optional[str] = Field(None, description="What permits needed and where to get them")
    skill_level_required: Optional[str] = Field(None, description="e.g., 'Beginner-friendly' or 'Intermediate - some experience needed'")
    
    # Steps
    steps: List[Step]
    
    # Quality and troubleshooting
    troubleshooting: List[Dict[str, Any]]
    quality_checks: List[str]
    
    # Research and references
    references: Optional[List[Dict[str, Any]]] = Field(None, description="List of sources/references (YouTube videos with thumbnails, building codes, tutorials)")
    youtube_videos: Optional[List[YouTubeVideo]] = Field(None, description="Enhanced YouTube video references with thumbnails")
    building_codes_checked: Optional[List[str]] = Field(None, description="Building codes verified (e.g., 'BC Fire Code Section 3.4')")
    
    # Gemini 3 features
    thinking_process: Optional[List[ThinkingStep]] = Field(None, description="Chain-of-thought reasoning steps")
    generated_ui_components: Optional[List[GeneratedUIComponent]] = Field(None, description="Interactive components generated for this guide")
    generation_metadata: Optional[Dict[str, Any]] = Field(None, description="Metadata about guide generation (model, timestamp, etc.)")
    
    # Context and memory
    conversation_context: Optional[Dict[str, Any]] = Field(None, description="Conversation history and user preferences")

# ============================================================================
# Streaming Response Models
# ============================================================================

class StreamingUpdate(BaseModel):
    """Update sent during streaming guide generation"""
    type: str = Field(..., description="thinking_update, section_complete, ui_component, image_generated, error")
    phase: Optional[str] = Field(None, description="Current phase of generation")
    message: Optional[str] = Field(None, description="Human-readable status message")
    data: Optional[Dict[str, Any]] = Field(None, description="Payload data for this update")
    progress: float = Field(0.0, description="Overall progress 0-1")
    timestamp: float = Field(default_factory=lambda: datetime.now().timestamp())

class StreamingThinkingUpdate(StreamingUpdate):
    """Specific update for thinking process"""
    type: str = "thinking_update"
    reasoning: str = Field(..., description="What the AI is currently thinking")
    sources_consulted: Optional[List[str]] = None
    confidence: Optional[float] = None

class StreamingSectionComplete(StreamingUpdate):
    """Update when a section is complete"""
    type: str = "section_complete"
    section: str = Field(..., description="materials, tools, steps, safety, etc.")
    data: Dict[str, Any] = Field(..., description="Complete section data")

class StreamingUIComponent(StreamingUpdate):
    """Update when a UI component is generated"""
    type: str = "ui_component"
    component: GeneratedUIComponent = Field(..., description="The generated component")

class StreamingImageGenerated(StreamingUpdate):
    """Update when an image is generated"""
    type: str = "image_generated"
    step_number: Optional[int] = None
    image_url: str = Field(..., description="Base64 or URL of generated image")
    caption: str = Field(..., description="Image caption/description")
