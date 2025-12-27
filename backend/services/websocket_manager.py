"""
WebSocket Manager Service - Centralized WebSocket Connection Management

This service provides a unified interface for managing WebSocket connections
across all workflow services in HomeView AI.

Features:
- Connection lifecycle management
- Standardized progress event broadcasting
- Error handling and recovery
- Message queuing
- Connection pooling
"""

import logging
import asyncio
import json
from typing import Dict, Any, Optional, Callable, Set
from datetime import datetime
from fastapi import WebSocket, WebSocketDisconnect

logger = logging.getLogger(__name__)


# ============================================================================
# Standardized Progress Event Structure
# ============================================================================

class ProgressEvent:
    """Standardized progress event structure for all workflows."""
    
    @staticmethod
    def create(
        phase: str,
        status: str,
        data: Optional[Dict[str, Any]] = None,
        message: Optional[str] = None,
        progress: Optional[float] = None
    ) -> Dict[str, Any]:
        """
        Create a standardized progress event.
        
        Args:
            phase: Current phase name (e.g., "material_calculations", "cost_estimate")
            status: Phase status ("in_progress", "complete", "error", "fallback")
            data: Phase-specific data
            message: Human-readable progress message
            progress: Progress percentage (0.0 to 1.0)
            
        Returns:
            Standardized progress event dictionary
        """
        event = {
            "phase": phase,
            "status": status,
            "timestamp": datetime.utcnow().isoformat()
        }
        
        if data is not None:
            event["data"] = data
        
        if message is not None:
            event["message"] = message
            
        if progress is not None:
            event["progress"] = min(max(progress, 0.0), 1.0)  # Clamp to [0, 1]
            
        return event


# ============================================================================
# WebSocket Connection Manager
# ============================================================================

