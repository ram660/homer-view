"""
FastAPI router for ADK session management.

Endpoints:
- POST /sessions/create - Create new session
- POST /sessions/{id}/checkpoint - Create rewind point
- POST /sessions/{id}/rewind - Restore to checkpoint
- GET /sessions/{id}/history - Get timeline for UI
- POST /sessions/{id}/suspend - Pause session
- POST /sessions/{id}/resume - Resume session
- POST /sessions/{id}/complete - Mark complete
- GET /sessions/user/{user_id} - List user's sessions
"""

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime

from adk_agents.session_manager import (
    ADKSessionManager,
    SessionStatus,
    SessionCheckpoint,
    ConversationMemory
)
from adk_config import get_firestore_client

# Initialize router
router = APIRouter(prefix="/api/v1/sessions", tags=["Session Management"])

# Initialize session manager
db = get_firestore_client()
session_mgr = ADKSessionManager(db)


# ============================================================================
# Request/Response Models
# ============================================================================

class CreateSessionRequest(BaseModel):
    """Request to create new session"""
    user_id: str = Field(..., description="User identifier")
    project_type: Optional[str] = Field(None, description="kitchen, bathroom, etc.")
    budget_cap_cad: Optional[float] = Field(None, description="Budget limit in CAD")


class CreateSessionResponse(BaseModel):
    """Response with new session details"""
    session_id: str
    status: str
    created_at: str
    message: str = "Session created successfully"


class CreateCheckpointRequest(BaseModel):
    """Request to create rewind checkpoint"""
    user_message: str = Field(..., description="User's message at this point")
    agent_response: Optional[str] = Field(None, description="Agent's response (optional)")


class CreateCheckpointResponse(BaseModel):
    """Response with checkpoint ID"""
    checkpoint_id: str
    turn_number: int
    timestamp: str
    message: str = "Checkpoint created - you can rewind to this point later"


class RewindRequest(BaseModel):
    """Request to rewind to checkpoint"""
    checkpoint_id: str = Field(..., description="Target checkpoint ID")
    discard_future: bool = Field(True, description="Delete checkpoints after this one")


class RewindResponse(BaseModel):
    """Response after rewind"""
    status: str
    current_turn: int
    checkpoint_id: str
    message: str


class MemoryItem(BaseModel):
    """Single conversation memory item"""
    turn: int
    timestamp: str
    user_message: str
    agent_response: str
    importance_score: float


class CheckpointItem(BaseModel):
    """Single checkpoint item"""
    checkpoint_id: str
    turn: int
    timestamp: str
    user_message: str
    parent_checkpoint_id: Optional[str]


class SessionHistoryResponse(BaseModel):
    """Complete session history for timeline UI"""
    session_id: str
    user_id: str
    status: str
    turn_count: int
    created_at: str
    updated_at: str
    memory: List[MemoryItem]
    checkpoints: List[CheckpointItem]


class SuspendRequest(BaseModel):
    """Request to suspend session"""
    reason: Optional[str] = Field(None, description="Why suspending")


class SuspendResponse(BaseModel):
    """Response after suspension"""
    session_id: str
    status: str
    message: str


class ResumeResponse(BaseModel):
    """Response after resumption"""
    session_id: str
    status: str
    turn_count: int
    message: str


class CompleteSessionRequest(BaseModel):
    """Request to complete session"""
    outcome: Optional[dict] = Field(None, description="Completion metadata")


class CompleteSessionResponse(BaseModel):
    """Response after completion"""
    session_id: str
    status: str
    completed_at: str
    message: str


class SessionListItem(BaseModel):
    """Summary of session for list view"""
    session_id: str
    status: str
    project_type: Optional[str]
    turn_count: int
    created_at: str
    updated_at: str


class SessionListResponse(BaseModel):
    """List of user's sessions"""
    user_id: str
    sessions: List[SessionListItem]
    total_count: int


# ============================================================================
# Endpoints
# ============================================================================

