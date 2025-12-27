/**
 * Project Flow Context
 * 
 * Manages seamless data transfer between Studio and Guide pages.
 * Enables Studio → Guide flow with session-based state persistence.
 * 
 * Features:
 * - Export Studio results to Guide
 * - Import Studio data in Guide page
 * - Session-based state management (1-hour TTL)
 * - Breadcrumb navigation tracking
 */

import React, { createContext, useContext, useState, ReactNode, useCallback } from 'react';

// ============================================================================
// TYPES
// ============================================================================

export interface StudioResult {
  originalImageUrl: string;
  transformedImageUrl?: string;
  workflowType: string;
  workflowParams?: Record<string, any>;
  analysis?: {
    dimensions?: any;
    materials?: any[];
    hazards?: any[];
    objects?: any[];
    colors?: any[];
  };
  metadata?: {
    generationTimeMs?: number;
    costUsd?: number;
    timestamp?: number;
  };
}

export interface GuideSessionData {
  guideSessionId: string;
  guideUrl: string;
  expiresInSeconds: number;
  message: string;
}

export type FlowStep = 'studio' | 'guide' | 'complete';

interface ProjectFlowContextType {
  // Current flow state
  currentStep: FlowStep;
  setCurrentStep: (step: FlowStep) => void;
  
  // Studio results
  studioResult: StudioResult | null;
  setStudioResult: (result: StudioResult | null) => void;
  
  // Guide session
  guideSessionData: GuideSessionData | null;
  
  // Actions
  exportToGuide: (result: StudioResult) => Promise<GuideSessionData>;
  importFromStudio: (sessionId: string) => Promise<StudioResult | null>;
  clearFlow: () => void;
  
  // Navigation
  breadcrumbs: string[];
}

// ============================================================================
// CONTEXT CREATION
// ============================================================================

const ProjectFlowContext = createContext<ProjectFlowContextType | undefined>(undefined);

// ============================================================================
// PROVIDER COMPONENT
// ============================================================================

export const ProjectFlowProvider: React.FC<{ children: ReactNode }> = ({ children }) => {
  const [currentStep, setCurrentStep] = useState<FlowStep>('studio');
  const [studioResult, setStudioResult] = useState<StudioResult | null>(null);
  const [guideSessionData, setGuideSessionData] = useState<GuideSessionData | null>(null);
  const [breadcrumbs, setBreadcrumbs] = useState<string[]>(['Studio']);

  // ============================================================================
  // ACTIONS
  // ============================================================================

  const exportToGuide = useCallback(async (result: StudioResult): Promise<GuideSessionData> => {
    try {
      const API_BASE = import.meta.env.VITE_API_URL || 'http://localhost:8000/api/v1';
      
      const response = await fetch(`${API_BASE}/studio/export-to-guide`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          original_image_url: result.originalImageUrl,
          transformed_image_url: result.transformedImageUrl,
          workflow_type: result.workflowType,
          workflow_params: result.workflowParams,
          analysis: result.analysis,
          metadata: result.metadata,
        }),
      });

      if (!response.ok) {
        throw new Error('Failed to export Studio results');
      }

      const data: GuideSessionData = await response.json();
      
      // Update state
      setStudioResult(result);
      setGuideSessionData(data);
      setCurrentStep('guide');
      setBreadcrumbs(['Studio', 'DIY Guide']);
      
      return data;
    } catch (error) {
      console.error('Export to Guide failed:', error);
      throw error;
    }
  }, []);

  const importFromStudio = useCallback(async (sessionId: string): Promise<StudioResult | null> => {
    try {
      const API_BASE = import.meta.env.VITE_API_URL || 'http://localhost:8000/api/v1';
      
      // The import happens automatically in the backend when guide_session_id is provided
      // This function is mainly for validation and state management
      
      // For now, we'll just mark that we're importing from a session
      setCurrentStep('guide');
      setBreadcrumbs(['Studio', 'DIY Guide']);
      
      return null; // Backend handles the actual import
    } catch (error) {
      console.error('Import from Studio failed:', error);
      return null;
    }
  }, []);

  const clearFlow = useCallback(() => {
    setCurrentStep('studio');
    setStudioResult(null);
    setGuideSessionData(null);
    setBreadcrumbs(['Studio']);
  }, []);

  // ============================================================================
  // CONTEXT VALUE
  // ============================================================================

  const value: ProjectFlowContextType = {
    currentStep,
    setCurrentStep,
    studioResult,
    setStudioResult,
    guideSessionData,
    exportToGuide,
    importFromStudio,
    clearFlow,
    breadcrumbs,
  };

  return <ProjectFlowContext.Provider value={value}>{children}</ProjectFlowContext.Provider>;
};

// ============================================================================
// CUSTOM HOOK
// ============================================================================

export const useProjectFlow = (): ProjectFlowContextType => {
  const context = useContext(ProjectFlowContext);
  if (!context) {
    throw new Error('useProjectFlow must be used within a ProjectFlowProvider');
  }
  return context;
};

