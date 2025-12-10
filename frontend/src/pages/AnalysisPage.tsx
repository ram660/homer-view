import React, { useState, useEffect } from 'react';
import { ArrowLeft, Download, Share2 } from 'lucide-react';
import type { AnalysisResponse } from '../types';
import { DamageCard } from '../components/analysis/DamageCard';
import { SeverityGauge } from '../components/analysis/SeverityGauge';
import { RecommendationList } from '../components/analysis/RecommendationList';
import { ContractorList } from '../components/contractors/ContractorList';
import { ProductGrid } from '../components/products/ProductGrid';
import { Button } from '../components/shared/Button';
import { LoadingWithTips } from '../components/shared/LoadingState';
import { analyzeImage } from '../services/api';

interface AnalysisPageProps {
  imageFile: File;
  imagePreview: string;
  onBack: () => void;
  onAnalysisComplete: (data: AnalysisResponse) => void;
}

const ANALYSIS_TIPS = [
  'Our AI analyzes over 20 types of home damage with 95%+ accuracy',
  'Gemini AI can detect issues invisible to the naked eye',
  'Get instant cost estimates and local contractor recommendations',
  'Professional damage assessment in seconds, not days',
  'We check for mold, water damage, structural issues, and more',
];

export const AnalysisPage: React.FC<AnalysisPageProps> = ({
  imageFile,
  imagePreview,
  onBack,
  onAnalysisComplete,
}) => {
  const [analysisData, setAnalysisData] = useState<AnalysisResponse | null>(null);
  const [isAnalyzing, setIsAnalyzing] = useState(true);
  const [error, setError] = useState<string | null>(null);

  // Trigger analysis on mount
  useEffect(() => {
    const runAnalysis = async () => {
      try {
        setIsAnalyzing(true);
        setError(null);
        const result = await analyzeImage(imageFile, 'British Columbia, Canada');
        setAnalysisData(result);
        onAnalysisComplete(result);
      } catch (err) {
        console.error('Analysis failed:', err);
        setError('Analysis failed. Please try again.');
      } finally {
        setIsAnalyzing(false);
      }
    };

    runAnalysis();
  }, [imageFile, onAnalysisComplete]);

  if (isAnalyzing) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-gray-50">
        <LoadingWithTips tips={ANALYSIS_TIPS} />
      </div>
    );
  }

  if (error || !analysisData) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-gray-50">
        <div className="text-center">
          <h2 className="text-2xl font-bold text-gray-900 mb-4">Analysis Failed</h2>
          <p className="text-gray-600 mb-6">{error || 'Unable to analyze image'}</p>
          <Button onClick={onBack}>Go Back</Button>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <div className="bg-white border-b border-gray-200">
        <div className="max-w-7xl mx-auto px-4 py-4 sm:px-6 lg:px-8">
          <div className="flex items-center justify-between">
            <button
              onClick={onBack}
              className="flex items-center gap-2 text-gray-600 hover:text-gray-900"
            >
              <ArrowLeft className="w-5 h-5" />
              <span>Back</span>
            </button>
            <div className="flex gap-2">
              <Button variant="ghost" size="sm">
                <Download className="w-4 h-4 mr-1" />
                Download Report
              </Button>
              <Button variant="ghost" size="sm">
                <Share2 className="w-4 h-4 mr-1" />
                Share
              </Button>
            </div>
          </div>
        </div>
      </div>

      {/* Main Content */}
      <div className="max-w-7xl mx-auto px-4 py-8 sm:px-6 lg:px-8">
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* Left Column - Image & Severity */}
          <div className="lg:col-span-1 space-y-6">
            {/* Image Preview */}
            <div className="bg-white rounded-lg shadow-soft overflow-hidden">
              <img
                src={imagePreview}
                alt="Analyzed home"
                className="w-full h-auto"
              />
            </div>

            {/* Severity Gauge */}
            <SeverityGauge analysis={analysisData.analysis} />
          </div>

          {/* Middle Column - Damages & Recommendations */}
          <div className="lg:col-span-2 space-y-6">
            {/* Detected Damages */}
            <div>
              <h2 className="text-xl font-semibold text-gray-900 mb-4">
                Detected Damages ({analysisData.damage_detections.length})
              </h2>
              <div className="grid gap-4 sm:grid-cols-2">
                {analysisData.damage_detections.map((damage, idx) => (
                  <DamageCard key={idx} damage={damage} />
                ))}
              </div>
            </div>

            {/* Recommendations */}
            <RecommendationList
              analysis={analysisData.analysis}
              costEstimate={analysisData.cost_estimate}
            />

            {/* Product Recommendations */}
            <div className="mt-6">
              <ProductGrid 
                products={[]} 
                title={`Recommended Products for ${analysisData.damage_detections[0]?.damage_type.replace(/_/g, ' ').toUpperCase() || 'Repair'}`} 
              />
            </div>

            {/* Contractors */}
            {analysisData.contractors.length > 0 && (
              <div className="mt-6">
                <ContractorList 
                  contractors={analysisData.contractors}
                />
              </div>
            )}
          </div>
        </div>

        {/* Processing Info */}
        <div className="mt-8 text-center text-sm text-gray-500">
          Analysis ID: {analysisData.analysis_id} •
          Processed in {Math.round(analysisData.processing_time_ms)}ms
        </div>
      </div>
    </div>
  );
};
