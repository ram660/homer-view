/**
 * Studio Page Skeleton Loaders
 * Loading states for Transform Studio components
 */

import React from 'react';

/**
 * Workflow Selector Skeleton
 * Shows loading state for workflow cards
 */
export const WorkflowSelectorSkeleton: React.FC = () => {
  return (
    <div className="bg-white border border-slate-200 rounded-xl p-6">
      <div className="h-6 w-48 bg-slate-200 rounded animate-pulse mb-4" />
      
      {/* Foundation Tier */}
      <div className="mb-6">
        <div className="h-4 w-32 bg-slate-200 rounded animate-pulse mb-3" />
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3">
          {[1, 2, 3].map((i) => (
            <div key={i} className="border border-slate-200 rounded-lg p-4">
              <div className="w-10 h-10 bg-slate-200 rounded-lg animate-pulse mb-3" />
              <div className="h-5 w-32 bg-slate-200 rounded animate-pulse mb-2" />
              <div className="h-3 w-full bg-slate-200 rounded animate-pulse" />
            </div>
          ))}
        </div>
      </div>

      {/* Workflows Tier */}
      <div className="mb-6">
        <div className="h-4 w-32 bg-slate-200 rounded animate-pulse mb-3" />
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3">
          {[1, 2, 3, 4].map((i) => (
            <div key={i} className="border border-slate-200 rounded-lg p-4">
              <div className="w-10 h-10 bg-slate-200 rounded-lg animate-pulse mb-3" />
              <div className="h-5 w-32 bg-slate-200 rounded animate-pulse mb-2" />
              <div className="h-3 w-full bg-slate-200 rounded animate-pulse" />
            </div>
          ))}
        </div>
      </div>

      {/* Utilities Tier */}
      <div>
        <div className="h-4 w-32 bg-slate-200 rounded animate-pulse mb-3" />
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3">
          {[1, 2].map((i) => (
            <div key={i} className="border border-slate-200 rounded-lg p-4">
              <div className="w-10 h-10 bg-slate-200 rounded-lg animate-pulse mb-3" />
              <div className="h-5 w-32 bg-slate-200 rounded animate-pulse mb-2" />
              <div className="h-3 w-full bg-slate-200 rounded animate-pulse" />
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};

/**
 * Image Upload Zone Skeleton
 * Shows loading state for image upload area
 */
export const ImageUploadZoneSkeleton: React.FC = () => {
  return (
    <div className="bg-white border border-slate-200 rounded-xl p-6">
      <div className="h-6 w-40 bg-slate-200 rounded animate-pulse mb-4" />
      <div className="border-2 border-dashed border-slate-300 rounded-lg p-8">
        <div className="flex flex-col items-center justify-center">
          <div className="w-16 h-16 bg-slate-200 rounded-full animate-pulse mb-4" />
          <div className="h-5 w-48 bg-slate-200 rounded animate-pulse mb-2" />
          <div className="h-4 w-64 bg-slate-200 rounded animate-pulse" />
        </div>
      </div>
    </div>
  );
};

/**
 * Workflow Parameter Panel Skeleton
 * Shows loading state for parameter inputs
 */
export const WorkflowParameterPanelSkeleton: React.FC = () => {
  return (
    <div className="bg-white border border-slate-200 rounded-xl p-6">
      <div className="h-6 w-48 bg-slate-200 rounded animate-pulse mb-4" />
      <div className="space-y-4">
        {[1, 2, 3].map((i) => (
          <div key={i}>
            <div className="h-4 w-32 bg-slate-200 rounded animate-pulse mb-2" />
            <div className="h-10 w-full bg-slate-200 rounded-lg animate-pulse" />
          </div>
        ))}
      </div>
    </div>
  );
};

/**
 * Results Display Skeleton
 * Shows loading state for transformation results
 */
export const ResultsDisplaySkeleton: React.FC = () => {
  return (
    <div className="bg-white border border-slate-200 rounded-xl p-6">
      <div className="h-6 w-40 bg-slate-200 rounded animate-pulse mb-4" />
      
      {/* Before/After Images */}
      <div className="grid grid-cols-2 gap-4 mb-6">
        <div>
          <div className="h-4 w-20 bg-slate-200 rounded animate-pulse mb-2" />
          <div className="aspect-video bg-slate-200 rounded-lg animate-pulse" />
        </div>
        <div>
          <div className="h-4 w-20 bg-slate-200 rounded animate-pulse mb-2" />
          <div className="aspect-video bg-slate-200 rounded-lg animate-pulse" />
        </div>
      </div>

      {/* Action Buttons */}
      <div className="flex gap-3">
        <div className="h-10 flex-1 bg-slate-200 rounded-lg animate-pulse" />
        <div className="h-10 flex-1 bg-slate-200 rounded-lg animate-pulse" />
      </div>
    </div>
  );
};

/**
 * Full Studio Page Skeleton
 * Complete loading state for the entire Studio page
 */
export const StudioPageSkeleton: React.FC = () => {
  return (
    <div className="max-w-7xl mx-auto px-4 py-8 space-y-8">
      {/* Header */}
      <div className="text-center space-y-2">
        <div className="h-8 w-64 bg-slate-200 rounded animate-pulse mx-auto mb-2" />
        <div className="h-4 w-96 bg-slate-200 rounded animate-pulse mx-auto" />
      </div>

      {/* Image Upload */}
      <ImageUploadZoneSkeleton />

      {/* Workflow Selector */}
      <WorkflowSelectorSkeleton />

      {/* Workflow Parameters */}
      <WorkflowParameterPanelSkeleton />
    </div>
  );
};

