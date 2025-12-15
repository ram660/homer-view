"""
Analysis Storage Service - Stores comprehensive analysis results in database

Handles both JSONB storage (full fidelity) and normalized table inserts
for efficient querying and analytics.

Tables managed:
- transformations (JSONB columns: dimension_analysis, hazard_analysis, image_analysis, etc.)
- object_inventory (30-50 rows per analysis)
- material_catalog (10-20 rows per analysis)
- hazard_details (0-10 rows per analysis)
- color_palette (7 rows per analysis)
- renovation_opportunities (5-15 rows per analysis)
- lighting_fixtures (5-10 rows per analysis)
"""

import logging
from typing import Dict, Any, List, Optional
from datetime import datetime
from sqlalchemy.orm import Session
from sqlalchemy import text

from models.enhanced_prompts_models import DimensionExtractionResponse, HazardDetectionResponse
from models.image_analysis_models import (
    ImageAnalysisResponse, 
    ObjectInventoryItem,
    MaterialCatalogItem,
    ColorPaletteAnalysis
)

logger = logging.getLogger(__name__)


class AnalysisStorageService:
    """
    Service for storing comprehensive analysis results in database.
    
    Responsibilities:
    1. Store full JSON in transformations JSONB columns
    2. Extract and insert normalized data into dedicated tables
    3. Handle bulk inserts efficiently
    4. Provide query methods for analytics
    """
    
    def __init__(self, db_session: Session):
        """
        Initialize with database session.
        
        Args:
            db_session: SQLAlchemy session for database operations
        """
        self.db = db_session
    
    async def store_comprehensive_analysis(
        self,
        user_id: str,
        session_id: str,
        image_ids: List[str],
        dimension_analysis: Optional[DimensionExtractionResponse] = None,
        hazard_analysis: Optional[Dict[str, Any]] = None,
        condition_analysis: Optional[Dict[str, Any]] = None,
        image_analysis: Optional[ImageAnalysisResponse] = None,
        project_id: Optional[str] = None
    ) -> str:
        """
        Store complete analysis results in database.
        
        Args:
            user_id: User who requested analysis
            session_id: Analysis session ID
            image_ids: List of image IDs analyzed
            dimension_analysis: 50+ field dimension extraction
            hazard_analysis: Hazard detection results
            condition_analysis: Condition assessment results
            image_analysis: 500+ field image analysis
            project_id: Optional project ID
        
        Returns:
            transformation_id: ID of created transformation record
        """
        try:
            # Create transformation record
            transformation_id = f"trans_{session_id}"
            
            # Prepare JSONB data
            dimension_json = dimension_analysis.model_dump() if dimension_analysis else None
            hazard_json = hazard_analysis if hazard_analysis else None
            condition_json = condition_analysis if condition_analysis else None
            image_json = image_analysis.model_dump() if image_analysis else None
            
            # Insert into transformations table with JSONB columns
            insert_query = text("""
                INSERT INTO transformations (
                    id, user_id, project_id, 
                    original_image_id, 
                    dimension_analysis, hazard_analysis, 
                    condition_analysis, image_analysis,
                    image_count, analysis_timestamp,
                    status, created_at
                ) VALUES (
                    :id, :user_id, :project_id,
                    :original_image_id,
                    :dimension_analysis::jsonb, :hazard_analysis::jsonb,
                    :condition_analysis::jsonb, :image_analysis::jsonb,
                    :image_count, :analysis_timestamp,
                    'completed', CURRENT_TIMESTAMP
                )
            """)
            
            self.db.execute(insert_query, {
                "id": transformation_id,
                "user_id": user_id,
                "project_id": project_id,
                "original_image_id": image_ids[0] if image_ids else None,
                "dimension_analysis": dimension_json,
                "hazard_analysis": hazard_json,
                "condition_analysis": condition_json,
                "image_analysis": image_json,
                "image_count": len(image_ids),
                "analysis_timestamp": datetime.utcnow().isoformat()
            })
            
            # Insert into normalized tables
            if image_analysis:
                await self._store_object_inventory(transformation_id, image_analysis.object_inventory)
                await self._store_material_catalog(transformation_id, image_analysis.material_catalog)
                await self._store_color_palette(transformation_id, image_analysis.color_palette)
                await self._store_renovation_opportunities(transformation_id, image_analysis.renovation_opportunities)
                await self._store_lighting_fixtures(transformation_id, image_analysis.lighting)
            
            if hazard_analysis and "hazards_identified" in hazard_analysis:
                await self._store_hazard_details(transformation_id, hazard_analysis["hazards_identified"])
            
            self.db.commit()
            
            logger.info(f"✅ Stored comprehensive analysis: {transformation_id}")
            return transformation_id
            
        except Exception as e:
            logger.error(f"Error storing analysis: {e}", exc_info=True)
            self.db.rollback()
            raise
    
    async def _store_object_inventory(
        self, 
        transformation_id: str, 
        objects: List[ObjectInventoryItem]
    ):
        """Store detected objects in object_inventory table"""
        if not objects:
            return
        
        try:
            for obj in objects[:50]:  # Limit to 50 objects
                insert_query = text("""
                    INSERT INTO object_inventory (
                        transformation_id, name, type, location,
                        material, color, condition, dimensions,
                        estimated_value, wear_level, replacement_cost,
                        diy_friendly, maintenance_required
                    ) VALUES (
                        :transformation_id, :name, :type, :location,
                        :material, :color, :condition, :dimensions::jsonb,
                        :estimated_value, :wear_level, :replacement_cost,
                        :diy_friendly, :maintenance_required
                    )
                """)
                
                self.db.execute(insert_query, {
                    "transformation_id": transformation_id,
                    "name": obj.name,
                    "type": obj.type,
                    "location": obj.location,
                    "material": obj.material,
                    "color": obj.color.model_dump() if hasattr(obj, 'color') and obj.color else None,
                    "condition": obj.condition,
                    "dimensions": obj.dimensions.model_dump() if hasattr(obj, 'dimensions') and obj.dimensions else None,
                    "estimated_value": obj.estimated_value if hasattr(obj, 'estimated_value') else None,
                    "wear_level": obj.wear_level if hasattr(obj, 'wear_level') else None,
                    "replacement_cost": obj.replacement_cost if hasattr(obj, 'replacement_cost') else None,
                    "diy_friendly": obj.diy_friendly if hasattr(obj, 'diy_friendly') else None,
                    "maintenance_required": obj.maintenance_required if hasattr(obj, 'maintenance_required') else None
                })
            
            logger.info(f"  ↳ Inserted {len(objects)} objects into object_inventory")
            
        except Exception as e:
            logger.warning(f"Error storing object inventory: {e}")
    
    async def _store_material_catalog(
        self, 
        transformation_id: str, 
        materials: List[MaterialCatalogItem]
    ):
        """Store materials in material_catalog table"""
        if not materials:
            return
        
        try:
            for material in materials[:20]:  # Limit to 20 materials
                insert_query = text("""
                    INSERT INTO material_catalog (
                        transformation_id, surface, material_type,
                        brand, color_name, paint_matches,
                        condition, estimated_age, installation_quality,
                        replacement_cost
                    ) VALUES (
                        :transformation_id, :surface, :material_type,
                        :brand, :color_name, :paint_matches::jsonb,
                        :condition, :estimated_age, :installation_quality,
                        :replacement_cost
                    )
                """)
                
                paint_matches = None
                if hasattr(material, 'paint_matches') and material.paint_matches:
                    paint_matches = [pm.model_dump() for pm in material.paint_matches]
                
                self.db.execute(insert_query, {
                    "transformation_id": transformation_id,
                    "surface": material.surface,
                    "material_type": material.material,
                    "brand": material.brand if hasattr(material, 'brand') else None,
                    "color_name": material.color,
                    "paint_matches": paint_matches,
                    "condition": material.condition if hasattr(material, 'condition') else None,
                    "estimated_age": material.estimated_age if hasattr(material, 'estimated_age') else None,
                    "installation_quality": material.installation_quality if hasattr(material, 'installation_quality') else None,
                    "replacement_cost": material.replacement_cost if hasattr(material, 'replacement_cost') else None
                })
            
            logger.info(f"  ↳ Inserted {len(materials)} materials into material_catalog")
            
        except Exception as e:
            logger.warning(f"Error storing material catalog: {e}")
    
    async def _store_color_palette(
        self, 
        transformation_id: str, 
        color_palette: ColorPaletteAnalysis
    ):
        """Store color palette in color_palette table"""
        if not color_palette or not hasattr(color_palette, 'dominant_colors'):
            return
        
        try:
            for color in color_palette.dominant_colors[:7]:  # Limit to 7 colors
                insert_query = text("""
                    INSERT INTO color_palette (
                        transformation_id, color_name, rgb_values,
                        hex_code, percentage, paint_matches
                    ) VALUES (
                        :transformation_id, :color_name, :rgb_values,
                        :hex_code, :percentage, :paint_matches::jsonb
                    )
                """)
                
                paint_matches = None
                if hasattr(color, 'paint_matches') and color.paint_matches:
                    paint_matches = [pm.model_dump() for pm in color.paint_matches]
                
                self.db.execute(insert_query, {
                    "transformation_id": transformation_id,
                    "color_name": color.name if hasattr(color, 'name') else color.color_name,
                    "rgb_values": color.rgb if hasattr(color, 'rgb') else None,
                    "hex_code": color.hex if hasattr(color, 'hex') else None,
                    "percentage": color.percentage if hasattr(color, 'percentage') else None,
                    "paint_matches": paint_matches
                })
            
            logger.info(f"  ↳ Inserted {len(color_palette.dominant_colors)} colors into color_palette")
            
        except Exception as e:
            logger.warning(f"Error storing color palette: {e}")
    
    async def _store_renovation_opportunities(
        self, 
        transformation_id: str, 
        opportunities: Any
    ):
        """Store renovation opportunities in renovation_opportunities table"""
        if not opportunities:
            return
        
        try:
            all_opportunities = []
            
            if hasattr(opportunities, 'quick_wins'):
                all_opportunities.extend([(opp, 'quick_win') for opp in opportunities.quick_wins])
            if hasattr(opportunities, 'medium_projects'):
                all_opportunities.extend([(opp, 'medium') for opp in opportunities.medium_projects])
            if hasattr(opportunities, 'major_renovations'):
                all_opportunities.extend([(opp, 'major') for opp in opportunities.major_renovations])
            
            for opp, category in all_opportunities[:15]:  # Limit to 15
                insert_query = text("""
                    INSERT INTO renovation_opportunities (
                        transformation_id, category, title, description,
                        estimated_cost, estimated_time, diy_friendly,
                        roi_impact, priority
                    ) VALUES (
                        :transformation_id, :category, :title, :description,
                        :estimated_cost, :estimated_time, :diy_friendly,
                        :roi_impact, :priority
                    )
                """)
                
                self.db.execute(insert_query, {
                    "transformation_id": transformation_id,
                    "category": category,
                    "title": opp.title if hasattr(opp, 'title') else str(opp),
                    "description": opp.description if hasattr(opp, 'description') else None,
                    "estimated_cost": opp.estimated_cost if hasattr(opp, 'estimated_cost') else None,
                    "estimated_time": opp.estimated_time if hasattr(opp, 'estimated_time') else None,
                    "diy_friendly": opp.diy_friendly if hasattr(opp, 'diy_friendly') else None,
                    "roi_impact": opp.roi_impact if hasattr(opp, 'roi_impact') else None,
                    "priority": opp.priority if hasattr(opp, 'priority') else None
                })
            
            logger.info(f"  ↳ Inserted {len(all_opportunities)} opportunities into renovation_opportunities")
            
        except Exception as e:
            logger.warning(f"Error storing renovation opportunities: {e}")
    
    async def _store_lighting_fixtures(
        self, 
        transformation_id: str, 
        lighting: Any
    ):
        """Store lighting fixtures in lighting_fixtures table"""
        if not lighting or not hasattr(lighting, 'artificial'):
            return
        
        try:
            if not hasattr(lighting.artificial, 'fixtures'):
                return
            
            for fixture in lighting.artificial.fixtures[:10]:  # Limit to 10 fixtures
                insert_query = text("""
                    INSERT INTO lighting_fixtures (
                        transformation_id, type, location, style,
                        color_temperature, brightness, condition,
                        replacement_cost, energy_efficient
                    ) VALUES (
                        :transformation_id, :type, :location, :style,
                        :color_temperature, :brightness, :condition,
                        :replacement_cost, :energy_efficient
                    )
                """)
                
                self.db.execute(insert_query, {
                    "transformation_id": transformation_id,
                    "type": fixture.type if hasattr(fixture, 'type') else None,
                    "location": fixture.location if hasattr(fixture, 'location') else None,
                    "style": fixture.style if hasattr(fixture, 'style') else None,
                    "color_temperature": fixture.color_temperature if hasattr(fixture, 'color_temperature') else None,
                    "brightness": fixture.brightness if hasattr(fixture, 'brightness') else None,
                    "condition": fixture.condition if hasattr(fixture, 'condition') else None,
                    "replacement_cost": fixture.replacement_cost if hasattr(fixture, 'replacement_cost') else None,
                    "energy_efficient": fixture.energy_efficient if hasattr(fixture, 'energy_efficient') else None
                })
            
            logger.info(f"  ↳ Inserted {len(lighting.artificial.fixtures)} fixtures into lighting_fixtures")
            
        except Exception as e:
            logger.warning(f"Error storing lighting fixtures: {e}")
    
    async def _store_hazard_details(
        self, 
        transformation_id: str, 
        hazards: List[Dict[str, Any]]
    ):
        """Store hazards in hazard_details table"""
        if not hazards:
            return
        
        try:
            for hazard in hazards[:10]:  # Limit to 10 hazards
                insert_query = text("""
                    INSERT INTO hazard_details (
                        transformation_id, category, description,
                        severity, remediation_cost, professional_required,
                        urgency, evidence
                    ) VALUES (
                        :transformation_id, :category, :description,
                        :severity, :remediation_cost, :professional_required,
                        :urgency, :evidence
                    )
                """)
                
                self.db.execute(insert_query, {
                    "transformation_id": transformation_id,
                    "category": hazard.get('category'),
                    "description": hazard.get('description'),
                    "severity": hazard.get('severity'),
                    "remediation_cost": hazard.get('remediation_cost'),
                    "professional_required": hazard.get('professional_required'),
                    "urgency": hazard.get('urgency'),
                    "evidence": hazard.get('evidence')
                })
            
            logger.info(f"  ↳ Inserted {len(hazards)} hazards into hazard_details")
            
        except Exception as e:
            logger.warning(f"Error storing hazard details: {e}")
    
    def get_analysis_summary(self, transformation_id: str) -> Dict[str, Any]:
        """
        Get summary of stored analysis data.
        
        Args:
            transformation_id: Transformation record ID
        
        Returns:
            Summary dict with counts and key metrics
        """
        try:
            # Get counts from normalized tables
            object_count = self.db.execute(
                text("SELECT COUNT(*) FROM object_inventory WHERE transformation_id = :id"),
                {"id": transformation_id}
            ).scalar()
            
            material_count = self.db.execute(
                text("SELECT COUNT(*) FROM material_catalog WHERE transformation_id = :id"),
                {"id": transformation_id}
            ).scalar()
            
            hazard_count = self.db.execute(
                text("SELECT COUNT(*) FROM hazard_details WHERE transformation_id = :id"),
                {"id": transformation_id}
            ).scalar()
            
            color_count = self.db.execute(
                text("SELECT COUNT(*) FROM color_palette WHERE transformation_id = :id"),
                {"id": transformation_id}
            ).scalar()
            
            opportunity_count = self.db.execute(
                text("SELECT COUNT(*) FROM renovation_opportunities WHERE transformation_id = :id"),
                {"id": transformation_id}
            ).scalar()
            
            fixture_count = self.db.execute(
                text("SELECT COUNT(*) FROM lighting_fixtures WHERE transformation_id = :id"),
                {"id": transformation_id}
            ).scalar()
            
            return {
                "transformation_id": transformation_id,
                "objects_stored": object_count,
                "materials_stored": material_count,
                "hazards_stored": hazard_count,
                "colors_stored": color_count,
                "opportunities_stored": opportunity_count,
                "fixtures_stored": fixture_count,
                "total_normalized_rows": (
                    object_count + material_count + hazard_count + 
                    color_count + opportunity_count + fixture_count
                )
            }
            
        except Exception as e:
            logger.error(f"Error getting analysis summary: {e}")
            return {}


# Singleton service instance (initialized with db session per request)
def get_analysis_storage_service(db_session: Session) -> AnalysisStorageService:
    """
    Factory function to create AnalysisStorageService instance.
    
    Usage:
        from services.analysis_storage_service import get_analysis_storage_service
        
        storage = get_analysis_storage_service(db_session)
        await storage.store_comprehensive_analysis(...)
    """
    return AnalysisStorageService(db_session)
