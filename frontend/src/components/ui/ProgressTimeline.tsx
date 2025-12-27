/**
 * ProgressTimeline Component
 * Horizontal stepper showing workflow progress
 * Pattern: Multi-step process visualization
 */

import React from 'react';
import { motion } from 'framer-motion';
import { Check, Loader2 } from 'lucide-react';
import { tokens } from '../../styles/tokens';
import { fadeInUp, staggerContainer, staggerItem } from '../../styles/animations';

export interface TimelineStep {
    id: string;
    label: string;
    status: 'pending' | 'active' | 'complete' | 'error';
    duration?: number;
    error?: string;
}

export interface ProgressTimelineProps {
    steps: TimelineStep[];
    className?: string;
}

export const ProgressTimeline: React.FC<ProgressTimelineProps> = ({
    steps,
    className = '',
}) => {
    return (
        <motion.div
            variants={staggerContainer}
            initial="hidden"
            animate="visible"
            className={`relative ${className}`}
        >
            {/* Progress Line */}
            <div className="absolute top-5 left-0 right-0 h-0.5 bg-gray-200 dark:bg-gray-700">
                <motion.div
                    className="h-full bg-blue-500"
                    initial={{ width: '0%' }}
                    animate={{
                        width: `${(steps.filter(s => s.status === 'complete').length / steps.length) * 100}%`
                    }}
                    transition={{ duration: 0.5, ease: 'easeOut' }}
                />
            </div>

            {/* Steps */}
            <div className="relative flex justify-between">
                {steps.map((step, index) => (
                    <motion.div
                        key={step.id}
                        variants={staggerItem}
                        className="flex flex-col items-center"
                        style={{ flex: 1 }}
                    >
                        {/* Step Circle */}
                        <div className={`
              relative z-10 w-10 h-10 rounded-full border-2 flex items-center justify-center
              transition-all duration-300
              ${step.status === 'complete'
                                ? 'bg-blue-500 border-blue-500'
                                : step.status === 'active'
                                    ? 'bg-white dark:bg-gray-800 border-blue-500'
                                    : step.status === 'error'
                                        ? 'bg-red-500 border-red-500'
                                        : 'bg-white dark:bg-gray-800 border-gray-300 dark:border-gray-600'
                            }
            `}>
                            {step.status === 'complete' && (
                                <motion.div
                                    initial={{ scale: 0 }}
                                    animate={{ scale: 1 }}
                                    transition={{ duration: 0.3 }}
                                >
                                    <Check className="w-5 h-5 text-white" />
                                </motion.div>
                            )}
                            {step.status === 'active' && (
                                <Loader2 className="w-5 h-5 text-blue-500 animate-spin" />
                            )}
                            {step.status === 'pending' && (
                                <span className="w-2 h-2 rounded-full bg-gray-300 dark:bg-gray-600" />
                            )}
                            {step.status === 'error' && (
                                <span className="text-white text-sm font-bold">!</span>
                            )}
                        </div>

                        {/* Label */}
                        <div className="mt-2 text-center max-w-[120px]">
                            <p className={`
                text-xs font-medium transition-colors
                ${step.status === 'complete'
                                    ? 'text-blue-600 dark:text-blue-400'
                                    : step.status === 'active'
                                        ? 'text-gray-900 dark:text-gray-100'
                                        : step.status === 'error'
                                            ? 'text-red-600 dark:text-red-400'
                                            : 'text-gray-500 dark:text-gray-400'
                                }
              `}>
                                {step.label}
                            </p>

                            {/* Duration */}
                            {step.duration !== undefined && step.status === 'complete' && (
                                <p className="text-xs text-gray-400 mt-0.5">
                                    {step.duration.toFixed(1)}s
                                </p>
                            )}

                            {/* Error */}
                            {step.error && step.status === 'error' && (
                                <p className="text-xs text-red-500 mt-1">
                                    {step.error}
                                </p>
                            )}
                        </div>
                    </motion.div>
                ))}
            </div>
        </motion.div>
    );
};
