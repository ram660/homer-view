/**
 * ProjectTypeSelector - Project type selection grid
 * 
 * Features:
 * - 8 predefined project types (Kitchen, Bathroom, Garage, etc.)
 * - Visual selection states
 * - Emoji icons for quick recognition
 * - Responsive grid layout
 * - Disabled state support
 */

import React from 'react';

export interface ProjectType {
    value: string;
    label: string;
    description: string;
}

interface ProjectTypeSelectorProps {
    projectTypes: readonly ProjectType[];
    selectedType: string;
    onSelectType: (type: string) => void;
    disabled?: boolean;
}

export function ProjectTypeSelector({
    projectTypes,
    selectedType,
    onSelectType,
    disabled = false,
}: ProjectTypeSelectorProps) {
    return (
        <div className="bg-white border border-slate-200 rounded-xl p-4">
            <div className="text-base font-semibold text-slate-900">2. Project Type</div>
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 mt-4">
                {projectTypes.map((type) => (
                    <button
                        key={type.value}
                        type="button"
                        onClick={() => !disabled && onSelectType(type.value)}
                        disabled={disabled}
                        className={`
                            text-left rounded-lg border px-3 py-3 transition-colors
                            ${selectedType === type.value
                                ? 'border-primary-300 bg-primary-50'
                                : 'border-slate-200 bg-white hover:bg-slate-50'
                            }
                            ${disabled ? 'opacity-50 cursor-not-allowed' : 'cursor-pointer'}
                        `}
                    >
                        <div className="font-medium text-slate-900">{type.label}</div>
                        <div className="text-xs text-slate-600 mt-1">{type.description}</div>
                    </button>
                ))}
            </div>
        </div>
    );
}

