/**
 * AI Progress Indicators
 * Enhanced progress feedback for AI operations with time estimates
 */

import React, { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import { Clock, CheckCircle, Loader2 } from 'lucide-react';

// ============================================================================
// AI Phase Progress
// ============================================================================

export interface AIPhase {
  id: string;
  name: string;
  description?: string;
  estimatedDuration?: number; // in seconds
  status: 'pending' | 'active' | 'complete' | 'error';
}

export interface AIPhaseProgressProps {
  phases: AIPhase[];
  currentPhaseId?: string;
  className?: string;
}

export const AIPhaseProgress: React.FC<AIPhaseProgressProps> = ({
  phases,
  currentPhaseId,
  className = '',
}) => {
  const currentIndex = phases.findIndex(p => p.id === currentPhaseId);

  return (
    <div className={`space-y-3 ${className}`}>
      {phases.map((phase, index) => {
        const isActive = phase.id === currentPhaseId;
        const isComplete = phase.status === 'complete' || index < currentIndex;
        const isError = phase.status === 'error';

        return (
          <motion.div
            key={phase.id}
            initial={{ opacity: 0, x: -20 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ delay: index * 0.1 }}
            className="flex items-start gap-3"
          >
            {/* Status indicator */}
            <div className="flex-shrink-0 mt-0.5">
              {isComplete ? (
                <div className="w-6 h-6 rounded-full bg-green-100 dark:bg-green-900/30 flex items-center justify-center">
                  <CheckCircle className="w-4 h-4 text-green-600 dark:text-green-400" />
                </div>
              ) : isActive ? (
                <div className="w-6 h-6 rounded-full bg-blue-100 dark:bg-blue-900/30 flex items-center justify-center">
                  <motion.div
                    animate={{ rotate: 360 }}
                    transition={{ duration: 1, repeat: Infinity, ease: 'linear' }}
                  >
                    <Loader2 className="w-4 h-4 text-blue-600 dark:text-blue-400" />
                  </motion.div>
                </div>
              ) : isError ? (
                <div className="w-6 h-6 rounded-full bg-red-100 dark:bg-red-900/30 flex items-center justify-center">
                  <span className="text-red-600 dark:text-red-400 text-xs font-bold">!</span>
                </div>
              ) : (
                <div className="w-6 h-6 rounded-full bg-gray-200 dark:bg-gray-700 flex items-center justify-center">
                  <span className="text-gray-400 dark:text-gray-500 text-xs">{index + 1}</span>
                </div>
              )}
            </div>

            {/* Content */}
            <div className="flex-1 min-w-0">
              <div className="flex items-center gap-2">
                <h4 className={`font-medium text-sm ${isActive ? 'text-blue-900 dark:text-blue-100' :
                    isComplete ? 'text-green-900 dark:text-green-100' :
                      isError ? 'text-red-900 dark:text-red-100' :
                        'text-gray-600 dark:text-gray-400'
                  }`}>
                  {phase.name}
                </h4>

                {phase.estimatedDuration && !isComplete && (
                  <span className="text-xs text-gray-500 dark:text-gray-400 flex items-center gap-1">
                    <Clock className="w-3 h-3" />
                    ~{phase.estimatedDuration}s
                  </span>
                )}
              </div>

              {phase.description && (
                <p className="text-xs text-gray-500 dark:text-gray-400 mt-0.5">
                  {phase.description}
                </p>
              )}

              {/* Progress bar for active phase */}
              {isActive && (
                <div className="mt-2 h-1 bg-gray-200 dark:bg-gray-700 rounded-full overflow-hidden">
                  <motion.div
                    className="h-full bg-blue-600 dark:bg-blue-400"
                    initial={{ width: '0%' }}
                    animate={{ width: '100%' }}
                    transition={{
                      duration: phase.estimatedDuration || 5,
                      ease: 'linear',
                    }}
                  />
                </div>
              )}
            </div>
          </motion.div>
        );
      })}
    </div>
  );
};

// ============================================================================
// AI Progress Bar with Time Estimate
// ============================================================================

export interface AIProgressBarProps {
  progress: number; // 0-100
  estimatedTimeRemaining?: number; // in seconds
  label?: string;
  showPercentage?: boolean;
  className?: string;
}

export const AIProgressBar: React.FC<AIProgressBarProps> = ({
  progress,
  estimatedTimeRemaining,
  label,
  showPercentage = true,
  className = '',
}) => {
  const [timeRemaining, setTimeRemaining] = useState(estimatedTimeRemaining);

  useEffect(() => {
    if (!estimatedTimeRemaining) return;

    setTimeRemaining(estimatedTimeRemaining);

    const interval = setInterval(() => {
      setTimeRemaining(prev => {
        if (!prev || prev <= 1) return 0;
        return prev - 1;
      });
    }, 1000);

    return () => clearInterval(interval);
  }, [estimatedTimeRemaining]);

  const formatTime = (seconds: number): string => {
    if (seconds < 60) return `${seconds}s`;
    const mins = Math.floor(seconds / 60);
    const secs = seconds % 60;
    return `${mins}m ${secs}s`;
  };

  return (
    <div className={className}>
      {/* Header */}
      <div className="flex items-center justify-between mb-2">
        <span className="text-sm font-medium text-gray-700 dark:text-gray-300">
          {label || 'Processing...'}
        </span>

        <div className="flex items-center gap-3 text-sm text-gray-600 dark:text-gray-400">
          {showPercentage && (
            <span className="font-semibold">{Math.round(progress)}%</span>
          )}

          {timeRemaining !== undefined && timeRemaining > 0 && (
            <span className="flex items-center gap-1">
              <Clock className="w-3.5 h-3.5" />
              {formatTime(timeRemaining)}
            </span>
          )}
        </div>
      </div>

      {/* Progress bar */}
      <div className="h-2 bg-gray-200 dark:bg-gray-700 rounded-full overflow-hidden">
        <motion.div
          className="h-full bg-gradient-to-r from-blue-500 to-purple-500 rounded-full"
          initial={{ width: 0 }}
          animate={{ width: `${progress}%` }}
          transition={{ duration: 0.3, ease: 'easeOut' }}
        />
      </div>
    </div>
  );
};

// ============================================================================
// AI Streaming Indicator
// ============================================================================

export interface AIStreamingIndicatorProps {
  message?: string;
  speed?: 'slow' | 'medium' | 'fast';
  variant?: 'dots' | 'pulse' | 'wave';
  className?: string;
}

export const AIStreamingIndicator: React.FC<AIStreamingIndicatorProps> = ({
  message = 'AI is generating...',
  speed = 'medium',
  variant = 'dots',
  className = '',
}) => {
  const speedDurations = {
    slow: 2,
    medium: 1.5,
    fast: 1,
  };

  const duration = speedDurations[speed];

  if (variant === 'dots') {
    return (
      <div className={`flex items-center gap-2 ${className}`}>
        <span className="text-sm text-gray-600 dark:text-gray-400">{message}</span>
        <div className="flex gap-1">
          {[0, 1, 2].map((i) => (
            <motion.div
              key={i}
              className="w-1.5 h-1.5 bg-blue-600 dark:bg-blue-400 rounded-full"
              animate={{
                scale: [1, 1.5, 1],
                opacity: [0.5, 1, 0.5],
              }}
              transition={{
                duration,
                repeat: Infinity,
                delay: i * 0.2,
              }}
            />
          ))}
        </div>
      </div>
    );
  }

  if (variant === 'pulse') {
    return (
      <div className={`flex items-center gap-3 ${className}`}>
        <motion.div
          className="w-3 h-3 bg-blue-600 dark:bg-blue-400 rounded-full"
          animate={{
            scale: [1, 1.3, 1],
            opacity: [0.7, 1, 0.7],
          }}
          transition={{
            duration,
            repeat: Infinity,
          }}
        />
        <span className="text-sm text-gray-600 dark:text-gray-400">{message}</span>
      </div>
    );
  }

  // Wave variant
  return (
    <div className={`flex items-center gap-2 ${className}`}>
      <span className="text-sm text-gray-600 dark:text-gray-400">{message}</span>
      <div className="flex gap-0.5">
        {[0, 1, 2, 3, 4].map((i) => (
          <motion.div
            key={i}
            className="w-1 bg-blue-600 dark:bg-blue-400 rounded-full"
            animate={{
              height: ['4px', '16px', '4px'],
            }}
            transition={{
              duration,
              repeat: Infinity,
              delay: i * 0.1,
            }}
          />
        ))}
      </div>
    </div>
  );
};

// ============================================================================
// AI Generation Stats
// ============================================================================

export interface AIGenerationStatsProps {
  tokensGenerated?: number;
  tokensPerSecond?: number;
  timeElapsed?: number; // in seconds
  className?: string;
}

export const AIGenerationStats: React.FC<AIGenerationStatsProps> = ({
  tokensGenerated,
  tokensPerSecond,
  timeElapsed,
  className = '',
}) => {
  const formatTime = (seconds: number): string => {
    if (seconds < 60) return `${seconds}s`;
    const mins = Math.floor(seconds / 60);
    const secs = seconds % 60;
    return `${mins}m ${secs}s`;
  };

  return (
    <div className={`flex items-center gap-4 text-xs text-gray-500 dark:text-gray-400 ${className}`}>
      {tokensGenerated !== undefined && (
        <div className="flex items-center gap-1">
          <span className="font-medium">Tokens:</span>
          <span>{tokensGenerated.toLocaleString()}</span>
        </div>
      )}

      {tokensPerSecond !== undefined && (
        <div className="flex items-center gap-1">
          <span className="font-medium">Speed:</span>
          <span>{tokensPerSecond.toFixed(1)} tok/s</span>
        </div>
      )}

      {timeElapsed !== undefined && (
        <div className="flex items-center gap-1">
          <Clock className="w-3 h-3" />
          <span>{formatTime(timeElapsed)}</span>
        </div>
      )}
    </div>
  );
};

