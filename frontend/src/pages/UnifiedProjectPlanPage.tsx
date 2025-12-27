/**
 * Unified Plan (DIY Guide + Project Planner)
 *
 * Uses AppShell for unified layout across application.
 * Supports optional entry from Design Studio via transformationData.
 */

import React, { useMemo, useState, useEffect } from 'react';
import { useSearchParams } from 'react-router-dom';
import { AppShell } from '../components/layout/AppShell';
import { MultiImageUpload } from '../components/diy/MultiImageUpload';
import { type SectionStatus } from '../components/diy/SectionProgressTracker';
import { useDIYStreaming } from '../hooks/useDIYStreaming';
import { useSmartProjectPlan } from '../hooks/useSmartProjectPlan';
import { useProjectFlow } from '../contexts/ProjectFlowContext';
import {
  VideoTutorialPlayer,
  MaterialStrategyBoard,
  RiskAssessmentPanel,
  CostPredictionTable,
  StepTimelineGantt,
  SustainabilityScore,
} from '../components/plan';
import {
  ProjectTypeSelector,
  PromptEditor,
  GenerationControls,
  GuideResultsViewer,
  StudioImportBanner,
  type ProjectType,
} from '../components/guide';
import { Sparkles, FileText, Loader2, Download, ArrowLeft, CheckCircle } from 'lucide-react';
import { exportProjectPlanPDF } from '../utils/pdfExporter';
import { ErrorBoundary } from '../components/shared';
import {
  AIBadge,
  AIPhaseProgress,
  AIProgressBar,
  AIErrorAlert,
  AIRegenerate,
  AIConfidence,
  AILiveRegion,
  type AIPhase
} from '../components/ui';
import { useAIStreamingAccessibility } from '../hooks/useAIAccessibility';

export interface TransformationData {
  originalImage: string;
  transformedImage: string;
  dimensions?: {
    room_length_m: number;
    room_width_m: number;
    ceiling_height_m: number;
    floor_area_sqft: number;
  };
  materials?: Array<{
    type: string;
    name: string;
    current: boolean;
  }>;
  colors?: Array<{
    hex: string;
    name: string;
  }>;
  style?: string;
  transformPrompt?: string;
  complexity?: string;
  projectType?: string;
}

interface UnifiedProjectPlanPageProps {
  onBack?: () => void;
  transformationData?: TransformationData;
}

const PROJECT_TYPES = [
  { value: 'kitchen', label: '🍳 Kitchen', description: 'Countertops, backsplash, cabinets' },
  { value: 'bathroom', label: '🚿 Bathroom', description: 'Fixtures, tiling, vanity' },
  { value: 'garage', label: '🚗 Garage', description: 'Storage, flooring, organization' },
  { value: 'basement', label: '🏠 Basement', description: 'Finishing, moisture, egress' },
  { value: 'exterior', label: '🌳 Exterior', description: 'Siding, painting, landscaping' },
  { value: 'flooring', label: '📐 Flooring', description: 'Hardwood, tile, laminate' },
  { value: 'painting', label: '🎨 Painting', description: 'Walls, trim, cabinets' },
  { value: 'general', label: '🔧 General', description: 'Other home improvements' },
] as const;

