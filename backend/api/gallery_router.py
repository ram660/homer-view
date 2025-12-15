"""
Gallery API endpoints for browsing and managing creations.
"""
import logging
from fastapi import APIRouter, HTTPException, Query
from typing import List, Optional
from pydantic import BaseModel

from services.creation_service import creation_service

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/gallery", tags=["gallery"])


class CreationResponse(BaseModel):
    """Response model for a creation."""
    id: str
    session_id: str
    user_id: Optional[str]
    creation_type: str
    title: str
    description: Optional[str]
    original_image_url: Optional[str]
    generated_image_url: Optional[str]
    thumbnail_url: Optional[str]
    project_type: Optional[str]
    style: Optional[str]
    estimated_cost_diy: Optional[float]
    estimated_cost_professional: Optional[float]
    is_favorite: bool
    is_public: bool
    view_count: int
    tags: Optional[List[str]]
    created_at: str
    
    class Config:
        from_attributes = True


class GalleryListResponse(BaseModel):
    """Response model for gallery list."""
    creations: List[CreationResponse]
    total: int
    limit: int
    offset: int


@router.get("/creations", response_model=GalleryListResponse)
async def get_creations(
    user_id: Optional[str] = Query(None, description="Filter by user ID"),
    session_id: Optional[str] = Query(None, description="Filter by session ID"),
    creation_type: Optional[str] = Query(None, description="Filter by type: transformation, generated_image, diy_guide"),
    project_type: Optional[str] = Query(None, description="Filter by project type: kitchen, bathroom, etc."),
    is_favorite: Optional[bool] = Query(None, description="Filter favorites only"),
    is_public: Optional[bool] = Query(None, description="Filter public creations"),
    tags: Optional[str] = Query(None, description="Comma-separated tags"),
    limit: int = Query(50, ge=1, le=100, description="Number of results"),
    offset: int = Query(0, ge=0, description="Offset for pagination"),
    sort_by: str = Query("created_at", description="Sort field"),
    sort_order: str = Query("desc", description="Sort order: asc or desc")
):
    """
    Get list of creations with filters.
    
    **Examples:**
    - Get all transformations: `?creation_type=transformation`
    - Get kitchen projects: `?project_type=kitchen`
    - Get favorites: `?is_favorite=true`
    - Get by session: `?session_id=abc-123`
    """
    try:
        # Parse tags
        tag_list = tags.split(",") if tags else None
        
        creations = creation_service.get_creations(
            user_id=user_id,
            session_id=session_id,
            creation_type=creation_type,
            project_type=project_type,
            is_favorite=is_favorite,
            is_public=is_public,
            tags=tag_list,
            limit=limit,
            offset=offset,
            sort_by=sort_by,
            sort_order=sort_order
        )
        
        # Convert to response models
        creation_responses = [
            CreationResponse(
                id=c['id'],
                session_id=c['session_id'],
                user_id=c['user_id'],
                creation_type=c['creation_type'],
                title=c['title'],
                description=c['description'],
                original_image_url=c['original_image_url'],
                generated_image_url=c['generated_image_url'],
                thumbnail_url=c['thumbnail_url'],
                project_type=c['project_type'],
                style=c['style'],
                estimated_cost_diy=c['estimated_cost_diy'],
                estimated_cost_professional=c['estimated_cost_professional'],
                is_favorite=c['is_favorite'],
                is_public=c['is_public'],
                view_count=c['view_count'],
                tags=c['tags'],
                created_at=c['created_at'].isoformat() if hasattr(c['created_at'], 'isoformat') else str(c['created_at'])
            )
            for c in creations
        ]
        
        return GalleryListResponse(
            creations=creation_responses,
            total=len(creation_responses),  # TODO: Add count query
            limit=limit,
            offset=offset
        )
        
    except Exception as e:
        logger.error(f"❌ Error fetching creations: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/creations/{creation_id}", response_model=CreationResponse)
async def get_creation(creation_id: str):
    """Get a single creation by ID."""
    try:
        creation = creation_service.get_creation(creation_id)
        
        if not creation:
            raise HTTPException(status_code=404, detail="Creation not found")
        
        return CreationResponse(
            id=creation['id'],
            session_id=creation['session_id'],
            user_id=creation['user_id'],
            creation_type=creation['creation_type'],
            title=creation['title'],
            description=creation['description'],
            original_image_url=creation['original_image_url'],
            generated_image_url=creation['generated_image_url'],
            thumbnail_url=creation['thumbnail_url'],
            project_type=creation['project_type'],
            style=creation['style'],
            estimated_cost_diy=creation['estimated_cost_diy'],
            estimated_cost_professional=creation['estimated_cost_professional'],
            is_favorite=creation['is_favorite'],
            is_public=creation['is_public'],
            view_count=creation['view_count'],
            tags=creation['tags'],
            created_at=creation['created_at'].isoformat() if hasattr(creation['created_at'], 'isoformat') else str(creation['created_at'])
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ Error fetching creation: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))

