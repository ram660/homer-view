import React, { useState } from 'react';
import {
  Calendar,
  Clock,
  AlertCircle,
  ChevronRight,
  CheckCircle2,
  Circle,
  ArrowRight,
  Layers,
  MapPin,
  Info
} from 'lucide-react';

/**
 * Step Timeline Gantt Component
 * 
 * Displays optimized project timeline as a Gantt chart with:
 * - Dependency arrows
 * - Zone color coding (floor/walls/ceiling/electrical/plumbing)
 * - Duration bars
 * - Critical path highlighting
 * - Parallel task indicators
 * 
 * Phase 4 - Smart Planner
 */

type ZoneType = 'floor' | 'walls' | 'ceiling' | 'electrical' | 'plumbing' | 'finishing' | 'prep';
type TaskStatus = 'not_started' | 'in_progress' | 'completed';

interface TimelineStep {
  id: string;
  stepNumber: number;
  title: string;
  description: string;
  zone: ZoneType;
  durationDays: number;
  startDay: number;
  endDay: number;
  dependencies: string[]; // IDs of prerequisite steps
  parallelWith: string[]; // IDs of steps that can run simultaneously
  criticalPath: boolean;
  tools: string[];
  workers: number;
  status?: TaskStatus;
}

interface OptimizedTimeline {
  steps: TimelineStep[];
  totalDurationDays: number;
  totalDurationWeeks: number;
  criticalPathSteps: string[];
  parallelizationSavings: number; // Days saved vs sequential
  milestones: {
    day: number;
    title: string;
    description: string;
  }[];
}

interface StepTimelineGanttProps {
  timeline: OptimizedTimeline;
}

