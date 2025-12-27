/**
 * useSmartProjectPlan Hook
 * 
 * Manages the unified project plan API integration for Phase 4.
 * Orchestrates calls to /unified/smart-project-plan endpoint which combines:
 * 1. VideoAnalysisService
 * 2. MaterialIntelligenceEngine
 * 3. SpatialStepOptimizer
 * 4. RiskAwareTutorialSelector
 * 5. IntelligentCostPredictor
 * 6. IntelligentTutorialMatcher
 */

import { useState, useCallback } from 'react';

// ============================================================================
// TYPE DEFINITIONS (matching backend models)
// ============================================================================

export interface UserPreferences {
  skill_level: 'BEGINNER' | 'INTERMEDIATE' | 'EXPERT';
  budget_cad?: number;
  timeline_preference?: 'rushed' | 'normal' | 'flexible';
  owned_tools: string[];
}

export interface AnalyzedVideo {
  url: string;
  title: string;
  duration: string;
  difficulty: string;
}

export interface TutorialStep {
  step_number: number;
  title: string;
  description: string;
  estimated_time_minutes: number;
  tools_needed: string[];
  materials_needed: string[];
  timestamp?: string;
  text?: string;
}

export interface SelectedTutorial {
  title: string;
  url: string;
  transcript?: Array<{
    timestamp: string;
    text: string;
  }>;
  steps: TutorialStep[];
}

export interface MaterialItem {
  item: string;
  condition?: string;
  savings_cad?: number;
  disposal_method?: string;
  disposal_cost_cad?: number;
  quantity?: number;
  unit_cost_cad?: number;
  total_cost_cad?: number;
  sustainability_score?: number;
}

export interface MaterialPlan {
  reuse_items: MaterialItem[];
  remove_items: MaterialItem[];
  buy_items: MaterialItem[];
  total_reuse_savings: number;
  sustainability_score: number;
  recommendations: string[];
}

export interface OptimizedStep {
  step_id: string;
  title: string;
  zone: string;
  dependencies: string[];
  estimated_time_minutes: number;
  can_parallel: boolean;
}

export interface OptimizedTimeline {
  total_duration_minutes: number;
  critical_path: string[];
  steps: OptimizedStep[];
  zone_breakdown: {
    floor?: any;
    walls?: any;
    ceiling?: any;
  };
}

export interface SafetyWarning {
  category: string;
  severity: 'CRITICAL' | 'HIGH' | 'MEDIUM' | 'LOW';
  description: string;
  mitigation: string;
}

export interface RequiredSkill {
  skill: string;
  user_proficiency: string;
  required_level: string;
  gap: boolean;
}

export interface RequiredTool {
  tool: string;
  user_owns: boolean;
  rental_cost_cad?: number;
}

export interface RiskAssessment {
  overall_risk_level: 'LOW' | 'MEDIUM' | 'HIGH' | 'CRITICAL';
  suitable_for_user: boolean;
  requires_professional: boolean;
  safety_warnings: SafetyWarning[];
  required_skills: RequiredSkill[];
  required_tools: RequiredTool[];
  ppe_required: string[];
}

export interface CostFactor {
  name: string;
  adjustment_percent: number;
  adjustment_amount_cad: number;
  reason: string;
}

export interface CostPrediction {
  base_cost_cad: number;
  factors: CostFactor[];
  confidence_interval: {
    low: number;
    high: number;
  };
  final_estimate_cad: number;
  confidence: 'LOW' | 'MEDIUM' | 'HIGH';
  budget_status?: 'UNDER' | 'ON_TRACK' | 'OVER';
  cost_warnings: string[];
  budget_recommendations: string[];
}

export interface ProjectSummary {
  title: string;
  difficulty: string;
  estimated_duration: string;
  estimated_cost_range: string;
  top_risks: string[];
  success_factors: string[];
}

export interface UnifiedProjectPlan {
  plan_id: string;
  generated_at: string;
  analyzed_videos: AnalyzedVideo[];
  selected_tutorial: SelectedTutorial;
  tutorial_compatibility_score: number;
  material_plan: MaterialPlan;
  optimized_timeline: OptimizedTimeline;
  risk_assessment: RiskAssessment;
  cost_prediction: CostPrediction;
  project_summary: ProjectSummary;
  warnings: string[];
  recommendations: string[];
  processing_time_ms: number;
  confidence: string;
}

