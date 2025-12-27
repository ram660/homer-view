/**
 * ResultsDisplay - Workflow results viewer with DIY Guide export
 *
 * Features:
 * - Before/After image comparison
 * - Product grid for Shop the Look
 * - Analysis data display (dimensions, materials, spatial analysis)
 * - Code execution results visibility
 * - "Get DIY Guide" button with data preview
 * - Loading and error states
 */

import React, { useState } from 'react';
import {
    FileText,
    ArrowRight,
    Loader2,
    ExternalLink,
    DollarSign,
    Package,
    Ruler,
    Layers,
    Code,
    ChevronDown,
    ChevronUp,
    CheckCircle,
    Image as ImageIcon
} from 'lucide-react';
import { StudioWorkflow } from './WorkflowSelector';

interface AnalysisData {
    dimensions?: {
        room_length_m?: number;
        room_width_m?: number;
        ceiling_height_m?: number;
        floor_area_m2?: number;
        measurement_confidence?: number;
    };
    materials?: Array<{
        surface: string;
        material: string;
        color: string;
        finish: string;
        quantity?: number;
        calculation_code?: string;
        calculation_result?: string;
    }>;
    spatial_analysis?: {
        room_type?: string;
        architectural_style?: string;
        condition_summary?: string;
    };
    objects?: Array<{
        name: string;
        location: string;
        condition: string;
    }>;
}

interface ResultsDisplayProps {
    workflow: StudioWorkflow | null;
    originalImage: string | null;
    resultImage: string | null;
    products?: any[];
    analysisData?: AnalysisData | null;
    isExporting?: boolean;
    onExportToGuide?: () => void;
}