const StepTimelineGantt: React.FC<StepTimelineGanttProps> = ({ timeline }) => {
  const [hoveredStep, setHoveredStep] = useState<string | null>(null);
  const [selectedStep, setSelectedStep] = useState<string | null>(null);

  const getZoneColor = (zone: ZoneType): string => {
    switch (zone) {
      case 'floor': return 'bg-amber-100 border-amber-400';
      case 'walls': return 'bg-blue-100 border-blue-400';
      case 'ceiling': return 'bg-purple-100 border-purple-400';
      case 'electrical': return 'bg-yellow-100 border-yellow-400';
      case 'plumbing': return 'bg-cyan-100 border-cyan-400';
      case 'finishing': return 'bg-green-100 border-green-400';
      case 'prep': return 'bg-gray-100 border-gray-400';
      default: return 'bg-gray-100 border-gray-400';
    }
  };

  const getZoneTextColor = (zone: ZoneType): string => {
    switch (zone) {
      case 'floor': return 'text-amber-800';
      case 'walls': return 'text-blue-800';
      case 'ceiling': return 'text-purple-800';
      case 'electrical': return 'text-yellow-800';
      case 'plumbing': return 'text-cyan-800';
      case 'finishing': return 'text-green-800';
      case 'prep': return 'text-gray-800';
      default: return 'text-gray-800';
    }
  };

  const getZoneBadgeColor = (zone: ZoneType): string => {
    switch (zone) {
      case 'floor': return 'bg-amber-600 text-white';
      case 'walls': return 'bg-blue-600 text-white';
      case 'ceiling': return 'bg-purple-600 text-white';
      case 'electrical': return 'bg-yellow-600 text-white';
      case 'plumbing': return 'bg-cyan-600 text-white';
      case 'finishing': return 'bg-green-600 text-white';
      case 'prep': return 'bg-gray-600 text-white';
      default: return 'bg-gray-600 text-white';
    }
  };

  const getStatusIcon = (status: TaskStatus = 'not_started') => {
    switch (status) {
      case 'completed': return <CheckCircle2 className="w-4 h-4 text-green-600" />;
      case 'in_progress': return <Clock className="w-4 h-4 text-blue-600 animate-pulse" />;
      case 'not_started': return <Circle className="w-4 h-4 text-gray-400" />;
      default: return <Circle className="w-4 h-4 text-gray-400" />;
    }
  };

  // Calculate chart dimensions
  const dayWidth = 40; // pixels per day
  const rowHeight = 50;
  const chartWidth = timeline.totalDurationDays * dayWidth + 100;
  const leftColumnWidth = 300;

  // Group steps by parallel execution
  const getRowForStep = (step: TimelineStep): number => {
    // Simple row assignment - could be more sophisticated
    return step.stepNumber - 1;
  };

  const selectedStepData = selectedStep
    ? timeline.steps.find(s => s.id === selectedStep)
    : null;

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="bg-gradient-to-r from-blue-50 to-indigo-50 rounded-lg p-6 border border-blue-200">
        <div className="flex items-center justify-between">
          <div>
            <h2 className="text-2xl font-bold text-gray-900 mb-2">
              Optimized Timeline
            </h2>
            <p className="text-gray-600">
              Intelligent step sequencing with dependency management
            </p>
          </div>

          <div className="text-right">
            <div className="text-4xl font-bold text-blue-700">
              {timeline.totalDurationDays}
            </div>
            <p className="text-sm text-gray-600">
              days ({timeline.totalDurationWeeks} weeks)
            </p>
            {timeline.parallelizationSavings > 0 && (
              <p className="text-xs text-green-600 font-medium mt-1">
                ⚡ {timeline.parallelizationSavings} days saved
              </p>
            )}
          </div>
        </div>

        {/* Legend */}
        <div className="mt-6 flex flex-wrap gap-3">
          <div className="flex items-center space-x-2">
            <div className="w-4 h-4 bg-amber-100 border-2 border-amber-400 rounded"></div>
            <span className="text-sm text-gray-700">Floor</span>
          </div>
          <div className="flex items-center space-x-2">
            <div className="w-4 h-4 bg-blue-100 border-2 border-blue-400 rounded"></div>
            <span className="text-sm text-gray-700">Walls</span>
          </div>
          <div className="flex items-center space-x-2">
            <div className="w-4 h-4 bg-purple-100 border-2 border-purple-400 rounded"></div>
            <span className="text-sm text-gray-700">Ceiling</span>
          </div>
          <div className="flex items-center space-x-2">
            <div className="w-4 h-4 bg-yellow-100 border-2 border-yellow-400 rounded"></div>
            <span className="text-sm text-gray-700">Electrical</span>
          </div>
          <div className="flex items-center space-x-2">
            <div className="w-4 h-4 bg-cyan-100 border-2 border-cyan-400 rounded"></div>
            <span className="text-sm text-gray-700">Plumbing</span>
          </div>
          <div className="flex items-center space-x-2">
            <div className="w-4 h-4 bg-green-100 border-2 border-green-400 rounded"></div>
            <span className="text-sm text-gray-700">Finishing</span>
          </div>
          <div className="flex items-center space-x-2">
            <div className="w-4 h-4 border-4 border-red-500 rounded"></div>
            <span className="text-sm text-gray-700">Critical Path</span>
          </div>
        </div>
      </div>

      {/* Gantt Chart */}
      <div className="bg-white rounded-lg border border-gray-200 overflow-hidden">
        <div className="overflow-x-auto">
          <div className="min-w-full">
            {/* Timeline Header */}
            <div className="flex border-b border-gray-200 bg-gray-50 sticky top-0 z-10">
              <div className="flex-shrink-0 p-4 font-semibold text-gray-900 border-r border-gray-200" style={{ width: `${leftColumnWidth}px` }}>
                Task
              </div>
              <div className="flex-1 flex items-center" style={{ minWidth: `${chartWidth}px` }}>
                {Array.from({ length: timeline.totalDurationDays }).map((_, dayIndex) => (
                  <div
                    key={dayIndex}
                    className="text-center border-r border-gray-200 text-xs text-gray-600 py-2"
                    style={{ width: `${dayWidth}px` }}
                  >
                    Day {dayIndex + 1}
                    {dayIndex % 7 === 6 && (
                      <div className="text-blue-600 font-medium">W{Math.floor(dayIndex / 7) + 1}</div>
                    )}
                  </div>
                ))}
              </div>
            </div>

            {/* Task Rows */}
            <div className="relative">
              {timeline.steps.map((step, idx) => {
                const isHovered = hoveredStep === step.id;
                const isSelected = selectedStep === step.id;
                const isDependency = selectedStepData?.dependencies.includes(step.id);
                const isDependent = timeline.steps.some(s => s.id === selectedStep && s.dependencies.includes(step.id));

                return (
                  <div
                    key={step.id}
                    className={`flex border-b border-gray-200 transition-colors ${isHovered || isSelected ? 'bg-blue-50' : idx % 2 === 0 ? 'bg-white' : 'bg-gray-50'
                      }`}
                    onMouseEnter={() => setHoveredStep(step.id)}
                    onMouseLeave={() => setHoveredStep(null)}
                    onClick={() => setSelectedStep(isSelected ? null : step.id)}
                    style={{ height: `${rowHeight}px` }}
                  >
                    {/* Left Column - Task Info */}
                    <div
                      className="flex-shrink-0 p-3 border-r border-gray-200 cursor-pointer"
                      style={{ width: `${leftColumnWidth}px` }}
                    >
                      <div className="flex items-start space-x-2">
                        <div className="flex-shrink-0 mt-0.5">
                          {getStatusIcon(step.status)}
                        </div>
                        <div className="flex-1 min-w-0">
                          <div className="flex items-center space-x-2 mb-1">
                            <span className="text-xs font-medium text-gray-500">
                              #{step.stepNumber}
                            </span>
                            <span className={`px-2 py-0.5 rounded text-xs font-medium ${getZoneBadgeColor(step.zone)}`}>
                              {step.zone}
                            </span>
                          </div>
                          <p className="text-sm font-medium text-gray-900 truncate">
                            {step.title}
                          </p>
                          <p className="text-xs text-gray-600 truncate">
                            {step.durationDays}d • {step.workers} worker{step.workers > 1 ? 's' : ''}
                          </p>
                        </div>
                      </div>
                    </div>

                    {/* Right Column - Timeline Bar */}
                    <div className="flex-1 relative" style={{ minWidth: `${chartWidth}px` }}>
                      {/* Day Grid Background */}
                      <div className="absolute inset-0 flex">
                        {Array.from({ length: timeline.totalDurationDays }).map((_, dayIndex) => (
                          <div
                            key={dayIndex}
                            className="border-r border-gray-100"
                            style={{ width: `${dayWidth}px` }}
                          />
                        ))}
                      </div>

                      {/* Task Bar */}
                      <div
                        className={`absolute top-1/2 transform -translate-y-1/2 rounded border-2 transition-all ${step.criticalPath ? 'border-red-500' : ''
                          } ${getZoneColor(step.zone)} ${isSelected ? 'ring-2 ring-blue-500' : ''
                          }`}
                        style={{
                          left: `${step.startDay * dayWidth + 4}px`,
                          width: `${step.durationDays * dayWidth - 8}px`,
                          height: '32px'
                        }}
                      >
                        <div className="flex items-center justify-between h-full px-2">
                          <span className={`text-xs font-medium truncate ${getZoneTextColor(step.zone)}`}>
                            {step.title}
                          </span>
                          {step.parallelWith.length > 0 && (
                            <Layers className={`w-3 h-3 ${getZoneTextColor(step.zone)}`} />
                          )}
                        </div>
                      </div>

                      {/* Dependency Arrows (simplified - would need SVG for proper arrows) */}
                      {isSelected && step.dependencies.length > 0 && (
                        <div className="absolute inset-0 pointer-events-none">
                          {step.dependencies.map(depId => {
                            const depStep = timeline.steps.find(s => s.id === depId);
                            if (!depStep) return null;

                            return (
                              <div
                                key={depId}
                                className="absolute h-0.5 bg-red-400"
                                style={{
                                  left: `${depStep.endDay * dayWidth}px`,
                                  width: `${(step.startDay - depStep.endDay) * dayWidth}px`,
                                  top: '50%'
                                }}
                              >
                                <ArrowRight className="w-4 h-4 text-red-600 absolute right-0 -top-2" />
                              </div>
                            );
                          })}
                        </div>
                      )}
                    </div>
                  </div>
                );
              })}

              {/* Milestones */}
              {timeline.milestones.map((milestone, idx) => (
                <div
                  key={idx}
                  className="absolute pointer-events-none"
                  style={{
                    left: `${leftColumnWidth + milestone.day * dayWidth}px`,
                    top: 0,
                    bottom: 0
                  }}
                >
                  <div className="relative h-full">
                    <div className="absolute left-0 top-0 bottom-0 w-0.5 bg-green-500"></div>
                    <div className="absolute left-2 top-2 bg-green-500 text-white text-xs px-2 py-1 rounded whitespace-nowrap">
                      🎯 {milestone.title}
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>

      {/* Selected Step Details */}
      {selectedStepData && (
        <div className="bg-blue-50 rounded-lg border border-blue-200 p-6">
          <div className="flex items-start justify-between mb-4">
            <div>
              <div className="flex items-center space-x-2 mb-2">
                <span className={`px-3 py-1 rounded font-medium ${getZoneBadgeColor(selectedStepData.zone)}`}>
                  {selectedStepData.zone}
                </span>
                {selectedStepData.criticalPath && (
                  <span className="px-3 py-1 rounded bg-red-600 text-white font-medium text-sm">
                    CRITICAL PATH
                  </span>
                )}
              </div>
              <h3 className="text-xl font-bold text-gray-900">
                Step {selectedStepData.stepNumber}: {selectedStepData.title}
              </h3>
              <p className="text-gray-700 mt-2">{selectedStepData.description}</p>
            </div>
            <button
              onClick={() => setSelectedStep(null)}
              className="text-gray-400 hover:text-gray-600"
            >
              ✕
            </button>
          </div>

          <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-4">
            <div className="bg-white rounded p-3">
              <div className="flex items-center space-x-2 text-gray-600 mb-1">
                <Calendar className="w-4 h-4" />
                <span className="text-xs font-medium">Duration</span>
              </div>
              <p className="text-lg font-bold text-gray-900">
                {selectedStepData.durationDays} days
              </p>
            </div>
            <div className="bg-white rounded p-3">
              <div className="flex items-center space-x-2 text-gray-600 mb-1">
                <Clock className="w-4 h-4" />
                <span className="text-xs font-medium">Timeline</span>
              </div>
              <p className="text-sm font-bold text-gray-900">
                Day {selectedStepData.startDay + 1} - {selectedStepData.endDay}
              </p>
            </div>
            <div className="bg-white rounded p-3">
              <div className="flex items-center space-x-2 text-gray-600 mb-1">
                <MapPin className="w-4 h-4" />
                <span className="text-xs font-medium">Workers</span>
              </div>
              <p className="text-lg font-bold text-gray-900">
                {selectedStepData.workers}
              </p>
            </div>
            <div className="bg-white rounded p-3">
              <div className="flex items-center space-x-2 text-gray-600 mb-1">
                <Layers className="w-4 h-4" />
                <span className="text-xs font-medium">Parallel</span>
              </div>
              <p className="text-lg font-bold text-gray-900">
                {selectedStepData.parallelWith.length > 0 ? 'Yes' : 'No'}
              </p>
            </div>
          </div>

          {selectedStepData.tools.length > 0 && (
            <div className="mb-4">
              <p className="text-sm font-medium text-gray-700 mb-2">Required Tools:</p>
              <div className="flex flex-wrap gap-2">
                {selectedStepData.tools.map((tool, idx) => (
                  <span key={idx} className="px-2 py-1 bg-white border border-gray-300 rounded text-xs text-gray-700">
                    {tool}
                  </span>
                ))}
              </div>
            </div>
          )}

          {selectedStepData.dependencies.length > 0 && (
            <div className="mb-4">
              <p className="text-sm font-medium text-gray-700 mb-2">
                Dependencies ({selectedStepData.dependencies.length}):
              </p>
              <div className="space-y-2">
                {selectedStepData.dependencies.map(depId => {
                  const depStep = timeline.steps.find(s => s.id === depId);
                  if (!depStep) return null;

                  return (
                    <div key={depId} className="flex items-center space-x-2 bg-white rounded p-2 border border-gray-200">
                      <ChevronRight className="w-4 h-4 text-gray-400" />
                      <span className="text-sm text-gray-900">
                        Step {depStep.stepNumber}: {depStep.title}
                      </span>
                    </div>
                  );
                })}
              </div>
            </div>
          )}

          {selectedStepData.parallelWith.length > 0 && (
            <div>
              <p className="text-sm font-medium text-gray-700 mb-2">
                Can run in parallel with:
              </p>
              <div className="space-y-2">
                {selectedStepData.parallelWith.map(parallelId => {
                  const parallelStep = timeline.steps.find(s => s.id === parallelId);
                  if (!parallelStep) return null;

                  return (
                    <div key={parallelId} className="flex items-center space-x-2 bg-white rounded p-2 border border-gray-200">
                      <Layers className="w-4 h-4 text-blue-600" />
                      <span className="text-sm text-gray-900">
                        Step {parallelStep.stepNumber}: {parallelStep.title}
                      </span>
                    </div>
                  );
                })}
              </div>
            </div>
          )}
        </div>
      )}

      {/* Critical Path Summary */}
      <div className="bg-red-50 rounded-lg border border-red-200 p-6">
        <div className="flex items-start space-x-3">
          <AlertCircle className="w-6 h-6 text-red-600 flex-shrink-0 mt-1" />
          <div className="flex-1">
            <h3 className="text-lg font-bold text-gray-900 mb-2">
              Critical Path ({timeline.criticalPathSteps.length} steps)
            </h3>
            <p className="text-sm text-gray-700 mb-3">
              These steps determine the minimum project duration. Any delay in critical path steps will delay the entire project.
            </p>
            <div className="flex flex-wrap gap-2">
              {timeline.criticalPathSteps.map(stepId => {
                const step = timeline.steps.find(s => s.id === stepId);
                if (!step) return null;

                return (
                  <button
                    key={stepId}
                    onClick={() => setSelectedStep(stepId)}
                    className="px-3 py-1 bg-white border-2 border-red-500 rounded text-sm font-medium text-gray-900 hover:bg-red-100 transition-colors"
                  >
                    Step {step.stepNumber}: {step.title}
                  </button>
                );
              })}
            </div>
          </div>
        </div>
      </div>

      {/* Tips */}
      <div className="bg-gray-50 rounded-lg border border-gray-200 p-6">
        <div className="flex items-start space-x-3">
          <Info className="w-5 h-5 text-gray-600 flex-shrink-0 mt-0.5" />
          <div className="flex-1">
            <p className="text-sm text-gray-700">
              <span className="font-semibold">💡 Tip:</span> Click on any task to see detailed information, dependencies, and required tools.
              Critical path tasks (highlighted in red) should be prioritized to avoid project delays.
            </p>
          </div>
        </div>
      </div>
    </div>
  );
};

export default StepTimelineGantt;
