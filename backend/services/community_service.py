"""
Community Service - Project sharing and social feed

Enables users to share completed projects and browse community renovations.
"""

import logging
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
import random
from sqlalchemy import Column, String, Integer, Float, DateTime, Text, Boolean, ForeignKey
from sqlalchemy.ext.declarative import declarative_base

from db_config import get_db, engine

logger = logging.getLogger(__name__)

Base = declarative_base()


class CommunityPostModel(Base):
    """SQLAlchemy model for community posts."""
    __tablename__ = "community_posts"
    
    post_id = Column(String, primary_key=True)
    project_id = Column(String)  # Reference to project, but no FK constraint
    user_id = Column(String, nullable=False)
    
    # Content
    title = Column(String)
    description = Column(Text)
    before_image_url = Column(String)
    after_image_url = Column(String)
    
    # Stats
    budget_cad = Column(Float)
    timeline_days = Column(Integer)
    diy_percentage = Column(Integer)  # % done by homeowner vs professionals
    
    # Engagement
    likes_count = Column(Integer, default=0)
    views_count = Column(Integer, default=0)
    
    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow)
    is_featured = Column(Boolean, default=False)


class CommunityService:
    """Service for project sharing and community feed."""
    
    @staticmethod
    def share_project(
        project_id: str,
        user_id: str,
        title: str,
        description: str,
        before_image_url: Optional[str] = None,
        after_image_url: Optional[str] = None,
        budget_cad: Optional[float] = None,
        timeline_days: Optional[int] = None,
        diy_percentage: Optional[int] = None
    ) -> Dict[str, Any]:
        """
        Share a completed project to the community.
        
        Args:
            project_id: Project identifier
            user_id: User identifier
            title: Post title
            description: Project description/story
            before_image_url: URL to before image
            after_image_url: URL to after image
            budget_cad: Project budget
            timeline_days: Project duration
            diy_percentage: Percentage done DIY vs professional
            
        Returns:
            Created community post
        """
        import uuid
        
        db = next(get_db())
        try:
            post_id = f"post_{uuid.uuid4().hex[:12]}"
            
            post = CommunityPostModel(
                post_id=post_id,
                project_id=project_id,
                user_id=user_id,
                title=title,
                description=description,
                before_image_url=before_image_url,
                after_image_url=after_image_url,
                budget_cad=budget_cad,
                timeline_days=timeline_days,
                diy_percentage=diy_percentage
            )
            
            db.add(post)
            db.commit()
            db.refresh(post)
            
            logger.info(f"Shared project {project_id} as post {post_id}")
            
            return {
                "post_id": post_id,
                "project_id": project_id,
                "title": title,
                "created_at": post.created_at.isoformat()
            }
            
        except Exception as e:
            db.rollback()
            logger.error(f"Failed to share project: {str(e)}")
            raise
        finally:
            db.close()
    
    @staticmethod
    def get_feed(
        filter_by: str = "latest",
        limit: int = 20,
        offset: int = 0
    ) -> List[Dict[str, Any]]:
        """
        Get community feed posts.
        
        Args:
            filter_by: Filter type (latest, trending, featured)
            limit: Number of posts to return
            offset: Offset for pagination
            
        Returns:
            List of community posts
        """
        db = next(get_db())
        try:
            query = db.query(CommunityPostModel)
            
            if filter_by == "featured":
                query = query.filter_by(is_featured=True)
            elif filter_by == "trending":
                # Trending = high engagement in last 7 days
                week_ago = datetime.utcnow() - timedelta(days=7)
                query = query.filter(CommunityPostModel.created_at >= week_ago)
                query = query.order_by(CommunityPostModel.likes_count.desc())
            else:  # latest
                query = query.order_by(CommunityPostModel.created_at.desc())
            
            posts = query.limit(limit).offset(offset).all()
            
            return [
                {
                    "post_id": p.post_id,
                    "project_id": p.project_id,
                    "user_id": p.user_id,
                    "title": p.title,
                    "description": p.description,
                    "before_image_url": p.before_image_url,
                    "after_image_url": p.after_image_url,
                    "budget_cad": p.budget_cad,
                    "timeline_days": p.timeline_days,
                    "diy_percentage": p.diy_percentage,
                    "likes_count": p.likes_count,
                    "views_count": p.views_count,
                    "created_at": p.created_at.isoformat(),
                    "is_featured": p.is_featured
                }
                for p in posts
            ]
            
        finally:
            db.close()
    
    @staticmethod
    def get_demo_feed(limit: int = 20) -> List[Dict[str, Any]]:
        """Get demo community feed for UI testing."""
        
        demo_projects = [
            {
                "title": "Modern Kitchen Transformation",
                "description": "Completely renovated our 1980s kitchen with modern finishes, quartz countertops, and smart appliances.",
                "budget_cad": 28000,
                "timeline_days": 45,
                "diy_percentage": 30,
                "likes_count": 234,
                "before_image": "/demo/kitchen_before.jpg",
                "after_image": "/demo/kitchen_after.jpg"
            },
            {
                "title": "Spa-Like Bathroom Retreat",
                "description": "Transformed dated bathroom into a modern spa with heated floors and frameless shower.",
                "budget_cad": 15500,
                "timeline_days": 21,
                "diy_percentage": 15,
                "likes_count": 189,
                "before_image": "/demo/bathroom_before.jpg",
                "after_image": "/demo/bathroom_after.jpg"
            },
            {
                "title": "Cozy Rustic Living Room",
                "description": "Added reclaimed wood accent wall, replaced flooring, and updated lighting for a warm cabin feel.",
                "budget_cad": 8200,
                "timeline_days": 14,
                "diy_percentage": 75,
                "likes_count": 156,
                "before_image": "/demo/living_before.jpg",
                "after_image": "/demo/living_after.jpg"
            }
        ]
        
        posts = []
        for i, proj in enumerate(demo_projects[:limit]):
            posts.append({
                "post_id": f"demo_post_{i+1}",
                "user_id": f"user_{random.randint(100, 999)}",
                "title": proj["title"],
                "description": proj["description"],
                "before_image_url": proj["before_image"],
                "after_image_url": proj["after_image"],
                "budget_cad": proj["budget_cad"],
                "timeline_days": proj["timeline_days"],
                "diy_percentage": proj["diy_percentage"],
                "likes_count": proj["likes_count"],
                "views_count": proj["likes_count"] * 8,
                "created_at": (datetime.utcnow() - timedelta(days=random.randint(1, 30))).isoformat(),
                "is_featured": i < 2
            })
        
        return posts


# Create tables
Base.metadata.create_all(bind=engine)

# Global service instance
community_service = CommunityService()
