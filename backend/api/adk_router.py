"""
ADK API Router - FastAPI Integration

This module provides FastAPI endpoints for the ADK agent workflow.

Endpoints:
- POST /api/v1/adk/guide/start - Start new renovation project
- GET /api/v1/adk/sessions/{session_id} - Get project state
- POST /api/v1/adk/sessions/{session_id}/confirm - HITL approval
- DELETE /api/v1/adk/sessions/{session_id} - Delete session
"""

import logging
from typing import List, Optional
from fastapi import APIRouter, HTTPException, UploadFile, File, Form
from fastapi.responses import StreamingResponse
import json
from datetime import datetime

from pydantic import BaseModel

from models.project_state import ProjectState, ProjectPhase
from adk_config import get_firestore_service, get_gemini_client
from adk_agents.project_manager import ProjectManagerAgent
from adk_agents.intake_vision_agent import IntakeVisionAgent
from adk_agents.compliance_loop_agent import ComplianceLoopAgent
from adk_agents.design_studio_agent import DesignStudioAgent
from adk_agents.sourcing_agent import SourcingAgent

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/adk", tags=["ADK Agents"])


# ============================================================================
# Request/Response Models
# ============================================================================

class StartProjectRequest(BaseModel):
    """Request to start a new renovation project"""
    user_id: str
    project_type: str
    user_prompt: str
    zip_code: Optional[str] = None
    budget_cap_cad: Optional[float] = None


class SessionResponse(BaseModel):
    """Session state response"""
    session_id: str
    project_id: str
    current_phase: str
    project_type: str
    user_prompt: str
    created_at: str
    updated_at: str
    
    # Optional detailed state
    dimensions: Optional[dict] = None
    compliance_findings: Optional[List[dict]] = None
    safety_hazards: Optional[List[dict]] = None
    design_artifacts: Optional[List[dict]] = None
    bill_of_materials: Optional[List[dict]] = None
    purchase_orders: Optional[List[dict]] = None


class HITLConfirmationRequest(BaseModel):
    """HITL approval decision"""
    action: str  # "approve" or "reject"
    order_id: str
    user_signature: Optional[str] = None  # Digital signature
    notes: Optional[str] = None


# ============================================================================
# Endpoints
# ============================================================================

