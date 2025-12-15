"""
Project Service - CRUD operations for renovation projects

Manages project lifecycle, persistence, and state transitions.
Provides interface between API and database (SQLite/Firestore).
"""

import logging
from typing import List, Dict, Any, Optional
from datetime import datetime
import json
from sqlalchemy.orm import Session
from sqlalchemy import create_engine, Column, String, Float, Integer, DateTime, Text, Boolean
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

from models.project_state import ProjectState, ProjectPhase
from db_config import get_db

logger = logging.getLogger(__name__)

Base = declarative_base()


class ProjectModel(Base):
    """SQLAlchemy model for projects table."""
    __tablename__ = "projects"
    
    project_id = Column(String, primary_key=True)
    user_id = Column(String, nullable=False, index=True)
    session_id = Column(String, unique=True)
    
    # Metadata
    project_type = Column(String)
    current_phase = Column(String, default="INTAKE")
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # User inputs
    user_prompt = Column(Text)
    budget_cap_cad = Column(Float, nullable=True)
    timeline_days = Column(Integer, nullable=True)
    zip_code = Column(String, nullable=True)
    
    # Costs
    estimated_cost_diy_cad = Column(Float, nullable=True)
    estimated_cost_professional_cad = Column(Float, nullable=True)
    committed_spend_cad = Column(Float, default=0.0)
    
    # State (JSON serialized)
    full_state_json = Column(Text)  # Complete ProjectState as JSON
    
    # Status flags
    is_archived = Column(Boolean, default=False)
    project_suitable_for_diy = Column(Boolean, default=True)


