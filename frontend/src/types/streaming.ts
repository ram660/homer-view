/**
 * Streaming Types for DIY Guide and Transformation
 * Replaces 'any' types with proper interfaces
 */

// ============================================================================
// DIY Guide Types
// ============================================================================

export interface SafetyItem {
  hazard: string;
  severity: 'low' | 'medium' | 'high' | 'critical';
  mitigation: string;
  required_ppe?: string[];
}

export interface Tool {
  name: string;
  required: boolean;
  alternatives?: string[];
  estimated_cost?: number;
}

export interface Material {
  name: string;
  quantity: number;
  unit: string;
  estimated_cost?: number;
  supplier?: string;
  alternatives?: string[];
}

export interface DIYStep {
  step_number: number;
  title: string;
  description: string;
  duration_minutes?: number;
  difficulty?: 'easy' | 'medium' | 'hard';
  tools_needed?: string[];
  materials_needed?: string[];
  safety_notes?: string[];
  tips?: string[];
  image_url?: string;
}

export interface TroubleshootingItem {
  problem: string;
  cause: string;
  solution: string;
  prevention?: string;
}

export interface Reference {
  type: 'video' | 'article' | 'manual' | 'code';
  title: string;
  url: string;
  description?: string;
}

// ============================================================================
// Transformation Types
// ============================================================================

export interface SpatialAnalysis {
  room_type?: string;
  room_length_m?: number;
  room_width_m?: number;
  ceiling_height_m?: number;
  floor_area_sqft?: number;
  floor_area_m2?: number;
  wall_area_sqft?: number;
  measurement_confidence?: number;
}

export interface DetectedObject {
  name: string;
  confidence: number;
  bounding_box?: {
    x: number;
    y: number;
    width: number;
    height: number;
  };
  category?: string;
}

export interface DetectedMaterial {
  type: string;
  name: string;
  location: string;
  condition?: 'excellent' | 'good' | 'fair' | 'poor';
  confidence: number;
  estimated_area?: number;
}

export interface CostEstimate {
  total_cost_low: number;
  total_cost_high: number;
  materials: Material[];
  labor_hours?: number;
  labor_cost?: number;
  // Backend SSE fields
  estimated_labor_hours?: number;
  total_labor_cost?: number;
  total_material_cost?: number;
  total_project_cost?: number;
  breakdown?: {
    materials: number;
    labor: number;
    permits?: number;
    contingency?: number;
  };
}

export interface Tutorial {
  title: string;
  channel: string;
  url: string;
  duration?: string;
  difficulty?: 'beginner' | 'intermediate' | 'advanced';
  views?: number;
  rating?: number;
}

export interface ProductLink {
  name: string;
  url: string;
  price?: number;
  retailer?: string;
  image_url?: string;
  rating?: number;
}

// ============================================================================
// Streaming Event Types
// ============================================================================

export interface StreamingEventData {
  type: string;
  phase?: string;
  message?: string;
  progress?: number;
  timestamp?: number;
  // Specific event data
  safety_overview?: SafetyItem[];
  tools?: Tool[];
  materials?: Material[];
  steps?: DIYStep[];
  troubleshooting?: TroubleshootingItem[];
  references?: Reference[];
  spatial_analysis?: SpatialAnalysis;
  objects?: DetectedObject[];
  cost_estimate?: CostEstimate;
  tutorials?: Tutorial[];
  product_links?: ProductLink[];
  [key: string]: unknown;
}