@router.post("/create", response_model=CreateSessionResponse)
async def create_session(request: CreateSessionRequest):
    """
    Create new renovation session.
    
    This starts the session lifecycle:
    CREATED → ACTIVE → (SUSPENDED ⇄ ACTIVE)* → COMPLETED
    
    Example:
        POST /api/v1/sessions/create
        {
            "user_id": "user_123",
            "project_type": "kitchen",
            "budget_cap_cad": 15000.00
        }
    """
    try:
        session = await session_mgr.create_session(
            user_id=request.user_id,
            project_type=request.project_type,
            budget_cap_cad=request.budget_cap_cad
        )
        
        # Auto-activate for convenience
        session = await session_mgr.activate_session(session.session_id)
        
        return CreateSessionResponse(
            session_id=session.session_id,
            status=session.status.value,
            created_at=session.created_at.isoformat()
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/{session_id}/checkpoint", response_model=CreateCheckpointResponse)
async def create_checkpoint(session_id: str, request: CreateCheckpointRequest):
    """
    Create rewind checkpoint.
    
    Use this before making decisions that user might want to undo.
    
    Example workflow:
    1. User: "Show me modern kitchen designs"
    2. **Create checkpoint here**
    3. Generate 3 modern designs
    4. User: "Actually, let's try rustic instead"
    5. Rewind to checkpoint, explore rustic path
    
    Example:
        POST /api/v1/sessions/{session_id}/checkpoint
        {
            "user_message": "Show me modern designs",
            "agent_response": "Generated 3 modern kitchen designs"
        }
    """
    try:
        checkpoint_id = await session_mgr.create_checkpoint(
            session_id=session_id,
            user_message=request.user_message,
            agent_response=request.agent_response
        )
        
        # Get checkpoint details for response
        checkpoints = await session_mgr.list_checkpoints(session_id)
        checkpoint = next(
            cp for cp in checkpoints if cp.checkpoint_id == checkpoint_id
        )
        
        return CreateCheckpointResponse(
            checkpoint_id=checkpoint_id,
            turn_number=checkpoint.turn_number,
            timestamp=checkpoint.timestamp.isoformat()
        )
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/{session_id}/rewind", response_model=RewindResponse)
async def rewind_session(session_id: str, request: RewindRequest):
    """
    Rewind session to previous checkpoint.
    
    This restores session state to exactly how it was at the checkpoint.
    Optionally discards all checkpoints created after target.
    
    Example:
        POST /api/v1/sessions/{session_id}/rewind
        {
            "checkpoint_id": "ckpt_abc123",
            "discard_future": true
        }
    """
    try:
        session = await session_mgr.rewind_to_checkpoint(
            session_id=session_id,
            checkpoint_id=request.checkpoint_id,
            discard_future=request.discard_future
        )
        
        return RewindResponse(
            status=session.status.value,
            current_turn=session.turn_number,
            checkpoint_id=request.checkpoint_id,
            message=f"Session rewound to turn {session.turn_number}"
        )
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{session_id}/history", response_model=SessionHistoryResponse)
async def get_session_history(session_id: str):
    """
    Get complete session history for timeline UI.
    
    Returns:
    - All conversation memory (turns)
    - All checkpoints (rewind points)
    - Session metadata
    
    Use this to display:
    - Conversation timeline
    - Checkpoint markers
    - Rewind controls in UI
    
    Example:
        GET /api/v1/sessions/{session_id}/history
    """
    try:
        session = await session_mgr.load_session(session_id)
        if not session:
            raise HTTPException(status_code=404, detail="Session not found")
        
        return SessionHistoryResponse(
            session_id=session.session_id,
            user_id=session.user_id,
            status=session.status.value,
            turn_count=session.turn_number,
            created_at=session.created_at.isoformat(),
            updated_at=session.updated_at.isoformat(),
            memory=[
                MemoryItem(
                    turn=mem.turn_number,
                    timestamp=mem.timestamp.isoformat(),
                    user_message=mem.user_message,
                    agent_response=mem.agent_response,
                    importance_score=mem.importance_score
                )
                for mem in session.conversation_memory
            ],
            checkpoints=[
                CheckpointItem(
                    checkpoint_id=cp.checkpoint_id,
                    turn=cp.turn_number,
                    timestamp=cp.timestamp.isoformat(),
                    user_message=cp.user_message,
                    parent_checkpoint_id=cp.parent_checkpoint_id
                )
                for cp in session.checkpoints
            ]
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/{session_id}/suspend", response_model=SuspendResponse)
async def suspend_session(session_id: str, request: SuspendRequest):
    """
    Suspend session for later resumption.
    
    Use cases:
    - User needs time to decide
    - Waiting for contractor quotes
    - Multi-day renovation planning
    
    Example:
        POST /api/v1/sessions/{session_id}/suspend
        {
            "reason": "Waiting for contractor feedback"
        }
    """
    try:
        session = await session_mgr.suspend_session(
            session_id=session_id,
            reason=request.reason
        )
        
        reason_msg = f": {request.reason}" if request.reason else ""
        
        return SuspendResponse(
            session_id=session.session_id,
            status=session.status.value,
            message=f"Session suspended{reason_msg}"
        )
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/{session_id}/resume", response_model=ResumeResponse)
async def resume_session(session_id: str):
    """
    Resume suspended session.
    
    Restores session to ACTIVE state so user can continue.
    
    Example:
        POST /api/v1/sessions/{session_id}/resume
    """
    try:
        session = await session_mgr.resume_session(session_id)
        
        return ResumeResponse(
            session_id=session.session_id,
            status=session.status.value,
            turn_count=session.turn_number,
            message="Session resumed successfully"
        )
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/{session_id}/complete", response_model=CompleteSessionResponse)
async def complete_session(session_id: str, request: CompleteSessionRequest):
    """
    Mark session as completed.
    
    Call this when renovation planning is finalized.
    Stores final outcome metadata.
    
    Example:
        POST /api/v1/sessions/{session_id}/complete
        {
            "outcome": {
                "total_cost_cad": 12500.00,
                "estimated_timeline_weeks": 3,
                "materials_ordered": true
            }
        }
    """
    try:
        session = await session_mgr.complete_session(
            session_id=session_id,
            outcome=request.outcome
        )
        
        return CompleteSessionResponse(
            session_id=session.session_id,
            status=session.status.value,
            completed_at=session.completed_at.isoformat(),
            message="Session completed successfully"
        )
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/user/{user_id}", response_model=SessionListResponse)
async def list_user_sessions(
    user_id: str,
    status: Optional[str] = Query(None, description="Filter by status"),
    limit: int = Query(50, ge=1, le=100, description="Max sessions to return")
):
    """
    List all sessions for a user.
    
    Optionally filter by status and limit results.
    
    Example:
        GET /api/v1/sessions/user/user_123?status=active&limit=20
    """
    try:
        status_filter = SessionStatus(status) if status else None
        
        sessions = await session_mgr.list_user_sessions(
            user_id=user_id,
            status_filter=status_filter,
            limit=limit
        )
        
        return SessionListResponse(
            user_id=user_id,
            sessions=[
                SessionListItem(
                    session_id=s.session_id,
                    status=s.status.value,
                    project_type=s.project_type,
                    turn_count=s.turn_number,
                    created_at=s.created_at.isoformat(),
                    updated_at=s.updated_at.isoformat()
                )
                for s in sessions
            ],
            total_count=len(sessions)
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ============================================================================
# Memory Search Endpoint (Advanced)
# ============================================================================

class MemorySearchRequest(BaseModel):
    """Request to search conversation memory"""
    query: str = Field(..., description="Search query")
    limit: int = Field(5, ge=1, le=20, description="Max results")


class MemorySearchResponse(BaseModel):
    """Memory search results"""
    session_id: str
    query: str
    results: List[MemoryItem]
    total_found: int


@router.post("/{session_id}/memory/search", response_model=MemorySearchResponse)
async def search_memory(session_id: str, request: MemorySearchRequest):
    """
    Search conversation memory for relevant context.
    
    Use for:
    - "Remember when we discussed X?" queries
    - Contextual recommendations
    - Finding past decisions
    
    Example:
        POST /api/v1/sessions/{session_id}/memory/search
        {
            "query": "white cabinets",
            "limit": 3
        }
    """
    try:
        memories = await session_mgr.search_memories(
            session_id=session_id,
            query=request.query,
            limit=request.limit
        )
        
        return MemorySearchResponse(
            session_id=session_id,
            query=request.query,
            results=[
                MemoryItem(
                    turn=mem.turn_number,
                    timestamp=mem.timestamp.isoformat(),
                    user_message=mem.user_message,
                    agent_response=mem.agent_response,
                    importance_score=mem.importance_score
                )
                for mem in memories
            ],
            total_found=len(memories)
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