class WebSocketManager:
    """
    Manages WebSocket connections and progress broadcasting.
    
    This service provides a centralized way to handle WebSocket connections
    across all workflow services with standardized progress events.
    """
    
    def __init__(self):
        """Initialize the WebSocket manager."""
        self.active_connections: Dict[str, WebSocket] = {}
        self.connection_tasks: Dict[str, asyncio.Task] = {}
        logger.info("✅ WebSocket Manager initialized")
    
    async def connect(self, websocket: WebSocket, session_id: str) -> None:
        """
        Accept and register a WebSocket connection.
        
        Args:
            websocket: FastAPI WebSocket instance
            session_id: Unique session identifier
        """
        await websocket.accept()
        self.active_connections[session_id] = websocket
        logger.info(f"🔌 WebSocket connected: {session_id}")
    
    def disconnect(self, session_id: str) -> None:
        """
        Remove a WebSocket connection.
        
        Args:
            session_id: Session identifier to disconnect
        """
        if session_id in self.active_connections:
            del self.active_connections[session_id]
            logger.info(f"🔌 WebSocket disconnected: {session_id}")
            
        # Cancel any running tasks
        if session_id in self.connection_tasks:
            task = self.connection_tasks[session_id]
            if not task.done():
                task.cancel()
            del self.connection_tasks[session_id]
    
    async def send_event(
        self,
        session_id: str,
        event: Dict[str, Any]
    ) -> bool:
        """
        Send a progress event to a specific session.
        
        Args:
            session_id: Target session ID
            event: Event dictionary to send
            
        Returns:
            True if sent successfully, False otherwise
        """
        if session_id not in self.active_connections:
            logger.warning(f"Cannot send event - session not found: {session_id}")
            return False
        
        websocket = self.active_connections[session_id]
        
        try:
            await websocket.send_json(event)
            return True
        except Exception as e:
            logger.error(f"❌ Failed to send event to {session_id}: {e}")
            self.disconnect(session_id)
            return False
    
    async def emit_progress(
        self,
        session_id: str,
        phase: str,
        status: str,
        data: Optional[Dict[str, Any]] = None,
        message: Optional[str] = None,
        progress: Optional[float] = None
    ) -> bool:
        """
        Emit a standardized progress event.
        
        Args:
            session_id: Target session ID
            phase: Current phase name
            status: Phase status
            data: Phase-specific data
            message: Progress message
            progress: Progress percentage (0.0 to 1.0)
            
        Returns:
            True if sent successfully, False otherwise
        """
        event = ProgressEvent.create(
            phase=phase,
            status=status,
            data=data,
            message=message,
            progress=progress
        )
        
        return await self.send_event(session_id, event)
    
    async def emit_phase_start(
        self,
        session_id: str,
        phase: str,
        message: str
    ) -> bool:
        """Emit phase start event."""
        return await self.emit_progress(
            session_id=session_id,
            phase=phase,
            status="in_progress",
            message=message
        )
    
    async def emit_phase_complete(
        self,
        session_id: str,
        phase: str,
        data: Dict[str, Any],
        message: Optional[str] = None
    ) -> bool:
        """Emit phase completion event."""
        return await self.emit_progress(
            session_id=session_id,
            phase=phase,
            status="complete",
            data=data,
            message=message
        )
    
    async def emit_error(
        self,
        session_id: str,
        phase: str,
        error_message: str
    ) -> bool:
        """Emit error event."""
        return await self.emit_progress(
            session_id=session_id,
            phase=phase,
            status="error",
            message=error_message
        )
    
    async def emit_final_result(
        self,
        session_id: str,
        data: Dict[str, Any]
    ) -> bool:
        """Emit final workflow result."""
        return await self.emit_progress(
            session_id=session_id,
            phase="complete",
            status="ok",
            data=data,
            message="Workflow completed successfully"
        )
    
    def create_progress_callback(self, session_id: str) -> Callable:
        """
        Create a progress callback function for a session.
        
        This callback can be passed to workflow services that support
        progress_callback parameter.
        
        Args:
            session_id: Session ID for this workflow
            
        Returns:
            Async callback function
        """
        async def progress_callback(event: Dict[str, Any]) -> None:
            """Progress callback that sends events via WebSocket."""
            await self.send_event(session_id, event)
        
        return progress_callback
    
    async def handle_workflow(
        self,
        websocket: WebSocket,
        session_id: str,
        workflow_func: Callable,
        start_message: Dict[str, Any]
    ) -> None:
        """
        Handle a complete workflow with WebSocket streaming.
        
        This is a convenience method that:
        1. Connects the WebSocket
        2. Creates a progress callback
        3. Runs the workflow function
        4. Sends the final result
        5. Handles errors and disconnection
        
        Args:
            websocket: FastAPI WebSocket instance
            session_id: Unique session identifier
            workflow_func: Async workflow function to execute
            start_message: Initial message from client
        """
        try:
            # Connect
            await self.connect(websocket, session_id)
            
            # Create progress callback
            progress_callback = self.create_progress_callback(session_id)
            
            # Run workflow with progress streaming
            result = await workflow_func(
                **start_message,
                progress_callback=progress_callback
            )
            
            # Send final result
            await self.emit_final_result(session_id, result)
            
        except WebSocketDisconnect:
            logger.info(f"WebSocket client disconnected: {session_id}")
            
        except Exception as e:
            logger.error(f"❌ Workflow error for {session_id}: {e}", exc_info=True)
            try:
                await self.emit_error(
                    session_id=session_id,
                    phase="error",
                    error_message=str(e)
                )
            except Exception:
                pass  # Connection might be closed
                
        finally:
            # Clean up
            self.disconnect(session_id)
            try:
                await websocket.close()
            except Exception:
                pass


# ============================================================================
# Global WebSocket Manager Instance
# ============================================================================

# Singleton instance for the entire application
websocket_manager = WebSocketManager()


# ============================================================================
# Helper Functions
# ============================================================================

def get_websocket_manager() -> WebSocketManager:
    """
    Get the global WebSocket manager instance.
    
    Returns:
        Global WebSocketManager instance
    """
    return websocket_manager
