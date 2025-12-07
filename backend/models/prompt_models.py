"""
Prompt Engine Data Models
"""

from enum import Enum
from typing import List, Dict, Optional, Any
from pydantic import BaseModel, Field


class PromptMode(str, Enum):
    """Prompt generation modes based on project type"""
    DIY_ASSEMBLY = "diy_assembly"
    RENOVATION = "renovation"
    TECHNICAL_REPAIR = "technical_repair"
    LANDSCAPING = "landscaping"


class GuideMetadata(BaseModel):
    """Metadata for generated DIY guides"""
    tools_depicted: List[str] = Field(default_factory=list, description="Tools visible in images")
    parts_list: List[Dict[str, str]] = Field(default_factory=list, description="Parts and materials used")
    safety_warnings: List[str] = Field(default_factory=list, description="Safety warnings detected")
    estimated_time: Optional[str] = Field(None, description="Estimated completion time")
    difficulty_level: Optional[str] = Field(None, description="Beginner, Intermediate, Advanced")
    requires_human_review: bool = Field(False, description="Flag for high-risk categories")
    prompt_mode: PromptMode = Field(PromptMode.DIY_ASSEMBLY, description="Prompt mode used")
    building_codes: List[str] = Field(default_factory=list, description="Relevant building codes")
    

class PromptTemplate(BaseModel):
    """Structured prompt template"""
    subject_definition: str = Field(..., description="Anchors the visual entity")
    geometric_constraint: Optional[str] = Field(None, description="Defines spatial logic")
    style_modifier: str = Field(..., description="Enforces clarity and legibility")
    labeling_logic: Optional[str] = Field(None, description="Text rendering instructions")
    negative_prompts: List[str] = Field(default_factory=list, description="Quality control filters")
    
    def compile(self) -> str:
        """Compile template components into final prompt"""
        parts = [self.subject_definition]
        
        if self.geometric_constraint:
            parts.append(self.geometric_constraint)
            
        parts.append(self.style_modifier)
        
        if self.labeling_logic:
            parts.append(self.labeling_logic)
            
        return " ".join(parts)


class ContextCacheInfo(BaseModel):
    """Information about cached context"""
    cache_id: str = Field(..., description="Unique cache identifier")
    session_id: str = Field(..., description="User session ID")
    cached_images: List[str] = Field(default_factory=list, description="Image identifiers")
    materials: List[Dict[str, Any]] = Field(default_factory=list, description="Cached material references")
    created_at: str = Field(..., description="Cache creation timestamp")
    expires_at: str = Field(..., description="Cache expiration timestamp")
    token_count: int = Field(0, description="Estimated token count for cached content")


class SafetyLabel(BaseModel):
    """ANSI Z535 compliant safety label"""
    signal_word: str = Field(..., description="DANGER, WARNING, CAUTION, NOTICE")
    hazard_description: str = Field(..., description="Description of hazard")
    background_color: str = Field(..., description="Red, Orange, Yellow, Blue")
    text_color: str = Field("white", description="Text color")
    symbol: Optional[str] = Field(None, description="Safety symbol identifier")
    position: str = Field("top-right", description="Label position in image")
    
    @property
    def ansi_compliant(self) -> bool:
        """Check if label meets ANSI Z535 standards"""
        valid_combinations = {
            "DANGER": "red",
            "WARNING": "orange",
            "CAUTION": "yellow",
            "NOTICE": "blue"
        }
        return valid_combinations.get(self.signal_word.upper()) == self.background_color.lower()
