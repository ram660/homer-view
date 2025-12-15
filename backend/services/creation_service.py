"""
Service for managing creations (gallery items).
Handles CRUD operations for transformations, generated images, and DIY guides.
"""
import logging
from typing import List, Optional, Dict, Any
from datetime import datetime
from sqlalchemy.orm import Session
from sqlalchemy import desc, and_, or_

from db_config import SessionLocal
from models.creation import Creation, CreationTag, CreationLike

logger = logging.getLogger(__name__)


class CreationService:
    """Service for managing user creations and gallery items."""
    
    def __init__(self):
        pass
    
    def _get_db(self) -> Session:
        """Get database session."""
        return SessionLocal()
    
    def create_creation(
        self,
        session_id: str,
        creation_type: str,
        title: str,
        description: Optional[str] = None,
        original_image_url: Optional[str] = None,
        generated_image_url: Optional[str] = None,
        thumbnail_url: Optional[str] = None,
        project_type: Optional[str] = None,
        style: Optional[str] = None,
        guide_data: Optional[Dict[str, Any]] = None,
        analysis_data: Optional[Dict[str, Any]] = None,
        estimated_cost_diy: Optional[float] = None,
        estimated_cost_professional: Optional[float] = None,
        tags: Optional[List[str]] = None,
        user_id: Optional[str] = None,
    ) -> Creation:
        """Create a new creation entry."""
        db = self._get_db()
        try:
            creation = Creation(
                session_id=session_id,
                user_id=user_id,
                creation_type=creation_type,
                title=title,
                description=description,
                original_image_url=original_image_url,
                generated_image_url=generated_image_url,
                thumbnail_url=thumbnail_url,
                project_type=project_type,
                style=style,
                guide_data=guide_data,
                analysis_data=analysis_data,
                estimated_cost_diy=estimated_cost_diy,
                estimated_cost_professional=estimated_cost_professional,
                tags=tags,
            )
            
            db.add(creation)
            db.commit()
            db.refresh(creation)
            
            # Update tag usage counts
            if tags:
                self._update_tag_counts(tags, db)
            
            logger.info(f"✅ Created {creation_type}: {creation.id}")
            return creation
            
        except Exception as e:
            logger.error(f"❌ Error creating creation: {str(e)}", exc_info=True)
            db.rollback()
            raise
        finally:
            db.close()
    
    def get_creation(self, creation_id: str) -> Optional[Dict[str, Any]]:
        """Get a single creation by ID."""
        db = self._get_db()
        try:
            creation = db.query(Creation).filter(
                Creation.id == creation_id,
                Creation.deleted_at.is_(None)
            ).first()

            if not creation:
                return None

            # Increment view count
            creation.view_count += 1
            db.commit()

            # Convert to dict to avoid session issues
            result = {
                'id': creation.id,
                'session_id': creation.session_id,
                'user_id': creation.user_id,
                'creation_type': creation.creation_type,
                'title': creation.title,
                'description': creation.description,
                'original_image_url': creation.original_image_url,
                'generated_image_url': creation.generated_image_url,
                'thumbnail_url': creation.thumbnail_url,
                'project_type': creation.project_type,
                'style': creation.style,
                'guide_data': creation.guide_data,
                'analysis_data': creation.analysis_data,
                'estimated_cost_diy': creation.estimated_cost_diy,
                'estimated_cost_professional': creation.estimated_cost_professional,
                'is_favorite': creation.is_favorite,
                'is_public': creation.is_public,
                'view_count': creation.view_count,
                'tags': creation.tags,
                'created_at': creation.created_at,
                'updated_at': creation.updated_at,
            }

            return result
        finally:
            db.close()
    
    def get_creations(
        self,
        user_id: Optional[str] = None,
        session_id: Optional[str] = None,
        creation_type: Optional[str] = None,
        project_type: Optional[str] = None,
        is_favorite: Optional[bool] = None,
        is_public: Optional[bool] = None,
        tags: Optional[List[str]] = None,
        limit: int = 50,
        offset: int = 0,
        sort_by: str = "created_at",
        sort_order: str = "desc"
    ) -> List[Dict[str, Any]]:
        """Get creations with filters."""
        db = self._get_db()
        try:
            query = db.query(Creation).filter(Creation.deleted_at.is_(None))

            # Apply filters
            if user_id:
                query = query.filter(Creation.user_id == user_id)
            if session_id:
                query = query.filter(Creation.session_id == session_id)
            if creation_type:
                query = query.filter(Creation.creation_type == creation_type)
            if project_type:
                query = query.filter(Creation.project_type == project_type)
            if is_favorite is not None:
                query = query.filter(Creation.is_favorite == is_favorite)
            if is_public is not None:
                query = query.filter(Creation.is_public == is_public)

            # Tag filtering (if tags provided, match any)
            if tags:
                # This is a simple implementation; for better performance use array operators
                tag_filters = [Creation.tags.contains([tag]) for tag in tags]
                query = query.filter(or_(*tag_filters))

            # Sorting
            sort_column = getattr(Creation, sort_by, Creation.created_at)
            if sort_order == "desc":
                query = query.order_by(desc(sort_column))
            else:
                query = query.order_by(sort_column)

            # Pagination
            query = query.limit(limit).offset(offset)

            creations = query.all()

            # Convert to dicts to avoid session issues
            results = []
            for creation in creations:
                results.append({
                    'id': creation.id,
                    'session_id': creation.session_id,
                    'user_id': creation.user_id,
                    'creation_type': creation.creation_type,
                    'title': creation.title,
                    'description': creation.description,
                    'original_image_url': creation.original_image_url,
                    'generated_image_url': creation.generated_image_url,
                    'thumbnail_url': creation.thumbnail_url,
                    'project_type': creation.project_type,
                    'style': creation.style,
                    'estimated_cost_diy': creation.estimated_cost_diy,
                    'estimated_cost_professional': creation.estimated_cost_professional,
                    'is_favorite': creation.is_favorite,
                    'is_public': creation.is_public,
                    'view_count': creation.view_count,
                    'tags': creation.tags,
                    'created_at': creation.created_at,
                })

            return results
        finally:
            db.close()
    
    def _update_tag_counts(self, tags: List[str], db: Session):
        """Update usage counts for tags."""
        for tag_name in tags:
            tag = db.query(CreationTag).filter(CreationTag.name == tag_name).first()
            if tag:
                tag.usage_count += 1
            else:
                tag = CreationTag(name=tag_name, usage_count=1)
                db.add(tag)
        db.commit()


# Global instance
creation_service = CreationService()

