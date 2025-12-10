"""
Chat API Router for HomeView AI ADK System

Provides a modern chat interface endpoint with:
- SSE streaming responses
- Multi-turn conversations
- Image upload support
- Session management
- ADK agent integration
"""

import logging
import json
import base64
import asyncio
from typing import Optional, List
from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from io import BytesIO
from PIL import Image

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/chat", tags=["chat"])


# ============================================================================
# Request/Response Models
# ============================================================================

class ChatMessage(BaseModel):
    role: str  # "user" | "assistant" | "system"
    content: str
    images: Optional[List[str]] = None  # Base64 encoded images
    timestamp: Optional[float] = None


class ChatRequest(BaseModel):
    message: str
    session_id: Optional[str] = None
    images: Optional[List[str]] = None  # Base64 encoded images


class ChatSession(BaseModel):
    session_id: str
    messages: List[ChatMessage]
    created_at: float
    updated_at: float


# ============================================================================
# In-Memory Session Store (Replace with Redis/DB in production)
# ============================================================================

sessions = {}


def get_or_create_session(session_id: Optional[str] = None) -> ChatSession:
    """Get existing session or create new one"""
    import time
    import uuid
    
    if session_id and session_id in sessions:
        return sessions[session_id]
    
    new_session_id = session_id or str(uuid.uuid4())
    new_session = ChatSession(
        session_id=new_session_id,
        messages=[],
        created_at=time.time(),
        updated_at=time.time()
    )
    sessions[new_session_id] = new_session
    return new_session


# ============================================================================
# Chat Endpoint with SSE Streaming
# ============================================================================

@router.post("/stream")
async def chat_stream(
    message: str = Form(...),
    session_id: Optional[str] = Form(None),
    images: Optional[List[UploadFile]] = File(None)
):
    """
    Main chat endpoint with Server-Sent Events (SSE) streaming.
    
    Supports:
    - Text messages
    - Image uploads
    - Multi-turn conversations
    - Real-time streaming responses
    - Thinking process visualization
    """
    try:
        import time
        from adk_agents import home_improvement_agent
        
        logger.info(f"💬 Chat request: {message[:100]}...")
        
        # Get or create session
        session = get_or_create_session(session_id)
        
        # Process uploaded images
        image_data_list = []
        if images:
            for img_file in images:
                img_bytes = await img_file.read()
                img_base64 = base64.b64encode(img_bytes).decode('utf-8')
                image_data_list.append(img_base64)
                logger.info(f"📸 Image uploaded: {img_file.filename}")
        
        # Add user message to session
        user_message = ChatMessage(
            role="user",
            content=message,
            images=image_data_list if image_data_list else None,
            timestamp=time.time()
        )
        session.messages.append(user_message)
        session.updated_at = time.time()
        
        # Streaming generator
        async def generate_stream():
            """Generate SSE stream from ADK agent"""
            try:
                # Send initial event
                yield f"data: {json.dumps({'type': 'start', 'session_id': session.session_id})}\n\n"
                
                # Prepare context from conversation history
                conversation_context = "\n".join([
                    f"{msg.role}: {msg.content}" 
                    for msg in session.messages[-5:]  # Last 5 messages for context
                ])
                
                # Build prompt with images
                prompt_parts = [conversation_context]
                
                # Add images if present
                if image_data_list:
                    for idx, img_b64 in enumerate(image_data_list):
                        prompt_parts.append(f"[Image {idx + 1} uploaded]")
                
                # TODO: Integrate with ADK agent
                # For now, simulate streaming response
                
                # Simulate thinking
                yield f"data: {json.dumps({'type': 'thinking', 'message': 'Analyzing your request...'})}\n\n"
                
                # Simulate agent response (replace with actual ADK integration)
                response_text = f"""👋 Hi! I'm HomeView AI, your home improvement assistant.

I can see you said: "{message}"

I can help you with:
- 🔍 Damage assessment and inspection
- 📝 DIY guides and instructions  
- 🎨 Room design transformations
- 👷 Professional contractor advice

{"📸 I also see you uploaded " + str(len(image_data_list)) + " image(s). Let me analyze them..." if image_data_list else ""}

What specific aspect would you like help with?"""
                
                # Stream response word by word
                words = response_text.split()
                accumulated = ""
                for word in words:
                    accumulated += word + " "
                    yield f"data: {json.dumps({'type': 'content', 'content': accumulated.strip()})}\n\n"
                    await asyncio.sleep(0.05)  # Simulate streaming delay
                
                # Add assistant message to session
                assistant_message = ChatMessage(
                    role="assistant",
                    content=response_text,
                    timestamp=time.time()
                )
                session.messages.append(assistant_message)
                session.updated_at = time.time()
                
                # Send completion event
                yield f"data: {json.dumps({'type': 'done', 'session_id': session.session_id})}\n\n"
                
            except Exception as e:
                logger.error(f"❌ Stream error: {str(e)}")
                yield f"data: {json.dumps({'type': 'error', 'error': str(e)})}\n\n"
        
        return StreamingResponse(
            generate_stream(),
            media_type="text/event-stream",
            headers={
                "Cache-Control": "no-cache",
                "Connection": "keep-alive",
                "X-Accel-Buffering": "no"
            }
        )
        
    except Exception as e:
        logger.error(f"❌ Chat endpoint error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/sessions/{session_id}")
async def get_session(session_id: str):
    """Get conversation history for a session"""
    if session_id not in sessions:
        raise HTTPException(status_code=404, detail="Session not found")
    
    return sessions[session_id]


@router.delete("/sessions/{session_id}")
async def delete_session(session_id: str):
    """Delete a session"""
    if session_id in sessions:
        del sessions[session_id]
        return {"status": "deleted", "session_id": session_id}
    
    raise HTTPException(status_code=404, detail="Session not found")