@router.post("/guide/start")
async def start_adk_guide(
    user_id: str = Form(...),
    project_type: str = Form(...),
    user_prompt: str = Form(...),
    zip_code: Optional[str] = Form(None),
    budget_cap_cad: Optional[float] = Form(None),
    images: List[UploadFile] = File(...)
):
    """
    Start a new ADK-based renovation project with streaming updates.
    
    This replaces the old /api/v1/diy-guide endpoint with ADK architecture.
    
    Returns:
        Streaming JSON events showing agent progress
    """
    logger.info(f"🚀 Starting ADK guide: {project_type} for user {user_id}")
    
    try:
        # Read uploaded images
        image_bytes = []
        for img in images:
            content = await img.read()
            image_bytes.append(content)
            logger.debug(f"Loaded image: {img.filename} ({len(content)} bytes)")
        
        # Create new project state
        project_state = ProjectState(
            project_id=f"proj_{int(datetime.utcnow().timestamp())}",
            session_id=f"sess_{int(datetime.utcnow().timestamp())}",
            user_id=user_id,
            project_type=project_type,
            user_prompt=user_prompt,
            zip_code=zip_code,
            budget_cap_cad=budget_cap_cad,
            current_phase=ProjectPhase.INTAKE
        )
        
        # Save initial state to Firestore
        firestore_service = get_firestore_service()
        await firestore_service.save_session(project_state.session_id, project_state.dict())
        
        logger.info(f"✅ Created session: {project_state.session_id}")
        
        # Stream the workflow execution
        async def generate_events():
            """Generate streaming SSE events"""
            try:
                # Initialize agents
                gemini_client = get_gemini_client()
                project_manager = ProjectManagerAgent()
                intake_agent = IntakeVisionAgent(gemini_client)
                compliance_agent = ComplianceLoopAgent(gemini_client, search_tool=None)  # TODO: Add search
                design_agent = DesignStudioAgent(gemini_client, image_gen_service=None)  # TODO: Add service
                sourcing_agent = SourcingAgent(gemini_client, search_tool=None)
                
                # Event 1: Session created
                yield f"data: {json.dumps({'type': 'session_created', 'session_id': project_state.session_id, 'timestamp': datetime.utcnow().isoformat()})}\n\n"
                
                # PHASE 1: INTAKE
                yield f"data: {json.dumps({'type': 'phase_start', 'phase': 'INTAKE', 'message': 'Analyzing images and requirements'})}\n\n"
                
                intake_results = await intake_agent.run(project_state, image_bytes, user_prompt)
                
                # Update project state
                project_state.dimensions = intake_results.get("dimensions")
                project_state.safety_hazards = intake_results.get("safety_hazards", [])
                project_state.project_suitable_for_diy = intake_results.get("project_suitable_for_diy", True)
                project_state.suitability_notes = intake_results.get("suitability_notes")
                
                await firestore_service.save_session(project_state.session_id, project_state.dict())
                
                yield f"data: {json.dumps({'type': 'phase_complete', 'phase': 'INTAKE', 'data': {'dimensions': project_state.dimensions.dict() if project_state.dimensions else None, 'hazards_count': len(project_state.safety_hazards)}})}\n\n"
                
                # Check suitability
                if not project_state.project_suitable_for_diy:
                    yield f"data: {json.dumps({'type': 'warning', 'message': 'Project may not be suitable for DIY', 'notes': project_state.suitability_notes})}\n\n"
                
                # Advance phase
                project_state.advance_phase(ProjectPhase.COMPLIANCE)
                
                # PHASE 2: COMPLIANCE
                yield f"data: {json.dumps({'type': 'phase_start', 'phase': 'COMPLIANCE', 'message': 'Verifying building code compliance'})}\n\n"
                
                compliance_results = await compliance_agent.run(project_state)
                
                project_state.compliance_findings = compliance_results.get("compliance_findings", [])
                project_state.permits_required = compliance_results.get("permits_required", False)
                project_state.permit_details = compliance_results.get("permit_details")
                
                await firestore_service.save_session(project_state.session_id, project_state.dict())
                
                yield f"data: {json.dumps({'type': 'phase_complete', 'phase': 'COMPLIANCE', 'data': {'findings_count': len(project_state.compliance_findings), 'permits_required': project_state.permits_required}})}\n\n"
                
                project_state.advance_phase(ProjectPhase.DESIGN)
                
                # PHASE 3: DESIGN
                yield f"data: {json.dumps({'type': 'phase_start', 'phase': 'DESIGN', 'message': 'Generating design concepts'})}\n\n"
                
                design_results = await design_agent.run(project_state, image_bytes[0])
                
                project_state.design_artifacts = design_results.get("design_artifacts", [])
                project_state.bill_of_materials = design_results.get("bill_of_materials", [])
                
                await firestore_service.save_session(project_state.session_id, project_state.dict())
                
                yield f"data: {json.dumps({'type': 'phase_complete', 'phase': 'DESIGN', 'data': {'artifacts_count': len(project_state.design_artifacts), 'materials_count': len(project_state.bill_of_materials)}})}\n\n"
                
                project_state.advance_phase(ProjectPhase.SOURCING)
                
                # PHASE 4: SOURCING
                yield f"data: {json.dumps({'type': 'phase_start', 'phase': 'SOURCING', 'message': 'Finding materials and pricing'})}\n\n"
                
                sourcing_results = await sourcing_agent.run(project_state, project_state.bill_of_materials)
                
                purchase_order = sourcing_results.get("purchase_order")
                project_state.purchase_orders = [purchase_order] if purchase_order else []
                
                await firestore_service.save_session(project_state.session_id, project_state.dict())
                
                # Check if HITL required
                if purchase_order and purchase_order.requires_hitl_approval:
                    yield f"data: {json.dumps({'type': 'hitl_required', 'order_id': purchase_order.order_id, 'total_cad': purchase_order.total_cad, 'message': 'Purchase approval needed'})}\n\n"
                else:
                    yield f"data: {json.dumps({'type': 'phase_complete', 'phase': 'SOURCING', 'data': {'total_cost': purchase_order.total_cad if purchase_order else 0}})}\n\n"
                
                # Final completion
                project_state.advance_phase(ProjectPhase.COMPLETED)
                await firestore_service.save_session(project_state.session_id, project_state.dict())
                
                yield f"data: {json.dumps({'type': 'workflow_complete', 'session_id': project_state.session_id, 'final_phase': 'COMPLETED'})}\n\n"
                
            except Exception as e:
                logger.error(f"Workflow error: {e}")
                yield f"data: {json.dumps({'type': 'error', 'message': str(e)})}\n\n"
        
        return StreamingResponse(generate_events(), media_type="text/event-stream")
        
    except Exception as e:
        logger.error(f"Failed to start ADK guide: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/sessions/{session_id}", response_model=SessionResponse)
