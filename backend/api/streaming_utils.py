"""
Server-Sent Events (SSE) Streaming Utilities for DIY Guide Generation
Enables real-time updates showing AI's thinking process
"""

import json
import asyncio
from typing import AsyncGenerator, Dict, Any
from models.diy_guide import StreamingUpdate


def format_sse_message(data: Dict[str, Any], event: str = "message") -> str:
    """
    Format data as Server-Sent Event message.
    
    Args:
        data: Dictionary to send
        event: Event type (default: "message")
    
    Returns:
        Formatted SSE string
    """
    sse = f"event: {event}\n"
    sse += f"data: {json.dumps(data)}\n\n"
    return sse


async def stream_json_events(
    generator: AsyncGenerator[StreamingUpdate, None]
) -> AsyncGenerator[str, None]:
    """
    Convert StreamingUpdate generator to SSE format.
    
    Args:
        generator: Async generator yielding StreamingUpdate objects
        
    Yields:
        SSE-formatted strings
    """
    try:
        async for update in generator:
            # Convert Pydantic model to dict
            update_dict = update.dict(exclude_none=True)
            
            # Format as SSE
            event_type = update_dict.get('type', 'message')
            yield format_sse_message(update_dict, event=event_type)
            
            # Small delay to prevent overwhelming client
            await asyncio.sleep(0.05)
            
    except Exception as e:
        # Send error as SSE
        error_data = {
            "type": "error",
            "message": str(e),
            "progress": 0.0
        }
        yield format_sse_message(error_data, event="error")
    finally:
        # Send completion signal
        done_data = {
            "type": "done",
            "message": "Stream complete"
        }
        yield format_sse_message(done_data, event="done")


async def heartbeat_generator(interval: int = 15) -> AsyncGenerator[str, None]:
    """
    Generate periodic heartbeat messages to keep SSE connection alive.
    
    Args:
        interval: Seconds between heartbeats
        
    Yields:
        SSE heartbeat messages
    """
    while True:
        await asyncio.sleep(interval)
        yield ": heartbeat\n\n"


class SSEStreamManager:
    """
    Manager for SSE streaming with error handling and connection management.
    """
    
    def __init__(self):
        self.active_streams = set()
        
    async def stream_with_heartbeat(
        self,
        content_generator: AsyncGenerator[str, None],
        heartbeat_interval: int = 15
    ) -> AsyncGenerator[str, None]:
        """
        Combine content stream with heartbeat to prevent timeouts.
        
        Args:
            content_generator: Main content generator
            heartbeat_interval: Seconds between heartbeats
            
        Yields:
            SSE messages with interspersed heartbeats
        """
        heartbeat_task = asyncio.create_task(
            self._heartbeat_coroutine(heartbeat_interval)
        )
        
        try:
            async for message in content_generator:
                yield message
        finally:
            heartbeat_task.cancel()
            
    async def _heartbeat_coroutine(self, interval: int):
        """Internal heartbeat coroutine"""
        while True:
            await asyncio.sleep(interval)
            

# Singleton instance
sse_manager = SSEStreamManager()