const UnifiedProjectPlanPageContent: React.FC<UnifiedProjectPlanPageProps> = ({ onBack, transformationData }) => {
  // Hooks
  const [searchParams] = useSearchParams();
  const { studioResult, importFromStudio } = useProjectFlow();

  // State
  const [images, setImages] = useState<File[]>([]);
  const [transformationPrompt, setTransformationPrompt] = useState(transformationData?.transformPrompt || '');
  const [projectType, setProjectType] = useState(transformationData?.projectType || 'kitchen');
  const [planMode, setPlanMode] = useState<'diy_guide' | 'smart_plan'>('diy_guide');
  const [projectDescription, setProjectDescription] = useState('');
  const [isImportingSession, setIsImportingSession] = useState(false);
  const [sessionImported, setSessionImported] = useState(false);
  const [guideSessionId, setGuideSessionId] = useState<string | null>(null);
  const [announcementMessage, setAnnouncementMessage] = useState('');

  // Import Studio session on mount if session parameter exists
  useEffect(() => {
    const sessionId = searchParams.get('session');
    if (sessionId && !sessionImported) {
      setIsImportingSession(true);
      setGuideSessionId(sessionId);
      importFromStudio(sessionId)
        .then(() => {
          setSessionImported(true);
          console.log('✅ Studio session imported successfully');
        })
        .catch((error) => {
          console.error('❌ Failed to import Studio session:', error);
        })
        .finally(() => {
          setIsImportingSession(false);
        });
    }
  }, [searchParams, importFromStudio, sessionImported]);

  // Smart Project Plan hook
  const {
    plan: smartPlan,
    isLoading: isGeneratingPlan,
    isComplete: isPlanComplete,
    error: planError,
    progress: planProgress,
    currentPhase: planPhase,
    generatePlan,
    reset: resetPlan,
  } = useSmartProjectPlan();

  const transformationContext =
    transformationData
      ? {
        from_transformation: true,
        original_image: transformationData.originalImage,
        transformed_image: transformationData.transformedImage,
        dimensions: transformationData.dimensions,
        style: transformationData.style,
        complexity: transformationData.complexity,
      }
      : undefined;

  const transformationMaterials = transformationData?.materials || [];

  const {
    guide,
    isStreaming,
    isComplete,
    progress,
    currentPhase,
    currentMessage,
    thinkingSteps,
    uiComponents,
    dimensions,
    imageContexts,
    completedSections,
    error,
    startStreaming,
    cancelStreaming,
  } = useDIYStreaming({
    images,
    transformationPrompt,
    projectType,
    materials: transformationMaterials,
    context: transformationContext,
    guideSessionId,  // NEW: Pass session ID for Studio import
  });

  // Accessibility: Announce streaming status for both modes
  const isAnyStreaming = isStreaming || isGeneratingPlan;
  useAIStreamingAccessibility(isAnyStreaming, {
    onStreamStart: () => setAnnouncementMessage(
      planMode === 'diy_guide'
        ? 'AI is generating your DIY guide'
        : 'AI is generating your project plan'
    ),
    onStreamEnd: () => setAnnouncementMessage(
      planMode === 'diy_guide'
        ? 'DIY guide generation complete'
        : 'Project plan generation complete'
    ),
  });

  // Convert plan phases to AIPhase format for AIPhaseProgress
  const planPhases: AIPhase[] = useMemo(() => {
    const phases: AIPhase[] = [
      { id: 'init', name: 'Initializing', status: 'pending' },
      { id: 'analysis', name: 'Analyzing Images', status: 'pending' },
      { id: 'materials', name: 'Material Intelligence', status: 'pending' },
      { id: 'steps', name: 'Optimizing Steps', status: 'pending' },
      { id: 'costs', name: 'Cost Prediction', status: 'pending' },
      { id: 'finalize', name: 'Finalizing Plan', status: 'pending' },
    ];

    if (!isGeneratingPlan) {
      if (isPlanComplete) {
        return phases.map(p => ({ ...p, status: 'complete' as const }));
      }
      return phases;
    }

    // Map current phase to phase index
    const phaseMap: Record<string, number> = {
      'Initializing': 0,
      'Analyzing': 1,
      'Material': 2,
      'Optimizing': 3,
      'Predicting': 4,
      'Finalizing': 5,
    };

    let currentIndex = 0;
    for (const [key, index] of Object.entries(phaseMap)) {
      if (planPhase?.includes(key)) {
        currentIndex = index;
        break;
      }
    }

    return phases.map((p, idx) => ({
      ...p,
      status: idx < currentIndex ? 'complete' : idx === currentIndex ? 'active' : 'pending',
    }));
  }, [isGeneratingPlan, isPlanComplete, planPhase]);

  const handleGenerate = () => {
    if (!transformationData && images.length === 0) {
      alert('Please upload at least one image');
      return;
    }
    if (!transformationPrompt.trim()) {
      alert('Please describe your project');
      return;
    }
    startStreaming();
  };

  const handleGeneratePlan = async () => {
    if (images.length === 0) {
      alert('Please upload at least one room image');
      return;
    }
    if (!projectDescription.trim()) {
      alert('Please describe your renovation project');
      return;
    }

    try {
      await generatePlan({
        images,
        projectDescription,
        projectType,
      });
    } catch (err) {
      console.error('Failed to generate plan:', err);
    }
  };

  const canGenerate =
    ((transformationData && transformationPrompt.trim().length > 0) ||
      (images.length > 0 && transformationPrompt.trim().length > 0)) &&
    !isStreaming;

  const sectionStatuses = useMemo((): SectionStatus[] => {
    return [
      {
        section: 'analyzing',
        label: 'Analyzing Images',
        icon: '🔍',
        status: completedSections.has('dimensions')
          ? 'complete'
          : currentPhase === 'analyzing'
            ? 'in_progress'
            : 'pending',
      },
      {
        section: 'materials',
        label: 'Materials & Tools',
        icon: '📦',
        status: completedSections.has('materials') || completedSections.has('overview')
          ? 'complete'
          : currentPhase === 'generating'
            ? 'in_progress'
            : 'pending',
      },
      {
        section: 'steps',
        label: 'Step-by-Step Guide',
        icon: '📋',
        status: completedSections.has('steps') || completedSections.has('overview')
          ? 'complete'
          : currentPhase === 'generating'
            ? 'in_progress'
            : 'pending',
        progress: guide?.steps ? { current: guide.steps.length, total: guide.steps.length } : undefined,
      },
      {
        section: 'images',
        label: 'Visual Guides',
        icon: '🎨',
        status: completedSections.has('complete')
          ? 'complete'
          : currentPhase === 'generating_images'
            ? 'in_progress'
            : 'pending',
        progress: guide?.steps
          ? {
            current: 0,
            total: Math.min(6, guide.steps.length),
          }
          : undefined,
      },
      {
        section: 'verification',
        label: 'Verification',
        icon: '✓',
        status: completedSections.has('complete')
          ? 'complete'
          : currentPhase === 'verifying'
            ? 'in_progress'
            : 'pending',
      },
    ];
  }, [completedSections, currentPhase, guide]);

  const header = transformationData ? (
    <div className="bg-white border border-slate-200 rounded-xl p-4">
      <div className="flex flex-col gap-4">
        <div className="min-w-0">
          <div className="text-sm font-medium text-slate-900">Goal from Design Studio</div>
          <div className="text-sm text-slate-600">
            {transformationData.style ? transformationData.style : 'Custom style'}
            {transformationData.projectType ? ` • ${transformationData.projectType.replace('_', ' ')}` : null}
            {transformationData.complexity ? ` • ${transformationData.complexity}` : null}
          </div>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-4 items-start">
          <div className="md:col-span-2 grid grid-cols-2 gap-3">
            <div className="relative overflow-hidden rounded-lg border border-slate-200 bg-slate-100 aspect-[4/3]">
              <img src={transformationData.originalImage} alt="Before" className="w-full h-full object-cover" loading="lazy" />
              <div className="absolute bottom-2 left-2 px-2 py-1 rounded bg-white/80 text-xs font-medium text-slate-700">Before</div>
            </div>
            <div className="relative overflow-hidden rounded-lg border border-slate-200 bg-slate-100 aspect-[4/3]">
              <img src={transformationData.transformedImage} alt="Goal" className="w-full h-full object-cover" loading="lazy" />
              <div className="absolute bottom-2 left-2 px-2 py-1 rounded bg-white/80 text-xs font-medium text-slate-700">Goal</div>
            </div>
          </div>

          <div className="space-y-3">
            {transformationData.dimensions ? (
              <div className="text-sm text-slate-700">
                <div className="text-xs text-slate-500">Room (estimate)</div>
                <div className="font-medium">
                  {transformationData.dimensions.room_length_m.toFixed(1)}m × {transformationData.dimensions.room_width_m.toFixed(1)}m
                </div>
              </div>
            ) : null}

            {transformationData.materials && transformationData.materials.length > 0 ? (
              <div className="text-sm text-slate-700">
                <div className="text-xs text-slate-500">Detected materials</div>
                <div className="flex flex-wrap gap-1 mt-1">
                  {transformationData.materials.slice(0, 6).map((m, i) => (
                    <span key={`${m.name}-${i}`} className="inline-flex items-center px-2 py-1 rounded-full bg-slate-100 text-slate-700 text-xs">
                      {m.name}
                    </span>
                  ))}
                  {transformationData.materials.length > 6 ? (
                    <span className="inline-flex items-center px-2 py-1 rounded-full bg-slate-100 text-slate-600 text-xs">
                      +{transformationData.materials.length - 6}
                    </span>
                  ) : null}
                </div>
              </div>
            ) : null}
          </div>
        </div>
      </div>
    </div>
  ) : null;

  return (
    <AppShell>
      <div className="h-full flex flex-col bg-gray-50 dark:bg-gray-900">
        {/* Header */}
        <div className="border-b border-gray-200 dark:border-gray-800 bg-white dark:bg-gray-900 px-6 py-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-3">
              <div className="p-2 bg-gradient-to-br from-blue-500 to-purple-600 rounded-lg">
                <Sparkles className="w-5 h-5 text-white" />
              </div>
              <div>
                <div className="flex items-center gap-2">
                  <h1 className="text-xl font-bold text-gray-900 dark:text-white">Project Plan</h1>
                  <AIBadge variant="subtle" />
                </div>
                <p className="text-sm text-gray-600 dark:text-gray-400">
                  Upload photos, describe your goal, and get a buildable plan
                </p>
              </div>
            </div>

            {/* Mode Toggle */}
            <div className="flex items-center gap-3">
              <div className="inline-flex rounded-lg border border-gray-200 dark:border-gray-700 bg-white dark:bg-gray-800 p-1">
                <button
                  type="button"
                  onClick={() => setPlanMode('diy_guide')}
                  className={`inline-flex items-center gap-2 px-4 py-2 rounded-md text-sm font-medium transition-colors ${planMode === 'diy_guide'
                    ? 'bg-blue-100 dark:bg-blue-900/20 text-blue-700 dark:text-blue-400'
                    : 'text-gray-600 dark:text-gray-300 hover:text-gray-900 dark:hover:text-white'
                    }`}
                >
                  <FileText className="w-4 h-4" />
                  DIY Guide
                </button>
                <button
                  type="button"
                  onClick={() => setPlanMode('smart_plan')}
                  className={`inline-flex items-center gap-2 px-4 py-2 rounded-md text-sm font-medium transition-colors ${planMode === 'smart_plan'
                    ? 'bg-blue-100 dark:bg-blue-900/20 text-blue-700 dark:text-blue-400'
                    : 'text-gray-600 dark:text-gray-300 hover:text-gray-900 dark:hover:text-white'
                    }`}
                >
                  <Sparkles className="w-4 h-4" />
                  Smart Plan
                </button>
              </div>
            </div>
          </div>
        </div>

        {/* Main Content */}
        <div className="flex-1 overflow-y-auto px-6 py-6">
          <div className="max-w-7xl mx-auto">
            {planMode === 'diy_guide' ? (
              // DIY Guide Mode (existing functionality)
              <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
                <div className="space-y-6">
                  {/* Studio Import Banner */}
                  <StudioImportBanner
                    isImporting={isImportingSession}
                    isImported={sessionImported}
                  />

                  {transformationData ? (
                    <div className="bg-white border border-slate-200 rounded-xl p-4">
                      <div className="text-sm font-medium text-slate-900">Building your transformation</div>
                      <div className="text-sm text-slate-600 mt-1">
                        Project details were pre-filled from your transformation. Add extra photos or refine the prompt below.
                      </div>
                    </div>
                  ) : null}

                  <div className="bg-white border border-slate-200 rounded-xl p-4">
                    <div className="text-base font-semibold text-slate-900">1. Upload Photos {transformationData ? '(optional)' : ''}</div>
                    <p className="text-sm text-slate-600 mt-1">
                      {transformationData ? 'Add more angles for better accuracy.' : 'Add multiple angles for better dimension accuracy.'}
                    </p>
                    <div className="mt-4">
                      <MultiImageUpload onImagesChange={setImages} maxImages={10} />
                    </div>
                  </div>

                  <ProjectTypeSelector
                    projectTypes={PROJECT_TYPES}
                    selectedType={projectType}
                    onSelectType={setProjectType}
                    disabled={isStreaming}
                  />

                  <PromptEditor
                    value={transformationPrompt}
                    onChange={setTransformationPrompt}
                    disabled={isStreaming}
                  />

                  <GenerationControls
                    isGenerating={isStreaming}
                    canGenerate={canGenerate}
                    isComplete={isComplete}
                    onGenerate={handleGenerate}
                    onCancel={cancelStreaming}
                  />
                </div>

                <GuideResultsViewer
                  guide={guide}
                  dimensions={dimensions}
                  imageContexts={imageContexts}
                  isStreaming={isStreaming}
                  isComplete={isComplete}
                  error={error}
                  sectionStatuses={sectionStatuses}
                  currentPhase={currentPhase}
                  currentMessage={currentMessage}
                  progress={progress}
                  thinkingSteps={thinkingSteps}
                  completedSections={completedSections}
                  uiComponents={uiComponents}
                  projectType={projectType}
                  onReload={() => window.location.reload()}
                />
              </div>
            ) : (
              // Smart Plan Mode (new Phase 4 functionality)
              <div className="space-y-6">
                {/* Input Section */}
                <div className="bg-white border border-slate-200 rounded-xl p-6">
                  <div className="flex items-start gap-4">
                    <div className="flex-shrink-0">
                      <div className="w-12 h-12 rounded-full bg-primary-100 flex items-center justify-center">
                        <Sparkles className="w-6 h-6 text-primary-600" />
                      </div>
                    </div>
                    <div className="flex-1 space-y-4">
                      <div>
                        <h2 className="text-xl font-semibold text-slate-900">AI-Powered Project Intelligence</h2>
                        <p className="text-sm text-slate-600 mt-1">
                          Upload room photos and describe your renovation goals. Our AI will analyze feasibility, generate
                          material strategies, predict costs, assess risks, optimize timelines, and curate video tutorials.
                        </p>
                      </div>

                      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                        <div>
                          <label className="block text-sm font-medium text-slate-900 mb-2">Room Images</label>
                          <MultiImageUpload onImagesChange={setImages} maxImages={5} />
                          <p className="text-xs text-slate-500 mt-1">Upload 1-5 photos from different angles</p>
                        </div>

                        <div>
                          <label className="block text-sm font-medium text-slate-900 mb-2">Project Type</label>
                          <select
                            value={projectType}
                            onChange={(e) => setProjectType(e.target.value)}
                            className="w-full rounded-lg border border-slate-200 bg-white px-3 py-2 text-sm text-slate-900 focus:outline-none focus:ring-2 focus:ring-primary-200"
                            disabled={isGeneratingPlan}
                          >
                            {PROJECT_TYPES.map((type) => (
                              <option key={type.value} value={type.value}>
                                {type.label.replace(/^.\s/, '')} - {type.description}
                              </option>
                            ))}
                          </select>
                        </div>
                      </div>

                      <div>
                        <label className="block text-sm font-medium text-slate-900 mb-2">Project Description</label>
                        <textarea
                          value={projectDescription}
                          onChange={(e) => setProjectDescription(e.target.value)}
                          placeholder="Describe your renovation goals, budget constraints, timeline, skill level, and any specific concerns..."
                          className="w-full rounded-lg border border-slate-200 bg-white px-3 py-2 text-sm text-slate-900 placeholder:text-slate-400 focus:outline-none focus:ring-2 focus:ring-primary-200"
                          rows={4}
                          disabled={isGeneratingPlan}
                        />
                      </div>

                      <div className="flex gap-3">
                        <button
                          type="button"
                          onClick={handleGeneratePlan}
                          disabled={isGeneratingPlan || images.length === 0 || !projectDescription.trim()}
                          className="flex-1 inline-flex items-center justify-center gap-2 rounded-lg bg-primary-600 text-white px-4 py-3 font-semibold hover:bg-primary-700 disabled:opacity-50 disabled:cursor-not-allowed"
                        >
                          {isGeneratingPlan ? (
                            <>
                              <Loader2 className="w-5 h-5 animate-spin" />
                              Generating Plan ({planProgress}%)
                            </>
                          ) : (
                            <>
                              <Sparkles className="w-5 h-5" />
                              Generate Smart Plan
                            </>
                          )}
                        </button>

                        {isPlanComplete && smartPlan && (
                          <button
                            type="button"
                            onClick={() => {
                              exportProjectPlanPDF(smartPlan, projectDescription);
                            }}
                            className="inline-flex items-center gap-2 rounded-lg border border-slate-200 bg-white px-4 py-3 font-semibold text-slate-700 hover:bg-slate-50"
                          >
                            <Download className="w-5 h-5" />
                            Export PDF
                          </button>
                        )}
                      </div>
                    </div>
                  </div>
                </div>

                {/* AI Phase Progress Indicator */}
                {isGeneratingPlan && (
                  <div className="bg-white border border-slate-200 rounded-xl p-6 space-y-4">
                    <AIPhaseProgress
                      phases={planPhases}
                      currentPhaseId={planPhases.find(p => p.status === 'active')?.id || 'init'}
                    />
                    <AIProgressBar
                      progress={planProgress}
                      label={planPhase || 'Generating...'}
                      showPercentage
                    />
                  </div>
                )}

                {/* Error Display with AI Error Alert */}
                {planError && (
                  <AIErrorAlert
                    error={{
                      type: 'server',
                      message: 'Failed to generate project plan',
                      details: planError,
                      suggestedAction: 'Please try again or check your inputs',
                      retryable: true,
                    }}
                    onRetry={resetPlan}
                    showDetails={import.meta.env.DEV}
                  />
                )}

                {/* Plan Results */}
                {isPlanComplete && smartPlan && (
                  <div className="space-y-6">
                    {/* Video Tutorials */}
                    {smartPlan.tutorials && smartPlan.tutorials.length > 0 && (
                      <div className="bg-white border border-slate-200 rounded-xl p-6">
                        <h3 className="text-lg font-semibold text-slate-900 mb-4">📺 Video Tutorials</h3>
                        <VideoTutorialPlayer tutorials={smartPlan.tutorials} />
                      </div>
                    )}

                    {/* Material Strategy */}
                    {smartPlan.materials && (
                      <div className="space-y-6">
                        <div className="bg-white border border-slate-200 rounded-xl p-6">
                          <h3 className="text-lg font-semibold text-slate-900 mb-4">♻️ Material Strategy</h3>
                          <MaterialStrategyBoard plan={smartPlan.materials} />
                        </div>

                        {/* Sustainability Score */}
                        {smartPlan.materials.environmentalImpact && (
                          <SustainabilityScore
                            score={smartPlan.materials.sustainabilityScore}
                            impact={{
                              co2SavedKg: smartPlan.materials.environmentalImpact.co2_saved || 0,
                              wasteReducedKg: smartPlan.materials.environmentalImpact.waste_reduced || 0,
                              treesEquivalent: smartPlan.materials.environmentalImpact.trees_equivalent || 0,
                              energySavedKwh: smartPlan.materials.environmentalImpact.energy_saved_kwh,
                              waterSavedLiters: smartPlan.materials.environmentalImpact.water_saved_liters,
                            }}
                            showDetails={true}
                            size="md"
                          />
                        )}
                      </div>
                    )}

                    {/* Risk Assessment */}
                    {smartPlan.risks && (
                      <div className="bg-white border border-slate-200 rounded-xl p-6">
                        <h3 className="text-lg font-semibold text-slate-900 mb-4">⚠️ Risk Assessment</h3>
                        <RiskAssessmentPanel assessment={smartPlan.risks} />
                      </div>
                    )}

                    {/* Cost Prediction */}
                    {smartPlan.costs && (
                      <div className="bg-white border border-slate-200 rounded-xl p-6">
                        <h3 className="text-lg font-semibold text-slate-900 mb-4">💰 Cost Prediction</h3>
                        <CostPredictionTable prediction={smartPlan.costs} />
                      </div>
                    )}

                    {/* Optimized Timeline */}
                    {smartPlan.timeline && (
                      <div className="bg-white border border-slate-200 rounded-xl p-6">
                        <h3 className="text-lg font-semibold text-slate-900 mb-4">📅 Optimized Timeline</h3>
                        <StepTimelineGantt timeline={smartPlan.timeline} />
                      </div>
                    )}

                    {/* Summary */}
                    {smartPlan.summary && (
                      <div className="bg-primary-50 border border-primary-200 rounded-xl p-6">
                        <h3 className="text-lg font-semibold text-primary-900 mb-3">✨ Executive Summary</h3>
                        <div className="prose prose-sm max-w-none">
                          <p className="text-slate-700">{smartPlan.summary.overview}</p>
                          {smartPlan.summary.keyRecommendations && smartPlan.summary.keyRecommendations.length > 0 && (
                            <div className="mt-4">
                              <h4 className="text-sm font-semibold text-slate-900 mb-2">Key Recommendations:</h4>
                              <ul className="space-y-1">
                                {smartPlan.summary.keyRecommendations.map((rec, idx) => (
                                  <li key={idx} className="text-sm text-slate-700">{rec}</li>
                                ))}
                              </ul>
                            </div>
                          )}
                        </div>
                      </div>
                    )}
                  </div>
                )}

                {/* Empty State */}
                {!isGeneratingPlan && !isPlanComplete && !planError && (
                  <div className="bg-white border border-slate-200 rounded-xl p-12 text-center">
                    <div className="w-16 h-16 rounded-full bg-primary-100 flex items-center justify-center mx-auto mb-4">
                      <Sparkles className="w-8 h-8 text-primary-600" />
                    </div>
                    <h3 className="text-lg font-semibold text-slate-900 mb-2">Ready to Plan Your Project</h3>
                    <p className="text-sm text-slate-600 max-w-md mx-auto mb-6">
                      Upload room photos and describe your renovation goals to get an AI-powered project plan with
                      material strategies, cost predictions, risk assessments, and optimized timelines.
                    </p>
                    <div className="grid grid-cols-1 sm:grid-cols-3 gap-3 max-w-2xl mx-auto">
                      <div className="rounded-lg border border-slate-200 bg-slate-50 p-4 text-sm text-slate-700">
                        <span className="font-semibold">📺</span> Video Tutorials
                      </div>
                      <div className="rounded-lg border border-slate-200 bg-slate-50 p-4 text-sm text-slate-700">
                        <span className="font-semibold">♻️</span> Material Strategy
                      </div>
                      <div className="rounded-lg border border-slate-200 bg-slate-50 p-4 text-sm text-slate-700">
                        <span className="font-semibold">⚠️</span> Risk Assessment
                      </div>
                      <div className="rounded-lg border border-slate-200 bg-slate-50 p-4 text-sm text-slate-700">
                        <span className="font-semibold">💰</span> Cost Prediction
                      </div>
                      <div className="rounded-lg border border-slate-200 bg-slate-50 p-4 text-sm text-slate-700">
                        <span className="font-semibold">📅</span> Timeline Optimizer
                      </div>
                      <div className="rounded-lg border border-slate-200 bg-slate-50 p-4 text-sm text-slate-700">
                        <span className="font-semibold">✨</span> AI Insights
                      </div>
                    </div>
                  </div>
                )}
              </div>
            )}
          </div>
        </div>

        {/* Accessibility: Live Region for Screen Reader Announcements */}
        <AILiveRegion message={announcementMessage} priority="polite" />
      </div>
    </AppShell>
  );
};

// Wrap with ErrorBoundary for production error handling
const UnifiedProjectPlanPage: React.FC<UnifiedProjectPlanPageProps> = (props) => (
  <ErrorBoundary showDetails={import.meta.env.DEV}>
    <UnifiedProjectPlanPageContent {...props} />
  </ErrorBoundary>
);

export default UnifiedProjectPlanPage;
