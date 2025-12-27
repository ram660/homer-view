/**
 * VideoTutorialPlayer Component
 * 
 * Displays YouTube tutorial videos with synchronized transcript and step highlighting.
 * Part of Phase 4 - Smart Planner enhancement.
 * 
 * Features:
 * - YouTube iframe embed with responsive sizing
 * - Clickable transcript with timestamp navigation
 * - Current step highlighting
 * - Compatibility score badge
 * - Step-by-step breakdown
 */

import React, { useState, useRef, useCallback } from 'react';
import { Play, Clock, CheckCircle2, AlertCircle } from 'lucide-react';

export interface VideoStep {
  step_number: number;
  timestamp: string;
  text: string;
  title?: string;
  description?: string;
  estimated_time_minutes?: number;
  tools_needed?: string[];
  materials_needed?: string[];
}

export interface VideoTutorialPlayerProps {
  videoUrl: string;
  title: string;
  duration?: string;
  compatibilityScore: number;
  transcript?: VideoStep[];
  steps?: VideoStep[];
  difficulty?: string;
  onStepClick?: (step: VideoStep) => void;
}

/**
 * Extract YouTube video ID from various URL formats
 */
function extractYouTubeId(url: string): string | null {
  const patterns = [
    /(?:youtube\.com\/watch\?v=|youtu\.be\/)([^&\n?#]+)/,
    /youtube\.com\/embed\/([^&\n?#]+)/,
    /youtube\.com\/v\/([^&\n?#]+)/,
  ];

  for (const pattern of patterns) {
    const match = url.match(pattern);
    if (match && match[1]) {
      return match[1];
    }
  }

  return null;
}

/**
 * Convert timestamp string to seconds
 */
function timestampToSeconds(timestamp: string): number {
  const parts = timestamp.split(':').map(Number);
  if (parts.length === 3) {
    const [hours, minutes, seconds] = parts;
    return hours * 3600 + minutes * 60 + seconds;
  } else if (parts.length === 2) {
    const [minutes, seconds] = parts;
    return minutes * 60 + seconds;
  }
  return 0;
}

/**
 * Get compatibility color based on score
 */
function getCompatibilityColor(score: number): string {
  if (score >= 80) return 'bg-green-100 text-green-700 border-green-300';
  if (score >= 60) return 'bg-yellow-100 text-yellow-700 border-yellow-300';
  if (score >= 40) return 'bg-orange-100 text-orange-700 border-orange-300';
  return 'bg-red-100 text-red-700 border-red-300';
}

/**
 * Get compatibility icon based on score
 */
function getCompatibilityIcon(score: number) {
  if (score >= 60) return <CheckCircle2 className="w-4 h-4" />;
  return <AlertCircle className="w-4 h-4" />;
}

export const VideoTutorialPlayer: React.FC<VideoTutorialPlayerProps> = ({
  videoUrl,
  title,
  duration,
  compatibilityScore,
  transcript = [],
  steps = [],
  difficulty,
  onStepClick,
}) => {
  const [currentStepIndex, setCurrentStepIndex] = useState<number>(0);
  const [activeTab, setActiveTab] = useState<'transcript' | 'steps'>('steps');
  const iframeRef = useRef<HTMLIFrameElement>(null);

  const videoId = extractYouTubeId(videoUrl);
  const displaySteps = steps.length > 0 ? steps : transcript;

  /**
   * Handle step click - jump to timestamp in video
   */
  const handleStepClick = useCallback((step: VideoStep, index: number) => {
    setCurrentStepIndex(index);

    if (onStepClick) {
      onStepClick(step);
    }

    // Jump to timestamp in YouTube video
    if (iframeRef.current && step.timestamp) {
      const seconds = timestampToSeconds(step.timestamp);
      const embedUrl = `https://www.youtube.com/embed/${videoId}?start=${seconds}&autoplay=1`;
      iframeRef.current.src = embedUrl;
    }
  }, [videoId, onStepClick]);

  if (!videoId) {
    return (
      <div className="bg-white border border-red-200 rounded-xl p-6">
        <div className="text-center">
          <AlertCircle className="w-12 h-12 text-red-500 mx-auto mb-3" />
          <div className="text-sm font-semibold text-red-700">Invalid YouTube URL</div>
          <div className="text-sm text-slate-600 mt-1">
            Please provide a valid YouTube video link
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="bg-white border border-slate-200 rounded-xl overflow-hidden">
      {/* Header */}
      <div className="border-b border-slate-200 p-4">
        <div className="flex items-start justify-between gap-4">
          <div className="flex-1 min-w-0">
            <div className="text-lg font-semibold text-slate-900 truncate">
              {title}
            </div>
            <div className="flex items-center gap-3 mt-2 text-sm text-slate-600">
              {duration && (
                <div className="flex items-center gap-1">
                  <Clock className="w-4 h-4" />
                  <span>{duration}</span>
                </div>
              )}
              {difficulty && (
                <div className="px-2 py-1 rounded bg-slate-100 text-slate-700 text-xs font-medium">
                  {difficulty}
                </div>
              )}
            </div>
          </div>

          {/* Compatibility Badge */}
          <div className={`flex items-center gap-2 px-3 py-2 rounded-lg border ${getCompatibilityColor(compatibilityScore)}`}>
            {getCompatibilityIcon(compatibilityScore)}
            <div className="text-sm font-semibold">
              {compatibilityScore}% Match
            </div>
          </div>
        </div>
      </div>

      {/* Video Player */}
      <div className="relative bg-slate-900" style={{ paddingTop: '56.25%' }}>
        <iframe
          ref={iframeRef}
          src={`https://www.youtube.com/embed/${videoId}`}
          title={title}
          allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture"
          allowFullScreen
          className="absolute inset-0 w-full h-full"
        />
      </div>

      {/* Tabs */}
      <div className="border-b border-slate-200 px-4">
        <div className="flex gap-1">
          <button
            onClick={() => setActiveTab('steps')}
            className={`px-4 py-3 text-sm font-medium border-b-2 transition-colors ${activeTab === 'steps'
                ? 'border-primary-600 text-primary-600'
                : 'border-transparent text-slate-600 hover:text-slate-900'
              }`}
          >
            Steps ({displaySteps.length})
          </button>
          {transcript.length > 0 && (
            <button
              onClick={() => setActiveTab('transcript')}
              className={`px-4 py-3 text-sm font-medium border-b-2 transition-colors ${activeTab === 'transcript'
                  ? 'border-primary-600 text-primary-600'
                  : 'border-transparent text-slate-600 hover:text-slate-900'
                }`}
            >
              Transcript
            </button>
          )}
        </div>
      </div>

      {/* Content */}
      <div className="p-4 max-h-96 overflow-y-auto">
        {activeTab === 'steps' && (
          <div className="space-y-3">
            {displaySteps.map((step, index) => (
              <button
                key={index}
                onClick={() => handleStepClick(step, index)}
                className={`w-full text-left rounded-lg border p-4 transition-all ${index === currentStepIndex
                    ? 'border-primary-300 bg-primary-50 shadow-sm'
                    : 'border-slate-200 bg-white hover:bg-slate-50'
                  }`}
              >
                <div className="flex items-start gap-3">
                  {/* Step Number */}
                  <div className={`flex-shrink-0 w-8 h-8 rounded-full flex items-center justify-center text-sm font-semibold ${index === currentStepIndex
                      ? 'bg-primary-600 text-white'
                      : 'bg-slate-100 text-slate-700'
                    }`}>
                    {step.step_number || index + 1}
                  </div>

                  {/* Step Content */}
                  <div className="flex-1 min-w-0">
                    <div className="flex items-start justify-between gap-2">
                      <div className="font-medium text-slate-900">
                        {step.title || step.text}
                      </div>
                      {step.timestamp && (
                        <div className="flex items-center gap-1 text-xs text-slate-500 flex-shrink-0">
                          <Play className="w-3 h-3" />
                          {step.timestamp}
                        </div>
                      )}
                    </div>

                    {step.description && (
                      <div className="text-sm text-slate-600 mt-1">
                        {step.description}
                      </div>
                    )}

                    {step.estimated_time_minutes && (
                      <div className="text-xs text-slate-500 mt-2">
                        ⏱️ ~{step.estimated_time_minutes} minutes
                      </div>
                    )}

                    {/* Tools and Materials */}
                    <div className="flex flex-wrap gap-2 mt-2">
                      {step.tools_needed?.map((tool, i) => (
                        <span
                          key={`tool-${i}`}
                          className="inline-flex items-center px-2 py-1 rounded bg-blue-50 text-blue-700 text-xs"
                        >
                          🔧 {tool}
                        </span>
                      ))}
                      {step.materials_needed?.map((material, i) => (
                        <span
                          key={`material-${i}`}
                          className="inline-flex items-center px-2 py-1 rounded bg-green-50 text-green-700 text-xs"
                        >
                          📦 {material}
                        </span>
                      ))}
                    </div>
                  </div>
                </div>
              </button>
            ))}
          </div>
        )}

        {activeTab === 'transcript' && transcript.length > 0 && (
          <div className="space-y-2">
            {transcript.map((item, index) => (
              <button
                key={index}
                onClick={() => handleStepClick(item, index)}
                className="w-full text-left hover:bg-slate-50 rounded-lg p-3 transition-colors"
              >
                <div className="flex gap-3">
                  <div className="text-xs text-primary-600 font-mono flex-shrink-0 w-16">
                    {item.timestamp}
                  </div>
                  <div className="text-sm text-slate-700 flex-1">
                    {item.text}
                  </div>
                </div>
              </button>
            ))}
          </div>
        )}
      </div>

      {/* Footer - Helpful Tips */}
      <div className="border-t border-slate-200 bg-slate-50 p-4">
        <div className="text-xs text-slate-600">
          💡 <span className="font-medium">Tip:</span> Click any step to jump to that part of the video
        </div>
      </div>
    </div>
  );
};

export default VideoTutorialPlayer;
