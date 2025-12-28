"""
Opik Service - Centralized LLM Observability Integration

This service manages Opik integration for HomerView.AI, providing:
- Wrapped Gemini clients with automatic tracing
- Project-based trace organization
- Graceful fallback if Opik is unavailable
"""
import os
import logging
from typing import Optional
from functools import lru_cache

logger = logging.getLogger(__name__)


class OpikService:
    """Singleton service for managing Opik integration"""
    
    _instance: Optional['OpikService'] = None
    _initialized: bool = False
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        """Initialize Opik service (only once)"""
        if self._initialized:
            return
            
        self.enabled = False
        self.opik_client = None
        self.track_genai = None
        self.track_decorator = None
        
        try:
            # Import Opik modules
            import opik
            from opik.integrations.genai import track_genai
            from opik import track
            
            # Configure Opik
            api_key = os.getenv('OPIK_API_KEY')
            
            if api_key:
                # Configure Opik with API key (workspace auto-detected)
                opik.configure(api_key=api_key)
                
                self.track_genai = track_genai
                self.track_decorator = track
                self.enabled = True
                
                logger.info(f"✅ Opik observability enabled")
            else:
                logger.warning("⚠️ OPIK_API_KEY not found - Opik observability disabled")
                
        except ImportError as e:
            logger.warning(f"⚠️ Opik not installed - LLM observability disabled: {e}")
        except Exception as e:
            logger.error(f"❌ Failed to initialize Opik: {e}")
            
        self._initialized = True
    
    def wrap_genai_client(self, client, project_name: str = "homerview-ai"):
        """
        Wrap a Gemini client with Opik tracing
        
        Args:
            client: google.genai.Client instance
            project_name: Project name for organizing traces
            
        Returns:
            Wrapped client with tracing, or original client if Opik disabled
        """
        if not self.enabled or self.track_genai is None:
            return client
            
        try:
            # Set project name for trace organization
            os.environ['OPIK_PROJECT_NAME'] = project_name
            
            # Wrap client with Opik tracking
            wrapped_client = self.track_genai(client)
            logger.debug(f"🔍 Wrapped Gemini client with Opik tracking - Project: {project_name}")
            return wrapped_client
            
        except Exception as e:
            logger.error(f"❌ Failed to wrap client with Opik: {e}")
            return client
    
    def get_track_decorator(self):
        """
        Get the @track decorator for function-level tracing
        
        Returns:
            @track decorator if enabled, otherwise a no-op decorator
        """
        if self.enabled and self.track_decorator is not None:
            return self.track_decorator
        else:
            # Return a no-op decorator
            def noop_decorator(func):
                return func
            return noop_decorator


# Global instance
@lru_cache(maxsize=1)
def get_opik_service() -> OpikService:
    """Get the singleton OpikService instance"""
    return OpikService()


# Convenience export
track = get_opik_service().get_track_decorator()
