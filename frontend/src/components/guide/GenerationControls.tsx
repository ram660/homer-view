/**
 * GenerationControls - Generate/Cancel buttons with loading states
 * 
 * Features:
 * - Generate button with loading spinner
 * - Cancel button during generation
 * - Disabled state management
 * - Dynamic button text based on state
 * - Icon support
 */

import React from 'react';
import { Loader2 } from 'lucide-react';

interface GenerationControlsProps {
    isGenerating: boolean;
    canGenerate: boolean;
    isComplete: boolean;
    onGenerate: () => void;
    onCancel: () => void;
    generateLabel?: string;
    regenerateLabel?: string;
    cancelLabel?: string;
    generateIcon?: React.ReactNode;
}

export function GenerationControls({
    isGenerating,
    canGenerate,
    isComplete,
    onGenerate,
    onCancel,
    generateLabel = 'Generate DIY Guide',
    regenerateLabel = 'Generate Another Guide',
    cancelLabel = 'Cancel Generation',
    generateIcon = <span aria-hidden="true">✨</span>,
}: GenerationControlsProps) {
    return (
        <div className="flex gap-3">
            {isGenerating ? (
                <button
                    type="button"
                    className="flex-1 inline-flex items-center justify-center gap-2 rounded-lg bg-danger-500 text-white px-4 py-3 font-semibold hover:bg-danger-600 transition-colors"
                    onClick={onCancel}
                >
                    <span aria-hidden="true">⏸️</span>
                    {cancelLabel}
                </button>
            ) : (
                <button
                    type="button"
                    className="flex-1 inline-flex items-center justify-center gap-2 rounded-lg bg-primary-600 text-white px-4 py-3 font-semibold hover:bg-primary-700 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
                    onClick={onGenerate}
                    disabled={!canGenerate}
                >
                    {generateIcon}
                    {isComplete ? regenerateLabel : generateLabel}
                </button>
            )}
        </div>
    );
}

