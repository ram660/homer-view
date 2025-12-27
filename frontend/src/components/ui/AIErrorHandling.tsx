/**
 * AI Error Handling Components
 * Graceful degradation and recovery for AI failures
 * Following best practices for AI-specific error states
 */

import React, { useState } from 'react';
import { AlertTriangle, RefreshCw, Clock, Wifi, Server, Zap, ChevronDown, ChevronUp } from 'lucide-react';
import { motion, AnimatePresence } from 'framer-motion';
import { Button } from './Button';

// ============================================================================
// AI Error Types
// ============================================================================

export type AIErrorType =
  | 'timeout'           // Request took too long
  | 'rate_limit'        // Too many requests
  | 'model_overload'    // AI model is overloaded
  | 'invalid_input'     // User input was invalid
  | 'content_filter'    // Content was filtered/blocked
  | 'network'           // Network connectivity issue
  | 'server'            // Server error
  | 'unknown';          // Unknown error

export interface AIError {
  type: AIErrorType;
  message: string;
  details?: string;
  retryable?: boolean;
  suggestedAction?: string;
}

// ============================================================================
// AI Error Alert
// ============================================================================

export interface AIErrorAlertProps {
  error: AIError;
  onRetry?: () => void;
  onDismiss?: () => void;
  showDetails?: boolean;
  className?: string;
}

export const AIErrorAlert: React.FC<AIErrorAlertProps> = ({
  error,
  onRetry,
  onDismiss,
  showDetails = false,
  className = '',
}) => {
  const [isExpanded, setIsExpanded] = useState(false);

  const getErrorIcon = () => {
    switch (error.type) {
      case 'timeout': return <Clock className="w-5 h-5" />;
      case 'rate_limit': return <Zap className="w-5 h-5" />;
      case 'model_overload': return <Server className="w-5 h-5" />;
      case 'network': return <Wifi className="w-5 h-5" />;
      default: return <AlertTriangle className="w-5 h-5" />;
    }
  };

  const getErrorColor = () => {
    switch (error.type) {
      case 'timeout':
      case 'rate_limit':
      case 'model_overload':
        return 'bg-yellow-50 border-yellow-200 text-yellow-800 dark:bg-yellow-900/20 dark:border-yellow-800 dark:text-yellow-200';
      case 'content_filter':
      case 'invalid_input':
        return 'bg-orange-50 border-orange-200 text-orange-800 dark:bg-orange-900/20 dark:border-orange-800 dark:text-orange-200';
      default:
        return 'bg-red-50 border-red-200 text-red-800 dark:bg-red-900/20 dark:border-red-800 dark:text-red-200';
    }
  };

  const getUserFriendlyMessage = () => {
    switch (error.type) {
      case 'timeout':
        return 'The AI is taking longer than expected. This might be due to high demand.';
      case 'rate_limit':
        return 'You\'ve made too many requests. Please wait a moment before trying again.';
      case 'model_overload':
        return 'Our AI service is experiencing high demand. Please try again in a few moments.';
      case 'invalid_input':
        return 'The input provided couldn\'t be processed. Please check your input and try again.';
      case 'content_filter':
        return 'The content was filtered for safety reasons. Please modify your request.';
      case 'network':
        return 'Network connection issue. Please check your internet connection.';
      case 'server':
        return 'Our servers are experiencing issues. We\'re working to fix this.';
      default:
        return error.message || 'An unexpected error occurred with the AI service.';
    }
  };

  return (
    <motion.div
      initial={{ opacity: 0, y: -10 }}
      animate={{ opacity: 1, y: 0 }}
      exit={{ opacity: 0, y: -10 }}
      className={`border rounded-lg p-4 ${getErrorColor()} ${className}`}
    >
      <div className="flex items-start gap-3">
        {/* Icon */}
        <div className="flex-shrink-0 mt-0.5">
          {getErrorIcon()}
        </div>

        {/* Content */}
        <div className="flex-1 min-w-0">
          <h3 className="font-semibold mb-1">
            {error.type === 'timeout' && 'Request Timeout'}
            {error.type === 'rate_limit' && 'Rate Limit Reached'}
            {error.type === 'model_overload' && 'Service Busy'}
            {error.type === 'invalid_input' && 'Invalid Input'}
            {error.type === 'content_filter' && 'Content Filtered'}
            {error.type === 'network' && 'Connection Issue'}
            {error.type === 'server' && 'Server Error'}
            {error.type === 'unknown' && 'Error Occurred'}
          </h3>

          <p className="text-sm mb-3">
            {getUserFriendlyMessage()}
          </p>

          {error.suggestedAction && (
            <p className="text-sm font-medium mb-3">
              💡 {error.suggestedAction}
            </p>
          )}

          {/* Details (expandable) */}
          {showDetails && error.details && (
            <div className="mt-2">
              <button
                onClick={() => setIsExpanded(!isExpanded)}
                className="flex items-center gap-1 text-xs font-medium hover:underline"
              >
                {isExpanded ? <ChevronUp className="w-3 h-3" /> : <ChevronDown className="w-3 h-3" />}
                Technical Details
              </button>

              <AnimatePresence>
                {isExpanded && (
                  <motion.div
                    initial={{ height: 0, opacity: 0 }}
                    animate={{ height: 'auto', opacity: 1 }}
                    exit={{ height: 0, opacity: 0 }}
                    className="mt-2 text-xs font-mono bg-black/5 dark:bg-white/5 p-2 rounded overflow-auto"
                  >
                    {error.details}
                  </motion.div>
                )}
              </AnimatePresence>
            </div>
          )}

          {/* Actions */}
          <div className="flex gap-2 mt-3">
            {error.retryable !== false && onRetry && (
              <Button
                onClick={onRetry}
                size="sm"
                variant="primary"
                className="flex items-center gap-1.5"
              >
                <RefreshCw className="w-3.5 h-3.5" />
                Try Again
              </Button>
            )}

            {onDismiss && (
              <Button
                onClick={onDismiss}
                size="sm"
                variant="secondary"
              >
                Dismiss
              </Button>
            )}
          </div>
        </div>
      </div>
    </motion.div>
  );
};

