import React from 'react';
import { Sparkles } from 'lucide-react';

interface VariationsGalleryProps {
  variations: string[];
  onSelect?: (index: number) => void;
  selectedIndex?: number;
}

export const VariationsGallery: React.FC<VariationsGalleryProps> = ({
  variations,
  onSelect,
  selectedIndex,
}) => {
  if (variations.length === 0) {
    return null;
  }

  return (
    <div>
      <div className="flex items-center gap-2 mb-4">
        <Sparkles className="w-5 h-5 text-primary-500" />
        <h3 className="font-semibold text-gray-900">Design Variations</h3>
      </div>
      <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 gap-4">
        {variations.map((variation, index) => (
          <button
            key={index}
            onClick={() => onSelect?.(index)}
            className={`relative rounded-lg overflow-hidden border-2 transition-all hover:scale-105 ${
              selectedIndex === index
                ? 'border-primary-500 shadow-lg'
                : 'border-gray-200 hover:border-primary-300'
            }`}
          >
            <img
              src={variation}
              alt={`Variation ${index + 1}`}
              className="w-full h-32 object-cover"
            />
            {selectedIndex === index && (
              <div className="absolute inset-0 bg-primary-500/20 flex items-center justify-center">
                <div className="bg-primary-500 text-white px-2 py-1 rounded-full text-xs font-medium">
                  Selected
                </div>
              </div>
            )}
          </button>
        ))}
      </div>
    </div>
  );
};
