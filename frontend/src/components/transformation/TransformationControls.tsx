import React, { useState } from 'react';
import { Wand2 } from 'lucide-react';
import { Button } from '../shared/Button';

interface TransformationControlsProps {
  onTransform: (prompt: string, style: string) => void;
  isLoading?: boolean;
}

const STYLE_OPTIONS = [
  { value: 'modern', label: 'Modern' },
  { value: 'traditional', label: 'Traditional' },
  { value: 'minimalist', label: 'Minimalist' },
  { value: 'industrial', label: 'Industrial' },
  { value: 'scandinavian', label: 'Scandinavian' },
  { value: 'farmhouse', label: 'Farmhouse' },
  { value: 'contemporary', label: 'Contemporary' },
  { value: 'rustic', label: 'Rustic' },
];

const PROMPT_SUGGESTIONS = [
  'White kitchen with marble countertops',
  'Cozy living room with fireplace',
  'Modern bathroom with walk-in shower',
  'Bedroom with natural wood accents',
  'Open concept kitchen and dining area',
];

export const TransformationControls: React.FC<TransformationControlsProps> = ({
  onTransform,
  isLoading = false,
}) => {
  const [prompt, setPrompt] = useState('');
  const [style, setStyle] = useState('modern');

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (prompt.trim()) {
      onTransform(prompt, style);
    }
  };

  return (
    <div className="bg-white rounded-lg p-6 shadow-soft border border-gray-200">
      <div className="flex items-center gap-2 mb-4">
        <Wand2 className="w-5 h-5 text-primary-500" />
        <h3 className="font-semibold text-gray-900">Design Transformation</h3>
      </div>

      <form onSubmit={handleSubmit} className="space-y-4">
        {/* Style Selector */}
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2">
            Style
          </label>
          <div className="grid grid-cols-4 gap-2">
            {STYLE_OPTIONS.map((option) => (
              <button
                key={option.value}
                type="button"
                onClick={() => setStyle(option.value)}
                className={`px-3 py-2 text-sm rounded-lg border-2 transition-colors ${
                  style === option.value
                    ? 'border-primary-500 bg-primary-50 text-primary-700 font-medium'
                    : 'border-gray-200 text-gray-700 hover:border-primary-300'
                }`}
              >
                {option.label}
              </button>
            ))}
          </div>
        </div>

        {/* Transformation Prompt */}
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2">
            Describe your vision
          </label>
          <textarea
            value={prompt}
            onChange={(e) => setPrompt(e.target.value)}
            placeholder="E.g., Modern white kitchen with marble countertops and stainless steel appliances"
            className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-primary-500 outline-none resize-none"
            rows={3}
          />
        </div>

        {/* Suggestions */}
        <div>
          <p className="text-xs text-gray-500 mb-2">Quick suggestions:</p>
          <div className="flex flex-wrap gap-2">
            {PROMPT_SUGGESTIONS.map((suggestion, idx) => (
              <button
                key={idx}
                type="button"
                onClick={() => setPrompt(suggestion)}
                className="text-xs px-3 py-1 bg-gray-100 text-gray-700 rounded-full hover:bg-primary-50 hover:text-primary-700 transition-colors"
              >
                {suggestion}
              </button>
            ))}
          </div>
        </div>

        {/* Generate Button */}
        <Button
          type="submit"
          variant="primary"
          size="lg"
          className="w-full"
          isLoading={isLoading}
          disabled={!prompt.trim() || isLoading}
        >
          <Wand2 className="w-5 h-5 mr-2" />
          Generate Transformation
        </Button>
      </form>
    </div>
  );
};
