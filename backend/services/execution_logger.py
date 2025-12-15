"""
Execution Logger - Comprehensive trace logging for DIY guide generation

Captures complete execution flow:
- All prompts sent to LLMs
- All API requests and responses
- Image generation details
- Timing information
- Session state changes
- Errors and exceptions

Logs are saved per session for easy debugging and analysis.
"""
import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional
from contextlib import contextmanager
import time

logger = logging.getLogger(__name__)


def _is_enabled() -> bool:
    """Check if execution logging is enabled."""
    try:
        from config import settings
        return settings.enable_execution_logging
    except:
        return True  # Default to enabled if config not available


class ExecutionLogger:
    """Logs complete execution trace for a session."""
    
    def __init__(self, session_id: str, log_dir: str = "execution_logs"):
        self.session_id = session_id
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(exist_ok=True)
        
        # Create session-specific log file
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.log_file = self.log_dir / f"{session_id}_{timestamp}.jsonl"
        
        # In-memory trace for quick access
        self.trace: List[Dict[str, Any]] = []
        
        # Start time
        self.start_time = time.time()
        
        self._log_event("session_start", {
            "session_id": session_id,
            "timestamp": datetime.now().isoformat()
        })
    
    def _log_event(self, event_type: str, data: Dict[str, Any]):
        """Log an event to both file and memory."""
        if not _is_enabled():
            return

        event = {
            "event_type": event_type,
            "timestamp": datetime.now().isoformat(),
            "elapsed_seconds": round(time.time() - self.start_time, 2),
            "data": data
        }

        # Add to memory
        self.trace.append(event)

        # Write to file (JSONL format - one JSON object per line)
        try:
            with open(self.log_file, "a", encoding="utf-8") as f:
                f.write(json.dumps(event, ensure_ascii=False, default=self._json_serializer) + "\n")
        except Exception as e:
            logger.error(f"Failed to write execution log: {e}")
    
    def _json_serializer(self, obj):
        """Custom JSON serializer for objects not serializable by default."""
        # Handle Pydantic models
        if hasattr(obj, 'model_dump'):
            return obj.model_dump()
        # Handle dataclasses
        if hasattr(obj, '__dataclass_fields__'):
            import dataclasses
            return dataclasses.asdict(obj)
        # Handle datetime
        if hasattr(obj, 'isoformat'):
            return obj.isoformat()
        # Handle bytes
        if isinstance(obj, bytes):
            return f"<bytes: {len(obj)} bytes>"
        # Fallback to string representation
        return str(obj)

    
    def log_prompt(self, prompt_name: str, prompt_text: str, model: str, 
                   temperature: float = None, max_tokens: int = None):
        """Log a prompt sent to an LLM."""
        self._log_event("llm_prompt", {
            "prompt_name": prompt_name,
            "model": model,
            "temperature": temperature,
            "max_tokens": max_tokens,
            "prompt_length": len(prompt_text),
            "prompt_text": prompt_text
        })
    
    def log_llm_response(self, prompt_name: str, response_text: str, 
                        model: str, tokens_used: int = None):
        """Log a response from an LLM."""
        self._log_event("llm_response", {
            "prompt_name": prompt_name,
            "model": model,
            "response_length": len(response_text),
            "tokens_used": tokens_used,
            "response_text": response_text
        })
    
    def log_image_generation(self, image_type: str, prompt: str, 
                            model: str, result_url: str = None, 
                            result_size_bytes: int = None):
        """Log image generation request and result."""
        self._log_event("image_generation", {
            "image_type": image_type,
            "model": model,
            "prompt_length": len(prompt),
            "prompt": prompt,
            "result_url": result_url,
            "result_size_bytes": result_size_bytes
        })
    
    def log_api_call(self, api_name: str, endpoint: str, 
                     request_data: Dict = None, response_data: Dict = None,
                     status_code: int = None, error: str = None):
        """Log external API call."""
        self._log_event("api_call", {
            "api_name": api_name,
            "endpoint": endpoint,
            "request_data": request_data,
            "response_data": response_data,
            "status_code": status_code,
            "error": error
        })
    
    def log_phase(self, phase_name: str, phase_number: int, description: str):
        """Log start of a processing phase."""
        self._log_event("phase_start", {
            "phase_name": phase_name,
            "phase_number": phase_number,
            "description": description
        })
    
    def log_step(self, step_name: str, details: Dict[str, Any] = None):
        """Log a processing step."""
        self._log_event("step", {
            "step_name": step_name,
            "details": details or {}
        })
    
    def log_error(self, error_type: str, error_message: str, 
                  traceback: str = None, context: Dict = None):
        """Log an error."""
        self._log_event("error", {
            "error_type": error_type,
            "error_message": error_message,
            "traceback": traceback,
            "context": context or {}
        })
    
    def log_state_change(self, state_name: str, old_value: Any, new_value: Any):
        """Log a session state change."""
        self._log_event("state_change", {
            "state_name": state_name,
            "old_value": old_value,
            "new_value": new_value
        })
    
    @contextmanager
    def log_operation(self, operation_name: str, **kwargs):
        """Context manager to log an operation with timing."""
        start = time.time()
        self._log_event("operation_start", {
            "operation_name": operation_name,
            **kwargs
        })
        
        try:
            yield
            duration = time.time() - start
            self._log_event("operation_complete", {
                "operation_name": operation_name,
                "duration_seconds": round(duration, 2),
                "status": "success"
            })
        except Exception as e:
            duration = time.time() - start
            self._log_event("operation_complete", {
                "operation_name": operation_name,
                "duration_seconds": round(duration, 2),
                "status": "error",
                "error": str(e)
            })
            raise
    
    def get_summary(self) -> Dict[str, Any]:
        """Get execution summary."""
        total_time = time.time() - self.start_time
        
        event_counts = {}
        for event in self.trace:
            event_type = event["event_type"]
            event_counts[event_type] = event_counts.get(event_type, 0) + 1
        
        return {
            "session_id": self.session_id,
            "total_events": len(self.trace),
            "total_time_seconds": round(total_time, 2),
            "event_counts": event_counts,
            "log_file": str(self.log_file)
        }
    
    def close(self):
        """Finalize the log."""
        self._log_event("session_end", self.get_summary())


# Global registry of execution loggers by session_id
_loggers: Dict[str, ExecutionLogger] = {}


def get_execution_logger(session_id: str) -> ExecutionLogger:
    """Get or create execution logger for a session."""
    if session_id not in _loggers:
        _loggers[session_id] = ExecutionLogger(session_id)
    return _loggers[session_id]


def close_execution_logger(session_id: str):
    """Close and remove execution logger for a session."""
    if session_id in _loggers:
        _loggers[session_id].close()
        del _loggers[session_id]

