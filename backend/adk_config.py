"""
Google ADK Configuration for HomeView AI

This module initializes the ADK runtime with:
- Gemini 2.5 Flash model configuration
- Firestore-based session persistence  
- OpenTelemetry tracing for observability
- State scoping (user_, session_, temp_)

Based on Google ADK best practices.
"""

import logging
import os
from typing import Optional
from google.cloud import firestore
from google.genai import Client
from config import settings

logger = logging.getLogger(__name__)


# ============================================================================
# ADK Model Configuration
# ============================================================================

def get_gemini_client(api_version: str = "v1") -> Client:
    """Initialize a Google GenAI client.

    Notes:
        - Text-only flows have historically used `v1`.
        - Some image-generation features (e.g. `response_modalities=['IMAGE']`) may
          require `v1beta` depending on the backend API.
    """
    return Client(
        api_key=settings.gemini_api_key,
        http_options={"api_version": api_version},
    )


def get_gemini_image_client() -> Client:
    """Gemini client configured for image generation/editing."""
    return get_gemini_client(api_version="v1beta")


# Model configurations for different agent types
MODEL_CONFIGS = {
    "default": {
        "model": "gemini-2.5-flash",
        "temperature": 0.7,
        "top_p": 0.95,
        "top_k": 40,
        "max_output_tokens": 8192,
    },
    "creative": {  # For design generation
        "model": "gemini-2.5-flash",
        "temperature": 0.9,
        "top_p": 0.95,
        "max_output_tokens": 8192,
    },
    "precise": {  # For compliance checking
        "model": "gemini-2.5-flash",
        "temperature": 0.1,
        "top_p": 0.9,
        "max_output_tokens": 8192,
    },
    "vision": {  # For image analysis
        "model": "gemini-2.5-flash",
        "temperature": 0.3,
        "top_p": 0.95,
        "max_output_tokens": 4096,
    }
}


# ============================================================================
# Firestore Client
# ============================================================================

_firestore_client: Optional[firestore.Client] = None

def get_firestore_client() -> firestore.Client:
    """
    Get or create Firestore client singleton.
    
    Returns:
        Configured Firestore client
    """
    global _firestore_client
    
    if _firestore_client is None:
        # Check if using emulator
        emulator_host = os.getenv("FIRESTORE_EMULATOR_HOST")
        if emulator_host:
            logger.info(f"Using Firestore emulator at {emulator_host}")
            _firestore_client = firestore.Client(project="demo-project")
        else:
            # Production Firestore
            project_id = settings.gcp_project_id
            if not project_id:
                raise ValueError("GCP_PROJECT_ID must be set for Firestore")
            
            logger.info(f"Initializing Firestore client for project: {project_id}")
            _firestore_client = firestore.Client(project=project_id)
    
    return _firestore_client


# ============================================================================
# Firestore Session Service (Legacy)
# ============================================================================

class FirestoreSessionService:
    """
    ADK-compatible session persistence using Google Cloud Firestore.
    
    This replaces the in-memory session service with durable storage
    that persists across server restarts and enables long-running
    renovation projects (months-long timelines).
    """
    
    def __init__(
        self,
        collection_name: str = "homerview_sessions",
        project_id: Optional[str] = None
    ):
        """
        Initialize Firestore client.
        
        Args:
            collection_name: Firestore collection for sessions
            project_id: GCP project ID (defaults to settings)
        """
        self.project_id = project_id or settings.gcp_project_id
        self.collection_name = collection_name
        
        # Initialize Firestore client
        try:
            self.db = firestore.Client(project=self.project_id)
            logger.info(f"Firestore session service initialized: {self.project_id}/{self.collection_name}")
        except Exception as e:
            logger.error(f"Failed to initialize Firestore: {e}")
            # Fallback to emulator for local development
            if os.getenv("FIRESTORE_EMULATOR_HOST"):
                logger.warning("Using Firestore emulator")
                self.db = firestore.Client(project=self.project_id)
            else:
                raise
    
    async def save_session(self, session_id: str, state: dict) -> None:
        """
        Persist session state to Firestore.
        
        Args:
            session_id: Unique session identifier
            state: Session state dictionary (ProjectState.dict())
        """
        try:
            doc_ref = self.db.collection(self.collection_name).document(session_id)
            
            # Add metadata
            state['_updated_at'] = firestore.SERVER_TIMESTAMP
            
            # Firestore merge to avoid overwriting concurrent updates
            doc_ref.set(state, merge=True)
            
            logger.debug(f"Session saved: {session_id}")
            
        except Exception as e:
            logger.error(f"Failed to save session {session_id}: {e}")
            raise
    
    async def load_session(self, session_id: str) -> Optional[dict]:
        """
        Load session state from Firestore.
        
        Args:
            session_id: Unique session identifier
            
        Returns:
            Session state dictionary or None if not found
        """
        try:
            doc_ref = self.db.collection(self.collection_name).document(session_id)
            doc = doc_ref.get()
            
            if doc.exists:
                logger.debug(f"Session loaded: {session_id}")
                return doc.to_dict()
            else:
                logger.warning(f"Session not found: {session_id}")
                return None
                
        except Exception as e:
            logger.error(f"Failed to load session {session_id}: {e}")
            raise
    
    async def delete_session(self, session_id: str) -> None:
        """
        Delete session from Firestore.
        
        Args:
            session_id: Unique session identifier
        """
        try:
            doc_ref = self.db.collection(self.collection_name).document(session_id)
            doc_ref.delete()
            logger.info(f"Session deleted: {session_id}")
            
        except Exception as e:
            logger.error(f"Failed to delete session {session_id}: {e}")
            raise
    
    async def list_user_sessions(self, user_id: str, limit: int = 50) -> list:
        """
        List all sessions for a user.
        
        Args:
            user_id: User identifier
            limit: Maximum number of sessions to return
            
        Returns:
            List of session dictionaries
        """
        try:
            query = (
                self.db.collection(self.collection_name)
                .where('user_id', '==', user_id)
                .order_by('_updated_at', direction=firestore.Query.DESCENDING)
                .limit(limit)
            )
            
            sessions = []
            for doc in query.stream():
                session_data = doc.to_dict()
                session_data['session_id'] = doc.id
                sessions.append(session_data)
            
            logger.debug(f"Found {len(sessions)} sessions for user {user_id}")
            return sessions
            
        except Exception as e:
            logger.error(f"Failed to list sessions for user {user_id}: {e}")
            raise


