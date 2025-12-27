/**
 * WorkflowSelector - Three-tier workflow selection grid
 * 
 * Displays workflows organized by tier:
 * - FOUNDATION: Core transformation workflows
 * - WORKFLOWS: Advanced editing workflows
 * - UTILITIES: Helper tools and comparisons
 */

import React from 'react';
import { LucideIcon } from 'lucide-react';

export interface StudioWorkflow {
    id: string;
    name: string;
    description: string;
    icon: LucideIcon;
    tier: 'foundation' | 'workflows' | 'utilities';
    endpoint: string | null;
    requiresImage: boolean;
    requiresMask?: boolean;
    comingSoon?: boolean;
}

interface WorkflowSelectorProps {
    workflows: StudioWorkflow[];
    selectedWorkflow: StudioWorkflow | null;
    onSelectWorkflow: (workflow: StudioWorkflow) => void;
    disabled?: boolean;
}

const TIER_CONFIG = {
    foundation: {
        title: 'Foundation',
        description: 'Core transformation workflows',
        color: 'blue',
    },
    workflows: {
        title: 'Workflows',
        description: 'Advanced editing tools',
        color: 'purple',
    },
    utilities: {
        title: 'Utilities',
        description: 'Helper tools',
        color: 'green',
    },
};

export const WorkflowSelector: React.FC<WorkflowSelectorProps> = ({
    workflows,
    selectedWorkflow,
    onSelectWorkflow,
    disabled = false,
}) => {
    const workflowsByTier = {
        foundation: workflows.filter(w => w.tier === 'foundation'),
        workflows: workflows.filter(w => w.tier === 'workflows'),
        utilities: workflows.filter(w => w.tier === 'utilities'),
    };

    const renderWorkflowCard = (workflow: StudioWorkflow) => {
        const Icon = workflow.icon;
        const isSelected = selectedWorkflow?.id === workflow.id;
        const isDisabled = disabled || workflow.comingSoon;

        return (
            <button
                key={workflow.id}
                onClick={() => !isDisabled && onSelectWorkflow(workflow)}
                disabled={isDisabled}
                className={`
                    relative p-4 rounded-xl border-2 transition-all duration-200 text-left
                    ${isSelected
                        ? 'border-blue-500 bg-blue-50 shadow-lg scale-105'
                        : 'border-gray-200 bg-white hover:border-blue-300 hover:shadow-md'
                    }
                    ${isDisabled ? 'opacity-50 cursor-not-allowed' : 'cursor-pointer'}
                `}
            >
                <div className="flex items-start gap-3">
                    <div className={`
                        p-2 rounded-lg
                        ${isSelected ? 'bg-blue-500 text-white' : 'bg-gray-100 text-gray-600'}
                    `}>
                        <Icon className="w-5 h-5" />
                    </div>
                    <div className="flex-1 min-w-0">
                        <h3 className="font-semibold text-gray-900 text-sm">
                            {workflow.name}
                        </h3>
                        <p className="text-xs text-gray-600 mt-1">
                            {workflow.description}
                        </p>
                    </div>
                    {isSelected && (
                        <div className="absolute top-2 right-2">
                            <div className="w-2 h-2 bg-blue-500 rounded-full animate-pulse" />
                        </div>
                    )}
                    {workflow.comingSoon && (
                        <div className="absolute top-2 right-2 bg-yellow-100 text-yellow-800 text-xs px-2 py-1 rounded-full font-medium">
                            Soon
                        </div>
                    )}
                </div>
            </button>
        );
    };

    return (
        <div className="space-y-6">
            {(Object.keys(workflowsByTier) as Array<keyof typeof workflowsByTier>).map((tier) => {
                const config = TIER_CONFIG[tier];
                const tierWorkflows = workflowsByTier[tier];

                if (tierWorkflows.length === 0) return null;

                return (
                    <div key={tier} className="space-y-3">
                        <div className="flex items-center gap-2">
                            <div className={`h-1 w-1 rounded-full bg-${config.color}-500`} />
                            <h2 className="text-sm font-bold text-gray-900 uppercase tracking-wide">
                                {config.title}
                            </h2>
                            <span className="text-xs text-gray-500">
                                {config.description}
                            </span>
                        </div>
                        <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
                            {tierWorkflows.map(renderWorkflowCard)}
                        </div>
                    </div>
                );
            })}
        </div>
    );
};

