"""
FastAPI router for PlumbingDiagnosticAgent.
Provides endpoints for multi-modal plumbing diagnostic conversations.
"""

from fastapi import APIRouter, UploadFile, File, HTTPException, Form
from fastapi.responses import StreamingResponse
from typing import List, Optional
from pydantic import BaseModel
import logging

from adk_agents.plumbing_diagnostic_agent import PlumbingDiagnosticAgent
from models.plumbing_models import PlumbingSession, RepairGuide, SafetyAssessment

logger = logging.getLogger(__name__)
router = APIRouter()

# Initialize agent
plumbing_agent = PlumbingDiagnosticAgent()


# Request/Response models
class StartSessionRequest(BaseModel):
    """Request to start a new plumbing session."""
    user_id: str


class SendMessageRequest(BaseModel):
    """Request to send a message in plumbing session."""
    session_id: str
    message: str


class SessionResponse(BaseModel):
    """Response containing session data."""
    session_id: str
    current_state: str
    message_count: int
    has_diagnosis: bool
    has_repair_guide: bool


# ========== ENDPOINTS ==========

@router.post("/plumbing/session/start")
async def start_plumbing_session(request: StartSessionRequest) -> SessionResponse:
    """
    Start a new plumbing diagnostic conversation.
    
    Returns session ID and welcome message.
    """
    try:
        logger.info(f"🔧 Starting plumbing session for user: {request.user_id}")
        
        session = await plumbing_agent.start_session(request.user_id)
        
        return SessionResponse(
            session_id=session.session_id,
            current_state=session.current_state,
            message_count=len(session.messages),
            has_diagnosis=session.diagnosis is not None,
            has_repair_guide=session.repair_guide is not None
        )
        
    except Exception as e:
        logger.error(f"Failed to start session: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/plumbing/message")
async def send_plumbing_message(
    session_id: str = Form(...),
    message: str = Form(...),
    images: Optional[List[UploadFile]] = File(None)
):
    """
    Send a message (with optional images) to the plumbing chatbot.
    
    Returns bot response.
    """
    try:
        logger.info(f"💬 Message to session {session_id}: {message[:100]}...")
        
        # Load session
        session = await plumbing_agent.load_session(session_id)
        if not session:
            raise HTTPException(status_code=404, detail="Session not found")
        
        # Process images
        image_bytes_list = []
        if images:
            for img_file in images:
                img_bytes = await img_file.read()
                image_bytes_list.append(img_bytes)
                logger.info(f"📸 Received image: {img_file.filename} ({len(img_bytes)} bytes)")
        
        # Send message and get response
        response_text = await plumbing_agent.send_message(
            session=session,
            message=message,
            images=image_bytes_list if image_bytes_list else None
        )
        
        return {
            "session_id": session_id,
            "response": response_text,
            "current_state": session.current_state,
            "has_diagnosis": session.diagnosis is not None,
            "has_repair_guide": session.repair_guide is not None
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to process message: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/plumbing/session/{session_id")
async def get_plumbing_session(session_id: str) -> PlumbingSession:
    """
    Get complete session data including conversation history.
    """
    try:
        session = await plumbing_agent.load_session(session_id)
        if not session:
            raise HTTPException(status_code=404, detail="Session not found")
        
        return session
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to load session: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/plumbing/repair-guide/{session_id}")
async def generate_plumbing_repair_guide(session_id: str) -> RepairGuide:
    """
    Generate complete DIY repair guide for diagnosed problem.
    
    Requires session to have a diagnosis first.
    """
    try:
        session = await plumbing_agent.load_session(session_id)
        if not session:
            raise HTTPException(status_code=404, detail="Session not found")
        
        if not session.diagnosis:
            raise HTTPException(
                status_code=400,
                detail="Cannot generate repair guide without diagnosis. Continue the conversation to diagnose the problem first."
            )
        
        repair_guide = await plumbing_agent.generate_repair_guide(session)
        return repair_guide
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to generate repair guide: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/plumbing/safety-assessment/{session_id}")
async def assess_plumbing_safety(session_id: str) -> SafetyAssessment:
    """
    Assess safety risks and determine if professional help is needed.
    
    Requires session to have a diagnosis first.
    """
    try:
        session = await plumbing_agent.load_session(session_id)
        if not session:
            raise HTTPException(status_code=404, detail="Session not found")
        
        if not session.diagnosis:
            raise HTTPException(
                status_code=400,
                detail="Cannot assess safety without diagnosis"
            )
        
        safety_assessment = await plumbing_agent.assess_safety(session)
        return safety_assessment
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to assess safety: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/plumbing/session/{session_id}")
async def end_plumbing_session(session_id: str):
    """
    End a plumbing session (marks as completed).
    """
    try:
        session = await plumbing_agent.load_session(session_id)
        if not session:
            raise HTTPException(status_code=404, detail="Session not found")
        
        session.current_state = "completed"
        await plumbing_agent._save_session(session)
        
        return {"message": "Session ended successfully", "session_id": session_id}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to end session: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/plumbing/health")
async def plumbing_agent_health():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "agent": "PlumbingDiagnosticAgent",
        "version": "1.0.0"
    }
