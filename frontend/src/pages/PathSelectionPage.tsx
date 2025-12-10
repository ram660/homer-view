import React from 'react';
import { Wand2, Search, ArrowRight } from 'lucide-react';

export type UserPath = 'transform' | 'analyze';

interface PathSelectionPageProps {
  imagePreview: string;
  onPathSelect: (path: UserPath) => void;
}

export const PathSelectionPage: React.FC<PathSelectionPageProps> = ({
  imagePreview,
  onPathSelect,
}) => {
  return (
    <div className="min-h-screen bg-gradient-to-br from-primary-50 via-white to-gray-50">
      <div className="max-w-6xl mx-auto px-4 py-12 sm:px-6 lg:px-8">
        {/* Header */}
        <div className="text-center mb-12">
          <h1 className="text-4xl font-bold text-gray-900 mb-4">
            What would you like to do?
          </h1>
          <p className="text-xl text-gray-600">
            Choose how you'd like to explore your space
          </p>
        </div>

        {/* Image Preview */}
        <div className="mb-12">
          <div className="max-w-2xl mx-auto">
            <div className="bg-white rounded-lg shadow-soft overflow-hidden">
              <img
                src={imagePreview}
                alt="Your upload"
                className="w-full h-auto max-h-96 object-contain"
              />
            </div>
          </div>
        </div>

        {/* Path Options */}
        <div className="grid md:grid-cols-2 gap-8 max-w-5xl mx-auto">
          {/* Transform Path */}
          <button
            onClick={() => onPathSelect('transform')}
            className="group relative bg-white rounded-xl p-8 shadow-soft border-2 border-gray-200 hover:border-primary-500 hover:shadow-medium transition-all duration-300 text-left"
          >
            <div className="flex items-start gap-4 mb-6">
              <div className="w-14 h-14 bg-gradient-to-br from-primary-500 to-primary-600 rounded-xl flex items-center justify-center flex-shrink-0 group-hover:scale-110 transition-transform">
                <Wand2 className="w-7 h-7 text-white" />
              </div>
              <div>
                <h2 className="text-2xl font-bold text-gray-900 mb-2">Transform</h2>
                <p className="text-primary-600 font-medium">Design & Renovate</p>
              </div>
            </div>

            <ul className="space-y-3 mb-6">
              <li className="flex items-start gap-2 text-gray-700">
                <span className="text-primary-500 mt-1">✓</span>
                <span>Visualize design transformations</span>
              </li>
              <li className="flex items-start gap-2 text-gray-700">
                <span className="text-primary-500 mt-1">✓</span>
                <span>Get detailed cost estimates</span>
              </li>
              <li className="flex items-start gap-2 text-gray-700">
                <span className="text-primary-500 mt-1">✓</span>
                <span>See materials & timeline</span>
              </li>
              <li className="flex items-start gap-2 text-gray-700">
                <span className="text-primary-500 mt-1">✓</span>
                <span>Find renovation contractors</span>
              </li>
            </ul>

            <div className="flex items-center justify-between">
              <span className="text-sm text-gray-500">Perfect for planning renovations</span>
              <ArrowRight className="w-5 h-5 text-primary-500 group-hover:translate-x-1 transition-transform" />
            </div>
          </button>

          {/* Analyze Path */}
          <button
            onClick={() => onPathSelect('analyze')}
            className="group relative bg-white rounded-xl p-8 shadow-soft border-2 border-gray-200 hover:border-success-500 hover:shadow-medium transition-all duration-300 text-left"
          >
            <div className="flex items-start gap-4 mb-6">
              <div className="w-14 h-14 bg-gradient-to-br from-success-500 to-success-600 rounded-xl flex items-center justify-center flex-shrink-0 group-hover:scale-110 transition-transform">
                <Search className="w-7 h-7 text-white" />
              </div>
              <div>
                <h2 className="text-2xl font-bold text-gray-900 mb-2">Analyze</h2>
                <p className="text-success-600 font-medium">Inspect & Understand</p>
              </div>
            </div>

            <ul className="space-y-3 mb-6">
              <li className="flex items-start gap-2 text-gray-700">
                <span className="text-success-500 mt-1">✓</span>
                <span>Detect objects, colors & materials</span>
              </li>
              <li className="flex items-start gap-2 text-gray-700">
                <span className="text-success-500 mt-1">✓</span>
                <span>Identify damage & issues</span>
              </li>
              <li className="flex items-start gap-2 text-gray-700">
                <span className="text-success-500 mt-1">✓</span>
                <span>Get repair costs & recommendations</span>
              </li>
              <li className="flex items-start gap-2 text-gray-700">
                <span className="text-success-500 mt-1">✓</span>
                <span>Find repair contractors</span>
              </li>
            </ul>

            <div className="flex items-center justify-between">
              <span className="text-sm text-gray-500">Perfect for maintenance & repairs</span>
              <ArrowRight className="w-5 h-5 text-success-500 group-hover:translate-x-1 transition-transform" />
            </div>
          </button>
        </div>

        {/* Help Text */}
        <div className="mt-12 text-center">
          <p className="text-sm text-gray-500">
            Not sure which path to choose? Start with <strong>Analyze</strong> to understand your space first.
          </p>
        </div>
      </div>
    </div>
  );
};