class ProjectService:
    """Service for managing renovation projects."""
    
    @staticmethod
    def create_project(
        user_id: str,
        project_type: str,
        user_prompt: str,
        budget_cap_cad: Optional[float] = None,
        timeline_days: Optional[int] = None,
        zip_code: Optional[str] = None
    ) -> ProjectState:
        """
        Create a new renovation project.
        
        Args:
            user_id: User identifier
            project_type: Type of project (kitchen, bathroom, etc.)
            user_prompt: User's renovation description
            budget_cap_cad: Optional budget limit
            timeline_days: Optional timeline constraint
            zip_code: Optional location
            
        Returns:
            ProjectState with project_id and session_id
        """
        import uuid
        
        # Generate IDs
        project_id = f"proj_{uuid.uuid4().hex[:12]}"
        session_id = f"sess_{uuid.uuid4().hex[:12]}"
        
        # Create ProjectState
        project_state = ProjectState(
            project_id=project_id,
            session_id=session_id,
            user_id=user_id,
            project_type=project_type,
            user_prompt=user_prompt,
            budget_cap_cad=budget_cap_cad,
            timeline_days=timeline_days,
            zip_code=zip_code,
            current_phase=ProjectPhase.INTAKE,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
        
        # Save to database
        db = next(get_db())
        try:
            project_model = ProjectModel(
                project_id=project_id,
                user_id=user_id,
                session_id=session_id,
                project_type=project_type,
                user_prompt=user_prompt,
                budget_cap_cad=budget_cap_cad,
                timeline_days=timeline_days,
                zip_code=zip_code,
                current_phase=ProjectPhase.INTAKE.value,
                full_state_json=project_state.json()
            )
            
            db.add(project_model)
            db.commit()
            db.refresh(project_model)
            
            logger.info(f"Created project {project_id} for user {user_id}")
            return project_state
            
        except Exception as e:
            db.rollback()
            logger.error(f"Failed to create project: {str(e)}")
            raise
        finally:
            db.close()
    
    @staticmethod
    def get_project(project_id: str) -> Optional[ProjectState]:
        """
        Retrieve project by ID.
        
        Args:
            project_id: Project identifier
            
        Returns:
            ProjectState or None if not found
        """
        db = next(get_db())
        try:
            project = db.query(ProjectModel).filter_by(project_id=project_id).first()
            
            if not project:
                return None
            
            # Deserialize from JSON
            if project.full_state_json:
                state_dict = json.loads(project.full_state_json)
                return ProjectState(**state_dict)
            
            # Fallback: reconstruct from columns
            return ProjectState(
                project_id=project.project_id,
                session_id=project.session_id,
                user_id=project.user_id,
                project_type=project.project_type,
                user_prompt=project.user_prompt,
                budget_cap_cad=project.budget_cap_cad,
                timeline_days=project.timeline_days,
                zip_code=project.zip_code,
                current_phase=ProjectPhase(project.current_phase),
                estimated_cost_diy_cad=project.estimated_cost_diy_cad,
                committed_spend_cad=project.committed_spend_cad
            )
            
        finally:
            db.close()
    
    @staticmethod
    def update_project(project_state: ProjectState) -> None:
        """
        Update existing project.
        
        Args:
            project_state: Updated ProjectState
        """
        db = next(get_db())
        try:
            project = db.query(ProjectModel).filter_by(
                project_id=project_state.project_id
            ).first()
            
            if not project:
                raise ValueError(f"Project {project_state.project_id} not found")
            
            # Update fields
            project.current_phase = project_state.current_phase.value
            project.budget_cap_cad = project_state.budget_cap_cad
            project.timeline_days = project_state.timeline_days
            project.estimated_cost_diy_cad = project_state.estimated_cost_diy_cad
            project.estimated_cost_professional_cad = project_state.estimated_cost_professional_cad
            project.committed_spend_cad = project_state.committed_spend_cad
            project.project_suitable_for_diy = project_state.project_suitable_for_diy
            project.updated_at = datetime.utcnow()
            project.full_state_json = project_state.json()
            
            db.commit()
            logger.info(f"Updated project {project_state.project_id}")
            
        except Exception as e:
            db.rollback()
            logger.error(f"Failed to update project: {str(e)}")
            raise
        finally:
            db.close()
    
    @staticmethod
    def list_projects(
        user_id: str,
        active_only: bool = True
    ) -> List[Dict[str, Any]]:
        """
        List projects for a user.
        
        Args:
            user_id: User identifier
            active_only: Only return non-archived projects
            
        Returns:
            List of project summaries
        """
        db = next(get_db())
        try:
            query = db.query(ProjectModel).filter_by(user_id=user_id)
            
            if active_only:
                query = query.filter_by(is_archived=False)
            
            projects = query.order_by(ProjectModel.updated_at.desc()).all()
            
            return [
                {
                    "project_id": p.project_id,
                    "project_type": p.project_type,
                    "current_phase": p.current_phase,
                    "budget_cap_cad": p.budget_cap_cad,
                    "estimated_cost_diy_cad": p.estimated_cost_diy_cad,
                    "committed_spend_cad": p.committed_spend_cad,
                    "timeline_days": p.timeline_days,
                    "created_at": p.created_at.isoformat(),
                    "updated_at": p.updated_at.isoformat(),
                    "is_archived": p.is_archived
                }
                for p in projects
            ]
            
        finally:
            db.close()
    
    @staticmethod
    def archive_project(project_id: str) -> None:
        """Archive a project (soft delete)."""
        db = next(get_db())
        try:
            project = db.query(ProjectModel).filter_by(project_id=project_id).first()
            
            if project:
                project.is_archived = True
                project.updated_at = datetime.utcnow()
                db.commit()
                logger.info(f"Archived project {project_id}")
            
        except Exception as e:
            db.rollback()
            logger.error(f"Failed to archive project: {str(e)}")
            raise
        finally:
            db.close()
    
    @staticmethod
    def get_budget_summary(project_id: str) -> Dict[str, float]:
        """
        Get budget summary for a project.
        
        Returns:
            Dict with budget, estimated, committed, and remaining amounts
        """
        project_state = ProjectService.get_project(project_id)
        
        if not project_state:
            raise ValueError(f"Project {project_id} not found")
        
        return {
            "budget_cap_cad": project_state.budget_cap_cad or 0.0,
            "estimated_cost_diy_cad": project_state.estimated_cost_diy_cad or 0.0,
            "committed_spend_cad": project_state.committed_spend_cad,
            "remaining_budget_cad": project_state.get_remaining_budget()
        }


# Create tables on import
from db_config import engine
Base.metadata.create_all(bind=engine)

logger.info("✅ Project tables created/verified")


# Global service instance
project_service = ProjectService()
