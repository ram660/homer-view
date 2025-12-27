/**
 * Guide Page Skeleton Loaders
 * Loading states for DIY Guide components
 */

import React from 'react';

/**
 * Project Type Selector Skeleton
 * Shows loading state for project type cards
 */
export const ProjectTypeSelectorSkeleton: React.FC = () => {
  return (
    <div className="bg-white border border-slate-200 rounded-xl p-4">
      <div className="h-5 w-32 bg-slate-200 rounded animate-pulse mb-4" />
      <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
        {[1, 2, 3, 4, 5, 6, 7, 8].map((i) => (
          <div key={i} className="border border-slate-200 rounded-lg px-3 py-3">
            <div className="h-5 w-32 bg-slate-200 rounded animate-pulse mb-1" />
            <div className="h-3 w-full bg-slate-200 rounded animate-pulse" />
          </div>
        ))}
      </div>
    </div>
  );
};

/**
 * Prompt Editor Skeleton
 * Shows loading state for prompt textarea
 */
export const PromptEditorSkeleton: React.FC = () => {
  return (
    <div className="bg-white border border-slate-200 rounded-xl p-4">
      <div className="h-5 w-40 bg-slate-200 rounded animate-pulse mb-3" />
      <div className="h-24 w-full bg-slate-200 rounded-lg animate-pulse" />
    </div>
  );
};

/**
 * Generation Controls Skeleton
 * Shows loading state for generate/cancel buttons
 */
export const GenerationControlsSkeleton: React.FC = () => {
  return (
    <div className="flex gap-3">
      <div className="h-12 flex-1 bg-slate-200 rounded-lg animate-pulse" />
    </div>
  );
};

/**
 * Dimensions Display Skeleton
 * Shows loading state for image analysis dimensions
 */
export const DimensionsDisplaySkeleton: React.FC = () => {
  return (
    <div className="bg-white border border-slate-200 rounded-xl p-4">
      <div className="h-5 w-48 bg-slate-200 rounded animate-pulse mb-4" />
      <div className="grid grid-cols-2 gap-4">
        {[1, 2, 3, 4].map((i) => (
          <div key={i} className="space-y-2">
            <div className="h-4 w-24 bg-slate-200 rounded animate-pulse" />
            <div className="h-6 w-32 bg-slate-200 rounded animate-pulse" />
          </div>
        ))}
      </div>
    </div>
  );
};

/**
 * Section Progress Tracker Skeleton
 * Shows loading state for progress tracking
 */
export const SectionProgressSkeleton: React.FC = () => {
  return (
    <div className="bg-white border border-slate-200 rounded-xl p-4">
      <div className="h-5 w-40 bg-slate-200 rounded animate-pulse mb-4" />
      <div className="space-y-3">
        {[1, 2, 3, 4, 5].map((i) => (
          <div key={i} className="flex items-center gap-3">
            <div className="w-6 h-6 bg-slate-200 rounded-full animate-pulse" />
            <div className="flex-1">
              <div className="h-4 w-48 bg-slate-200 rounded animate-pulse mb-1" />
              <div className="h-2 w-full bg-slate-200 rounded-full animate-pulse" />
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};

/**
 * Thinking Process Skeleton
 * Shows loading state for AI thinking display
 */
export const ThinkingProcessSkeleton: React.FC = () => {
  return (
    <div className="bg-white border border-slate-200 rounded-xl p-4">
      <div className="h-5 w-48 bg-slate-200 rounded animate-pulse mb-4" />
      <div className="space-y-3">
        {[1, 2, 3].map((i) => (
          <div key={i} className="flex gap-3">
            <div className="w-8 h-8 bg-slate-200 rounded-full animate-pulse flex-shrink-0" />
            <div className="flex-1 space-y-2">
              <div className="h-4 w-full bg-slate-200 rounded animate-pulse" />
              <div className="h-4 w-3/4 bg-slate-200 rounded animate-pulse" />
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};

/**
 * Guide Content Skeleton
 * Shows loading state for the main guide content
 */
export const GuideContentSkeleton: React.FC = () => {
  return (
    <div className="bg-white border border-slate-200 rounded-xl p-6 space-y-6">
      {/* Overview Section */}
      <div>
        <div className="h-6 w-40 bg-slate-200 rounded animate-pulse mb-3" />
        <div className="space-y-2">
          <div className="h-4 w-full bg-slate-200 rounded animate-pulse" />
          <div className="h-4 w-full bg-slate-200 rounded animate-pulse" />
          <div className="h-4 w-3/4 bg-slate-200 rounded animate-pulse" />
        </div>
      </div>

      {/* Materials Section */}
      <div>
        <div className="h-6 w-32 bg-slate-200 rounded animate-pulse mb-3" />
        <div className="grid grid-cols-2 sm:grid-cols-3 gap-3">
          {[1, 2, 3, 4, 5, 6].map((i) => (
            <div key={i} className="border border-slate-200 rounded-lg p-3">
              <div className="h-4 w-full bg-slate-200 rounded animate-pulse mb-2" />
              <div className="h-3 w-20 bg-slate-200 rounded animate-pulse" />
            </div>
          ))}
        </div>
      </div>

      {/* Steps Section */}
      <div>
        <div className="h-6 w-24 bg-slate-200 rounded animate-pulse mb-3" />
        <div className="space-y-4">
          {[1, 2, 3, 4].map((i) => (
            <div key={i} className="border border-slate-200 rounded-lg p-4">
              <div className="h-5 w-48 bg-slate-200 rounded animate-pulse mb-3" />
              <div className="aspect-video bg-slate-200 rounded-lg animate-pulse mb-3" />
              <div className="space-y-2">
                <div className="h-4 w-full bg-slate-200 rounded animate-pulse" />
                <div className="h-4 w-full bg-slate-200 rounded animate-pulse" />
                <div className="h-4 w-2/3 bg-slate-200 rounded animate-pulse" />
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};

/**
 * Full Guide Results Skeleton
 * Complete loading state for guide results viewer
 */
export const GuideResultsSkeleton: React.FC = () => {
  return (
    <div className="space-y-6">
      <DimensionsDisplaySkeleton />
      <SectionProgressSkeleton />
      <ThinkingProcessSkeleton />
      <GuideContentSkeleton />
    </div>
  );
};

