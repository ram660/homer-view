from datetime import datetime
from typing import Optional

import logging
from sqlalchemy.orm import Session

from db_config import SessionLocal
from models.project_session_db import ProjectSessionDB
from models.session import Message, ProjectSession, ProjectState

logger = logging.getLogger(__name__)


class SessionManager:
    """Session manager backed by the database.

    This replaces the previous in-memory dict with a thin
    SQLAlchemy-backed layer, while keeping the public interface and the
    Pydantic ``ProjectSession`` model used throughout the app.
    """

    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(SessionManager, cls).__new__(cls)
        return cls._instance

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------
    def _get_db(self) -> Session:
        """Return a new SQLAlchemy session.

        We do not reuse connections here to keep things simple and
        friendly for Cloud Run, where processes are short-lived and
        connection pooling is handled by SQLAlchemy/pgBouncer/Cloud SQL.
        """

        return SessionLocal()

    def _to_pydantic(self, db_obj: ProjectSessionDB) -> ProjectSession:
        """Convert a ``ProjectSessionDB`` row into a Pydantic ``ProjectSession``."""

        messages_data = db_obj.messages or []
        state_data = db_obj.state or {}
        reference_images = db_obj.reference_images or []

        messages = [Message(**m) for m in messages_data]
        state = ProjectState(**state_data) if state_data else ProjectState()

        created_ts = (
            db_obj.created_at.timestamp() if db_obj.created_at else datetime.now().timestamp()
        )
        updated_ts = (
            db_obj.updated_at.timestamp() if db_obj.updated_at else created_ts
        )

        return ProjectSession(
            session_id=db_obj.session_id,
            project_name=db_obj.project_name,
            project_type=db_obj.project_type,
            created_at=created_ts,
            updated_at=updated_ts,
            messages=messages,
            state=state,
            dimensions=db_obj.dimensions,
            guide_data=db_obj.guide_data,
            reference_images=reference_images,
            total_tokens_used=getattr(db_obj, 'total_tokens_used', 0),
            total_cost_usd=getattr(db_obj, 'total_cost_usd', 0.0),
            guides_generated=getattr(db_obj, 'guides_generated', 0),
            last_activity_time=getattr(db_obj, 'last_activity_time', updated_ts),
        )

    def _apply_pydantic(self, db_obj: ProjectSessionDB, session: ProjectSession) -> None:
        """Copy fields from a Pydantic ``ProjectSession`` to the DB row."""

        db_obj.session_id = session.session_id
        db_obj.project_name = session.project_name
        db_obj.project_type = session.project_type

        db_obj.messages = [m.model_dump() for m in session.messages]
        db_obj.state = session.state.model_dump()
        db_obj.dimensions = session.dimensions
        db_obj.guide_data = session.guide_data
        db_obj.reference_images = session.reference_images
        
        # Token tracking fields (P1)
        if hasattr(db_obj, 'total_tokens_used'):
            db_obj.total_tokens_used = session.total_tokens_used
        if hasattr(db_obj, 'total_cost_usd'):
            db_obj.total_cost_usd = session.total_cost_usd
        if hasattr(db_obj, 'guides_generated'):
            db_obj.guides_generated = session.guides_generated
        if hasattr(db_obj, 'last_activity_time'):
            db_obj.last_activity_time = datetime.fromtimestamp(session.last_activity_time)

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------
    def create_session(
        self,
        project_name: str = "New Project",
        project_type: str = "general",
    ) -> ProjectSession:
        """Create a new session and persist it to the database."""

        session = ProjectSession(project_name=project_name, project_type=project_type)

        db = self._get_db()
        try:
            db_obj = ProjectSessionDB(
                session_id=session.session_id,
                project_name=session.project_name,
                project_type=session.project_type,
            )
            self._apply_pydantic(db_obj, session)
            db.add(db_obj)
            db.commit()
            logger.info(f"Created new project session in DB: {session.session_id}")
        except Exception:
            logger.exception("Failed to create project session in DB")
            db.rollback()
        finally:
            db.close()

        return session

    def get_session(self, session_id: str) -> Optional[ProjectSession]:
        """Retrieve a session by ``session_id`` from the database."""

        db = self._get_db()
        try:
            db_obj = (
                db.query(ProjectSessionDB)
                .filter(ProjectSessionDB.session_id == session_id)
                .first()
            )
            if not db_obj:
                return None
            return self._to_pydantic(db_obj)
        finally:
            db.close()

    def update_session(self, session: ProjectSession) -> None:
        """Persist changes to an existing session.

        If the session does not yet exist in the DB (e.g. was created
        purely in memory), it will be inserted.
        """

        db = self._get_db()
        try:
            db_obj = (
                db.query(ProjectSessionDB)
                .filter(ProjectSessionDB.session_id == session.session_id)
                .first()
            )
            if not db_obj:
                db_obj = ProjectSessionDB(session_id=session.session_id)
                db.add(db_obj)

            self._apply_pydantic(db_obj, session)
            db.commit()
        except Exception:
            logger.exception("Failed to update project session in DB")
            db.rollback()
        finally:
            db.close()

    def delete_session(self, session_id: str) -> None:
        """Delete a session from the database."""

        db = self._get_db()
        try:
            db.query(ProjectSessionDB).filter(
                ProjectSessionDB.session_id == session_id
            ).delete()
            db.commit()
        except Exception:
            logger.exception("Failed to delete project session from DB")
            db.rollback()
        finally:
            db.close()
    
    def cleanup_expired_sessions(self, timeout_minutes: int = 30) -> int:
        """Delete sessions that have been inactive for longer than timeout_minutes.
        
        Args:
            timeout_minutes: Inactivity threshold in minutes (default: 30)
            
        Returns:
            Number of sessions deleted
        """
        from services.execution_logger import close_execution_logger
        import time
        
        db = self._get_db()
        deleted_count = 0
        
        try:
            # Calculate cutoff timestamp
            cutoff_time = time.time() - (timeout_minutes * 60)
            cutoff_datetime = datetime.fromtimestamp(cutoff_time)
            
            # Find expired sessions
            # Note: This assumes last_activity_time exists in DB schema
            # For now, we'll use updated_at as a fallback
            expired_sessions = (
                db.query(ProjectSessionDB)
                .filter(ProjectSessionDB.updated_at < cutoff_datetime)
                .all()
            )
            
            for session in expired_sessions:
                # Close execution logger if open
                try:
                    close_execution_logger(session.session_id)
                except Exception as e:
                    logger.warning(f"Could not close execution logger for {session.session_id}: {e}")
                
                # Delete from database
                db.delete(session)
                deleted_count += 1
                logger.info(f"Deleted expired session: {session.session_id}")
            
            db.commit()
            
            if deleted_count > 0:
                logger.info(f"Cleaned up {deleted_count} expired sessions (timeout: {timeout_minutes}min)")
            
        except Exception:
            logger.exception("Failed to cleanup expired sessions")
            db.rollback()
        finally:
            db.close()
        
        return deleted_count
    
    def get_active_sessions_count(self) -> int:
        """Get count of all active sessions in database."""
        db = self._get_db()
        try:
            return db.query(ProjectSessionDB).count()
        finally:
            db.close()


# Global singleton instance used across the app
session_manager = SessionManager()
