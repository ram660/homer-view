import React, { useState } from 'react';
import { ArrowLeft, Download, Share2, Shuffle } from 'lucide-react';
import { BeforeAfterView } from '../components/transformation/BeforeAfterView';
import { VariationsGallery } from '../components/transformation/VariationsGallery';
import { TransformationControls } from '../components/transformation/TransformationControls';
import { ProductGrid } from '../components/products/ProductGrid';
import { Button } from '../components/shared/Button';
import { LoadingState } from '../components/shared/LoadingState';
import { ImageAnalysisDisplay } from '../components/diy/ImageAnalysisDisplay';
import { transformRoom, generateVariations, analyzeTransformationCosts } from '../services/api';
import type { TransformationCostAnalysis } from '../types';
import type { TransformationData } from './DIYGuidePage';
import type { ProjectDimensions, ImageContext } from '../hooks/useDIYStreaming';

interface TransformationPageProps {
  originalImage: string;
  imageFile: File;
  onBack: () => void;
  onGetDIYGuide?: (data: TransformationData) => void;
}

export const TransformationPage: React.FC<TransformationPageProps> = ({
  originalImage,
  imageFile,
  onBack,
  onGetDIYGuide,
}) => {
  const [isTransforming, setIsTransforming] = useState(false);
  const [isGeneratingVariations, setIsGeneratingVariations] = useState(false);
  const [isAnalyzingCosts, setIsAnalyzingCosts] = useState(false);
  const [transformedImage, setTransformedImage] = useState<string | null>(null);
  const [variations, setVariations] = useState<string[]>([]);
  const [selectedVariation, setSelectedVariation] = useState<number | null>(null);
  const [costAnalysis, setCostAnalysis] = useState<TransformationCostAnalysis | null>(null);
  const [transformPrompt, setTransformPrompt] = useState<string>('');
  const [transformStyle, setTransformStyle] = useState<string>('modern');

  const handleTransform = async (prompt: string, style: string) => {
    setIsTransforming(true);
    setTransformPrompt(prompt);
    setTransformStyle(style);
    
    try {
      const result = await transformRoom(imageFile, prompt, style);
      
      if (result.generated_images.length > 0) {
        // Convert base64 to data URL if needed
        const imageUrl = result.generated_images[0].startsWith('data:')
          ? result.generated_images[0]
          : `data:image/png;base64,${result.generated_images[0]}`;
        setTransformedImage(imageUrl);
        
        // DON'T auto-trigger analysis - let user click the button
        // analyzeCosts(result.generated_images[0], prompt, style);
      }
    } catch (error) {
      console.error('Transformation failed:', error);
      alert('Transformation failed. Please try again.');
    } finally {
      setIsTransforming(false);
    }
  };

  const analyzeCosts = async (transformedImageBase64: string, prompt: string, style: string) => {
    setIsAnalyzingCosts(true);
    console.log('🔍 Starting cost analysis...');
    try {
      const analysis = await analyzeTransformationCosts(
        imageFile,
        transformedImageBase64,
        prompt,
        style
      );
      console.log('✅ Cost analysis received:', analysis);
      console.log('📺 YouTube videos:', analysis.tutorial_videos);
      console.log('🛒 Product links:', analysis.product_links);
      setCostAnalysis(analysis);
    } catch (error) {
      console.error('❌ Cost analysis failed:', error);
      // Don't alert - cost analysis is optional
    } finally {
      setIsAnalyzingCosts(false);
    }
  };

  const handleGenerateVariations = async () => {
    if (!transformedImage) return;

    setIsGeneratingVariations(true);
    try {
      const result = await generateVariations(imageFile, {
        variation_prompt: 'Create similar design variations with different colors and materials',
        count: 4,
      });
      
      const variationUrls = result.variations.map(v =>
        v.startsWith('data:') ? v : `data:image/png;base64,${v}`
      );
      setVariations(variationUrls);
    } catch (error) {
      console.error('Variation generation failed:', error);
      alert('Variation generation failed. Please try again.');
    } finally {
      setIsGeneratingVariations(false);
    }
  };

  const currentAfterImage = selectedVariation !== null && variations[selectedVariation]
    ? variations[selectedVariation]
    : transformedImage;

  // Handler to navigate to DIY Guide with transformation data
  const handleGetDIYGuide = () => {
    if (!transformedImage || !onGetDIYGuide) return;

    // Detect project type from prompt
    const detectProjectType = (prompt: string): string => {
      const lower = prompt.toLowerCase();
      if (lower.includes('kitchen')) return 'kitchen';
      if (lower.includes('bathroom')) return 'bathroom';
      if (lower.includes('bedroom')) return 'bedroom';
      if (lower.includes('living')) return 'living_room';
      if (lower.includes('dining')) return 'dining_room';
      if (lower.includes('office')) return 'office';
      if (lower.includes('basement')) return 'basement';
      return 'other';
    };

    // Prepare transformation data
    const transformationData: TransformationData = {
      originalImage: originalImage,
      transformedImage: currentAfterImage || transformedImage,
      dimensions: costAnalysis?.dimensions,
      materials: costAnalysis?.materials_needed?.map(m => ({
        type: m.material,
        name: m.material,
        current: true
      })),
      colors: undefined, // TODO: Extract from analysis
      style: transformStyle,
      transformPrompt: transformPrompt,
      complexity: costAnalysis ? 'medium' : undefined,
      projectType: detectProjectType(transformPrompt)
    };

    onGetDIYGuide(transformationData);
  };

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
                Download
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
        {isTransforming ? (
          <LoadingState
            message="Generating transformation..."
            submessage="This may take up to 30 seconds for high-quality results"
          />
        ) : (
          <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
            {/* Left - Before/After */}
            <div className="lg:col-span-2 space-y-6">
              {transformedImage && currentAfterImage ? (
                <>
                  <BeforeAfterView
                    beforeImage={originalImage}
                    afterImage={currentAfterImage}
                    title="Drag slider to compare"
                  />
                  
                  {/* Get Renovation Plan Button */}
                  {transformedImage && !costAnalysis && !isAnalyzingCosts && (
                    <div className="bg-gradient-to-r from-primary-50 to-primary-100 rounded-lg p-6 border-2 border-primary-200">
                      <div className="flex items-start gap-4">
                        <div className="flex-shrink-0">
                          <div className="w-12 h-12 bg-primary-600 rounded-full flex items-center justify-center">
                            <svg className="w-6 h-6 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
                            </svg>
                          </div>
                        </div>
                        <div className="flex-1">
                          <h3 className="text-lg font-semibold text-gray-900 mb-2">
                            Love this design? Get your renovation plan!
                          </h3>
                          <p className="text-gray-600 text-sm mb-4">
                            Get detailed costs, timeline, materials list, YouTube tutorials, and local contractor recommendations.
                          </p>
                          <button
                            onClick={() => {
                              const img = transformedImage.replace(/^data:image\/[a-z]+;base64,/, '');
                              analyzeCosts(img, transformPrompt, transformStyle);
                            }}
                            className="bg-primary-600 hover:bg-primary-700 text-white px-6 py-3 rounded-lg font-medium transition-colors inline-flex items-center gap-2"
                          >
                            <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 7h8m0 0v8m0-8l-8 8-4-4-6 6" />
                            </svg>
                            Get Detailed Renovation Plan
                          </button>
                          <div className="mt-3 flex items-center gap-4 text-xs text-gray-500">
                            <span className="flex items-center gap-1">
                              <svg className="w-4 h-4" fill="currentColor" viewBox="0 0 20 20">
                                <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm1-12a1 1 0 10-2 0v4a1 1 0 00.293.707l2.828 2.829a1 1 0 101.415-1.415L11 9.586V6z" clipRule="evenodd" />
                              </svg>
                              ~2 seconds
                            </span>
                            <span>•</span>
                            <span>Vancouver market pricing</span>
                            <span>•</span>
                            <span>Free to use</span>
                          </div>
                        </div>
                      </div>
                    </div>
                  )}
                  
                  {transformedImage && !isGeneratingVariations && variations.length === 0 && (
                    <Button
                      variant="outline"
                      size="md"
                      onClick={handleGenerateVariations}
                      className="w-full"
                    >
                      <Shuffle className="w-4 h-4 mr-2" />
                      Generate More Variations
                    </Button>
                  )}

                  {isGeneratingVariations && (
                    <LoadingState message="Generating variations..." />
                  )}

                  {variations.length > 0 && (
                    <VariationsGallery
                      variations={variations}
                      onSelect={setSelectedVariation}
                      selectedIndex={selectedVariation}
                    />
                  )}

                  {/* Cost Analysis */}
                  {isAnalyzingCosts && (
                    <div className="bg-white rounded-lg p-6 shadow-soft">
                      <LoadingState message="Analyzing transformation costs..." />
                    </div>
                  )}

                  {costAnalysis && !isAnalyzingCosts && (
                    <div className="bg-white rounded-lg p-6 shadow-soft space-y-6">
                      <h2 className="text-2xl font-bold text-gray-900">Renovation Plan</h2>

                      {/* Image Analysis - Dimensions & Spatial Analysis */}
                      {costAnalysis.dimensions && (
                        <div className="bg-gradient-to-br from-blue-50 to-indigo-50 rounded-lg p-6 border-2 border-blue-200">
                          <div className="mb-4">
                            <h3 className="text-xl font-semibold text-gray-900 mb-2 flex items-center gap-2">
                              <svg className="w-6 h-6 text-blue-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" />
                              </svg>
                              AI Visual Intelligence - Room Analysis
                            </h3>
                            <p className="text-sm text-gray-600">
                              Our AI analyzed your space to provide accurate measurements and spatial understanding
                            </p>
                          </div>
                          <ImageAnalysisDisplay
                            dimensions={costAnalysis.dimensions as ProjectDimensions}
                            imageContexts={[]}
                          />
                        </div>
                      )}

                      {/* Cost Summary */}
                      <div className="bg-gradient-to-br from-primary-50 to-success-50 rounded-lg p-6">
                        <h3 className="text-lg font-semibold text-gray-900 mb-4">Cost Estimate</h3>
                        <div className="grid grid-cols-3 gap-4">
                          <div>
                            <div className="text-sm text-gray-600">Minimum</div>
                            <div className="text-xl font-bold text-gray-900">
                              ${costAnalysis.cost_summary.total_min.toLocaleString()}
                            </div>
                          </div>
                          <div>
                            <div className="text-sm text-gray-600">Most Likely</div>
                            <div className="text-2xl font-bold text-primary-600">
                              ${costAnalysis.cost_summary.most_likely.toLocaleString()}
                            </div>
                          </div>
                          <div>
                            <div className="text-sm text-gray-600">Maximum</div>
                            <div className="text-xl font-bold text-gray-900">
                              ${costAnalysis.cost_summary.total_max.toLocaleString()}
                            </div>
                          </div>
                        </div>
                        <div className="mt-4 grid grid-cols-2 gap-4 text-sm">
                          <div>
                            <span className="text-gray-600">Materials:</span>
                            <span className="ml-2 font-semibold">${costAnalysis.cost_summary.materials_total.toLocaleString()}</span>
                          </div>
                          <div>
                            <span className="text-gray-600">Labor:</span>
                            <span className="ml-2 font-semibold">${costAnalysis.cost_summary.labor_total.toLocaleString()}</span>
                          </div>
                        </div>
                      </div>

                      {/* Timeline */}
                      <div>
                        <h3 className="text-lg font-semibold text-gray-900 mb-3">Timeline</h3>
                        <div className="flex items-center gap-2 mb-4">
                          <div className="text-3xl font-bold text-primary-600">
                            {costAnalysis.timeline.total_weeks}
                          </div>
                          <div className="text-gray-600">weeks</div>
                        </div>
                        <div className="space-y-2">
                          {costAnalysis.timeline.phases.map((phase, idx) => (
                            <div key={idx} className="flex items-center gap-3 p-3 bg-gray-50 rounded">
                              <div className="w-16 text-center">
                                <div className="text-sm font-semibold text-gray-900">{phase.duration_days}</div>
                                <div className="text-xs text-gray-500">days</div>
                              </div>
                              <div className="flex-1">
                                <div className="font-medium text-gray-900 capitalize">{phase.phase}</div>
                                <div className="text-sm text-gray-600">{phase.description}</div>
                              </div>
                            </div>
                          ))}
                        </div>
                      </div>

                      {/* Materials */}
                      <div>
                        <h3 className="text-lg font-semibold text-gray-900 mb-3">Materials Needed</h3>
                        <div className="space-y-2">
                          {costAnalysis.materials_needed.map((material, idx) => (
                            <div key={idx} className="flex justify-between items-center p-3 bg-gray-50 rounded">
                              <div>
                                <div className="font-medium text-gray-900">{material.material}</div>
                                <div className="text-sm text-gray-600">
                                  {material.quantity} {material.unit} × ${material.cost_per_unit}
                                </div>
                              </div>
                              <div className="font-semibold text-gray-900">
                                ${material.total_cost.toLocaleString()}
                              </div>
                            </div>
                          ))}
                        </div>
                      </div>

                      {/* Labor */}
                      <div>
                        <h3 className="text-lg font-semibold text-gray-900 mb-3">Labor Breakdown</h3>
                        <div className="space-y-2">
                          {costAnalysis.labor_breakdown.map((labor, idx) => (
                            <div key={idx} className="flex justify-between items-center p-3 bg-gray-50 rounded">
                              <div>
                                <div className="font-medium text-gray-900 capitalize">{labor.trade}</div>
                                <div className="text-sm text-gray-600">
                                  {labor.task} ({labor.hours}h @ ${labor.rate_per_hour}/h)
                                </div>
                              </div>
                              <div className="font-semibold text-gray-900">
                                ${labor.total_cost.toLocaleString()}
                              </div>
                            </div>
                          ))}
                        </div>
                      </div>

                      {/* Contractors Needed */}
                      <div>
                        <h3 className="text-lg font-semibold text-gray-900 mb-3">Contractors Needed</h3>
                        <div className="flex flex-wrap gap-2">
                          {costAnalysis.contractor_types_needed.map((contractor, idx) => (
                            <span key={idx} className="px-3 py-1 bg-primary-100 text-primary-700 rounded-full text-sm font-medium capitalize">
                              {contractor}
                            </span>
                          ))}
                        </div>
                      </div>

                      {/* Key Considerations */}
                      {costAnalysis.key_considerations.length > 0 && (
                        <div>
                          <h3 className="text-lg font-semibold text-gray-900 mb-3">Important Notes</h3>
                          <div className="space-y-2">
                            {costAnalysis.key_considerations.map((note, idx) => (
                              <div key={idx} className="flex items-start gap-2 p-3 bg-warning-50 rounded">
                                <span className="text-warning-600 mt-0.5">⚠️</span>
                                <span className="text-sm text-gray-700">{note}</span>
                              </div>
                            ))}
                          </div>
                        </div>
                      )}

                      {/* Find Contractors */}
                      {costAnalysis.contractors && costAnalysis.contractors.length > 0 && (
                        <div>
                          <h3 className="text-lg font-semibold text-gray-900 mb-3">Find Contractors</h3>
                          <div className="space-y-3">
                            {costAnalysis.contractors.slice(0, 3).map((contractor: any, idx: number) => (
                              <div key={idx} className="p-4 bg-gray-50 rounded-lg border border-gray-200">
                                <div className="flex justify-between items-start mb-2">
                                  <div>
                                    <h4 className="font-semibold text-gray-900">{contractor.name}</h4>
                                    <div className="flex items-center gap-2 mt-1">
                                      <span className="text-yellow-500">★</span>
                                      <span className="text-sm font-medium">{contractor.rating}</span>
                                      <span className="text-sm text-gray-500">({contractor.review_count} reviews)</span>
                                    </div>
                                  </div>
                                  {contractor.emergency_available && (
                                    <span className="px-2 py-1 bg-success-100 text-success-700 text-xs rounded">
                                      Available
                                    </span>
                                  )}
                                </div>
                                <div className="text-sm text-gray-600 mb-2">{contractor.address}</div>
                                <div className="flex flex-wrap gap-1 mb-2">
                                  {contractor.specialties.slice(0, 3).map((specialty: string, i: number) => (
                                    <span key={i} className="px-2 py-0.5 bg-primary-50 text-primary-700 text-xs rounded">
                                      {specialty}
                                    </span>
                                  ))}
                                </div>
                                <div className="flex items-center justify-between mt-3 pt-3 border-t border-gray-200">
                                  <span className="text-sm text-gray-600">{contractor.distance_km} km away</span>
                                  <a href={`tel:${contractor.phone}`} className="text-sm font-medium text-primary-600 hover:text-primary-700">
                                    {contractor.phone}
                                  </a>
                                </div>
                              </div>
                            ))}
                          </div>
                        </div>
                      )}

                      {/* Tutorial Videos */}
                      {costAnalysis.tutorial_videos && costAnalysis.tutorial_videos.length > 0 && (
                        <div>
                          <h3 className="text-lg font-semibold text-gray-900 mb-3">📺 How-To Tutorials</h3>
                          <p className="text-sm text-gray-600 mb-4">
                            Watch these DIY guides to learn the techniques for your renovation
                          </p>
                          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                            {costAnalysis.tutorial_videos.slice(0, 4).map((video, idx) => (
                              <a
                                key={idx}
                                href={video.url}
                                target="_blank"
                                rel="noopener noreferrer"
                                className="block bg-gray-50 rounded-lg overflow-hidden hover:shadow-md transition-shadow"
                              >
                                <div className="relative">
                                  <img
                                    src={video.thumbnail}
                                    alt={video.title}
                                    className="w-full h-40 object-cover"
                                  />
                                  <div className="absolute inset-0 flex items-center justify-center bg-black bg-opacity-30 hover:bg-opacity-20 transition-opacity">
                                    <div className="w-12 h-12 bg-red-600 rounded-full flex items-center justify-center">
                                      <div className="w-0 h-0 border-l-8 border-l-white border-t-6 border-t-transparent border-b-6 border-b-transparent ml-1"></div>
                                    </div>
                                  </div>
                                </div>
                                <div className="p-3">
                                  <h4 className="font-medium text-gray-900 text-sm line-clamp-2 mb-1">
                                    {video.title}
                                  </h4>
                                  <div className="flex items-center justify-between text-xs text-gray-500">
                                    <span>{video.channel}</span>
                                    <span>{(video.view_count / 1000).toFixed(0)}K views</span>
                                  </div>
                                </div>
                              </a>
                            ))}
                          </div>
                        </div>
                      )}
                    </div>
                  )}

                  {/* Get DIY Guide CTA - Show after transformation is complete */}
                  {transformedImage && onGetDIYGuide && (
                    <div className="bg-gradient-to-br from-green-50 to-emerald-50 rounded-lg p-8 border-2 border-green-200 shadow-lg">
                      <div className="flex items-start gap-6">
                        <div className="flex-shrink-0">
                          <div className="w-16 h-16 bg-gradient-to-br from-green-500 to-emerald-600 rounded-2xl flex items-center justify-center shadow-lg">
                            <svg className="w-8 h-8 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
                            </svg>
                          </div>
                        </div>
                        <div className="flex-1">
                          <h3 className="text-2xl font-bold text-gray-900 mb-2">
                            💪 Ready to Build This Design Yourself?
                          </h3>
                          <p className="text-gray-700 text-base mb-4">
                            Get a personalized, step-by-step DIY guide to transform your space exactly like this design!
                          </p>

                          <div className="grid grid-cols-2 gap-3 mb-6">
                            <div className="flex items-start gap-2">
                              <svg className="w-5 h-5 text-green-600 mt-0.5 flex-shrink-0" fill="currentColor" viewBox="0 0 20 20">
                                <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z" clipRule="evenodd" />
                              </svg>
                              <span className="text-sm text-gray-700">Detailed step-by-step instructions</span>
                            </div>
                            <div className="flex items-start gap-2">
                              <svg className="w-5 h-5 text-green-600 mt-0.5 flex-shrink-0" fill="currentColor" viewBox="0 0 20 20">
                                <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z" clipRule="evenodd" />
                              </svg>
                              <span className="text-sm text-gray-700">Material list with quantities</span>
                            </div>
                            <div className="flex items-start gap-2">
                              <svg className="w-5 h-5 text-green-600 mt-0.5 flex-shrink-0" fill="currentColor" viewBox="0 0 20 20">
                                <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z" clipRule="evenodd" />
                              </svg>
                              <span className="text-sm text-gray-700">Tool recommendations</span>
                            </div>
                            <div className="flex items-start gap-2">
                              <svg className="w-5 h-5 text-green-600 mt-0.5 flex-shrink-0" fill="currentColor" viewBox="0 0 20 20">
                                <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z" clipRule="evenodd" />
                              </svg>
                              <span className="text-sm text-gray-700">Safety warnings & tips</span>
                            </div>
                            <div className="flex items-start gap-2">
                              <svg className="w-5 h-5 text-green-600 mt-0.5 flex-shrink-0" fill="currentColor" viewBox="0 0 20 20">
                                <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z" clipRule="evenodd" />
                              </svg>
                              <span className="text-sm text-gray-700">YouTube video tutorials</span>
                            </div>
                            <div className="flex items-start gap-2">
                              <svg className="w-5 h-5 text-green-600 mt-0.5 flex-shrink-0" fill="currentColor" viewBox="0 0 20 20">
                                <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z" clipRule="evenodd" />
                              </svg>
                              <span className="text-sm text-gray-700">Time estimates per step</span>
                            </div>
                          </div>

                          <button
                            onClick={handleGetDIYGuide}
                            className="w-full bg-gradient-to-r from-green-600 to-emerald-600 hover:from-green-700 hover:to-emerald-700 text-white px-8 py-4 rounded-xl font-semibold text-lg transition-all shadow-lg hover:shadow-xl transform hover:-translate-y-0.5 inline-flex items-center justify-center gap-3"
                          >
                            <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 10V3L4 14h7v7l9-11h-7z" />
                            </svg>
                            Get Your Personalized DIY Guide
                            <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5l7 7-7 7" />
                            </svg>
                          </button>

                          <div className="mt-4 flex items-center justify-center gap-4 text-sm text-gray-600">
                            <span className="flex items-center gap-1">
                              <svg className="w-4 h-4 text-green-600" fill="currentColor" viewBox="0 0 20 20">
                                <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z" clipRule="evenodd" />
                              </svg>
                              AI-Powered
                            </span>
                            <span>•</span>
                            <span className="flex items-center gap-1">
                              <svg className="w-4 h-4 text-green-600" fill="currentColor" viewBox="0 0 20 20">
                                <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z" clipRule="evenodd" />
                              </svg>
                              Personalized for Your Space
                            </span>
                            <span>•</span>
                            <span className="flex items-center gap-1">
                              <svg className="w-4 h-4 text-green-600" fill="currentColor" viewBox="0 0 20 20">
                                <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z" clipRule="evenodd" />
                              </svg>
                              Free to Use
                            </span>
                          </div>
                        </div>
                      </div>
                    </div>
                  )}
                </>
              ) : (
                <div className="bg-white rounded-lg shadow-soft overflow-hidden">
                  <img
                    src={originalImage}
                    alt="Original"
                    className="w-full h-auto"
                  />
                </div>
              )}
            </div>

            {/* Right - Controls */}
            <div className="lg:col-span-1">
              <TransformationControls
                onTransform={handleTransform}
                isLoading={isTransforming}
              />
            </div>
          </div>
        )}

        {/* Products - Show after cost analysis */}
        {costAnalysis && costAnalysis.materials_needed && costAnalysis.materials_needed.length > 0 && (
          <div className="mt-12">
            <div className="bg-white rounded-lg p-6 shadow-soft">
              <h2 className="text-2xl font-bold text-gray-900 mb-4">🛒 Shop for Materials</h2>
              <p className="text-gray-600 mb-6">
                Click to buy the exact materials you need from Vancouver retailers
              </p>
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
                {costAnalysis.materials_needed.map((material, idx) => (
                  <div key={idx} className="border border-gray-200 rounded-lg p-4 hover:border-primary-500 transition-colors">
                    <h3 className="font-semibold text-gray-900 mb-2">{material.material}</h3>
                    <div className="text-sm text-gray-600 mb-3">
                      <div>Quantity: {material.quantity} {material.unit}</div>
                      <div className="text-lg font-bold text-primary-600 mt-2">
                        ${material.total_cost.toLocaleString()}
                      </div>
                    </div>
                    
                    {/* Product Links */}
                    {costAnalysis.product_links && costAnalysis.product_links[material.material] && (
                      <div className="space-y-2 mt-3 pt-3 border-t border-gray-200">
                        <div className="text-xs font-medium text-gray-500 uppercase">Buy Now:</div>
                        {costAnalysis.product_links[material.material].slice(0, 3).map((link, linkIdx) => (
                          <a
                            key={linkIdx}
                            href={link.url}
                            target="_blank"
                            rel="noopener noreferrer"
                            className="flex items-center justify-between p-2 bg-gray-50 rounded hover:bg-primary-50 transition-colors group"
                          >
                            <span className="text-sm font-medium text-gray-700 group-hover:text-primary-700">
                              {link.retailer}
                            </span>
                            <svg className="w-4 h-4 text-gray-400 group-hover:text-primary-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M10 6H6a2 2 0 00-2 2v10a2 2 0 002 2h10a2 2 0 002-2v-4M14 4h6m0 0v6m0-6L10 14" />
                            </svg>
                          </a>
                        ))}
                      </div>
                    )}
                  </div>
                ))}
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};
