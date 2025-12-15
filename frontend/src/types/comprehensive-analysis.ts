/**
 * Comprehensive Analysis Types
 * 
 * Types matching backend's enhanced prompts system with 500+ fields
 * from dimension analysis, hazard detection, and image analysis.
 */

// ============================================================================
// Dimension Analysis (50+ fields)
// ============================================================================

export interface DimensionAnalysis {
    room_type: string;
    dimensions: {
        width_m: number;
        length_m: number;
        ceiling_height_m: number;
        floor_area_m2: number;
        wall_area_m2?: number;
        total_volume_m3?: number;
    };
    confidence: number;
    method: string;
    reference_objects?: string[];
    architectural_features?: {
        windows?: number;
        doors?: number;
        skylights?: number;
        columns?: number;
    };
    spatial_layout?: {
        open_plan: boolean;
        separate_rooms: number;
        hallways: boolean;
    };
}

// ============================================================================
// Hazard Analysis (100+ potential hazards)
// ============================================================================

export interface HazardItem {
    hazard_type: string;
    severity: 'CRITICAL' | 'HIGH' | 'MODERATE' | 'LOW';
    location: string;
    visual_evidence: string;
    immediate_action: string;
    requires_professional: boolean;
    estimated_cost_cad?: number;
    urgency_timeline?: string;
}

export interface HazardAnalysis {
    hazards_identified: HazardItem[];
    total_hazards: number;
    high_severity_count: number;
}

// ============================================================================
// Condition Analysis (200+ fields)
// ============================================================================

export interface ConditionAnalysis {
    assessment_text: string;
    timestamp: string;
    overall_condition?: 'excellent' | 'good' | 'fair' | 'poor';
    renovation_urgency?: 'immediate' | 'soon' | 'medium_term' | 'low_priority';
}

// ============================================================================
// Image Analysis (500+ fields)
// ============================================================================

// Object Inventory (30-50 objects per image)
export interface ObjectInventoryItem {
    name: string;
    type: string;
    location: string;
    condition: 'excellent' | 'good' | 'fair' | 'poor';
    material?: string;
    color?: string;
    style?: string;
    age_estimate_years?: number;
    estimated_value?: number;
    replacement_recommended?: boolean;
}

// Material Catalog (10-20 materials)
export interface MaterialCatalogItem {
    surface: string;
    material: string;
    color: string;
    finish: string;
    condition: string;
    paint_matches?: Array<{
        brand: string;
        code: string;
        name: string;
    }>;
    estimated_cost_per_m2?: number;
}

// Color Palette (7 dominant colors)
export interface ColorPaletteItem {
    color_name: string;
    hex_code: string;
    rgb: [number, number, number];
    percentage: number;
    benjamin_moore_match?: string;
    sherwin_williams_match?: string;
}

// Renovation Opportunities
export interface RenovationOpportunity {
    category: 'quick_win' | 'medium_project' | 'major_renovation' | 'layout_change';
    title: string;
    description: string;
    estimated_cost: number;
    estimated_time_hours: number;
    roi_impact: 'high' | 'medium' | 'low';
    diy_friendly: boolean;
    priority: 'high' | 'medium' | 'low';
}

// Lighting Fixtures
export interface LightingFixture {
    fixture_type: string;
    location: string;
    current_type: string;
    recommended_upgrade?: string;
    estimated_cost?: number;
}

// Complete Image Analysis
export interface ImageAnalysis {
    object_inventory: ObjectInventoryItem[];
    material_catalog: MaterialCatalogItem[];
    color_palette: {
        dominant_colors: ColorPaletteItem[];
        accent_colors?: ColorPaletteItem[];
    };
    renovation_opportunities: RenovationOpportunity[];
    lighting_fixtures?: LightingFixture[];
    style_analysis?: {
        primary_style: string;
        style_confidence: number;
        style_elements: string[];
    };
    functional_assessment?: {
        workflow_rating: number;
        storage_adequacy: string;
        ergonomics_rating: number;
    };
}

// ============================================================================
// Storage Summary (Database persistence)
// ============================================================================

export interface StorageSummary {
    transformation_id: string;
    objects_stored: number;
    materials_stored: number;
    hazards_stored: number;
    colors_stored: number;
    opportunities_stored: number;
    fixtures_stored: number;
    total_normalized_rows: number;
}

// ============================================================================
// Comprehensive Analysis Response (Complete)
// ============================================================================

export interface ComprehensiveAnalysisResponse {
    session_id: string;
    image_count: number;
    analysis_timestamp: string;

    // Core Analysis Results (500+ fields total)
    dimension_analysis: DimensionAnalysis;
    hazard_analysis: HazardAnalysis;
    condition_analysis: ConditionAnalysis;
    image_analysis: ImageAnalysis;

    // Quick Summary
    summary?: {
        objects_detected: number;
        materials_cataloged: number;
        renovation_opportunities_count: number;
    };

    // Database Storage Metrics
    storage_summary?: StorageSummary;
}

// ============================================================================
// Request Types
// ============================================================================

export interface ComprehensiveAnalysisRequest {
    images: File[];
    room_type?: string;
    project_type?: string;
    user_prompt?: string;
}
