/**
 * AI Explainability Components
 * Show users how AI arrived at conclusions, build trust through transparency
 */

import React, { useState } from 'react';
import { ChevronDown, ChevronUp, Brain, Eye, Lightbulb, AlertTriangle } from 'lucide-react';
import { motion, AnimatePresence } from 'framer-motion';

// ============================================================================
// AI Reasoning Steps
// ============================================================================

export interface ReasoningStep {
  step: number;
  title: string;
  description: string;
  confidence?: number;
  icon?: 'brain' | 'eye' | 'lightbulb' | 'warning';
}

export interface AIReasoningProps {
  steps: ReasoningStep[];
  title?: string;
  defaultExpanded?: boolean;
  className?: string;
}

export const AIReasoning: React.FC<AIReasoningProps> = ({
  steps,
  title = 'How AI analyzed this',
  defaultExpanded = false,
  className = '',
}) => {
  const [isExpanded, setIsExpanded] = useState(defaultExpanded);

  const getIcon = (iconType?: string) => {
    switch (iconType) {
      case 'brain': return <Brain className="w-4 h-4" />;
      case 'eye': return <Eye className="w-4 h-4" />;
      case 'lightbulb': return <Lightbulb className="w-4 h-4" />;
      case 'warning': return <AlertTriangle className="w-4 h-4" />;
      default: return <Brain className="w-4 h-4" />;
    }
  };

  return (
    <div className={`border border-gray-200 dark:border-gray-700 rounded-lg overflow-hidden ${className}`}>
      {/* Header - Always visible */}
      <button
        onClick={() => setIsExpanded(!isExpanded)}
        className="w-full px-4 py-3 bg-gray-50 dark:bg-gray-800 hover:bg-gray-100 dark:hover:bg-gray-750 transition-colors flex items-center justify-between"
      >
        <div className="flex items-center gap-2">
          <Brain className="w-5 h-5 text-purple-600 dark:text-purple-400" />
          <span className="font-medium text-gray-900 dark:text-white">{title}</span>
          <span className="text-xs text-gray-500 dark:text-gray-400">
            ({steps.length} steps)
          </span>
        </div>
        {isExpanded ? (
          <ChevronUp className="w-5 h-5 text-gray-500" />
        ) : (
          <ChevronDown className="w-5 h-5 text-gray-500" />
        )}
      </button>

      {/* Expandable content */}
      <AnimatePresence>
        {isExpanded && (
          <motion.div
            initial={{ height: 0, opacity: 0 }}
            animate={{ height: 'auto', opacity: 1 }}
            exit={{ height: 0, opacity: 0 }}
            transition={{ duration: 0.3 }}
            className="overflow-hidden"
          >
            <div className="p-4 space-y-3 bg-white dark:bg-gray-900">
              {steps.map((step, index) => (
                <motion.div
                  key={step.step}
                  initial={{ opacity: 0, x: -20 }}
                  animate={{ opacity: 1, x: 0 }}
                  transition={{ delay: index * 0.1 }}
                  className="flex gap-3 p-3 bg-gray-50 dark:bg-gray-800 rounded-lg"
                >
                  {/* Step number & icon */}
                  <div className="flex-shrink-0">
                    <div className="w-8 h-8 rounded-full bg-purple-100 dark:bg-purple-900/30 flex items-center justify-center text-purple-700 dark:text-purple-300 font-semibold text-sm">
                      {step.step}
                    </div>
                  </div>

                  {/* Content */}
                  <div className="flex-1 min-w-0">
                    <div className="flex items-center gap-2 mb-1">
                      <div className="text-purple-600 dark:text-purple-400">
                        {getIcon(step.icon)}
                      </div>
                      <h4 className="font-medium text-gray-900 dark:text-white text-sm">
                        {step.title}
                      </h4>
                      {step.confidence !== undefined && (
                        <span className="text-xs text-gray-500 dark:text-gray-400 ml-auto">
                          {Math.round(step.confidence * 100)}% confident
                        </span>
                      )}
                    </div>
                    <p className="text-sm text-gray-600 dark:text-gray-400">
                      {step.description}
                    </p>
                  </div>
                </motion.div>
              ))}
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
};

// ============================================================================
// AI Data Sources Indicator
// ============================================================================

export interface DataSource {
  name: string;
  type: 'image' | 'text' | 'database' | 'api';
  description?: string;
}

export interface AIDataSourcesProps {
  sources: DataSource[];
  className?: string;
}

export const AIDataSources: React.FC<AIDataSourcesProps> = ({
  sources,
  className = '',
}) => {
  return (
    <div className={`text-xs text-gray-600 dark:text-gray-400 ${className}`}>
      <span className="font-medium">Data sources: </span>
      {sources.map((source, index) => (
        <span key={index}>
          {source.name}
          {index < sources.length - 1 && ', '}
        </span>
      ))}
    </div>
  );
};

