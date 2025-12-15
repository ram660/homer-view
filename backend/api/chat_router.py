"""
Chat Router - Intelligent conversational endpoints

Provides SSE streaming chat interface with multi-agent AI orchestration.
"""

import logging
from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from fastapi.responses import StreamingResponse
from typing import List, Optional
import json
from pydantic import BaseModel

from services.chat_service import chat_service
from services.session_manager import SessionManager

logger = logging.getLogger(__name__)

router = APIRouter(tags=["chat"])
session_manager = SessionManager()


class ChatMessage(BaseModel):
    """Chat message request model"""
    user_id: str
    message: str
    project_id: Optional[str] = None


@router.post("/chat/stream")
async def stream_chat(
    message: str = Form(...),
    session_id: Optional[str] = Form(None),
    images: Optional[List[UploadFile]] = File(None)
):
    """
    Unified multimodal chat endpoint with SSE streaming.

    Supports:
    - Text-only conversations
    - Image analysis and generation
    - Session management and context persistence
    - Multi-turn conversations

    Args:
        message: User's message text
        session_id: Optional session ID for context
        images: Optional uploaded images

    Returns:
        SSE stream with thinking, content, and image events
    """
    logger.info(f"💬 Chat stream request: {message[:50]}... (session: {session_id})")

    # Convert uploaded files to bytes
    image_bytes = None
    if images:
        image_bytes = []
        for image in images:
            content = await image.read()
            image_bytes.append(content)
        logger.info(f"📸 Received {len(image_bytes)} images")

    # Get or create session
    if session_id:
        session = session_manager.get_session(session_id)
        if not session:
            logger.warning(f"Session {session_id} not found, creating new one")
            session = session_manager.create_session()
    else:
        session = session_manager.create_session()
        logger.info(f"✨ Created new session: {session.session_id}")

    async def event_stream():
        """Generate SSE events"""
        try:
            # Send session ID
            yield f"data: {json.dumps({'type': 'start', 'session_id': session.session_id})}\n\n"

            # Add user message to session
            session.add_message("user", message, images=[f"image_{i}" for i in range(len(image_bytes))] if image_bytes else None)
            session_manager.update_session(session)

            # Stream response from chat service
            async for event in chat_service.process_multimodal_message(
                message=message,
                images=image_bytes,
                session=session
            ):
                # Format as SSE
                yield f"data: {json.dumps(event)}\n\n"

                # Update session with assistant response
                if event.get("type") == "content" and event.get("content"):
                    # Update last assistant message or add new one
                    if session.messages and session.messages[-1].role == "assistant":
                        session.messages[-1].content = event["content"]
                    else:
                        session.add_message("assistant", event["content"])
                    session_manager.update_session(session)

            # Send done event
            yield f"data: {json.dumps({'type': 'done'})}\n\n"

        except Exception as e:
            logger.error(f"❌ Error in chat stream: {str(e)}", exc_info=True)
            error_event = {
                "type": "error",
                "error": str(e)
            }
            yield f"data: {json.dumps(error_event)}\n\n"

    return StreamingResponse(
        event_stream(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no"  # Disable nginx buffering
        }
    )


@router.post("/chat/message")
async def send_chat_message(
    user_id: str = Form(...),
    message: str = Form(...),
    project_id: Optional[str] = Form(None),
    images: Optional[List[UploadFile]] = File(None)
):
    """
    Legacy chat endpoint - redirects to /chat/stream

    Args:
        user_id: User identifier
        message: User's message text
        project_id: Optional project context
        images: Optional uploaded images

    Returns:
        SSE stream of analysis events
    """
    logger.info(f"Chat message from user {user_id}: {message[:50]}...")

    # Convert uploaded files to bytes
    image_bytes = None
    if images:
        image_bytes = []
        for image in images:
            content = await image.read()
            image_bytes.append(content)
        logger.info(f"Received {len(image_bytes)} images")

    async def event_stream():
        """Generate SSE events"""
        try:
            async for event in chat_service.process_message(
                user_id=user_id,
                message=message,
                images=image_bytes,
                project_id=project_id
            ):
                # Format as SSE
                yield f"data: {json.dumps(event)}\n\n"
        except Exception as e:
            logger.error(f"Error in chat stream: {str(e)}", exc_info=True)
            error_event = {
                "type": "error",
                "error": str(e)
            }
            yield f"data: {json.dumps(error_event)}\n\n"

    return StreamingResponse(
        event_stream(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no"  # Disable nginx buffering
        }
    )


@router.post("/analysis/urgency")
async def assess_urgency(
    message: str = Form(...),
    images: Optional[List[UploadFile]] = File(None)
):
    """
    Quick urgency assessment without full chat context.
    
    Returns JSON instead of SSE for simple cases.
    """
    image_bytes = None
    if images:
        image_bytes = [await img.read() for img in images]
    
    from adk_agents.urgency_triage_agent import UrgencyTriageAgent
    from adk_config import get_gemini_client
    
    agent = UrgencyTriageAgent(get_gemini_client())
    
    result = await agent.assess_urgency(
        description=message,
        images=image_bytes
    )
    
    return result


@router.post("/analysis/damage")
async def analyze_damage(
    message: str = Form(...),
    images: List[UploadFile] = File(...)
):
    """
    Damage assessment from uploaded images.
    
    Returns comprehensive image analysis.
    """
    if not images:
        raise HTTPException(status_code=400, detail="At least one image required")
    
    image_bytes = [await img.read() for img in images]
    
    from services.enhanced_image_analyzer import enhanced_image_analyzer
    
    analysis = await enhanced_image_analyzer.analyze_comprehensive(
        images=image_bytes,
        project_type="general",
        transformation_prompt=message
    )
    
    # Convert Pydantic models to dict
    return {
        "damage_assessment": analysis.damage_assessment.dict() if analysis.damage_assessment else None,
        "material_analysis": analysis.material_analysis.dict() if analysis.material_analysis else None,
        "safety_hazards": analysis.safety_hazards.dict() if analysis.safety_hazards else None,
        "cost_estimate": analysis.cost_pre_estimation.dict() if analysis.cost_pre_estimation else None
    }
