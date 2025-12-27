from pydantic import BaseModel, Field
from typing import List, Dict, Optional, Any
from datetime import datetime
import uuid

class Message(BaseModel):
    role: str  # "user", "assistant", "system"
    content: str
    timestamp: float = Field(default_factory=lambda: datetime.now().timestamp())
    images: Optional[List[str]] = None  # List of image IDs or URLs
    image_analysis: Optional[Dict[str, Any]] = None  # Store analysis results for context persistence

class ProjectState(BaseModel):
    current_phase: str = "planning"  # planning, materials, demolition, construction, finishing, complete
    completed_steps: List[int] = []
    current_step_index: int = 0
    inventory: List[str] = []  # List of acquired materials/tools
    budget_spent: float = 0.0
    last_updated: float = Field(default_factory=lambda: datetime.now().timestamp())

class ProjectSession(BaseModel):
    session_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    project_name: str = "New Project"
    project_type: str = "general"
    created_at: float = Field(default_factory=lambda: datetime.now().timestamp())
    updated_at: float = Field(default_factory=lambda: datetime.now().timestamp())
    
    # Conversation History
    messages: List[Message] = []
    
    # Project Context
    state: ProjectState = Field(default_factory=ProjectState)
    dimensions: Optional[Dict[str, Any]] = None
    guide_data: Optional[Dict[str, Any]] = None  # The generated DIY guide
    
    # Reference Images (e.g., style inspiration, before photos)
    reference_images: List[Dict[str, Any]] = []
    
    # Token Usage & Cost Tracking (P1)
    total_tokens_used: int = 0
    total_cost_usd: float = 0.0
    guides_generated: int = 0
    
    # Session Management (P1)
    last_activity_time: float = Field(default_factory=lambda: datetime.now().timestamp())
    
    def add_message(self, role: str, content: str, images: Optional[List[str]] = None):
        self.messages.append(Message(role=role, content=content, images=images))
        self.updated_at = datetime.now().timestamp()
        self.last_activity_time = datetime.now().timestamp()  # Track activity for session timeout

    def update_state(self, **kwargs):
        for key, value in kwargs.items():
            if hasattr(self.state, key):
                setattr(self.state, key, value)
        self.state.last_updated = datetime.now().timestamp()
        self.updated_at = datetime.now().timestamp()
