/**
 * AI-Specific UI Indicators
 * Components for showing AI confidence, generation status, and transparency
 * Following best practices from IBM Design for AI and Google's AI Design Guidelines
 */

import React from 'react';
import { Sparkles, AlertCircle, CheckCircle, Info } from 'lucide-react';
import { motion } from 'framer-motion';

// ============================================================================
// AI Confidence Indicator
// ============================================================================

export interface AIConfidenceProps {
  confidence: number; // 0-1
  label?: string;
  showPercentage?: boolean;
  size?: 'sm' | 'md' | 'lg';
  className?: string;
}

export const AIConfidence: React.FC<AIConfidenceProps> = ({
  confidence,
  label = 'AI Confidence',
  showPercentage = true,
  size = 'md',
  className = '',
}) => {
  const percentage = Math.round(confidence * 100);
  
  // Color based on confidence level
  const getColor = () => {
    if (confidence >= 0.8) return 'text-green-600 bg-green-100 border-green-200';
    if (confidence >= 0.6) return 'text-yellow-600 bg-yellow-100 border-yellow-200';
    return 'text-orange-600 bg-orange-100 border-orange-200';
  };

  const getIcon = () => {
    if (confidence >= 0.8) return <CheckCircle className="w-4 h-4" />;
    if (confidence >= 0.6) return <Info className="w-4 h-4" />;
    return <AlertCircle className="w-4 h-4" />;
  };

  const sizeClasses = {
    sm: 'text-xs px-2 py-1',
    md: 'text-sm px-3 py-1.5',
    lg: 'text-base px-4 py-2',
  };

  return (
    <div className={`inline-flex items-center gap-2 rounded-full border ${getColor()} ${sizeClasses[size]} ${className}`}>
      {getIcon()}
      <span className="font-medium">{label}</span>
      {showPercentage && (
        <span className="font-semibold">{percentage}%</span>
      )}
    </div>
  );
};

// ============================================================================
// AI Generated Badge
// ============================================================================

export interface AIBadgeProps {
  variant?: 'default' | 'subtle' | 'prominent';
  label?: string;
  className?: string;
  showIcon?: boolean;
}

export const AIBadge: React.FC<AIBadgeProps> = ({
  variant = 'default',
  label = 'AI Generated',
  className = '',
  showIcon = true,
}) => {
  const variantClasses = {
    default: 'bg-purple-100 text-purple-700 border-purple-200',
    subtle: 'bg-gray-100 text-gray-600 border-gray-200',
    prominent: 'bg-gradient-to-r from-purple-500 to-blue-500 text-white border-transparent',
  };

  return (
    <div className={`inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full border text-xs font-medium ${variantClasses[variant]} ${className}`}>
      {showIcon && <Sparkles className="w-3 h-3" />}
      <span>{label}</span>
    </div>
  );
};

// ============================================================================
// AI Thinking Indicator (Animated)
// ============================================================================

export interface AIThinkingProps {
  message?: string;
  phase?: string;
  className?: string;
}

export const AIThinking: React.FC<AIThinkingProps> = ({
  message = 'AI is thinking...',
  phase,
  className = '',
}) => {
  return (
    <motion.div
      initial={{ opacity: 0, y: 10 }}
      animate={{ opacity: 1, y: 0 }}
      exit={{ opacity: 0, y: -10 }}
      className={`flex items-center gap-3 px-4 py-3 bg-blue-50 dark:bg-blue-900/20 border border-blue-200 dark:border-blue-800 rounded-lg ${className}`}
    >
      {/* Animated sparkles icon */}
      <motion.div
        animate={{
          rotate: [0, 360],
          scale: [1, 1.1, 1],
        }}
        transition={{
          duration: 2,
          repeat: Infinity,
          ease: 'easeInOut',
        }}
      >
        <Sparkles className="w-5 h-5 text-blue-600 dark:text-blue-400" />
      </motion.div>

      <div className="flex-1">
        <p className="text-sm font-medium text-blue-900 dark:text-blue-100">
          {message}
        </p>
        {phase && (
          <p className="text-xs text-blue-600 dark:text-blue-400 mt-0.5">
            {phase}
          </p>
        )}
      </div>

      {/* Animated dots */}
      <div className="flex gap-1">
        {[0, 1, 2].map((i) => (
          <motion.div
            key={i}
            className="w-2 h-2 bg-blue-600 dark:bg-blue-400 rounded-full"
            animate={{
              scale: [1, 1.5, 1],
              opacity: [0.5, 1, 0.5],
            }}
            transition={{
              duration: 1.5,
              repeat: Infinity,
              delay: i * 0.2,
            }}
          />
        ))}
      </div>
    </motion.div>
  );
};

