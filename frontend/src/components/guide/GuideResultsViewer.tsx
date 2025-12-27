/**
 * GuideResultsViewer - DIY guide display with progress tracking
 * 
 * Features:
 * - Empty state when no guide generated
 * - Progress tracking during generation
 * - Thinking process display
 * - Error handling
 * - Interactive tools display
 * - Layout router for guide content
 */

import React from 'react';
import { EnhancedAnalysisCard } from '../diy/EnhancedAnalysisCard';
import { ImageAnalysisDisplay } from '../diy/ImageAnalysisDisplay';
import { LayoutRouter } from '../diy/layouts/LayoutRouter';
import { SectionProgressTracker, type SectionStatus } from '../diy/SectionProgressTracker';
import { ThinkingProcessDisplay } from '../diy/ThinkingProcessDisplay';

interface GuideResultsViewerProps {
    // Guide data
    guide: any | null;
    dimensions: any | null;
    imageContexts: any[];
    
    // Progress tracking
    isStreaming: boolean;
    isComplete: boolean;
    error: string | null;
    
    // Streaming state
    sectionStatuses: SectionStatus[];
    currentPhase: string;
    currentMessage: string;
    progress: number;
    thinkingSteps: any[];
    completedSections: Set<string>;
    
    // UI components
    uiComponents: any[];
    
    // Project info
    projectType: string;
    
    // Actions
    onReload?: () => void;
}

export function GuideResultsViewer({
    guide,
    dimensions,
    imageContexts,
    isStreaming,
    isComplete,
    error,
    sectionStatuses,
    currentPhase,
    currentMessage,
    progress,
    thinkingSteps,
    completedSections,
    uiComponents,
    projectType,
    onReload,
}: GuideResultsViewerProps) {
    return (
        <div className="space-y-6">
            {/* Dimensions Display */}
            {dimensions && (
                <div className="bg-white border border-slate-200 rounded-xl p-4">
                    <ImageAnalysisDisplay dimensions={dimensions} imageContexts={imageContexts} />
                </div>
            )}

            {/* Enhanced Analysis */}
            {guide?.generation_metadata?.enhanced_analysis && (
                <div className="bg-white border border-slate-200 rounded-xl p-4">
                    <EnhancedAnalysisCard enhancedAnalysis={guide.generation_metadata.enhanced_analysis} />
                </div>
            )}

            {/* Section Progress Tracker */}
            {isStreaming && (
                <div className="bg-white border border-slate-200 rounded-xl p-4">
                    <SectionProgressTracker sections={sectionStatuses} currentPhase={currentPhase} />
                </div>
            )}

            {/* Thinking Process Display */}
            {(isStreaming || thinkingSteps.length > 0) && (
                <div className="bg-white border border-slate-200 rounded-xl p-4">
                    <ThinkingProcessDisplay
                        thinkingSteps={thinkingSteps}
                        currentPhase={currentPhase}
                        currentMessage={currentMessage}
                        progress={progress}
                        isActive={isStreaming}
                    />
                </div>
            )}

            {/* Error Display */}
            {error && (
                <div className="bg-white border border-danger-200 rounded-xl p-4">
                    <div className="text-sm font-semibold text-danger-700">Error</div>
                    <div className="text-sm text-slate-700 mt-1">{error}</div>
                    {onReload && (
                        <button
                            type="button"
                            className="mt-4 inline-flex items-center justify-center rounded-lg border border-slate-200 bg-white px-3 py-2 text-sm font-semibold text-slate-700 hover:bg-slate-50"
                            onClick={onReload}
                        >
                            Reload
                        </button>
                    )}
                </div>
            )}

            {/* Interactive Tools */}
            {uiComponents.length > 0 && (
                <div className="bg-white border border-slate-200 rounded-xl p-4">
                    <div className="text-sm font-semibold text-slate-900">Interactive Tools</div>
                    <div className="mt-3 space-y-4">
                        {uiComponents.map((component, index) => (
                            <div key={index} className="rounded-lg border border-slate-200 bg-slate-50 p-3">
                                <div className="text-sm font-medium text-slate-900">{component.title}</div>
                                <div className="text-xs text-slate-600 mt-1">{component.description}</div>
                                <div className="mt-3" dangerouslySetInnerHTML={{ __html: component.html_code }} />
                                {component.javascript_code && (
                                    <script dangerouslySetInnerHTML={{ __html: component.javascript_code }} />
                                )}
                            </div>
                        ))}
                    </div>
                </div>
            )}

            {/* Guide Content */}
            {guide && (
                <div className="bg-white border border-slate-200 rounded-xl p-4">
                    <LayoutRouter
                        guide={guide}
                        projectType={projectType}
                        dimensions={dimensions ?? undefined}
                        imageContexts={imageContexts}
                        isStreaming={isStreaming}
                        completedSections={completedSections}
                    />
                </div>
            )}

            {/* Empty State */}
            {!isStreaming && !guide && !error && <GuideEmptyState />}
        </div>
    );
}

// Empty State Component
function GuideEmptyState() {
    return (
        <div className="bg-white border border-slate-200 rounded-xl p-6 text-center">
            <div className="text-4xl">📋</div>
            <div className="text-base font-semibold text-slate-900 mt-3">Your DIY guide will appear here</div>
            <div className="text-sm text-slate-600 mt-1">Add photos, describe your goal, then generate.</div>
            <div className="mt-6 grid grid-cols-1 sm:grid-cols-2 gap-3 text-left">
                <div className="rounded-lg border border-slate-200 bg-slate-50 p-3 text-sm text-slate-700">
                    <span className="font-semibold">✨</span> Real-time thinking + progress
                </div>
                <div className="rounded-lg border border-slate-200 bg-slate-50 p-3 text-sm text-slate-700">
                    <span className="font-semibold">📐</span> Auto dimensions + context
                </div>
                <div className="rounded-lg border border-slate-200 bg-slate-50 p-3 text-sm text-slate-700">
                    <span className="font-semibold">🧮</span> Interactive calculators
                </div>
                <div className="rounded-lg border border-slate-200 bg-slate-50 p-3 text-sm text-slate-700">
                    <span className="font-semibold">✓</span> Verification + safety notes
                </div>
            </div>
        </div>
    );
}

