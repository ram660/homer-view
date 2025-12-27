/**
 * PromptEditor - Transformation prompt textarea
 * 
 * Features:
 * - Multi-line text input
 * - Character count (optional)
 * - Placeholder examples
 * - Disabled state support
 * - Auto-resize (optional)
 */

import React from 'react';

interface PromptEditorProps {
    value: string;
    onChange: (value: string) => void;
    disabled?: boolean;
    placeholder?: string;
    rows?: number;
    maxLength?: number;
    showCharCount?: boolean;
    label?: string;
    description?: string;
}

export function PromptEditor({
    value,
    onChange,
    disabled = false,
    placeholder = 'e.g., Install subway tile backsplash behind the stove, remove old tiles first, modern white grout',
    rows = 4,
    maxLength,
    showCharCount = false,
    label = '3. Describe the goal',
    description,
}: PromptEditorProps) {
    const textareaId = 'transformation-prompt';
    const descriptionId = description ? 'prompt-description' : undefined;

    return (
        <div className="bg-white border border-slate-200 rounded-xl p-4">
            <label htmlFor={textareaId} className="text-base font-semibold text-slate-900">
                {label}
            </label>
            {description && (
                <p id={descriptionId} className="text-sm text-slate-600 mt-1">
                    {description}
                </p>
            )}
            <textarea
                id={textareaId}
                className="mt-3 w-full rounded-lg border border-slate-200 bg-white px-3 py-2 text-sm text-slate-900 placeholder:text-slate-400 focus:outline-none focus:ring-2 focus:ring-primary-200 disabled:opacity-50 disabled:cursor-not-allowed"
                placeholder={placeholder}
                value={value}
                onChange={(e) => onChange(e.target.value)}
                rows={rows}
                maxLength={maxLength}
                disabled={disabled}
                aria-label={label}
                aria-describedby={descriptionId}
            />
            {showCharCount && maxLength && (
                <div className="mt-2 text-xs text-slate-500 text-right" aria-live="polite">
                    {value.length} / {maxLength} characters
                </div>
            )}
        </div>
    );
}

