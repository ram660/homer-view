"""
Design Discovery Service - Design inspiration search and recommendations

Curated design gallery with search and filtering capabilities.
"""

import logging
from typing import List, Dict, Any, Optional
import random

logger = logging.getLogger(__name__)


class DesignDiscoveryService:
    """Service for design inspiration and discovery."""
    
    def __init__(self):
        """Initialize design discovery service."""
        self.curated_designs = self._load_curated_designs()
        logger.info("Design discovery service initialized")
    
    async def search_designs(
        self,
        query: Optional[str] = None,
        style: Optional[str] = None,
        room_type: Optional[str] = None,
        budget_max: Optional[float] = None,
        limit: int = 20,
        offset: int = 0
    ) -> List[Dict[str, Any]]:
        """
        Search design inspirations.
        
        Args:
            query: Search query
            style: Design style filter (modern, rustic, etc.)
            room_type: Room type filter (kitchen, bathroom, etc.)
            budget_max: Maximum budget filter
            limit: Number of results
            offset: Pagination offset
            
        Returns:
            List of design inspirations
        """
        designs = self.curated_designs.copy()
        
        # Apply filters
        if style:
            designs = [d for d in designs if d.get("style", "").lower() == style.lower()]
        
        if room_type:
            designs = [d for d in designs if d.get("room_type", "").lower() == room_type.lower()]
        
        if budget_max:
            designs = [d for d in designs if d.get("estimated_cost", 0) <= budget_max]
        
        if query:
            # Simple keyword search
            query_lower = query.lower()
            designs = [
                d for d in designs
                if query_lower in d.get("title", "").lower() or
                   query_lower in d.get("description", "").lower()
            ]
        
        # Pagination
        return designs[offset:offset + limit]
    
    async def get_popular_categories(self) -> List[Dict[str, Any]]:
        """Get popular design categories."""
        return [
            {
                "name": "Modern Kitchens",
                "style": "modern",
                "room_type": "kitchen",
                "count": 45,
                "thumbnail": "/categories/modern_kitchen.jpg"
            },
            {
                "name": "Spa Bathrooms",
                "style": "modern",
                "room_type": "bathroom",
                "count": 32,
                "thumbnail": "/categories/spa_bathroom.jpg"
            },
            {
                "name": "Rustic Living Rooms",
                "style": "rustic",
                "room_type": "living_room",
                "count": 28,
                "thumbnail": "/categories/rustic_living.jpg"
            },
            {
                "name": "Coastal Bedrooms",
                "style": "coastal",
                "room_type": "bedroom",
                "count": 24,
                "thumbnail": "/categories/coastal_bedroom.jpg"
            }
        ]
    
    def _load_curated_designs(self) -> List[Dict[str, Any]]:
        """Load curated design gallery (demo data)."""
        
        styles = ["modern", "rustic", "coastal", "industrial", "traditional", "scandinavian"]
        rooms = ["kitchen", "bathroom", "living_room", "bedroom", "dining_room"]
        
        designs = []
        
        for i in range(50):
            style = random.choice(styles)
            room = random.choice(rooms)
            
            designs.append({
                "design_id": f"design_{i+1:04d}",
                "title": f"{style.title()} {room.replace('_', ' ').title()} Design",
                "description": f"Beautiful {style} design featuring premium finishes and thoughtful layout.",
                "style": style,
                "room_type": room,
                "image_url": f"/designs/{room}_{style}_{i+1}.jpg",
                "estimated_cost": random.randint(5000, 50000),
                "likes_count": random.randint(50, 500),
                "saves_count": random.randint(20, 200),
                "designer": f"Designer {random.randint(1, 20)}",
                "tags": [style, room, random.choice(["budget-friendly", "luxury", "eco-friendly"])]
            })
        
        return designs
    
    async def get_recommendations(
        self,
        based_on_project_id: str
    ) -> List[Dict[str, Any]]:
        """
        Get personalized design recommendations based on user's project.
        
        Args:
            based_on_project_id: Project ID to base recommendations on
            
        Returns:
            List of recommended designs
        """
        # TODO: Use project style/room type to filter
        # For now, return random selection
        return random.sample(self.curated_designs, min(10, len(self.curated_designs)))


# Global service instance
design_discovery_service = DesignDiscoveryService()
