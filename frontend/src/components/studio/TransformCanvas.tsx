/**
 * Transform Canvas Component
 * Displays transformation results with before/after comparison
 */

import { Download, Share2, Loader2, ArrowLeftRight } from 'lucide-react';
import { ReactCompareSlider, ReactCompareSliderImage } from 'react-compare-slider';

interface TransformCanvasProps {
  originalImage: string | null;
  resultImage: string | null;
  isProcessing: boolean;
  progress?: number;
  stage?: string;
  variations?: string[];
  onDownload?: () => void;
  onShare?: () => void;
}

export function TransformCanvas({
  originalImage,
  resultImage,
  isProcessing,
  progress = 0,
  stage = 'Processing...',
  variations = [],
  onDownload,
  onShare
}: TransformCanvasProps) {
  return (
    <div className="bg-white rounded-xl border border-gray-200 p-6 flex flex-col min-h-[600px] h-full shadow-sm">
      {/* Header */}
      <div className="flex items-center justify-between mb-4">
        <h3 className="text-lg font-semibold flex items-center gap-2">
          <ArrowLeftRight className="w-5 h-5 text-blue-600" />
          Transformation
        </h3>
        {resultImage && (
          <div className="flex gap-2">
            <button
              onClick={onDownload}
              className="p-2 hover:bg-gray-100 rounded-lg transition-colors"
              title="Download"
            >
              <Download className="w-5 h-5 text-gray-600" />
            </button>
            <button
              onClick={onShare}
              className="p-2 hover:bg-gray-100 rounded-lg transition-colors"
              title="Share"
            >
              <Share2 className="w-5 h-5 text-gray-600" />
            </button>
          </div>
        )}
      </div>

      {/* Main Display */}
      <div className="flex-1 bg-gray-50 rounded-lg overflow-hidden flex items-center justify-center mb-4">
        {isProcessing ? (
          <div className="text-center p-8">
            <Loader2 className="w-16 h-16 text-blue-500 animate-spin mx-auto mb-4" />
            <p className="text-lg font-medium text-gray-900 mb-2">Transforming...</p>
            <div className="w-64 bg-gray-200 rounded-full h-2 mb-2">
              <div
                className="bg-gradient-to-r from-blue-500 to-purple-500 h-2 rounded-full transition-all duration-300"
                style={{ width: `${progress}%` }}
              />
            </div>
            <p className="text-sm text-gray-600">{stage} - {progress}%</p>
            <p className="text-xs text-gray-500 mt-1">Est. 15-20 seconds</p>
          </div>
        ) : originalImage && resultImage ? (
          <div className="w-full h-full">
            <ReactCompareSlider
              itemOne={
                <ReactCompareSliderImage
                  src={originalImage}
                  alt="Before"
                  style={{ objectFit: 'contain', height: '100%' }}
                />
              }
              itemTwo={
                <ReactCompareSliderImage
                  src={resultImage}
                  alt="After"
                  style={{ objectFit: 'contain', height: '100%' }}
                />
              }
              style={{ height: '100%' }}
            />
            <div className="absolute top-4 left-4 bg-black/60 text-white px-3 py-1 rounded-full text-sm font-medium backdrop-blur-sm">
              Before
            </div>
            <div className="absolute top-4 right-4 bg-black/60 text-white px-3 py-1 rounded-full text-sm font-medium backdrop-blur-sm">
              After
            </div>
          </div>
        ) : resultImage ? (
          <img
            src={resultImage}
            alt="Transformation result"
            className="max-w-full max-h-full object-contain"
          />
        ) : (
          <div className="text-center p-8">
            <div className="w-24 h-24 bg-gray-200 rounded-full flex items-center justify-center mx-auto mb-4">
              <ArrowLeftRight className="w-12 h-12 text-gray-400" />
            </div>
            <p className="text-gray-500 text-lg font-medium">Upload an image to start</p>
            <p className="text-gray-400 text-sm mt-1">Select a style and click Transform</p>
          </div>
        )}
      </div>

      {/* Variations Grid */}
      {variations.length > 0 && (
        <div>
          <h4 className="text-sm font-medium text-gray-700 mb-2">Variations</h4>
          <div className="grid grid-cols-3 gap-2">
            {variations.map((variation, index) => (
              <div
                key={index}
                className="aspect-square bg-gray-100 rounded-lg overflow-hidden cursor-pointer hover:ring-2 hover:ring-blue-500 transition-all"
              >
                <img
                  src={variation}
                  alt={`Variation ${index + 1}`}
                  className="w-full h-full object-cover"
                />
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
