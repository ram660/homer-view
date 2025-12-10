"""SQLAlchemy models for project sessions.

These models persist session-based DIY projects, tying together
conversation history, dimensions, guide data, and reference images by
session_id. They are designed to work with both local development
(SQLite/Postgres) and Cloud Run + Cloud SQL.
"""
from datetime import datetime

from sqlalchemy import Column, DateTime, Integer, JSON, String

from db_config import Base


class ProjectSessionDB(Base):
    """Persistent representation of a DIY project session.

    This mirrors the shape of models.session.ProjectSession but stores
    everything in a single JSON-friendly row so it is easy to use with
    Postgres JSONB or SQLite.
    """

    __tablename__ = "project_sessions"

    id = Column(Integer, primary_key=True, index=True)

    # Public identifier used by frontend and APIs
    session_id = Column(String(64), unique=True, index=True, nullable=False)

    # Optional link to authenticated user (when available)
    user_id = Column(Integer, index=True, nullable=True)

    project_name = Column(String(255), default="New Project")
    project_type = Column(String(64), default="general")

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # JSON blobs mirroring the Pydantic ProjectSession fields
    messages = Column(JSON, default=list)          # List[Message]
    state = Column(JSON, default=dict)             # ProjectState
    dimensions = Column(JSON, nullable=True)       # Dict[str, Any]
    guide_data = Column(JSON, nullable=True)       # DIYGuide as dict
    reference_images = Column(JSON, default=list)  # List[Dict[str, Any]]

