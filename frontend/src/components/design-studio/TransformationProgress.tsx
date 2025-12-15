/**
 * TransformationProgress Component
 * Real-time progress indicator for image transformation
 * Shows detailed step-by-step progress with visual feedback
 */

import React from 'react';
import { Loader, Check, AlertCircle, Image, Search, Palette, DollarSign } from 'lucide-react';

export interface ProgressStep {
    id: string;
    label: string;
    status: 'pending' | 'in-progress' | 'complete' | 'error';
    message?: string;
    icon: React.ComponentType<any>;
}

interface TransformationProgressProps {
    steps: ProgressStep[];
    currentStep?: string;
}

export const TransformationProgress: React.FC<TransformationProgressProps> = ({
    steps,
    currentStep
}) => {
    const getStatusIcon = (step: ProgressStep) => {
        switch (step.status) {
            case 'complete':
                return <Check className="w-5 h-5 text-green-500" />;
            case 'error':
                return <AlertCircle className="w-5 h-5 text-red-500" />;
            case 'in-progress':
                return <Loader className="w-5 h-5 text-purple-500 animate-spin" />;
            default:
                return <div className="w-5 h-5 rounded-full border-2 border-gray-300" />;
        }
    };

    const getProgressBarColor = (step: ProgressStep) => {
        switch (step.status) {
            case 'complete':
                return 'bg-green-500';
            case 'error':
                return 'bg-red-500';
            case 'in-progress':
                return 'bg-purple-500';
            default:
                return 'bg-gray-200';
        }
    };

    return (
        <div className="bg-white rounded-lg border border-gray-200 p-6 shadow-sm">
            <div className="flex items-center justify-between mb-4">
                <h3 className="text-lg font-semibold text-gray-900">Transformation Progress</h3>
                <div className="flex items-center gap-2 text-sm text-gray-500">
                    <Loader className="w-4 h-4 animate-spin" />
                    Processing...
                </div>
            </div>

            <div className="space-y-4">
                {steps.map((step, index) => {
                    const StepIcon = step.icon;
                    const isActive = step.status === 'in-progress' || step.id === currentStep;

                    return (
                        <div key={step.id} className="relative">
                            {/* Connector Line */}
                            {index < steps.length - 1 && (
                                <div
                                    className={`absolute left-5 top-12 w-0.5 h-8 transition-colors duration-300 ${step.status === 'complete' ? 'bg-green-500' : 'bg-gray-200'
                                        }`}
                                />
                            )}

                            {/* Step Content */}
                            <div className={`flex items-start gap-4 p-4 rounded-lg transition-all duration-300 ${isActive ? 'bg-purple-50 border border-purple-200' : 'bg-gray-50'
                                }`}>
                                {/* Icon Circle */}
                                <div className={`flex-shrink-0 w-10 h-10 rounded-full flex items-center justify-center transition-all duration-300 ${step.status === 'complete'
                                        ? 'bg-green-100'
                                        : step.status === 'error'
                                            ? 'bg-red-100'
                                            : step.status === 'in-progress'
                                                ? 'bg-purple-100 ring-4 ring-purple-100 ring-opacity-50'
                                                : 'bg-gray-100'
                                    }`}>
                                    {step.status === 'pending' ? (
                                        <StepIcon className="w-5 h-5 text-gray-400" />
                                    ) : (
                                        getStatusIcon(step)
                                    )}
                                </div>

                                {/* Step Details */}
                                <div className="flex-1 min-w-0">
                                    <div className="flex items-center justify-between mb-1">
                                        <h4 className={`text-sm font-medium transition-colors ${isActive ? 'text-purple-900' : 'text-gray-900'
                                            }`}>
                                            {step.label}
                                        </h4>
                                        {step.status === 'complete' && (
                                            <span className="text-xs text-green-600 font-medium">Complete</span>
                                        )}
                                    </div>

                                    {/* Progress Message */}
                                    {step.message && (
                                        <p className="text-sm text-gray-600 mt-1 animate-fade-in">
                                            {step.message}
                                        </p>
                                    )}

                                    {/* Loading Bar for Active Step */}
                                    {step.status === 'in-progress' && (
                                        <div className="mt-3 h-1 bg-gray-200 rounded-full overflow-hidden">
                                            <div className="h-full bg-gradient-to-r from-purple-500 to-purple-600 animate-progress" />
                                        </div>
                                    )}
                                </div>
                            </div>
                        </div>
                    );
                })}
            </div>

            {/* Overall Progress */}
            <div className="mt-6 pt-4 border-t border-gray-200">
                <div className="flex items-center justify-between text-sm mb-2">
                    <span className="text-gray-600">Overall Progress</span>
                    <span className="font-medium text-gray-900">
                        {steps.filter(s => s.status === 'complete').length} / {steps.length} steps
                    </span>
                </div>
                <div className="h-2 bg-gray-200 rounded-full overflow-hidden">
                    <div
                        className="h-full bg-gradient-to-r from-purple-500 to-purple-600 transition-all duration-500"
                        style={{
                            width: `${(steps.filter(s => s.status === 'complete').length / steps.length) * 100}%`
                        }}
                    />
                </div>
            </div>
        </div>
    );
};

// Animation styles (add to global CSS or styled-components)
const styles = `
  @keyframes fade-in {
    from { opacity: 0; transform: translateY(-4px); }
    to { opacity: 1; transform: translateY(0); }
  }

  @keyframes progress {
    0% { width: 0%; }
    100% { width: 100%; }
  }

  .animate-fade-in {
    animation: fade-in 0.3s ease-out;
  }

  .animate-progress {
    animation: progress 2s ease-in-out infinite;
  }
`;
