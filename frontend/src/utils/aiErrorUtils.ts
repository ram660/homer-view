/**
 * AI Error Utilities
 * Helper functions for parsing and converting errors to AIError format
 */

import type { AIError, AIErrorType } from '../components/ui';

/**
 * Parse HTTP error response to AIError
 */
export const parseHTTPError = async (response: Response): Promise<AIError> => {
  let details = '';
  
  try {
    const data = await response.json();
    details = data.detail || data.message || JSON.stringify(data);
  } catch {
    details = await response.text();
  }

  // Determine error type based on status code
  let type: AIErrorType = 'unknown';
  let message = 'An error occurred';
  let suggestedAction: string | undefined;

  switch (response.status) {
    case 408: // Request Timeout
      type = 'timeout';
      message = 'Request timed out';
      suggestedAction = 'Try again with a simpler request or wait a moment.';
      break;

    case 429: // Too Many Requests
      type = 'rate_limit';
      message = 'Rate limit exceeded';
      suggestedAction = 'Please wait a few minutes before trying again.';
      break;

    case 503: // Service Unavailable
      type = 'model_overload';
      message = 'AI service is currently overloaded';
      suggestedAction = 'Try again in a few moments when demand is lower.';
      break;

    case 400: // Bad Request
      type = 'invalid_input';
      message = 'Invalid input provided';
      suggestedAction = 'Check your input and try again.';
      break;

    case 451: // Unavailable For Legal Reasons (content filter)
      type = 'content_filter';
      message = 'Content was filtered';
      suggestedAction = 'Modify your request to comply with content policies.';
      break;

    case 500:
    case 502:
    case 504:
      type = 'server';
      message = 'Server error occurred';
      suggestedAction = 'Please try again later. If the problem persists, contact support.';
      break;

    default:
      type = 'unknown';
      message = `Error ${response.status}: ${response.statusText}`;
  }

  return {
    type,
    message,
    details,
    retryable: [408, 429, 503, 500, 502, 504].includes(response.status),
    suggestedAction,
  };
};

/**
 * Parse network error to AIError
 */
export const parseNetworkError = (error: Error): AIError => {
  // Check if it's a timeout error
  if (error.name === 'AbortError' || error.message.includes('timeout')) {
    return {
      type: 'timeout',
      message: 'Request timed out',
      details: error.message,
      retryable: true,
      suggestedAction: 'Check your connection and try again.',
    };
  }

  // Check if it's a network error
  if (error.message.includes('fetch') || error.message.includes('network')) {
    return {
      type: 'network',
      message: 'Network connection failed',
      details: error.message,
      retryable: true,
      suggestedAction: 'Check your internet connection and try again.',
    };
  }

  // Generic error
  return {
    type: 'unknown',
    message: error.message || 'An unexpected error occurred',
    details: error.stack,
    retryable: true,
  };
};

/**
 * Convert any error to AIError
 */
export const toAIError = async (error: unknown): Promise<AIError> => {
  // Already an AIError
  if (isAIError(error)) {
    return error;
  }

  // HTTP Response error
  if (error instanceof Response) {
    return parseHTTPError(error);
  }

  // Network/JavaScript error
  if (error instanceof Error) {
    return parseNetworkError(error);
  }

  // String error
  if (typeof error === 'string') {
    return {
      type: 'unknown',
      message: error,
      retryable: false,
    };
  }

  // Unknown error type
  return {
    type: 'unknown',
    message: 'An unexpected error occurred',
    details: JSON.stringify(error),
    retryable: false,
  };
};

/**
 * Type guard for AIError
 */
export const isAIError = (error: unknown): error is AIError => {
  return (
    typeof error === 'object' &&
    error !== null &&
    'type' in error &&
    'message' in error
  );
};

/**
 * Get retry delay based on error type (in milliseconds)
 */
export const getRetryDelay = (errorType: AIErrorType, attempt: number): number => {
  const baseDelays: Record<AIErrorType, number> = {
    timeout: 3000,
    rate_limit: 60000, // 1 minute
    model_overload: 5000,
    network: 2000,
    server: 5000,
    invalid_input: 0, // Don't retry
    content_filter: 0, // Don't retry
    unknown: 3000,
  };

  const baseDelay = baseDelays[errorType];
  
  // Exponential backoff: delay * (2 ^ attempt)
  return baseDelay * Math.pow(2, attempt - 1);
};

