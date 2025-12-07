"""
Landscaping Prompter
Specialized for garden design, plant selection, seasonal simulations
Focus: Biological accuracy, USDA zone compliance, temporal simulation
"""

from typing import List, Dict, Optional, Any
from models.prompt_models import PromptMode, PromptTemplate
from .base_prompter import BasePrompter
from .negative_prompts import get_negative_prompts


class LandscapingPrompter(BasePrompter):
    """
    Prompt strategy for Landscaping mode.
    Optimized for: botanical accuracy, seasonal changes, zone compliance
    Visual style: Natural outdoor photography, garden visualizations
    """
    
    SEASONS = ["spring", "summer", "fall", "winter"]
    GROWTH_STAGES = ["vegetative", "flowering", "fruiting", "senescent", "dormant"]
    
    def __init__(self):
        super().__init__(PromptMode.LANDSCAPING)
        self.use_scientific_names = True
        self.verify_hardiness_zones = True
        
    def build_prompt(
        self,
        description: str,
        context: Optional[Dict[str, Any]] = None,
        season: Optional[str] = None,
        usda_zone: Optional[str] = None,
        use_search_grounding: bool = True,
        **kwargs
    ) -> PromptTemplate:
        """
        Build Landscaping prompt with biological accuracy.
        
        Args:
            description: Landscaping design description
            context: Yard dimensions, existing plants, soil type
            season: Target season for visualization
            usda_zone: USDA hardiness zone (e.g., "5b", "7a")
            use_search_grounding: Verify plant species
            
        Returns:
            PromptTemplate for landscaping
        """
        
        # Subject Definition with botanical accuracy
        if use_search_grounding:
            subject = self._build_botanical_subject(
                description, season, usda_zone, context
            )
        else:
            subject = self._build_standard_subject(description, season)
        
        # Geometric Constraint - spatial layout and perspective
        geometric = self._build_landscape_layout(context, season)
        
        # Style Modifier - natural outdoor photography
        style = self._build_natural_style(season)
        
        # Labeling Logic - plant labels, zones
        labeling = self._build_plant_labeling(context, usda_zone)
        
        # Negative Prompts
        negative_prompts = self.get_negative_prompts()
        
        return PromptTemplate(
            subject_definition=subject,
            geometric_constraint=geometric,
            style_modifier=style,
            labeling_logic=labeling,
            negative_prompts=negative_prompts
        )
    
    def _build_botanical_subject(
        self,
        description: str,
        season: Optional[str],
        usda_zone: Optional[str],
        context: Optional[Dict[str, Any]]
    ) -> str:
        """Build subject with botanical accuracy via search grounding"""
        
        subject_parts = []
        
        # Add zone-based plant verification
        if usda_zone:
            subject_parts.append(
                f"Grounding: Search for plants suitable for USDA Hardiness Zone {usda_zone}. "
                f"Only include plants that survive in this climate zone."
            )
        
        # Main description
        subject_parts.append(
            f"Generate a photorealistic {season or 'summer'} garden design: {description}."
        )
        
        # Add botanical accuracy requirement
        if self.use_scientific_names and context and "plants" in context:
            plant_specs = self._convert_to_scientific_names(context["plants"])
            subject_parts.append(
                f"Plants to include: {plant_specs}. "
                f"Constraint: Accurately render the leaf structure, flower morphology, "
                f"and growth habit characteristic of each species."
            )
        
        return " ".join(subject_parts)
    
    def _build_standard_subject(
        self,
        description: str,
        season: Optional[str]
    ) -> str:
        """Build standard landscaping subject"""
        season_str = f"{season} " if season else ""
        return f"Photorealistic {season_str}garden landscape design showing {description}."
    
    def _convert_to_scientific_names(self, plants: List[Dict[str, str]]) -> str:
        """Convert common plant names to scientific nomenclature"""
        
        # Common name to scientific name mapping (expandable)
        scientific_map = {
            "purple coneflower": "Echinacea purpurea",
            "black-eyed susan": "Rudbeckia hirta",
            "hosta": "Hosta spp.",
            "daylily": "Hemerocallis spp.",
            "lavender": "Lavandula angustifolia",
            "ornamental grass": "Miscanthus sinensis",
            "peony": "Paeonia lactiflora",
            "sedum": "Sedum spectabile",
            "yucca": "Yucca filamentosa"
        }
        
        plant_names = []
        for plant in plants:
            common_name = plant.get("name", "").lower()
            scientific = scientific_map.get(common_name, common_name)
            plant_names.append(scientific)
        
        return ", ".join(plant_names)
    
    def _build_landscape_layout(
        self,
        context: Optional[Dict[str, Any]],
        season: Optional[str]
    ) -> str:
        """Build spatial layout constraints"""
        
        constraints = []
        
        # Add camera perspective
        constraints.append(
            "Camera: Wide-angle shot capturing the full garden bed. "
            "Perspective: Slight elevated angle (5 feet height) for better depth perception."
        )
        
        # Add layout requirements
        if context and "layout" in context:
            layout = context["layout"]
            if layout.get("height_arrangement"):
                constraints.append(
                    "Plant Arrangement: Taller plants in back, medium in middle, low groundcover in front."
                )
        
        return " ".join(constraints)
    
    def _build_natural_style(self, season: Optional[str]) -> str:
        """Build natural outdoor photography style"""
        
        # Season-specific lighting
        lighting_map = {
            "spring": "soft, diffuse spring morning light (6000K), fresh atmosphere",
            "summer": "bright, high-contrast noon sunlight (5500K), lush vibrant colors",
            "fall": "warm, golden late afternoon light (3500K), rich autumn tones",
            "winter": "cool, overcast light (7000K), muted dormant colors"
        }
        
        lighting = lighting_map.get(season or "summer", "natural daylight")
        
        style = (
            f"Style: Professional garden photography with {lighting}. "
            f"Photorealistic with accurate plant textures and natural shadows. "
            f"Depth of field showing detail on foreground plants with gentle background blur. "
            f"Natural, unposed garden setting."
        )
        
        return style
    
    def _build_plant_labeling(
        self,
        context: Optional[Dict[str, Any]],
        usda_zone: Optional[str]
    ) -> str:
        """Build plant identification labels"""
        
        labeling_parts = []
        
        if context and "plants" in context:
            plants = context["plants"]
            labels = [p.get("name", f"Plant {i}") for i, p in enumerate(plants)]
            
            if labels:
                labeling_parts.append(
                    self.add_text_rendering_instructions(labels=labels)
                )
        
        if usda_zone:
            labeling_parts.append(
                f"Zone Label: Add subtle text in corner: 'USDA Zone {usda_zone}'."
            )
        
        return " ".join(labeling_parts) if labeling_parts else ""
    
    def build_seasonal_progression_prompt(
        self,
        design_description: str,
        base_context: Dict[str, Any],
        usda_zone: str,
        **kwargs
    ) -> List[PromptTemplate]:
        """
        Build 4-season progression showing temporal changes.
        Based on "Seasonal Simulation" strategy.
        
        Args:
            design_description: Base garden design
            base_context: Plants, layout, dimensions
            usda_zone: Climate zone
            
        Returns:
            List of 4 PromptTemplates (one per season)
        """
        
        templates = []
        
        # Base scene lock (camera angle, layout)
        base_scene = (
            f"Base Scene: {design_description}. "
            f"Camera position and layout LOCKED - maintain exact same composition across all seasons."
        )
        
        # Season-specific parameters
        season_params = {
            "spring": {
                "stage": "Vegetative Stage",
                "description": "Small green shoots emerging from mulch, early bulbs blooming",
                "lighting": "soft, diffuse spring morning light"
            },
            "summer": {
                "stage": "Flowering Stage",
                "description": "Lush, full growth, peak blooms, vibrant colors",
                "lighting": "bright, high-contrast noon sunlight"
            },
            "fall": {
                "stage": "Senescent Stage",
                "description": "Leaves turning yellow/brown, seed heads visible, fallen leaves",
                "lighting": "warm golden late afternoon light"
            },
            "winter": {
                "stage": "Dormant Stage",
                "description": "Bare stems, evergreen structure plants, minimal foliage",
                "lighting": "cool overcast light, possible light snow"
            }
        }
        
        for season, params in season_params.items():
            subject = (
                f"{base_scene} "
                f"Season: {season.capitalize()}. "
                f"Plant Growth: {params['stage']}. {params['description']}. "
                f"USDA Zone {usda_zone} climate conditions."
            )
            
            geometric = (
                "Layout: LOCKED from base scene. "
                "All hardscaping (paths, walls, furniture) unchanged. "
                "Only plant appearance changes with season."
            )
            
            style = (
                f"Style: Natural garden photography with {params['lighting']}. "
                f"Realistic {season} atmosphere and seasonal colors."
            )
            
            labeling = f"Season Label: Display '{season.capitalize()}' in top-right corner."
            
            templates.append(PromptTemplate(
                subject_definition=subject,
                geometric_constraint=geometric,
                style_modifier=style,
                labeling_logic=labeling,
                negative_prompts=self.get_negative_prompts()
            ))
        
        return templates
    
    def build_plant_selection_prompt(
        self,
        garden_goals: List[str],
        usda_zone: str,
        sun_exposure: str,
        soil_type: str,
        **kwargs
    ) -> PromptTemplate:
        """
        Build prompt for appropriate plant selection visualization.
        Uses search grounding to verify zone compatibility.
        
        Args:
            garden_goals: e.g., ["pollinator garden", "low maintenance", "drought tolerant"]
            usda_zone: Hardiness zone
            sun_exposure: "full sun", "partial shade", "full shade"
            soil_type: "clay", "loam", "sandy", etc.
            
        Returns:
            PromptTemplate for plant selection guide
        """
        
        goals_str = ", ".join(garden_goals)
        
        subject = (
            f"Grounding: Search for plants suitable for: "
            f"USDA Zone {usda_zone}, {sun_exposure}, {soil_type} soil, {goals_str}. "
            f"Generate a plant selection guide showing recommended species. "
            f"Display each plant with its scientific name, common name, and key characteristics."
        )
        
        geometric = (
            "Layout: Grid layout with 6-9 plants displayed. "
            "Each plant shown as individual specimen photo with clear detail."
        )
        
        style = (
            "Style: Professional horticultural reference with clean white background. "
            "Botanical accuracy showing diagnostic features (leaf shape, flower structure)."
        )
        
        labeling = (
            "Text Instructions: Label each plant with: "
            "1) Scientific name (italicized), "
            "2) Common name, "
            "3) Bloom time, "
            "4) Height/spread."
        )
        
        return PromptTemplate(
            subject_definition=subject,
            geometric_constraint=geometric,
            style_modifier=style,
            labeling_logic=labeling,
            negative_prompts=self.get_negative_prompts()
        )
    
    def get_negative_prompts(self) -> List[str]:
        """Get Landscaping specific negative prompts"""
        return get_negative_prompts(PromptMode.LANDSCAPING)
