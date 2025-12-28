"""
Base Workflow Service - Shared functionality for all workflow services

Provides common patterns:
- Standardized LLM calls with error handling
- Grounded search with source validation
- Parallel execution support
- Consistent JSON extraction and validation
"""

import logging
import asyncio
from typing import Dict, Any, Optional, List, Callable, Tuple
from abc import ABC, abstractmethod

import google.generativeai as genai
from google import genai as genai_sdk
from google.genai import types

from adk_config import get_gemini_client
from config import settings
from utils.json_parser import extract_json_from_response
from utils.gemini_generate_config import build_generate_config

# Opik observability
from services.opik_service import get_opik_service, track

logger = logging.getLogger(__name__)


class WorkflowError(Exception):
    """Base exception for workflow errors"""
    pass


class GroundingFailedError(WorkflowError):
    """Raised when grounded search fails to find sources"""
    pass


class ValidationError(WorkflowError):
    """Raised when LLM response doesn't match expected schema"""
    pass


class BaseWorkflowService(ABC):
    """
    Base class for all workflow services.
    
    Provides:
    - Standardized LLM calls
    - Grounded search with validation
    - Parallel execution helpers
    - Error handling utilities
    """
    
    def __init__(self):
        """Initialize Gemini clients with Opik observability"""
        # Initialize base Gemini clients
        self.gemini_client = get_gemini_client()
        base_genai_sdk_client = genai_sdk.Client(api_key=settings.gemini_api_key)
        genai.configure(api_key=settings.gemini_api_key)
        self.model = genai.GenerativeModel('gemini-2.0-flash-exp')
        
        # Wrap with Opik observability
        service_name = self.__class__.__name__
        opik_service = get_opik_service()
        self.genai_sdk_client = opik_service.wrap_genai_client(
            base_genai_sdk_client,
            project_name=f"homerview-{service_name.lower()}"
        )
        
        logger.info(f"✅ {service_name} initialized with BaseWorkflowService + Opik observability")
    
    async def _llm_call(
        self,
        prompt: str,
        temperature: float = 0.3,
        max_output_tokens: int = 32768,
        thinking_budget: int = 0,
        fallback: Optional[Dict[str, Any]] = None,
        step_name: str = "LLM call"
    ) -> Dict[str, Any]:
        """
        Standardized LLM call with error handling.
        
        Args:
            prompt: The prompt to send
            temperature: Temperature for generation (0.0-1.0)
            max_output_tokens: Maximum tokens in response
            thinking_budget: Thinking budget for reasoning
            fallback: Fallback response if parsing fails
            step_name: Name of step for logging
            
        Returns:
            Parsed JSON response or fallback
        """
        try:
            logger.info(f"🤖 {step_name}...")
            
            response = await asyncio.to_thread(
                self.gemini_client.models.generate_content,
                model=settings.gemini_model,
                contents=prompt,
                config=build_generate_config(
                    temperature=temperature,
                    thinking_budget=thinking_budget,
                    max_output_tokens=max_output_tokens
                )
            )
            
            result = extract_json_from_response(
                response.text,
                fallback or {}
            )
            
            logger.info(f"✅ {step_name} completed")
            return result
            
        except Exception as e:
            logger.error(f"❌ {step_name} failed: {e}", exc_info=True)
            if fallback is not None:
                logger.warning(f"⚠️ Using fallback for {step_name}")
                return fallback
            raise WorkflowError(f"{step_name} failed: {e}")
    
    async def _grounded_search(
        self,
        prompt: str,
        step_name: str = "Grounded search",
        fallback: Optional[Dict[str, Any]] = None,
        min_sources: int = 1
    ) -> Dict[str, Any]:
        """
        Standardized grounded search with source validation.
        
        Args:
            prompt: Search prompt with clear instructions
            step_name: Name for logging
            fallback: Fallback if search fails
            min_sources: Minimum number of sources required
            
        Returns:
            Response with grounded data or fallback
            
        Raises:
            GroundingFailedError: If grounding fails and no fallback
        """
        try:
            logger.info(f"🔍 {step_name}...")
            
            config = types.GenerateContentConfig(
                tools=[types.Tool(google_search=types.GoogleSearch())]
            )
            
            def search():
                return self.genai_sdk_client.models.generate_content(
                    model="gemini-2.0-flash-exp",
                    contents=prompt,
                    config=config
                )
            
            response = await asyncio.to_thread(search)
            
            # Validate grounding
            source_count = 0
            if hasattr(response, 'candidates') and response.candidates:
                candidate = response.candidates[0]
                if hasattr(candidate, 'grounding_metadata') and candidate.grounding_metadata:
                    grounding_chunks = candidate.grounding_metadata.grounding_chunks
                    if grounding_chunks:
                        source_count = len(grounding_chunks)
                        logger.info(f"✅ {step_name} grounded in {source_count} sources")
            
            if source_count < min_sources:
                logger.warning(f"⚠️ {step_name} found only {source_count} sources (min: {min_sources})")
                if fallback is None:
                    raise GroundingFailedError(f"Insufficient sources: {source_count} < {min_sources}")
            
            # Extract response
            response_text = response.text if hasattr(response, 'text') else str(response)
            result = extract_json_from_response(response_text, fallback or {})
            
            return result
            
        except Exception as e:
            logger.error(f"❌ {step_name} failed: {e}", exc_info=True)
            if fallback is not None:
                logger.warning(f"⚠️ Using fallback for {step_name}")
                return fallback
            raise GroundingFailedError(f"{step_name} failed: {e}")
    
    async def _parallel_llm_calls(
        self,
        calls: List[Tuple[str, Callable, Dict[str, Any]]]
    ) -> Dict[str, Any]:
        """
        Execute multiple LLM calls in parallel.
        
        Args:
            calls: List of (name, callable, kwargs) tuples
                   Each callable should be an async function
                   
        Returns:
            Dict mapping call names to their results
            
        Example:
            results = await self._parallel_llm_calls([
                ("materials", self._research_materials, {"analysis": analysis}),
                ("labor", self._estimate_labor, {"analysis": analysis}),
                ("tools", self._calculate_tools, {"analysis": analysis})
            ])
            # Access: results["materials"], results["labor"], etc.
        """
        logger.info(f"⚡ Running {len(calls)} calls in parallel...")
        
        async def run_call(name: str, func: Callable, kwargs: Dict) -> Tuple[str, Any]:
            try:
                result = await func(**kwargs)
                return (name, result)
            except Exception as e:
                logger.error(f"❌ Parallel call '{name}' failed: {e}")
                return (name, None)
        
        # Execute all calls concurrently
        results = await asyncio.gather(*[
            run_call(name, func, kwargs)
            for name, func, kwargs in calls
        ])
        
        # Convert to dict
        result_dict = {name: result for name, result in results}
        
        successful = sum(1 for r in result_dict.values() if r is not None)
        logger.info(f"✅ Parallel execution complete: {successful}/{len(calls)} succeeded")
        
        return result_dict
    
    def _create_research_error_response(
        self,
        item_description: str,
        resource_links: List[Dict[str, str]]
    ) -> Dict[str, Any]:
        """
        Create standardized error response when research fails.
        
        Args:
            item_description: What was being researched
            resource_links: List of {'name': str, 'url': str, 'description': str}
            
        Returns:
            Consistent error response structure
        """
        return {
            "error": f"Unable to find current data for {item_description}",
            "manual_research_required": True,
            "message": f"We couldn't find accurate information for {item_description}. Please use the resources below to research manually.",
            "recommended_resources": resource_links,
            "confidence_level": "low"
        }
    
    def _validate_response_structure(
        self,
        response: Dict[str, Any],
        required_keys: List[str]
    ) -> bool:
        """
        Validate that response has required keys.
        
        Args:
            response: Response to validate
            required_keys: List of required key names
            
        Returns:
            True if valid, False otherwise
        """
        if not isinstance(response, dict):
            return False
            
        missing_keys = [key for key in required_keys if key not in response]
        
        if missing_keys:
            logger.warning(f"⚠️ Response missing keys: {missing_keys}")
            return False
            
        return True
    
    async def _with_progress(
        self,
        func: Callable,
        progress_callback: Optional[Callable] = None,
        message: str = "Processing",
        progress_pct: int = 0
    ) -> Any:
        """
        Execute function with optional progress callback.
        
        Args:
            func: Async function to execute
            progress_callback: Optional callback(message, percent)
            message: Progress message
            progress_pct: Progress percentage (0-100)
            
        Returns:
            Result of func
        """
        if progress_callback:
            await progress_callback(message, progress_pct)
        
        return await func()
    
    @abstractmethod
    async def execute(self, **kwargs) -> Dict[str, Any]:
        """
        Main execution method - must be implemented by subclasses.
        
        This is the primary entry point for the workflow.
        """
        pass


# Singleton instance for shared utilities
_base_workflow_service = None

def get_base_workflow_service() -> BaseWorkflowService:
    """Get shared BaseWorkflowService instance for utilities"""
    global _base_workflow_service
    if _base_workflow_service is None:
        # Create minimal implementation for utility usage
        class UtilityWorkflowService(BaseWorkflowService):
            async def execute(self, **kwargs):
                raise NotImplementedError("Utility service not meant for execution")
        _base_workflow_service = UtilityWorkflowService()
    return _base_workflow_service
