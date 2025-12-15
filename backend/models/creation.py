"""
Creation model for storing all generated content (images, transformations, guides).
This enables the gallery feature and content management.
"""
from sqlalchemy import Column, String, Text, Float, Integer, DateTime, JSON, Boolean, ForeignKey, Index
from sqlalchemy.orm import relationship
from datetime import datetime
import uuid

from db_config import Base


class Creation(Base):
    """
    Stores all user-generated content including:
    - Image transformations
    - Generated images
    - DIY guides
    - Design variations
    """
    __tablename__ = "creations"

    # Primary Key
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    
    # User & Session Info
    user_id = Column(String(100), nullable=True, index=True)  # For future auth
    session_id = Column(String(36), ForeignKey('project_sessions.session_id'), nullable=False, index=True)
    
    # Creation Type
    creation_type = Column(String(50), nullable=False, index=True)  
    # Types: 'transformation', 'generated_image', 'diy_guide', 'variation', 'analysis'
    
    # Content
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    
    # Images
    original_image_url = Column(Text, nullable=True)  # Before image
    generated_image_url = Column(Text, nullable=True)  # After/generated image
    thumbnail_url = Column(Text, nullable=True)  # Thumbnail for gallery
    
    # Additional images (variations, steps, etc.)
    additional_images = Column(JSON, nullable=True)  # List of image URLs
    
    # Metadata
    project_type = Column(String(50), nullable=True, index=True)  # kitchen, bathroom, etc.
    style = Column(String(100), nullable=True)  # modern, rustic, etc.
    room_type = Column(String(100), nullable=True)
    
    # Guide Data (for DIY guides)
    guide_data = Column(JSON, nullable=True)  # Full DIY guide JSON
    
    # Analysis Data (for image analysis)
    analysis_data = Column(JSON, nullable=True)  # Dimensions, materials, damage, etc.
    
    # Costs & Estimates
    estimated_cost_diy = Column(Float, nullable=True)
    estimated_cost_professional = Column(Float, nullable=True)
    
    # User Interaction
    is_favorite = Column(Boolean, default=False, index=True)
    is_public = Column(Boolean, default=False, index=True)  # For community sharing
    view_count = Column(Integer, default=0)
    
    # Tags for search
    tags = Column(JSON, nullable=True)  # List of tags
    
    # Vector embedding for semantic search (pgvector)
    # This will be added when we enable pgvector extension
    # embedding = Column(Vector(1536), nullable=True)  # OpenAI ada-002 dimension
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Soft delete
    deleted_at = Column(DateTime, nullable=True)
    
    # Relationships
    # session = relationship("ProjectSessionDB", back_populates="creations")
    
    # Indexes for common queries
    __table_args__ = (
        Index('idx_user_created', 'user_id', 'created_at'),
        Index('idx_type_created', 'creation_type', 'created_at'),
        Index('idx_project_type_created', 'project_type', 'created_at'),
        Index('idx_favorites', 'user_id', 'is_favorite', 'created_at'),
        Index('idx_public', 'is_public', 'created_at'),
    )

    def __repr__(self):
        return f"<Creation(id={self.id}, type={self.creation_type}, title={self.title})>"


class CreationTag(Base):
    """Tags for categorizing and searching creations"""
    __tablename__ = "creation_tags"
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String(100), nullable=False, unique=True, index=True)
    category = Column(String(50), nullable=True)  # style, room, material, etc.
    usage_count = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    def __repr__(self):
        return f"<CreationTag(name={self.name}, count={self.usage_count})>"


class CreationLike(Base):
    """User likes/favorites for creations (for future social features)"""
    __tablename__ = "creation_likes"
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    creation_id = Column(String(36), ForeignKey('creations.id'), nullable=False, index=True)
    user_id = Column(String(100), nullable=False, index=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    __table_args__ = (
        Index('idx_creation_user', 'creation_id', 'user_id', unique=True),
    )
    
    def __repr__(self):
        return f"<CreationLike(creation_id={self.creation_id}, user_id={self.user_id})>"