// ============================================================================
// HOOK INTERFACE
// ============================================================================

interface UseSmartProjectPlanOptions {
  roomAnalysis?: any; // Comprehensive room analysis (500+ fields)
  spatialData?: {
    room_length_m?: number;
    room_width_m?: number;
    ceiling_height_m?: number;
    total_area_sqm?: number;
  };
  userGoals?: string;
  videoUrls?: string[];
  userPreferences?: UserPreferences;
}

interface UseSmartProjectPlanResult {
  plan: UnifiedProjectPlan | null;
  isLoading: boolean;
  isComplete: boolean;
  error: string | null;
  progress: number;
  currentPhase: string;
  generatePlan: () => Promise<void>;
  reset: () => void;
}

// ============================================================================
// HOOK IMPLEMENTATION
// ============================================================================

export function useSmartProjectPlan(options: UseSmartProjectPlanOptions = {}): UseSmartProjectPlanResult {
  const {
    roomAnalysis,
    spatialData,
    userGoals,
    videoUrls = [],
    userPreferences = {
      skill_level: 'BEGINNER',
      owned_tools: [],
    },
  } = options;
  const [plan, setPlan] = useState<UnifiedProjectPlan | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [isComplete, setIsComplete] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [progress, setProgress] = useState(0);
  const [currentPhase, setCurrentPhase] = useState('');

  /**
   * Generate unified project plan
   */
  const generatePlan = useCallback(async () => {
    // Validation
    if (!roomAnalysis) {
      setError('Room analysis is required. Please analyze images first.');
      return;
    }

    if (!userGoals || userGoals.trim().length === 0) {
      setError('Please describe your project goals.');
      return;
    }

    // Reset state
    setPlan(null);
    setIsLoading(true);
    setIsComplete(false);
    setError(null);
    setProgress(0);
    setCurrentPhase('Initializing...');

    try {
      const API_URL = (import.meta as any).env?.VITE_API_URL || 'http://localhost:8000';
      const token = localStorage.getItem('token');

      // Prepare request payload
      const requestPayload = {
        room_analysis: roomAnalysis,
        spatial_data: spatialData || {},
        user_goals: userGoals,
        youtube_video_urls: videoUrls,
        user_preferences: userPreferences,
      };

      // Phase 1: Analyzing videos
      setCurrentPhase('Analyzing tutorial videos...');
      setProgress(10);

      const response = await fetch(`${API_URL}/api/v1/unified/smart-project-plan`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          ...(token ? { Authorization: `Bearer ${token}` } : {}),
        },
        body: JSON.stringify(requestPayload),
      });

      if (!response.ok) {
        const errorData = await response.json().catch(() => ({}));
        throw new Error(
          errorData.detail?.message ||
          errorData.detail ||
          `HTTP ${response.status}: Failed to generate project plan`
        );
      }

      // Phase 2: Matching tutorials
      setCurrentPhase('Matching tutorials to your room...');
      setProgress(25);

      // Phase 3: Optimizing materials
      setCurrentPhase('Optimizing material usage...');
      setProgress(40);

      // Phase 4: Sequencing steps
      setCurrentPhase('Optimizing step sequence...');
      setProgress(60);

      // Phase 5: Assessing risks
      setCurrentPhase('Assessing project risks...');
      setProgress(75);

      // Phase 6: Calculating costs
      setCurrentPhase('Calculating personalized costs...');
      setProgress(90);

      const data: UnifiedProjectPlan = await response.json();

      // Complete
      setCurrentPhase('Complete!');
      setProgress(100);
      setPlan(data);
      setIsComplete(true);
      setIsLoading(false);

    } catch (err: any) {
      console.error('Error generating smart project plan:', err);
      setError(err.message || 'Failed to generate project plan');
      setIsLoading(false);
      setProgress(0);
      setCurrentPhase('');
    }
  }, [roomAnalysis, spatialData, userGoals, videoUrls, userPreferences]);

  /**
   * Reset hook state
   */
  const reset = useCallback(() => {
    setPlan(null);
    setIsLoading(false);
    setIsComplete(false);
    setError(null);
    setProgress(0);
    setCurrentPhase('');
  }, []);

  return {
    plan,
    isLoading,
    isComplete,
    error,
    progress,
    currentPhase,
    generatePlan,
    reset,
  };
}

export default useSmartProjectPlan;
