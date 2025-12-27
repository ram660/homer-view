/**
 * ThinkingBubble Component
 * Displays AI reasoning process with expandable details
 * Pattern: ChatGPT-style expandable thinking
 */

import React, { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { ChevronDown, ChevronUp, Sparkles, Clock } from 'lucide-react';
import { tokens } from '../../styles/tokens';
import { expandCollapse, thinkingPulse } from '../../styles/animations';

export interface ThinkingStep {
    id: string;
    step: string;
    reasoning: string;
    confidence?: number;
    timestamp?: string;
    duration?: number;
}

export interface ThinkingBubbleProps {
    steps: ThinkingStep[];
    isActive?: boolean;
    variant?: 'compact' | 'detailed';
    className?: string;
}

export const ThinkingBubble: React.FC<ThinkingBubbleProps> = ({
    steps,
    isActive = false,
    variant = 'compact',
    className = '',
}) => {
    const [isExpanded, setIsExpanded] = useState(false);

    if (steps.length === 0 && !isActive) return null;

    const currentStep = steps[steps.length - 1];
    const completedSteps = steps.slice(0, -1);

    return (
        <motion.div
            variants={thinkingPulse}
            animate={isActive ? 'pulse' : undefined}
            className={`bg-purple-50 dark:bg-purple-900/20 border border-purple-200 dark:border-purple-800 
                  rounded-lg p-4 ${className}`}
        >
            {/* Header */}
            <div className="flex items-center justify-between mb-2">
                <div className="flex items-center gap-2">
                    <Sparkles className="w-4 h-4 text-purple-600" />
                    <span className="text-sm font-medium text-purple-700 dark:text-purple-300">
                        {isActive ? 'Thinking...' : 'Thought Process'}
                    </span>
                </div>

                {steps.length > 0 && (
                    <button
                        onClick={() => setIsExpanded(!isExpanded)}
                        className="flex items-center gap-1 text-xs text-purple-600 hover:text-purple-700 
                       dark:text-purple-400 dark:hover:text-purple-300 transition-colors"
                    >
                        <span>{steps.length} step{steps.length > 1 ? 's' : ''}</span>
                        {isExpanded ? (
                            <ChevronUp className="w-4 h-4" />
                        ) : (
                            <ChevronDown className="w-4 h-4" />
                        )}
                    </button>
                )}
            </div>

            {/* Current/Latest Step (always visible) */}
            {currentStep && (
                <div className="mb-2">
                    <p className="text-sm text-gray-700 dark:text-gray-300">
                        {currentStep.step}
                    </p>
                    {variant === 'detailed' && currentStep.reasoning && (
                        <p className="text-xs text-gray-600 dark:text-gray-400 mt-1">
                            {currentStep.reasoning}
                        </p>
                    )}

                    {/* Metadata */}
                    <div className="flex items-center gap-3 mt-2 text-xs text-gray-500">
                        {currentStep.confidence !== undefined && (
                            <span className="flex items-center gap-1">
                                <span className="font-medium">Confidence:</span>
                                <span className={`font-semibold ${currentStep.confidence >= 0.8 ? 'text-green-600' :
                                        currentStep.confidence >= 0.6 ? 'text-yellow-600' :
                                            'text-orange-600'
                                    }`}>
                                    {(currentStep.confidence * 100).toFixed(0)}%
                                </span>
                            </span>
                        )}
                        {currentStep.duration !== undefined && (
                            <span className="flex items-center gap-1">
                                <Clock className="w-3 h-3" />
                                {currentStep.duration.toFixed(1)}s
                            </span>
                        )}
                    </div>
                </div>
            )}

            {/* Expanded Steps */}
            <AnimatePresence>
                {isExpanded && completedSteps.length > 0 && (
                    <motion.div
                        variants={expandCollapse}
                        initial="collapsed"
                        animate="expanded"
                        exit="collapsed"
                        className="mt-3 pt-3 border-t border-purple-200 dark:border-purple-800"
                    >
                        <div className="space-y-3">
                            {completedSteps.map((step, index) => (
                                <div key={step.id} className="text-sm">
                                    <div className="flex items-start gap-2">
                                        <span className="flex-shrink-0 w-5 h-5 rounded-full bg-purple-200 dark:bg-purple-800 
                                   text-purple-700 dark:text-purple-300 text-xs flex items-center 
                                   justify-center font-medium">
                                            {index + 1}
                                        </span>
                                        <div className="flex-1">
                                            <p className="text-gray-700 dark:text-gray-300 font-medium">
                                                {step.step}
                                            </p>
                                            {variant === 'detailed' && step.reasoning && (
                                                <p className="text-xs text-gray-600 dark:text-gray-400 mt-1">
                                                    {step.reasoning}
                                                </p>
                                            )}
                                            <div className="flex items-center gap-2 mt-1 text-xs text-gray-500">
                                                {step.confidence !== undefined && (
                                                    <span>{(step.confidence * 100).toFixed(0)}% confidence</span>
                                                )}
                                                {step.duration !== undefined && (
                                                    <span>{step.duration.toFixed(1)}s</span>
                                                )}
                                            </div>
                                        </div>
                                    </div>
                                </div>
                            ))}
                        </div>
                    </motion.div>
                )}
            </AnimatePresence>

            {/* Active indicator */}
            {isActive && (
                <div className="flex items-center gap-2 mt-3 pt-3 border-t border-purple-200 dark:border-purple-800">
                    <div className="flex gap-1">
                        {[0, 1, 2].map((i) => (
                            <motion.div
                                key={i}
                                variants={{
                                    typing: {
                                        y: [0, -6, 0],
                                        transition: {
                                            duration: 0.6,
                                            repeat: Infinity,
                                            delay: i * 0.15,
                                            ease: "easeInOut",
                                        },
                                    },
                                }}
                                animate="typing"
                                className="w-1.5 h-1.5 rounded-full bg-purple-500"
                            />
                        ))}
                    </div>
                    <span className="text-xs text-purple-600 dark:text-purple-400">
                        Analyzing...
                    </span>
                </div>
            )}
        </motion.div>
    );
};