// ============================================================================
// AI Retry Handler (Hook)
// ============================================================================

export interface RetryConfig {
  maxAttempts?: number;
  delayMs?: number;
  backoffMultiplier?: number;
  onRetry?: (attempt: number) => void;
}

export interface RetryState {
  attempt: number;
  isRetrying: boolean;
  canRetry: boolean;
  nextRetryIn?: number;
}

export const useAIRetry = (config: RetryConfig = {}) => {
  const {
    maxAttempts = 3,
    delayMs = 2000,
    backoffMultiplier = 2,
    onRetry,
  } = config;

  const [retryState, setRetryState] = useState<RetryState>({
    attempt: 0,
    isRetrying: false,
    canRetry: true,
    nextRetryIn: undefined,
  });

  const executeWithRetry = async <T,>(
    fn: () => Promise<T>,
    onError?: (error: AIError) => void
  ): Promise<T | null> => {
    let lastError: AIError | null = null;

    for (let attempt = 1; attempt <= maxAttempts; attempt++) {
      try {
        setRetryState({
          attempt,
          isRetrying: attempt > 1,
          canRetry: attempt < maxAttempts,
          nextRetryIn: undefined,
        });

        if (attempt > 1) {
          onRetry?.(attempt);
        }

        const result = await fn();

        // Success - reset state
        setRetryState({
          attempt: 0,
          isRetrying: false,
          canRetry: true,
          nextRetryIn: undefined,
        });

        return result;

      } catch (error) {
        lastError = error as AIError;

        // If this was the last attempt, don't retry
        if (attempt === maxAttempts) {
          setRetryState({
            attempt,
            isRetrying: false,
            canRetry: false,
            nextRetryIn: undefined,
          });
          onError?.(lastError);
          break;
        }

        // Calculate delay with exponential backoff
        const delay = delayMs * Math.pow(backoffMultiplier, attempt - 1);

        setRetryState({
          attempt,
          isRetrying: false,
          canRetry: true,
          nextRetryIn: delay,
        });

        // Wait before next retry
        await new Promise(resolve => setTimeout(resolve, delay));
      }
    }

    return null;
  };

  const reset = () => {
    setRetryState({
      attempt: 0,
      isRetrying: false,
      canRetry: true,
      nextRetryIn: undefined,
    });
  };

  return {
    retryState,
    executeWithRetry,
    reset,
  };
};

// ============================================================================
// AI Timeout Wrapper
// ============================================================================

export interface AITimeoutProps {
  timeoutMs?: number;
  onTimeout?: () => void;
  children: React.ReactNode;
  fallback?: React.ReactNode;
}

export const AITimeout: React.FC<AITimeoutProps> = ({
  timeoutMs = 30000, // 30 seconds default
  onTimeout,
  children,
  fallback,
}) => {
  const [hasTimedOut, setHasTimedOut] = useState(false);

  React.useEffect(() => {
    const timer = setTimeout(() => {
      setHasTimedOut(true);
      onTimeout?.();
    }, timeoutMs);

    return () => clearTimeout(timer);
  }, [timeoutMs, onTimeout]);

  if (hasTimedOut && fallback) {
    return <>{fallback}</>;
  }

  return <>{children}</>;
};

// ============================================================================
// AI Fallback Content
// ============================================================================

export interface AIFallbackProps {
  title?: string;
  message?: string;
  action?: {
    label: string;
    onClick: () => void;
  };
  className?: string;
}

export const AIFallback: React.FC<AIFallbackProps> = ({
  title = 'AI Service Unavailable',
  message = 'We\'re having trouble connecting to our AI service. You can still use basic features.',
  action,
  className = '',
}) => {
  return (
    <div className={`bg-gray-50 dark:bg-gray-800 border border-gray-200 dark:border-gray-700 rounded-lg p-6 text-center ${className}`}>
      <div className="w-12 h-12 bg-gray-200 dark:bg-gray-700 rounded-full flex items-center justify-center mx-auto mb-3">
        <Server className="w-6 h-6 text-gray-500 dark:text-gray-400" />
      </div>

      <h3 className="font-semibold text-gray-900 dark:text-white mb-2">
        {title}
      </h3>

      <p className="text-sm text-gray-600 dark:text-gray-400 mb-4">
        {message}
      </p>

      {action && (
        <Button onClick={action.onClick} variant="secondary" size="sm">
          {action.label}
        </Button>
      )}
    </div>
  );
};

