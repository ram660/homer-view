"""
Image Analysis Models for Enhanced Prompts

Handles comprehensive object inventory, material catalog, color palette,
lighting analysis, style assessment, and renovation opportunities from
the 580-line image_analysis prompt.

Created: December 14, 2025
"""

from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any, Literal
from enum import Enum


# ============================================================================
# IMAGE ANALYSIS MODELS (from 580-line prompt)
# ============================================================================

class ImageMetadata(BaseModel):
    """Image technical metadata"""
    image_number: int
    resolution: str
    quality_score: float = Field(..., ge=0.0, le=1.0)
    lighting_conditions: str
    camera_angle: str
    coverage_assessment: str = Field(..., description="What areas are visible/obscured")
    recommended_additional_photos: List[str] = Field(default_factory=list)


class SpatialDimensionalAnalysis(BaseModel):
    """Spatial and dimensional understanding"""
    estimated_room_type: str
    estimated_area_sqft: Optional[float] = None
    ceiling_height_ft: Optional[float] = None
    viewpoint: str = Field(..., description="standing, eye_level, elevated, corner, etc.")
    perspective_distortion: Literal["minimal", "moderate", "significant"]


class ObjectInventoryItem(BaseModel):
    """Individual object in comprehensive inventory (15+ attributes)"""
    object_id: str
    category: str = Field(..., description="furniture, fixture, appliance, architectural, decor, etc.")
    subcategory: str = Field(..., description="cabinet, countertop, sink, stove, etc.")
    name: str = Field(..., description="Common name: 'Upper Kitchen Cabinets', 'Kitchen Island', etc.")
    
    # Location
    location: str = Field(..., description="northwest_corner, above_sink, center_island, etc.")
    coordinates_normalized: Optional[Dict[str, float]] = Field(None, description="x, y, z coordinates if determinable")
    
    # Dimensions
    dimensions: Dict[str, Any] = Field(..., description="width_m, height_m, depth_m with confidence scores")
    
    # Material Composition
    material_composition: Dict[str, Any] = Field(..., description="primary_material, grade, finish, color, hex_code")
    
    # Condition Assessment
    condition_assessment: Dict[str, Any] = Field(..., description="overall_score 0-10, wear_level, visible_damage, functionality_issues")
    
    # Age Estimate
    age_estimate: Dict[str, Any] = Field(..., description="estimated_age_years, era, age_indicators")
    
    # Brand Identification
    brand_identification: Optional[Dict[str, str]] = Field(None, description="brand, model, series if identifiable")
    
    # Renovation Assessment
    renovation_assessment: Dict[str, Any] = Field(..., description="action_recommendation, remaining_useful_life_years, replacement_cost_cad, refinish_potential, urgency_score")


class MaterialCatalogItem(BaseModel):
    """Material catalog entry per surface"""
    surface_id: str
    surface_name: str = Field(..., description="kitchen_cabinets, backsplash, countertop, flooring, etc.")
    
    # Identification
    material: str
    quality_tier: Literal["economy", "mid_grade", "premium", "luxury"]
    finish: str = Field(..., description="glossy, matte, satin, textured, etc.")
    pattern: Optional[str] = Field(None, description="solid, veined, speckled, wood_grain, etc.")
    
    # Color Specification
    color_name: str
    hex_code: str
    paint_brand_match: Optional[Dict[str, str]] = Field(None, description="brand, color_name, code")
    undertones: List[str] = Field(default_factory=list)
    lrv: Optional[int] = Field(None, description="Light Reflectance Value 0-100", ge=0, le=100)
    
    # Coverage
    area_coverage_m2: Optional[float] = None
    area_coverage_sqft: Optional[float] = None
    percentage_of_visible_space: Optional[float] = None
    
    # Condition
    condition: str = Field(..., description="excellent, good, fair, poor, failed")
    wear_level: Literal["none", "light", "moderate", "heavy", "severe"]
    damage_notes: Optional[str] = None
    repair_needs: List[str] = Field(default_factory=list)
    
    # Market Data
    market_availability: Literal["readily_available", "special_order", "discontinued", "custom"]
    cost_indicator: Literal["$", "$$", "$$$", "$$$$"]
    installation_complexity: Literal["diy_easy", "diy_moderate", "professional_recommended", "professional_required"]
    
    # Replacement Compatibility
    replacement_options: List[str] = Field(default_factory=list)
    modern_equivalent: Optional[str] = None