export const ResultsDisplay: React.FC<ResultsDisplayProps> = ({
    workflow,
    originalImage,
    resultImage,
    products = [],
    analysisData = null,
    isExporting = false,
    onExportToGuide,
}) => {
    const [showAnalysis, setShowAnalysis] = useState(true);
    const [showCodeDetails, setShowCodeDetails] = useState<Record<number, boolean>>({});
    const [showDataPreview, setShowDataPreview] = useState(false);

    // No results yet
    if (!resultImage && products.length === 0) {
        return null;
    }

    const toggleCodeDetails = (index: number) => {
        setShowCodeDetails(prev => ({
            ...prev,
            [index]: !prev[index]
        }));
    };

    // Product results (Shop the Look)
    if (products.length > 0) {
        return (
            <div className="space-y-4">
                <h3 className="text-lg font-semibold text-gray-900">
                    Found {products.length} Products
                </h3>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                    {products.map((product, index) => (
                        <div
                            key={index}
                            className="bg-white border border-gray-200 rounded-xl p-4 hover:shadow-lg transition-shadow"
                        >
                            {product.image_url && (
                                <img
                                    src={product.image_url}
                                    alt={product.name}
                                    className="w-full h-48 object-cover rounded-lg mb-3"
                                />
                            )}
                            <h4 className="font-semibold text-gray-900">{product.name}</h4>
                            <p className="text-sm text-gray-600 mt-1">{product.description}</p>
                            <div className="flex items-center justify-between mt-3">
                                <div className="flex items-center gap-2">
                                    <DollarSign className="w-4 h-4 text-green-600" />
                                    <span className="font-bold text-gray-900">{product.price}</span>
                                </div>
                                {product.url && (
                                    <a
                                        href={product.url}
                                        target="_blank"
                                        rel="noopener noreferrer"
                                        className="flex items-center gap-1 text-blue-600 hover:text-blue-700 text-sm font-medium"
                                    >
                                        View
                                        <ExternalLink className="w-4 h-4" />
                                    </a>
                                )}
                            </div>
                        </div>
                    ))}
                </div>
            </div>
        );
    }

    // Image transformation results
    return (
        <div className="space-y-6">
            {/* Before/After Images */}
            <div className="grid grid-cols-2 gap-4">
                {originalImage && (
                    <div className="space-y-2">
                        <h3 className="font-semibold text-gray-900">Original</h3>
                        <img
                            src={originalImage}
                            alt="Original"
                            className="w-full rounded-lg border-2 border-gray-200"
                        />
                    </div>
                )}
                {resultImage && (
                    <div className="space-y-2">
                        <h3 className="font-semibold text-gray-900">Result</h3>
                        <img
                            src={resultImage}
                            alt="Result"
                            className="w-full rounded-lg border-2 border-gray-200"
                        />
                    </div>
                )}
            </div>

            {/* Analysis Data Display */}
            {analysisData && (
                <div className="bg-white border-2 border-gray-200 rounded-xl overflow-hidden">
                    <button
                        onClick={() => setShowAnalysis(!showAnalysis)}
                        className="w-full px-6 py-4 flex items-center justify-between bg-gradient-to-r from-blue-50 to-purple-50 hover:from-blue-100 hover:to-purple-100 transition-colors"
                    >
                        <div className="flex items-center gap-3">
                            <Layers className="w-5 h-5 text-blue-600" />
                            <h3 className="text-lg font-semibold text-gray-900">
                                AI Analysis Results
                            </h3>
                            <span className="text-sm text-gray-600">
                                (Powered by Gemini 2.5 Flash)
                            </span>
                        </div>
                        {showAnalysis ? (
                            <ChevronUp className="w-5 h-5 text-gray-600" />
                        ) : (
                            <ChevronDown className="w-5 h-5 text-gray-600" />
                        )}
                    </button>

                    {showAnalysis && (
                        <div className="p-6 space-y-6">
                            {/* Dimensions */}
                            {analysisData.dimensions && (
                                <div className="space-y-3">
                                    <div className="flex items-center gap-2">
                                        <Ruler className="w-4 h-4 text-blue-600" />
                                        <h4 className="font-semibold text-gray-900">Room Dimensions</h4>
                                        {analysisData.dimensions.measurement_confidence && (
                                            <span className="text-xs bg-green-100 text-green-700 px-2 py-1 rounded-full">
                                                {Math.round(analysisData.dimensions.measurement_confidence * 100)}% confidence
                                            </span>
                                        )}
                                    </div>
                                    <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                                        {analysisData.dimensions.room_length_m && (
                                            <div className="bg-gray-50 rounded-lg p-3">
                                                <div className="text-xs text-gray-600">Length</div>
                                                <div className="text-lg font-bold text-gray-900">
                                                    {analysisData.dimensions.room_length_m.toFixed(2)}m
                                                </div>
                                            </div>
                                        )}
                                        {analysisData.dimensions.room_width_m && (
                                            <div className="bg-gray-50 rounded-lg p-3">
                                                <div className="text-xs text-gray-600">Width</div>
                                                <div className="text-lg font-bold text-gray-900">
                                                    {analysisData.dimensions.room_width_m.toFixed(2)}m
                                                </div>
                                            </div>
                                        )}
                                        {analysisData.dimensions.ceiling_height_m && (
                                            <div className="bg-gray-50 rounded-lg p-3">
                                                <div className="text-xs text-gray-600">Height</div>
                                                <div className="text-lg font-bold text-gray-900">
                                                    {analysisData.dimensions.ceiling_height_m.toFixed(2)}m
                                                </div>
                                            </div>
                                        )}
                                        {analysisData.dimensions.floor_area_m2 && (
                                            <div className="bg-gray-50 rounded-lg p-3">
                                                <div className="text-xs text-gray-600">Floor Area</div>
                                                <div className="text-lg font-bold text-gray-900">
                                                    {analysisData.dimensions.floor_area_m2.toFixed(2)}m²
                                                </div>
                                            </div>
                                        )}
                                    </div>
                                </div>
                            )}

                            {/* Spatial Analysis */}
                            {analysisData.spatial_analysis && (
                                <div className="space-y-3">
                                    <h4 className="font-semibold text-gray-900">Spatial Analysis</h4>
                                    <div className="grid grid-cols-1 md:grid-cols-3 gap-3">
                                        {analysisData.spatial_analysis.room_type && (
                                            <div className="bg-blue-50 rounded-lg p-3">
                                                <div className="text-xs text-blue-600 font-medium">Room Type</div>
                                                <div className="text-sm text-gray-900 mt-1">
                                                    {analysisData.spatial_analysis.room_type}
                                                </div>
                                            </div>
                                        )}
                                        {analysisData.spatial_analysis.architectural_style && (
                                            <div className="bg-purple-50 rounded-lg p-3">
                                                <div className="text-xs text-purple-600 font-medium">Style</div>
                                                <div className="text-sm text-gray-900 mt-1">
                                                    {analysisData.spatial_analysis.architectural_style}
                                                </div>
                                            </div>
                                        )}
                                        {analysisData.spatial_analysis.condition_summary && (
                                            <div className="bg-green-50 rounded-lg p-3">
                                                <div className="text-xs text-green-600 font-medium">Condition</div>
                                                <div className="text-sm text-gray-900 mt-1">
                                                    {analysisData.spatial_analysis.condition_summary}
                                                </div>
                                            </div>
                                        )}
                                    </div>
                                </div>
                            )}

                            {/* Materials with Code Execution */}
                            {analysisData.materials && analysisData.materials.length > 0 && (
                                <div className="space-y-3">
                                    <div className="flex items-center gap-2">
                                        <Package className="w-4 h-4 text-purple-600" />
                                        <h4 className="font-semibold text-gray-900">Materials Detected</h4>
                                    </div>
                                    <div className="space-y-3">
                                        {analysisData.materials.map((material, index) => (
                                            <div key={index} className="border border-gray-200 rounded-lg p-4 space-y-2">
                                                <div className="flex items-start justify-between">
                                                    <div className="flex-1">
                                                        <div className="font-medium text-gray-900">{material.surface}</div>
                                                        <div className="text-sm text-gray-600 mt-1">
                                                            {material.material} • {material.color} • {material.finish}
                                                        </div>
                                                        {material.quantity && (
                                                            <div className="text-sm text-gray-900 mt-2 font-medium">
                                                                Quantity: {material.quantity}
                                                            </div>
                                                        )}
                                                    </div>
                                                    {material.calculation_code && (
                                                        <button
                                                            onClick={() => toggleCodeDetails(index)}
                                                            className="flex items-center gap-1 text-xs bg-green-100 text-green-700 px-2 py-1 rounded-full hover:bg-green-200 transition-colors"
                                                        >
                                                            <Code className="w-3 h-3" />
                                                            {showCodeDetails[index] ? 'Hide' : 'Show'} Code
                                                        </button>
                                                    )}
                                                </div>

                                                {/* Code Execution Display */}
                                                {material.calculation_code && showCodeDetails[index] && (
                                                    <div className="mt-3 space-y-2">
                                                        <div className="bg-gray-900 rounded-lg p-3 overflow-x-auto">
                                                            <div className="text-xs text-green-400 mb-2">
                                                                # Python Code (executed by Gemini)
                                                            </div>
                                                            <pre className="text-xs text-gray-100 font-mono">
                                                                {material.calculation_code}
                                                            </pre>
                                                        </div>
                                                        {material.calculation_result && (
                                                            <div className="bg-blue-50 rounded-lg p-3">
                                                                <div className="text-xs text-blue-600 font-medium mb-1">
                                                                    Execution Result:
                                                                </div>
                                                                <div className="text-sm text-gray-900 font-mono">
                                                                    {material.calculation_result}
                                                                </div>
                                                            </div>
                                                        )}
                                                        <div className="flex items-center gap-2 text-xs text-gray-600">
                                                            <CheckCircle className="w-3 h-3 text-green-600" />
                                                            Calculated using Gemini Code Execution for accuracy
                                                        </div>
                                                    </div>
                                                )}
                                            </div>
                                        ))}
                                    </div>
                                </div>
                            )}

                            {/* Objects Detected */}
                            {analysisData.objects && analysisData.objects.length > 0 && (
                                <div className="space-y-3">
                                    <h4 className="font-semibold text-gray-900">Objects Detected</h4>
                                    <div className="flex flex-wrap gap-2">
                                        {analysisData.objects.map((obj, index) => (
                                            <div
                                                key={index}
                                                className="bg-gray-100 rounded-lg px-3 py-2 text-sm"
                                            >
                                                <span className="font-medium text-gray-900">{obj.name}</span>
                                                <span className="text-gray-600 mx-2">•</span>
                                                <span className="text-gray-600">{obj.location}</span>
                                                {obj.condition && (
                                                    <>
                                                        <span className="text-gray-600 mx-2">•</span>
                                                        <span className={`
                                                            ${obj.condition === 'good' ? 'text-green-600' : ''}
                                                            ${obj.condition === 'fair' ? 'text-yellow-600' : ''}
                                                            ${obj.condition === 'poor' ? 'text-red-600' : ''}
                                                        `}>
                                                            {obj.condition}
                                                        </span>
                                                    </>
                                                )}
                                            </div>
                                        ))}
                                    </div>
                                </div>
                            )}
                        </div>
                    )}
                </div>
            )}

            {/* Get DIY Guide Button with Data Preview */}
            {resultImage && originalImage && workflow && onExportToGuide && (
                <div className="bg-gradient-to-r from-blue-50 to-purple-50 rounded-xl border-2 border-blue-200 overflow-hidden">
                    <div className="p-6">
                        <div className="flex items-center justify-between">
                            <div className="flex-1">
                                <div className="flex items-center gap-2 mb-2">
                                    <FileText className="w-5 h-5 text-blue-600" />
                                    <h3 className="text-lg font-semibold text-gray-900">
                                        Ready for the next step?
                                    </h3>
                                </div>
                                <p className="text-gray-600 text-sm">
                                    Generate a complete DIY guide with step-by-step instructions, materials list, and cost estimates based on your transformation.
                                </p>
                            </div>
                            <button
                                onClick={onExportToGuide}
                                disabled={isExporting}
                                className="ml-6 px-6 py-3 bg-gradient-to-r from-blue-600 to-purple-600 text-white rounded-lg font-semibold hover:from-blue-700 hover:to-purple-700 transition-all duration-200 flex items-center gap-2 disabled:opacity-50 disabled:cursor-not-allowed shadow-lg hover:shadow-xl"
                            >
                                {isExporting ? (
                                    <>
                                        <Loader2 className="w-5 h-5 animate-spin" />
                                        Exporting...
                                    </>
                                ) : (
                                    <>
                                        Get DIY Guide
                                        <ArrowRight className="w-5 h-5" />
                                    </>
                                )}
                            </button>
                        </div>

                        {/* Data Preview Toggle */}
                        <button
                            onClick={() => setShowDataPreview(!showDataPreview)}
                            className="mt-4 text-sm text-blue-600 hover:text-blue-700 flex items-center gap-1"
                        >
                            {showDataPreview ? (
                                <>
                                    <ChevronUp className="w-4 h-4" />
                                    Hide data preview
                                </>
                            ) : (
                                <>
                                    <ChevronDown className="w-4 h-4" />
                                    Show what data will be passed
                                </>
                            )}
                        </button>
                    </div>

                    {/* Data Preview */}
                    {showDataPreview && (
                        <div className="bg-white border-t-2 border-blue-200 p-6 space-y-4">
                            <h4 className="font-semibold text-gray-900 mb-3">
                                Data that will be sent to DIY Guide:
                            </h4>

                            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                                {/* Images */}
                                <div className="space-y-2">
                                    <div className="flex items-center gap-2 text-sm font-medium text-gray-700">
                                        <ImageIcon className="w-4 h-4" />
                                        Images (2)
                                    </div>
                                    <div className="grid grid-cols-2 gap-2">
                                        <div className="relative group">
                                            <img
                                                src={originalImage}
                                                alt="Original"
                                                className="w-full h-20 object-cover rounded border border-gray-200"
                                            />
                                            <div className="absolute inset-0 bg-black bg-opacity-0 group-hover:bg-opacity-50 transition-opacity rounded flex items-center justify-center">
                                                <span className="text-white text-xs opacity-0 group-hover:opacity-100">
                                                    Original
                                                </span>
                                            </div>
                                        </div>
                                        <div className="relative group">
                                            <img
                                                src={resultImage}
                                                alt="Transformed"
                                                className="w-full h-20 object-cover rounded border border-gray-200"
                                            />
                                            <div className="absolute inset-0 bg-black bg-opacity-0 group-hover:bg-opacity-50 transition-opacity rounded flex items-center justify-center">
                                                <span className="text-white text-xs opacity-0 group-hover:opacity-100">
                                                    Transformed
                                                </span>
                                            </div>
                                        </div>
                                    </div>
                                </div>

                                {/* Workflow Info */}
                                <div className="space-y-2">
                                    <div className="text-sm font-medium text-gray-700">Workflow Details</div>
                                    <div className="bg-gray-50 rounded p-3 space-y-1 text-sm">
                                        <div>
                                            <span className="text-gray-600">Type:</span>{' '}
                                            <span className="font-medium text-gray-900">{workflow.name}</span>
                                        </div>
                                        <div>
                                            <span className="text-gray-600">ID:</span>{' '}
                                            <span className="font-mono text-xs text-gray-900">{workflow.id}</span>
                                        </div>
                                    </div>
                                </div>
                            </div>

                            {/* Analysis Summary */}
                            {analysisData && (
                                <div className="space-y-2">
                                    <div className="text-sm font-medium text-gray-700">Analysis Data</div>
                                    <div className="bg-gray-50 rounded p-3 space-y-2 text-sm">
                                        {analysisData.dimensions && (
                                            <div className="flex items-center gap-2">
                                                <CheckCircle className="w-4 h-4 text-green-600" />
                                                <span className="text-gray-900">
                                                    Room dimensions ({analysisData.dimensions.floor_area_m2?.toFixed(1)}m²)
                                                </span>
                                            </div>
                                        )}
                                        {analysisData.materials && analysisData.materials.length > 0 && (
                                            <div className="flex items-center gap-2">
                                                <CheckCircle className="w-4 h-4 text-green-600" />
                                                <span className="text-gray-900">
                                                    {analysisData.materials.length} materials detected
                                                </span>
                                            </div>
                                        )}
                                        {analysisData.spatial_analysis && (
                                            <div className="flex items-center gap-2">
                                                <CheckCircle className="w-4 h-4 text-green-600" />
                                                <span className="text-gray-900">
                                                    Spatial analysis ({analysisData.spatial_analysis.room_type})
                                                </span>
                                            </div>
                                        )}
                                        {analysisData.objects && analysisData.objects.length > 0 && (
                                            <div className="flex items-center gap-2">
                                                <CheckCircle className="w-4 h-4 text-green-600" />
                                                <span className="text-gray-900">
                                                    {analysisData.objects.length} objects identified
                                                </span>
                                            </div>
                                        )}
                                    </div>
                                </div>
                            )}

                            <div className="text-xs text-gray-600 bg-blue-50 rounded p-3 border border-blue-200">
                                💡 <strong>Tip:</strong> All this data will be used by Gemini to generate accurate material calculations,
                                building code compliance checks, and cost estimates in your DIY guide.
                            </div>
                        </div>
                    )}
                </div>
            )}
        </div>
    );
};

