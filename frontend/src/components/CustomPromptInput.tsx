import React, { useState } from 'react';
import { Info } from 'lucide-react';

interface CustomPromptInputProps {
  value: string;
  onChange: (value: string) => void;
  placeholder?: string;
  examples?: string[];
  maxLength?: number;
}

export function CustomPromptInput({
  value,
  onChange,
  placeholder = "Add specific requirements or preferences...",
  examples = [],
  maxLength = 500
}: CustomPromptInputProps) {
  const [showExamples, setShowExamples] = useState(false);

  return (
    <div className="space-y-2">
      {/* Label with Examples Toggle */}
      <div className="flex items-center justify-between">
        <label className="block text-sm font-medium text-gray-700 dark:text-gray-300">
          Custom Instructions
          <span className="text-gray-500 text-xs ml-2">(Optional)</span>
        </label>
        
        {examples.length > 0 && (
          <button
            type="button"
            onClick={() => setShowExamples(!showExamples)}
            className="text-sm text-blue-600 hover:text-blue-700 dark:text-blue-400 dark:hover:text-blue-300 flex items-center gap-1"
          >
            <Info className="w-4 h-4" />
            {showExamples ? 'Hide' : 'Show'} Examples
          </button>
        )}
      </div>

      {/* Examples Dropdown */}
      {showExamples && examples.length > 0 && (
        <div className="bg-blue-50 dark:bg-blue-900/20 border border-blue-200 dark:border-blue-800 rounded-lg p-3 space-y-2">
          <p className="text-xs text-gray-600 dark:text-gray-400 font-medium">
            Click an example to use it:
          </p>
          <div className="flex flex-wrap gap-2">
            {examples.map((example, idx) => (
              <button
                key={idx}
                type="button"
                onClick={() => onChange(example)}
                className="text-xs px-3 py-1.5 bg-white dark:bg-gray-800 border border-gray-300 dark:border-gray-600 rounded-full hover:bg-blue-50 dark:hover:bg-blue-900/30 hover:border-blue-400 dark:hover:border-blue-500 transition-colors"
              >
                {example}
              </button>
            ))}
          </div>
        </div>
      )}

      {/* Textarea Input */}
      <textarea
        value={value}
        onChange={(e) => onChange(e.target.value)}
        placeholder={placeholder}
        maxLength={maxLength}
        rows={3}
        className="w-full px-4 py-3 border border-gray-300 dark:border-gray-600 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent dark:bg-gray-800 dark:text-white resize-none"
      />

      {/* Character Counter */}
      <div className="flex justify-between items-center text-xs text-gray-500 dark:text-gray-400">
        <div className="flex items-center gap-2">
          <Info className="w-3 h-3" />
          <span>
            Be specific about your requirements (e.g., budget, style, priorities)
          </span>
        </div>
        <span className={value.length > maxLength * 0.9 ? 'text-orange-600 dark:text-orange-400 font-medium' : ''}>
          {value.length}/{maxLength}
        </span>
      </div>
    </div>
  );
}

// Workflow-specific example sets
export const MATERIAL_CALCULATOR_EXAMPLES = [
  "Prefer eco-friendly materials",
  "Budget under $1000",
  "Must match existing oak trim",
  "Low-VOC or zero-VOC only",
  "DIY-friendly, no special tools"
];

export const COST_ESTIMATOR_EXAMPLES = [
  "Keep total under $2000",
  "Prefer local suppliers",
  "Include green building incentives",
  "Willing to pay more for quality",
  "Need financing options"
];

export const PRODUCT_COMPARISON_EXAMPLES = [
  "Energy efficiency is top priority",
  "Longevity over upfront cost",
  "Must have 5+ year warranty",
  "Prefer American-made products",
  "Smart home compatible preferred"
];

export const INSTALLATION_EXAMPLES = [
  "Complete beginner, very easy only",
  "Have basic tools, intermediate OK",
  "Professional installation preferred",
  "Weekend project, 2-day max",
  "Must not disturb existing structures"
];

export const FIX_REPAIR_EXAMPLES = [
  "Need temporary fix for now",
  "Permanent solution only",
  "Safe for kids and pets required",
  "Prefer to fix rather than replace",
  "Emergency - fastest solution"
];