class DominantColor(BaseModel):
    """Individual color in palette"""
    color_name: str
    hex_code: str
    pantone_match: Optional[str] = None
    paint_brand_matches: List[Dict[str, str]] = Field(default_factory=list, description="[{brand, color, code}, ...]")
    percentage_visual_space: float
    undertones: List[str] = Field(default_factory=list)
    surface_where_found: List[str] = Field(default_factory=list)


class ColorPaletteAnalysis(BaseModel):
    """Complete color palette extraction"""
    dominant_colors: List[DominantColor] = Field(..., min_items=1, max_items=7)
    accent_colors: List[DominantColor] = Field(default_factory=list)
    color_scheme_type: str = Field(..., description="monochromatic, analogous, complementary, triadic, neutral, etc.")
    temperature: Literal["warm", "cool", "neutral", "mixed"]
    harmony_score: float = Field(..., ge=0.0, le=10.0, description="How well colors work together")
    recommended_complementary_palette: List[Dict[str, str]] = Field(default_factory=list)


class NaturalLighting(BaseModel):
    """Natural light analysis"""
    window_count: int
    total_glazing_area_m2: float
    window_orientations: List[str] = Field(default_factory=list, description="north, south, east, west")
    estimated_daylight_factor: float = Field(..., ge=0.0, le=100.0, description="Percentage")
    time_of_day_estimated: str
    shadow_analysis: str
    natural_light_quality_score: float = Field(..., ge=0.0, le=10.0)


class LightingFixture(BaseModel):
    """Individual artificial light fixture"""
    fixture_id: str
    type: str = Field(..., description="recessed, pendant, under_cabinet, chandelier, track, etc.")
    quantity: int
    location: str
    bulb_type: str = Field(..., description="LED, incandescent, CFL, halogen")
    color_temperature_k: Optional[int] = Field(None, description="Kelvin rating")
    estimated_lumens: Optional[int] = None
    condition: str


class ArtificialLighting(BaseModel):
    """Artificial lighting analysis"""
    fixtures: List[LightingFixture] = Field(default_factory=list)
    lighting_layers: Dict[str, str] = Field(..., description="ambient, task, accent → quality assessment")
    overall_lighting_score: float = Field(..., ge=0.0, le=10.0)
    dark_zones: List[str] = Field(default_factory=list)
    improvement_recommendations: List[Dict[str, Any]] = Field(default_factory=list)


class ComprehensiveLighting(BaseModel):
    """Combined natural and artificial lighting"""
    natural: NaturalLighting
    artificial: ArtificialLighting


class StyleDesignAnalysis(BaseModel):
    """Style and design assessment"""
    primary_style: str = Field(..., description="modern, traditional, transitional, farmhouse, industrial, etc.")
    style_confidence: float = Field(..., ge=0.0, le=1.0)
    sub_styles: List[str] = Field(default_factory=list)
    
    era_indicators: Dict[str, List[str]] = Field(..., description="dated_elements, timeless_elements")
    cohesion_score: float = Field(..., ge=0.0, le=10.0, description="How well design elements work together")
    
    trend_analysis: Dict[str, Any] = Field(..., description="current_with_trends, longevity_score_years")
    design_quality_score: float = Field(..., ge=0.0, le=10.0)


