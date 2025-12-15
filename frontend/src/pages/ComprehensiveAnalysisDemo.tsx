/**
 * Comprehensive Analysis Demo Page
 * 
 * Example integration of comprehensive analysis feature.
 * Shows how to:
 * - Upload images
 * - Call comprehensive analysis endpoint
 * - Display 500+ field results
 * - Show storage summary and caching benefits
 */

import React, { useState } from 'react';
import { Upload, Loader, AlertCircle, CheckCircle2, Camera, TrendingUp } from 'lucide-react';
import { useComprehensiveAnalysis } from '../hooks/useComprehensiveAnalysis';
import { ComprehensiveAnalysisView } from '../components/analysis/ComprehensiveAnalysisView';

export default function ComprehensiveAnalysisDemo() {
    const { analyze, analysis, isLoading, error, reset } = useComprehensiveAnalysis();
    const [selectedImages, setSelectedImages] = useState<File[]>([]);
    const [roomType, setRoomType] = useState('kitchen');
    const [projectType, setProjectType] = useState('renovation');
    const [userPrompt, setUserPrompt] = useState('');

    const handleImageSelect = (e: React.ChangeEvent<HTMLInputElement>) => {
        if (e.target.files) {
            setSelectedImages(Array.from(e.target.files));
        }
    };

    const handleAnalyze = async () => {
        if (selectedImages.length === 0) return;

        await analyze(selectedImages, {
            room_type: roomType,
            project_type: projectType,
            user_prompt: userPrompt || undefined
        });
    };

    const handleReset = () => {
        reset();
        setSelectedImages([]);
        setUserPrompt('');
    };

    return (
        <div className="min-h-screen bg-gray-50">
            {/* Header */}
            <div className="bg-white border-b border-gray-200">
                <div className="max-w-7xl mx-auto px-4 py-6">
                    <div className="flex items-center justify-between">
                        <div>
                            <h1 className="text-3xl font-bold text-gray-900">
                                Comprehensive Room Analysis
                            </h1>
                            <p className="text-gray-600 mt-1">
                                Enhanced AI prompts extract 500+ fields • Auto-saves to database • 97% cost reduction with caching
                            </p>
                        </div>
                        {analysis && (
                            <button
                                onClick={handleReset}
                                className="px-4 py-2 bg-gray-100 hover:bg-gray-200 rounded-lg text-gray-700 transition-colors"
                            >
                                New Analysis
                            </button>
                        )}
                    </div>
                </div>
            </div>

            <div className="max-w-7xl mx-auto px-4 py-8">
                {!analysis ? (
                    /* Upload Section */
                    <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
                        <h2 className="text-xl font-semibold mb-4">Upload Room Images</h2>

                        {/* Image Upload */}
                        <div className="mb-6">
                            <label className="block">
                                <div className={`
                  border-2 border-dashed rounded-lg p-8 text-center cursor-pointer
                  transition-colors
                  ${selectedImages.length > 0
                                        ? 'border-blue-400 bg-blue-50'
                                        : 'border-gray-300 hover:border-gray-400 bg-gray-50'
                                    }
                `}>
                                    <Camera className="w-12 h-12 mx-auto mb-3 text-gray-400" />
                                    <div className="text-sm text-gray-600">
                                        {selectedImages.length > 0
                                            ? `${selectedImages.length} image(s) selected`
                                            : 'Click to upload room images'
                                        }
                                    </div>
                                    <div className="text-xs text-gray-500 mt-1">
                                        Supports: JPG, PNG • Max 10MB per image
                                    </div>
                                    <input
                                        type="file"
                                        accept="image/*"
                                        multiple
                                        onChange={handleImageSelect}
                                        className="hidden"
                                    />
                                </div>
                            </label>
                        </div>

                        {/* Options */}
                        <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mb-6">
                            <div>
                                <label className="block text-sm font-medium text-gray-700 mb-1">
                                    Room Type
                                </label>
                                <select
                                    value={roomType}
                                    onChange={(e) => setRoomType(e.target.value)}
                                    className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
                                >
                                    <option value="kitchen">Kitchen</option>
                                    <option value="bathroom">Bathroom</option>
                                    <option value="living_room">Living Room</option>
                                    <option value="bedroom">Bedroom</option>
                                    <option value="outdoor">Outdoor</option>
                                    <option value="other">Other</option>
                                </select>
                            </div>

                            <div>
                                <label className="block text-sm font-medium text-gray-700 mb-1">
                                    Project Type
                                </label>
                                <select
                                    value={projectType}
                                    onChange={(e) => setProjectType(e.target.value)}
                                    className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
                                >
                                    <option value="renovation">Renovation</option>
                                    <option value="new_construction">New Construction</option>
                                    <option value="inspection">Inspection</option>
                                    <option value="appraisal">Appraisal</option>
                                    <option value="design">Design</option>
                                </select>
                            </div>
                        </div>

                        {/* Custom Prompt */}
                        <div className="mb-6">
                            <label className="block text-sm font-medium text-gray-700 mb-1">
                                Custom Instructions (Optional)
                            </label>
                            <textarea
                                value={userPrompt}
                                onChange={(e) => setUserPrompt(e.target.value)}
                                placeholder="E.g., Focus on lighting fixtures, ignore furniture..."
                                rows={3}
                                className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
                            />
                        </div>

                        {/* Analyze Button */}
                        <button
                            onClick={handleAnalyze}
                            disabled={selectedImages.length === 0 || isLoading}
                            className={`
                w-full py-3 px-4 rounded-lg font-semibold text-white
                transition-colors flex items-center justify-center gap-2
                ${selectedImages.length === 0 || isLoading
                                    ? 'bg-gray-400 cursor-not-allowed'
                                    : 'bg-blue-600 hover:bg-blue-700'
                                }
              `}
                        >
                            {isLoading ? (
                                <>
                                    <Loader className="w-5 h-5 animate-spin" />
                                    Analyzing ({selectedImages.length} image{selectedImages.length > 1 ? 's' : ''})...
                                </>
                            ) : (
                                <>
                                    <TrendingUp className="w-5 h-5" />
                                    Analyze Room ({selectedImages.length} image{selectedImages.length > 1 ? 's' : ''})
                                </>
                            )}
                        </button>

                        {/* Loading State */}
                        {isLoading && (
                            <div className="mt-4 p-4 bg-blue-50 rounded-lg border border-blue-200">
                                <div className="flex items-start gap-3">
                                    <Loader className="w-5 h-5 text-blue-600 animate-spin mt-0.5" />
                                    <div className="flex-1">
                                        <div className="font-medium text-blue-900">Processing your images...</div>
                                        <div className="text-sm text-blue-700 mt-1">
                                            <div>✓ Extracting dimensions using reference objects</div>
                                            <div>✓ Detecting safety hazards (100+ categories)</div>
                                            <div>✓ Cataloging objects and materials</div>
                                            <div>✓ Analyzing color palette with paint matches</div>
                                            <div>✓ Identifying renovation opportunities</div>
                                            <div className="mt-2 text-xs text-blue-600">
                                                Using context caching for 97% cost reduction
                                            </div>
                                        </div>
                                    </div>
                                </div>
                            </div>
                        )}

                        {/* Error State */}
                        {error && (
                            <div className="mt-4 p-4 bg-red-50 rounded-lg border border-red-200">
                                <div className="flex items-start gap-3">
                                    <AlertCircle className="w-5 h-5 text-red-600 mt-0.5" />
                                    <div>
                                        <div className="font-medium text-red-900">Analysis Failed</div>
                                        <div className="text-sm text-red-700 mt-1">{error}</div>
                                    </div>
                                </div>
                            </div>
                        )}

                        {/* Info Box */}
                        <div className="mt-6 p-4 bg-gray-50 rounded-lg border border-gray-200">
                            <h3 className="font-semibold text-gray-900 mb-2">What You'll Get:</h3>
                            <ul className="space-y-1 text-sm text-gray-600">
                                <li>✓ <strong>Dimensions:</strong> Room measurements using AI reference detection</li>
                                <li>✓ <strong>Hazards:</strong> Safety issues by severity (CRITICAL/HIGH/MODERATE/LOW)</li>
                                <li>✓ <strong>Objects:</strong> 30-50 objects with condition, material, value estimates</li>
                                <li>✓ <strong>Materials:</strong> 10-20 materials with Benjamin Moore/Sherwin-Williams paint matches</li>
                                <li>✓ <strong>Colors:</strong> 7 dominant colors with hex codes and paint matches</li>
                                <li>✓ <strong>Opportunities:</strong> Renovation projects with ROI, cost, time estimates</li>
                                <li>✓ <strong>Storage:</strong> All data auto-saved to database (89+ rows per analysis)</li>
                            </ul>
                        </div>
                    </div>
                ) : (
                    /* Results Section */
                    <div>
                        {/* Success Banner */}
                        <div className="mb-6 p-4 bg-green-50 rounded-lg border border-green-200">
                            <div className="flex items-start gap-3">
                                <CheckCircle2 className="w-5 h-5 text-green-600 mt-0.5" />
                                <div className="flex-1">
                                    <div className="font-medium text-green-900">Analysis Complete!</div>
                                    <div className="text-sm text-green-700 mt-1">
                                        Analyzed {analysis.image_count} image{analysis.image_count > 1 ? 's' : ''}
                                        {analysis.storage_summary && (
                                            <> • Saved {analysis.storage_summary.total_normalized_rows} rows to database</>
                                        )}
                                    </div>
                                    <div className="text-xs text-green-600 mt-1">
                                        Session ID: {analysis.session_id}
                                    </div>
                                </div>
                            </div>
                        </div>

                        {/* Analysis Results */}
                        <ComprehensiveAnalysisView analysis={analysis} />
                    </div>
                )}
            </div>
        </div>
    );
}