async def get_session_state(session_id: str):
    """
    Retrieve current project state from Firestore.
    
    Used by frontend to resume sessions or check status.
    """
    logger.info(f"📊 Getting session state: {session_id}")
    
    try:
        firestore_service = get_firestore_service()
        state_dict = await firestore_service.load_session(session_id)
        
        if not state_dict:
            raise HTTPException(status_code=404, detail="Session not found")
        
        # Convert to response model
        response = SessionResponse(
            session_id=state_dict.get("session_id"),
            project_id=state_dict.get("project_id"),
            current_phase=state_dict.get("current_phase"),
            project_type=state_dict.get("project_type"),
            user_prompt=state_dict.get("user_prompt"),
            created_at=state_dict.get("created_at"),
            updated_at=state_dict.get("updated_at"),
            dimensions=state_dict.get("dimensions"),
            compliance_findings=state_dict.get("compliance_findings"),
            safety_hazards=state_dict.get("safety_hazards"),
            design_artifacts=state_dict.get("design_artifacts"),
            bill_of_materials=state_dict.get("bill_of_materials"),
            purchase_orders=state_dict.get("purchase_orders")
        )
        
        return response
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get session: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/sessions/{session_id}/confirm")
async def confirm_hitl_action(session_id: str, request: HITLConfirmationRequest):
    """
    Handle HITL confirmation for sensitive actions (e.g., purchase approval).
    
    When user approves/rejects in the frontend modal, this endpoint processes the decision.
    """
    logger.info(f"💳 HITL confirmation: {session_id} - {request.action}")
    
    try:
        firestore_service = get_firestore_service()
        state_dict = await firestore_service.load_session(session_id)
        
        if not state_dict:
            raise HTTPException(status_code=404, detail="Session not found")
        
        project_state = ProjectState(**state_dict)
        
        # Find the purchase order
        order = next((po for po in project_state.purchase_orders if po.order_id == request.order_id), None)
        
        if not order:
            raise HTTPException(status_code=404, detail="Purchase order not found")
        
        # Process decision
        if request.action == "approve":
            order.approved = True
            order.approved_by = project_state.user_id
            order.approved_at = datetime.utcnow()
            
            # Update committed spend
            project_state.committed_spend_cad += order.total_cad
            
            logger.info(f"✅ Purchase approved: {order.order_id} for ${order.total_cad:.2f}")
            
        elif request.action == "reject":
            order.approved = False
            logger.info(f"❌ Purchase rejected: {order.order_id}")
        
        else:
            raise HTTPException(status_code=400, detail="Invalid action")
        
        # Log the HITL decision
        project_state.log_agent_action(
            agent_name="HITL",
            action=f"purchase_{request.action}",
            data={
                "order_id": order.order_id,
                "total_cad": order.total_cad,
                "signature": request.user_signature,
                "notes": request.notes
            }
        )
        
        # Save updated state
        await firestore_service.save_session(session_id, project_state.dict())
        
        return {
            "status": "success",
            "action": request.action,
            "order_id": order.order_id,
            "approved": order.approved
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"HITL confirmation failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/sessions/{session_id}")
async def delete_session(session_id: str):
    """
    Delete a session from Firestore.
    
    Used for cleanup or user-initiated session deletion.
    """
    logger.info(f"🗑️  Deleting session: {session_id}")
    
    try:
        firestore_service = get_firestore_service()
        await firestore_service.delete_session(session_id)
        
        return {"status": "deleted", "session_id": session_id}
        
    except Exception as e:
        logger.error(f"Failed to delete session: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/sessions/user/{user_id}")
async def list_user_sessions(user_id: str, limit: int = 50):
    """
    List all sessions for a user.
    
    Used for showing user's project history.
    """
    logger.info(f"📋 Listing sessions for user: {user_id}")
    
    try:
        firestore_service = get_firestore_service()
        sessions = await firestore_service.list_user_sessions(user_id, limit)
        
        return {"user_id": user_id, "sessions": sessions, "count": len(sessions)}
        
    except Exception as e:
        logger.error(f"Failed to list sessions: {e}")
        raise HTTPException(status_code=500, detail=str(e))
