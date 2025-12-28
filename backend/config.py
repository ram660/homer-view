"""
Configuration Module - HomeView AI Platform
Loads environment variables and provides configuration
"""

import os
from typing import Optional, List
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings from environment variables"""
    
    model_config = SettingsConfigDict(
        env_file='.env',
        env_file_encoding='utf-8',
        case_sensitive=False,
        extra='ignore'
    )
    
    # Environment
    environment: str = "local"  # local, development, staging, production
    
    # Google Cloud
    gcp_project_id: str
    gcp_region: str = "us-central1"
    gcp_bucket_name: Optional[str] = None  # Optional - falls back to base64 if not configured
    
    # Vertex AI
    vertex_ai_location: str = "us-central1"
    
    # Gemini API
    gemini_api_key: str
    gemini_model: str = "gemini-2.5-flash"  # Using stable 2.5 Flash (very fast and capable)
    
    # Gemini Image Generation Models  
    gemini_image_model_pro: str = "gemini-3-pro-image-preview"  # Nano Banana Pro (4K) - when available
    gemini_image_model_fast: str = "gemini-2.5-flash-image"  # Nano Banana (1K, fast)
    
    # YouTube API
    youtube_api_key: str = ""
    
    # Gemini thinking (google-genai SDK)
    # NOTE: ThinkingConfig is ONLY supported by Gemini 3 Pro models
    # Gemini 2.5 Flash does NOT support ThinkingConfig - these settings are ignored
    # - Gemini 2.5: ThinkingConfig not supported (will cause API errors if used)
    # - Gemini 3 Pro: use thinking_level ("low"|"high")
    enable_thinking_mode: bool = False  # Disabled for Gemini 2.5 Flash
    gemini_include_thought_summaries: bool = False  # Do not expose chain-of-thought by default
    gemini_thinking_budget_quick: int = 0
    gemini_thinking_budget_medium: int = 1024
    gemini_thinking_budget_deep: int = 4096
    gemini_thinking_level_default: str = "high"
    
    # Image Generation Settings
    imagen_default_resolution: str = "2048x2048"
    imagen_max_resolution: str = "4096x4096"
    imagen_aspect_ratio: str = "1:1"
    
    # Image Storage Strategy
    image_storage_strategy: str = "auto"  # auto, base64, gcs
    image_base64_max_size_kb: int = 500  # Use base64 for images smaller than this
    gcs_signed_url_expiration_days: int = 7  # Signed URLs valid for 7 days
    
    # Database
    database_url: str = "sqlite:///:memory:"  # In-memory SQLite for Cloud Run
    database_pool_size: int = 20
    database_max_overflow: int = 10
    
    # Redis
    redis_url: str = "redis://localhost:6379/0"
    redis_cache_ttl: int = 3600
    
    # Authentication
    jwt_secret_key: str
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    
    # Rate Limiting
    rate_limit_per_minute: int = 10
    rate_limit_per_hour: int = 100
    
    # Neo4j
    neo4j_uri: Optional[str] = None
    neo4j_user: Optional[str] = None
    neo4j_password: Optional[str] = None
    
    # Logging
    log_level: str = "INFO"
    sentry_dsn: Optional[str] = None
    enable_execution_logging: bool = True  # Detailed execution trace logging
    
    # CORS
    frontend_url: str = "http://localhost:3000"
    cors_origins: str = "http://localhost:3000,http://localhost:8000"
    
    # Feature Flags
    enable_image_generation: bool = True
    enable_grounding_search: bool = True
    enable_google_search_grounding: bool = True  # Gemini 3 grounding feature
    enable_cost_estimation: bool = True
    dev_mode: bool = True  # Authentication disabled - open to all users
    
    # Opik Observability
    opik_api_key: Optional[str] = None
    opik_workspace: str = "homerview-ai"
    opik_enabled: bool = True  # Enable/disable Opik observability
    
    # Business Logic
    canadian_tax_rate: float = 0.12
    default_currency: str = "CAD"
    default_location: str = "British Columbia, Canada"
    
    # API Configuration
    api_version: str = "v1"
    api_prefix: str = "/api/v1"
    max_upload_size_mb: int = 10
    max_images_per_analysis: int = 5
    
    # DIY Guide Configuration (Gemini 3 Enhanced)
    max_images_per_diy_project: int = 10
    enable_diy_streaming: bool = True
    diy_context_ttl_seconds: int = 3600
    supported_project_types: List[str] = [
        "kitchen", "bathroom", "garage", "basement",
        "exterior", "flooring", "painting", "general"
    ]

    # Service Timeouts and Retries
    youtube_timeout: float = 60.0  # YouTube API timeout in seconds
    max_tutorial_steps: int = 20  # Maximum tutorial steps to extract
    cache_ttl: int = 3600  # Context cache TTL in seconds
    max_retries: int = 3  # Maximum retries for API calls
    retry_delay: float = 1.0  # Delay between retries in seconds

    # Cost Prediction
    default_labor_rate: float = 75.0  # Default labor rate per hour (CAD)

    # Compliance Loop
    compliance_max_iterations: int = 5  # Maximum compliance check iterations
    compliance_confidence_threshold: float = 0.9  # Minimum confidence to pass

    # Transformation Service
    transformation_timeout: float = 120.0  # Image transformation timeout
    transformation_max_retries: int = 3  # Max retries for transformations

    # Session Management
    session_ttl_seconds: int = 3600  # Session TTL (1 hour)
    session_cleanup_interval: int = 300  # Cleanup old sessions every 5 minutes

    @property
    def cors_origins_list(self) -> list[str]:
        """Get CORS origins as a list"""
        return [origin.strip() for origin in self.cors_origins.split(',')]


# Global settings instance
settings = Settings()