# ============================================================================
# State Scoping Utilities
# ============================================================================

class StateScope:
    """
    Utilities for managing state scope prefixes.
    
    ADK best practice: use prefixes to distinguish state lifetimes
    - user_*: Persists across all projects for a user
    - session_*: Persists only for current renovation project
    - temp_*: Ephemeral, cleared after each agent turn
    """
    
    @staticmethod
    def user_key(key: str) -> str:
        """Create user-scoped key"""
        return f"user_{key}"
    
    @staticmethod
    def session_key(key: str) -> str:
        """Create session-scoped key"""
        return f"session_{key}"
    
    @staticmethod
    def temp_key(key: str) -> str:
        """Create temporary key"""
        return f"temp_{key}"
    
    @staticmethod
    def is_user_scoped(key: str) -> bool:
        """Check if key is user-scoped"""
        return key.startswith("user_")
    
    @staticmethod
    def is_session_scoped(key: str) -> bool:
        """Check if key is session-scoped"""
        return key.startswith("session_")
    
    @staticmethod
    def is_temp(key: str) -> bool:
        """Check if key is temporary"""
        return key.startswith("temp_")


# ============================================================================
# Observability Setup
# ============================================================================

def setup_observability():
    """
    Initialize OpenTelemetry tracing for ADK agents.
    
    This enables monitoring of:
    - Agent decision chains
    - Tool invocations
    - Model inference times
    - State mutations
    """
    try:
        from opentelemetry import trace
        from opentelemetry.sdk.trace import TracerProvider
        from opentelemetry.sdk.trace.export import BatchSpanProcessor, ConsoleSpanExporter
        from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter
        
        # Set up tracer provider
        provider = TracerProvider()
        trace.set_tracer_provider(provider)
        
        # Console exporter for local development
        if settings.environment == "local":
            console_exporter = ConsoleSpanExporter()
            provider.add_span_processor(BatchSpanProcessor(console_exporter))
            logger.info("OpenTelemetry console exporter enabled")
        
        # OTLP exporter for production (e.g., to Google Cloud Trace)
        if os.getenv("OTEL_EXPORTER_OTLP_ENDPOINT"):
            otlp_exporter = OTLPSpanExporter()
            provider.add_span_processor(BatchSpanProcessor(otlp_exporter))
            logger.info("OpenTelemetry OTLP exporter enabled")
        
    except ImportError:
        logger.warning("OpenTelemetry not installed, skipping observability setup")
    except Exception as e:
        logger.error(f"Failed to setup observability: {e}")


# ============================================================================
# Singleton Instances
# ============================================================================

# Global session service instance
_firestore_service: Optional[FirestoreSessionService] = None


def get_firestore_service() -> FirestoreSessionService:
    """Get or create Firestore session service singleton"""
    global _firestore_service
    
    if _firestore_service is None:
        _firestore_service = FirestoreSessionService()
    
    return _firestore_service


# Initialize observability on module import
setup_observability()


# ============================================================================
# Configuration Summary
# ============================================================================

logger.info("=" * 80)
logger.info("ADK Configuration Loaded")
logger.info(f"  Model: gemini-2.5-flash")
logger.info(f"  Session Storage: Firestore ({settings.gcp_project_id})")
logger.info(f"  Observability: {'Enabled' if os.getenv('OTEL_EXPORTER_OTLP_ENDPOINT') else 'Console Only'}")
logger.info("=" * 80)
