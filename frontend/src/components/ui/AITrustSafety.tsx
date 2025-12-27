/**
 * AI Trust & Safety Components
 * Build user trust with citations, warnings, and verification indicators
 */

import React, { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { ExternalLink, AlertTriangle, Shield, CheckCircle, Info, ChevronDown, ChevronUp } from 'lucide-react';

// ============================================================================
// AI Source Citation
// ============================================================================

export interface Source {
  id: string;
  title: string;
  url?: string;
  type: 'image' | 'document' | 'database' | 'api' | 'web' | 'user_input';
  reliability?: 'high' | 'medium' | 'low';
}

export interface AISourceCitationProps {
  sources: Source[];
  inline?: boolean;
  showReliability?: boolean;
  className?: string;
}

export const AISourceCitation: React.FC<AISourceCitationProps> = ({
  sources,
  inline = false,
  showReliability = true,
  className = '',
}) => {
  const [isExpanded, setIsExpanded] = useState(false);

  const getReliabilityColor = (reliability?: string) => {
    switch (reliability) {
      case 'high':
        return 'text-green-600 dark:text-green-400';
      case 'medium':
        return 'text-yellow-600 dark:text-yellow-400';
      case 'low':
        return 'text-orange-600 dark:text-orange-400';
      default:
        return 'text-gray-600 dark:text-gray-400';
    }
  };

  const getTypeIcon = (type: Source['type']) => {
    const iconClass = 'w-3.5 h-3.5';
    switch (type) {
      case 'web':
        return <ExternalLink className={iconClass} />;
      case 'database':
      case 'api':
        return <Shield className={iconClass} />;
      default:
        return <Info className={iconClass} />;
    }
  };

  if (inline) {
    return (
      <span className={`inline-flex items-center gap-1 text-xs text-blue-600 dark:text-blue-400 ${className}`}>
        <sup className="cursor-pointer hover:underline" onClick={() => setIsExpanded(!isExpanded)}>
          [{sources.map((_, i) => i + 1).join(', ')}]
        </sup>
      </span>
    );
  }

  return (
    <div className={`border border-gray-200 dark:border-gray-700 rounded-lg ${className}`}>
      {/* Header */}
      <button
        onClick={() => setIsExpanded(!isExpanded)}
        className="w-full flex items-center justify-between p-3 text-left hover:bg-gray-50 dark:hover:bg-gray-800 transition-colors"
      >
        <div className="flex items-center gap-2">
          <Shield className="w-4 h-4 text-gray-600 dark:text-gray-400" />
          <span className="text-sm font-medium text-gray-900 dark:text-white">
            Sources ({sources.length})
          </span>
        </div>
        {isExpanded ? (
          <ChevronUp className="w-4 h-4 text-gray-400" />
        ) : (
          <ChevronDown className="w-4 h-4 text-gray-400" />
        )}
      </button>

      {/* Expanded Content */}
      <AnimatePresence>
        {isExpanded && (
          <motion.div
            initial={{ height: 0, opacity: 0 }}
            animate={{ height: 'auto', opacity: 1 }}
            exit={{ height: 0, opacity: 0 }}
            className="border-t border-gray-200 dark:border-gray-700"
          >
            <div className="p-3 space-y-2">
              {sources.map((source, index) => (
                <div
                  key={source.id}
                  className="flex items-start gap-2 text-sm p-2 rounded hover:bg-gray-50 dark:hover:bg-gray-800"
                >
                  <span className="text-gray-400 font-mono text-xs mt-0.5">[{index + 1}]</span>

                  <div className="flex-1 min-w-0">
                    <div className="flex items-center gap-2">
                      {getTypeIcon(source.type)}
                      {source.url ? (
                        <a
                          href={source.url}
                          target="_blank"
                          rel="noopener noreferrer"
                          className="text-blue-600 dark:text-blue-400 hover:underline truncate"
                        >
                          {source.title}
                        </a>
                      ) : (
                        <span className="text-gray-900 dark:text-white truncate">{source.title}</span>
                      )}
                    </div>

                    {showReliability && source.reliability && (
                      <div className={`text-xs mt-1 ${getReliabilityColor(source.reliability)}`}>
                        Reliability: {source.reliability}
                      </div>
                    )}
                  </div>
                </div>
              ))}
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
};

// ============================================================================
// AI Safety Warning
// ============================================================================

export type SafetyLevel = 'info' | 'warning' | 'critical';

export interface AISafetyWarningProps {
  level: SafetyLevel;
  title: string;
  message: string;
  details?: string;
  showIcon?: boolean;
  dismissible?: boolean;
  onDismiss?: () => void;
  className?: string;
}

export const AISafetyWarning: React.FC<AISafetyWarningProps> = ({
  level,
  title,
  message,
  details,
  showIcon = true,
  dismissible = false,
  onDismiss,
  className = '',
}) => {
  const [isDismissed, setIsDismissed] = useState(false);

  const getStyles = () => {
    switch (level) {
      case 'critical':
        return {
          bg: 'bg-red-50 dark:bg-red-900/20',
          border: 'border-red-200 dark:border-red-800',
          text: 'text-red-900 dark:text-red-100',
          icon: 'text-red-600 dark:text-red-400',
        };
      case 'warning':
        return {
          bg: 'bg-yellow-50 dark:bg-yellow-900/20',
          border: 'border-yellow-200 dark:border-yellow-800',
          text: 'text-yellow-900 dark:text-yellow-100',
          icon: 'text-yellow-600 dark:text-yellow-400',
        };
      case 'info':
      default:
        return {
          bg: 'bg-blue-50 dark:bg-blue-900/20',
          border: 'border-blue-200 dark:border-blue-800',
          text: 'text-blue-900 dark:text-blue-100',
          icon: 'text-blue-600 dark:text-blue-400',
        };
    }
  };

  const handleDismiss = () => {
    setIsDismissed(true);
    onDismiss?.();
  };

  if (isDismissed) return null;

  const styles = getStyles();

  return (
    <motion.div
      initial={{ opacity: 0, y: -10 }}
      animate={{ opacity: 1, y: 0 }}
      className={`${styles.bg} ${styles.border} border rounded-lg p-4 ${className}`}
    >
      <div className="flex items-start gap-3">
        {showIcon && (
          <div className={styles.icon}>
            {level === 'critical' || level === 'warning' ? (
              <AlertTriangle className="w-5 h-5" />
            ) : (
              <Info className="w-5 h-5" />
            )}
          </div>
        )}

        <div className="flex-1 min-w-0">
          <h4 className={`font-semibold text-sm mb-1 ${styles.text}`}>{title}</h4>
          <p className={`text-sm ${styles.text}`}>{message}</p>

          {details && (
            <p className={`text-xs mt-2 ${styles.text} opacity-80`}>{details}</p>
          )}
        </div>

        {dismissible && (
          <button
            onClick={handleDismiss}
            className={`${styles.text} hover:opacity-70 transition-opacity`}
            aria-label="Dismiss"
          >
            ✕
          </button>
        )}
      </div>
    </motion.div>
  );
};

// ============================================================================
// AI Verification Badge
// ============================================================================

export type VerificationStatus = 'verified' | 'unverified' | 'disputed' | 'pending';

export interface AIVerificationBadgeProps {
  status: VerificationStatus;
  label?: string;
  tooltip?: string;
  size?: 'sm' | 'md' | 'lg';
  className?: string;
}

export const AIVerificationBadge: React.FC<AIVerificationBadgeProps> = ({
  status,
  label,
  tooltip,
  size = 'md',
  className = '',
}) => {
  const getStyles = () => {
    switch (status) {
      case 'verified':
        return {
          bg: 'bg-green-100 dark:bg-green-900/30',
          text: 'text-green-700 dark:text-green-300',
          border: 'border-green-200 dark:border-green-800',
          icon: <CheckCircle className="w-3.5 h-3.5" />,
          defaultLabel: 'Verified',
        };
      case 'disputed':
        return {
          bg: 'bg-red-100 dark:bg-red-900/30',
          text: 'text-red-700 dark:text-red-300',
          border: 'border-red-200 dark:border-red-800',
          icon: <AlertTriangle className="w-3.5 h-3.5" />,
          defaultLabel: 'Disputed',
        };
      case 'pending':
        return {
          bg: 'bg-yellow-100 dark:bg-yellow-900/30',
          text: 'text-yellow-700 dark:text-yellow-300',
          border: 'border-yellow-200 dark:border-yellow-800',
          icon: <Info className="w-3.5 h-3.5" />,
          defaultLabel: 'Pending',
        };
      case 'unverified':
      default:
        return {
          bg: 'bg-gray-100 dark:bg-gray-800',
          text: 'text-gray-700 dark:text-gray-300',
          border: 'border-gray-200 dark:border-gray-700',
          icon: <Info className="w-3.5 h-3.5" />,
          defaultLabel: 'Unverified',
        };
    }
  };

  const styles = getStyles();
  const sizeClasses = {
    sm: 'text-xs px-2 py-0.5',
    md: 'text-sm px-2.5 py-1',
    lg: 'text-base px-3 py-1.5',
  };

  return (
    <span
      className={`inline-flex items-center gap-1.5 ${styles.bg} ${styles.text} ${styles.border} border rounded-full ${sizeClasses[size]} font-medium ${className}`}
      title={tooltip}
    >
      {styles.icon}
      {label || styles.defaultLabel}
    </span>
  );
};

