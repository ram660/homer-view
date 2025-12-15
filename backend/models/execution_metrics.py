"""
Database models for execution log analytics

Stores aggregated workflow metrics for long-term analysis and dashboards.
"""

from sqlalchemy import Column, String, Float, Integer, Boolean, JSON, DateTime
from sqlalchemy.ext.declarative import declarative_base
from datetime import datetime

Base = declarative_base()


class WorkflowMetric(Base):
    """Aggregated metrics for transformation workflows."""
    
    __tablename__ = "workflow_metrics"
    
    id = Column(String, primary_key=True)
    session_id = Column(String, index=True, nullable=False)
    
    # Workflow type
    workflow_type = Column(String, index=True)  # "transformation", "adk_guide", etc.
    
    # Transformation specific
    style = Column(String, index=True)
    user_prompt = Column(String)
    project_type = Column(String)
    
    # Timing metrics
    started_at = Column(DateTime, index=True)
    completed_at = Column(DateTime)
    total_duration_seconds = Column(Float)
    
    # Status
    completed = Column(Boolean, default=False, index=True)
    error_occurred = Column(Boolean, default=False)
    error_type = Column(String)
    error_message = Column(String)
    
    # Image metrics
    input_image_size_bytes = Column(Integer)
    output_image_size_bytes = Column(Integer)
    
    # AI metrics
    llm_calls_count = Column(Integer, default=0)
    image_gen_calls_count = Column(Integer, default=0)
    total_tokens_used = Column(Integer, default=0)
    
    # Performance metrics
    image_generation_duration_seconds = Column(Float)
    llm_processing_duration_seconds = Column(Float)
    
    # Additional metadata
    metadata_json = Column(JSON)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class UserBehaviorMetric(Base):
    """User interaction and behavior metrics."""
    
    __tablename__ = "user_behavior_metrics"
    
    id = Column(String, primary_key=True)
    user_id = Column(String, index=True)
    session_id = Column(String, index=True)
    
    # Session info
    session_started_at = Column(DateTime, index=True)
    session_ended_at = Column(DateTime)
    session_duration_seconds = Column(Float)
    
    # Engagement metrics
    pages_visited = Column(JSON)  # List of page URLs
    actions_taken = Column(JSON)  # List of action types
    total_actions = Column(Integer, default=0)
    
    # Conversion metrics
    started_transformation = Column(Boolean, default=False)
    completed_transformation = Column(Boolean, default=False)
    downloaded_result = Column(Boolean, default=False)
    
    # Style preferences
    styles_tried = Column(JSON)  # List of styles
    favorite_style = Column(String)
    
    # Platform info
    user_agent = Column(String)
    device_type = Column(String)  # "mobile", "tablet", "desktop"
    browser = Column(String)
    
    created_at = Column(DateTime, default=datetime.utcnow)


class AIPerformanceMetric(Base):
    """AI model performance tracking."""
    
    __tablename__ = "ai_performance_metrics"
    
    id = Column(String, primary_key=True)
    session_id = Column(String, index=True)
    
    # Model info
    model_name = Column(String, index=True)
    model_type = Column(String)  # "llm", "image_generation"
    prompt_type = Column(String, index=True)
    
    # Request details
    request_timestamp = Column(DateTime, index=True)
    prompt_length = Column(Integer)
    temperature = Column(Float)
    max_tokens = Column(Integer)
    
    # Response details
    response_timestamp = Column(DateTime)
    response_length = Column(Integer)
    tokens_used = Column(Integer)
    response_time_seconds = Column(Float)
    
    # Quality metrics
    success = Column(Boolean, default=True)
    error_message = Column(String)
    retry_count = Column(Integer, default=0)
    
    # Cost estimation
    estimated_cost_usd = Column(Float)
    
    created_at = Column(DateTime, default=datetime.utcnow)


class ErrorLog(Base):
    """Detailed error tracking for debugging."""
    
    __tablename__ = "error_logs"
    
    id = Column(String, primary_key=True)
    session_id = Column(String, index=True)
    
    # Error details
    error_type = Column(String, index=True)
    error_message = Column(String)
    error_traceback = Column(String)
    
    # Context
    workflow_step = Column(String)
    user_input = Column(JSON)
    system_state = Column(JSON)
    
    # Occurrence
    occurred_at = Column(DateTime, index=True)
    resolved = Column(Boolean, default=False)
    resolution_notes = Column(String)
    
    created_at = Column(DateTime, default=datetime.utcnow)
