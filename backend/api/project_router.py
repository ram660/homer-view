"""
Project Router - Project management endpoints

Provides CRUD operations for renovation projects.
"""

import logging
from fastapi import APIRouter, HTTPException, Depends
from typing import List, Optional
from pydantic import BaseModel

from services.project_service import project_service, ProjectService
from models.project_state import ProjectState

logger = logging.getLogger(__name__)

router = APIRouter(tags=["projects"])


class CreateProjectRequest(BaseModel):
    """Request model for creating a project"""
    user_id: str
    project_type: str
    user_prompt: str
    budget_cap_cad: Optional[float] = None
    timeline_days: Optional[int] = None
    zip_code: Optional[str] = None


@router.post("/projects")
async def create_project(request: CreateProjectRequest):
    """
    Create a new renovation project.
    
    Returns:
        Created project with project_id and session_id
    """
    try:
        project_state = ProjectService.create_project(
            user_id=request.user_id,
            project_type=request.project_type,
            user_prompt=request.user_prompt,
            budget_cap_cad=request.budget_cap_cad,
            timeline_days=request.timeline_days,
            zip_code=request.zip_code
        )
        
        return {
            "project_id": project_state.project_id,
            "session_id": project_state.session_id,
            "project_type": project_state.project_type,
            "current_phase": project_state.current_phase.value,
            "created_at": project_state.created_at.isoformat()
        }
        
    except Exception as e:
        logger.error(f"Failed to create project: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/projects/user/{user_id}")
async def list_user_projects(user_id: str, active_only: bool = True):
    """
    List all projects for a user.
    
    Args:
        user_id: User identifier
        active_only: Only return non-archived projects
        
    Returns:
        List of project summaries
    """
    try:
        projects = ProjectService.list_projects(user_id, active_only=active_only)
        return {"projects": projects}
        
    except Exception as e:
        logger.error(f"Failed to list projects: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/projects/{project_id}")
async def get_project(project_id: str):
    """
    Get full project details.
    
    Returns:
        Complete ProjectState
    """
    try:
        project_state = ProjectService.get_project(project_id)
        
        if not project_state:
            raise HTTPException(status_code=404, detail="Project not found")
        
        return project_state.dict()
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get project: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/projects/{project_id}/budget")
async def get_project_budget(project_id: str):
    """
    Get budget summary for a project.
    
    Returns:
        Budget breakdown with cap, estimated, committed, and remaining
    """
    try:
        budget = ProjectService.get_budget_summary(project_id)
        return budget
        
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        logger.error(f"Failed to get budget: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.put("/projects/{project_id}")
async def update_project(project_id: str, project_state: dict):
    """
    Update existing project.
    
    Args:
        project_id: Project identifier
        project_state: Updated ProjectState as dict
    """
    try:
        # Convert dict to ProjectState
        state = ProjectState(**project_state)
        
        if state.project_id != project_id:
            raise HTTPException(status_code=400, detail="Project ID mismatch")
        
        ProjectService.update_project(state)
        
        return {"status": "updated", "project_id": project_id}
        
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        logger.error(f"Failed to update project: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/projects/{project_id}")
async def archive_project(project_id: str):
    """
    Archive a project (soft delete).
    
    Args:
        project_id: Project identifier
    """
    try:
        ProjectService.archive_project(project_id)
        return {"status": "archived", "project_id": project_id}
        
    except Exception as e:
        logger.error(f"Failed to archive project: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))