class FunctionalAssessment(BaseModel):
    """Functional layout and ergonomics"""
    layout_efficiency_score: float = Field(..., ge=0.0, le=10.0)
    workflow_assessment: str
    ergonomics_issues: List[str] = Field(default_factory=list)
    wasted_space: List[str] = Field(default_factory=list)
    
    storage_adequacy: Dict[str, Any] = Field(..., description="linear_feet_available, adequacy_score, recommendations")
    
    # Kitchen-specific
    work_triangle_compliant: Optional[bool] = None
    work_triangle_total_ft: Optional[float] = None
    
    # Accessibility
    accessibility_score: float = Field(..., ge=0.0, le=10.0)
    barrier_free_design_elements: List[str] = Field(default_factory=list)
    accessibility_improvement_needs: List[str] = Field(default_factory=list)


class QuickWinProject(BaseModel):
    """Low-cost, high-impact renovation opportunity"""
    project: str
    estimated_cost_cad: float
    estimated_time_hours: float
    diy_feasible: bool
    impact_score: float = Field(..., ge=0.0, le=10.0)
    roi_potential: Literal["excellent", "good", "moderate", "low"]
    description: str


class MediumProject(BaseModel):
    """Medium-scope renovation"""
    project: str
    estimated_cost_cad_low: float
    estimated_cost_cad_high: float
    estimated_time_days: int
    professional_required: bool
    impact_score: float = Field(..., ge=0.0, le=10.0)
    description: str


class MajorRenovation(BaseModel):
    """Major renovation opportunity"""
    project: str
    estimated_cost_cad_low: float
    estimated_cost_cad_high: float
    estimated_time_weeks: int
    permits_required: bool
    roi_potential: str
    description: str


class LayoutReconfiguration(BaseModel):
    """Structural layout changes"""
    reconfiguration_type: str
    feasibility: Literal["straightforward", "possible_with_engineering", "major_structural", "not_feasible"]
    structural_concerns: List[str] = Field(default_factory=list)
    estimated_cost_cad_low: float
    estimated_cost_cad_high: float
    description: str


class RenovationOpportunities(BaseModel):
    """All renovation opportunity recommendations"""
    quick_wins: List[QuickWinProject] = Field(default_factory=list)
    medium_projects: List[MediumProject] = Field(default_factory=list)
    major_renovations: List[MajorRenovation] = Field(default_factory=list)
    layout_reconfigurations: List[LayoutReconfiguration] = Field(default_factory=list)


class BrandProduct(BaseModel):
    """Brand/product identification"""
    category: str
    brand: str
    model: Optional[str] = None
    confidence: float = Field(..., ge=0.0, le=1.0)
    current_availability: Literal["current_model", "recently_discontinued", "vintage", "unknown"]
    replacement_options: List[str] = Field(default_factory=list)


class MarketPositioning(BaseModel):
    """Market positioning analysis"""
    quality_tier: Literal["entry_level", "mid_range", "upper_mid", "luxury", "ultra_luxury"]
    estimated_renovation_budget_spent: str = Field(..., description="E.g., '$15,000-$25,000 CAD'")
    resale_appeal: Literal["excellent", "good", "average", "below_average", "poor"]
    target_buyer: str = Field(..., description="first_time_buyer, move_up_buyer, luxury_buyer, etc.")
    competitive_advantages: List[str] = Field(default_factory=list)
    value_detractors: List[str] = Field(default_factory=list)
    improvement_priorities: List[str] = Field(default_factory=list)


class ImageAnalysisResponse(BaseModel):
    """Complete image analysis response matching 580-line prompt"""
    image_metadata: List[ImageMetadata]
    spatial_dimensional: SpatialDimensionalAnalysis
    comprehensive_object_inventory: List[ObjectInventoryItem] = Field(default_factory=list)
    material_catalog: List[MaterialCatalogItem] = Field(default_factory=list)
    color_palette_analysis: ColorPaletteAnalysis
    architectural_features: Dict[str, Any] = Field(..., description="Doorways, windows, built-ins, etc.")
    lighting_comprehensive: ComprehensiveLighting
    style_design_analysis: StyleDesignAnalysis
    functional_assessment: FunctionalAssessment
    renovation_opportunities: RenovationOpportunities
    brand_product_identification: List[BrandProduct] = Field(default_factory=list)
    market_positioning: MarketPositioning

