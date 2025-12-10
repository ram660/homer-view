// API Response Types
export interface DamageDetection {
  damage_type: string;
  confidence: number;
  bounding_box: number[];
  affected_area_sqm: number;
  severity_score: number;
}

export interface AnalysisResult {
  severity: 'LOW' | 'MODERATE' | 'MODERATE-HIGH' | 'HIGH' | 'CRITICAL';
  urgency_score: number;
  likely_cause: string;
  immediate_risks: string[];
  recommended_actions: string[];
  diy_feasible: boolean;
  professional_required: boolean;
  estimated_timeline: string;
  safety_concerns: string[];
  reasoning_process?: string; // Gemini thought summary
}

export interface CostEstimate {
  labor_cost_min: number;
  labor_cost_max: number;
  materials_cost_min: number;
  materials_cost_max: number;
  total_min: number;
  total_max: number;
  most_likely: number;
  breakdown: Record<string, string>;
}

export interface Contractor {
  name: string;
  rating: number;
  review_count: number;
  phone: string;
  address: string;
  distance_km: number;
  emergency_available: boolean;
  specialties: string[];
  license_verified: boolean;
  grounding_citations?: string[];
  rank_score?: number;
}

export interface AnalysisResponse {
  analysis_id: string;
  damage_detections: DamageDetection[];
  analysis: AnalysisResult;
  cost_estimate: CostEstimate;
  contractors: Contractor[];
  before_after_images?: string[];
  processing_time_ms: number;
}

// Transformation Types
export interface TransformationRequest {
  transformation_prompt: string;
  style?: string;
  resolution?: string;
  use_grounding?: boolean;
}

export interface TransformationResult {
  generated_images: string[];
  thought_summary?: string;
  grounding_citations?: string[];
}

export interface TransformationResponse {
  generated_images: string[];
  metadata?: Record<string, any>;
}

export interface VariationRequest {
  variation_prompt: string;
  count?: number;
}

export interface VariationResponse {
  variations: string[]; // base64 encoded images
  count: number;
}

// Transformation Cost Analysis Types
export interface TransformationCostAnalysis {
  dimensions?: RoomDimensions;  // Room dimensions from image analysis
  changes_detected: ChangeDetected[];
  materials_needed: MaterialItem[];
  labor_breakdown: LaborItem[];
  timeline: Timeline;
  cost_summary: CostSummary;
  contractor_types_needed: string[];
  contractors?: Contractor[];
  tutorial_videos?: YouTubeVideo[];
  product_links?: Record<string, ProductLink[]>;
  difficulty_level: string;
  key_considerations: string[];
  money_saving_tips?: string[];
  upgrade_opportunities?: string[];
  roi_estimate?: string;
}

export interface RoomDimensions {
  room_length_m?: number;
  room_width_m?: number;
  ceiling_height_m?: number;
  total_area_sqm?: number;
  measurements_confidence?: number;
  measurement_method?: string;
  reference_objects?: string[];
  notes?: string;
}

export interface YouTubeVideo {
  video_id: string;
  title: string;
  description: string;
  thumbnail: string;
  channel: string;
  published_at: string;
  url: string;
  view_count: number;
  like_count: number;
  duration: string;
}

export interface ProductLink {
  url: string;
  title: string;
  retailer: string;
}

export interface ChangeDetected {
  category: string;
  item: string;
  from: string;
  to: string;
}

export interface MaterialItem {
  material: string;
  quantity: number;
  unit: string;
  cost_per_unit: number;
  total_cost: number;
  category: string;
  supplier_suggestions?: string[];
}

export interface LaborItem {
  trade: string;
  task: string;
  hours: number;
  rate_per_hour: number;
  total_cost: number;
  complexity?: string;
}

export interface Timeline {
  total_weeks: number;
  phases: TimelinePhase[];
}

export interface TimelinePhase {
  phase: string;
  duration_days: number;
  description: string;
  dependencies?: string[];
}

export interface CostSummary {
  materials_total: number;
  labor_total: number;
  permits_fees: number;
  disposal_fees?: number;
  delivery_fees?: number;
  contingency: number;
  subtotal?: number;
  gst_pst?: number;
  total_min: number;
  total_max: number;
  most_likely: number;
}

// Product Types
export interface Product {
  id: string;
  name: string;
  description: string;
  price: number;
  rating: number;
  review_count: number;
  image_url: string;
  purchase_url: string;
  category: string;
  why_recommended?: string;
}

// UI State Types
export interface UploadedImage {
  file: File;
  preview: string;
}

export interface LoadingState {
  isLoading: boolean;
  message?: string;
  progress?: number;
}
