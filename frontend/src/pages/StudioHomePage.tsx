/**
 * StudioHomePage - AI-Powered Home Design Studio (Refactored)
 * 
 * Simplified version using extracted components:
 * - WorkflowSelector: Three-tier workflow grid
 * - ImageUploadZone: Drag-and-drop upload
 * - WorkflowParameterPanel: Dynamic parameter inputs
 * - ResultsDisplay: Results viewer with DIY Guide export
 */

import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { AppShell } from '../components/layout/AppShell';
import { BeforeAfterView } from '../components/transformation/BeforeAfterView';
import { useProjectFlow } from '../contexts/ProjectFlowContext';
import {
    WorkflowSelector,
    ImageUploadZone,
    WorkflowParameterPanel,
    ResultsDisplay,
    StudioWorkflow,
} from '../components/studio';
import {
    Home,
    Trash2,
    Palette,
    Sparkles,
    PencilRuler,
    Cloud,
    Target,
    ShoppingBag,
    ArrowLeftRight,
    Wand2,
    Loader2,
    TrendingUp,
} from 'lucide-react';
import { ErrorBoundary } from '../components/shared';

// Workflow Definitions
const WORKFLOWS: StudioWorkflow[] = [
    // FOUNDATION TIER
    { id: 'virtual-staging', name: 'Virtual Staging', description: 'Add furniture to empty rooms', icon: Home, tier: 'foundation', endpoint: '/studio/virtual-staging', requiresImage: true },
    { id: 'unstaging', name: 'Unstaging', description: 'Remove furniture from rooms', icon: Trash2, tier: 'foundation', endpoint: '/studio/unstaging', requiresImage: true },
    { id: 'material-swap', name: 'Material Swap', description: 'Change floors, walls, countertops', icon: Palette, tier: 'foundation', endpoint: '/studio/material-swap', requiresImage: true },
    { id: 'fill-spaces', name: 'Fill Spaces', description: 'Complete unfinished areas', icon: Sparkles, tier: 'foundation', endpoint: '/studio/fill-spaces', requiresImage: true },

    // WORKFLOWS TIER
    { id: 'sketch-to-render', name: 'Sketch to Render', description: 'Transform sketches to realistic images', icon: PencilRuler, tier: 'workflows', endpoint: '/studio/sketch-to-render', requiresImage: true },
    { id: 'sky-colors', name: 'Sky Colors', description: 'Change sky mood and lighting', icon: Cloud, tier: 'workflows', endpoint: '/studio/sky-colors', requiresImage: true },
    { id: 'precision-edit', name: 'Precision Edit', description: 'Mask-based targeted changes', icon: Target, tier: 'workflows', endpoint: '/studio/precision-edit', requiresImage: true, requiresMask: true },

    // UTILITIES TIER
    { id: 'shop-the-look', name: 'Shop the Look', description: 'Find furniture from staged images', icon: ShoppingBag, tier: 'utilities', endpoint: '/sourcing/furniture-finder', requiresImage: true },
    { id: 'compare-products', name: 'Compare Products', description: 'Multi-URL product comparison', icon: TrendingUp, tier: 'utilities', endpoint: '/sourcing/multi-url-compare', requiresImage: false },
    { id: 'before-after', name: 'Before/After', description: 'Compare original vs transformed', icon: ArrowLeftRight, tier: 'utilities', endpoint: null, requiresImage: true },
];

function StudioHomePageContent() {
    const navigate = useNavigate();
    const { exportToGuide } = useProjectFlow();

    // State
    const [uploadedImage, setUploadedImage] = useState<string | null>(null);
    const [resultImage, setResultImage] = useState<string | null>(null);
    const [selectedWorkflow, setSelectedWorkflow] = useState<StudioWorkflow | null>(null);
    const [isProcessing, setIsProcessing] = useState(false);
    const [workflowParams, setWorkflowParams] = useState<any>({});
    const [products, setProducts] = useState<any[]>([]);
    const [showComparison, setShowComparison] = useState(false);
    const [analysisData, setAnalysisData] = useState<any>(null);
    const [isExportingToGuide, setIsExportingToGuide] = useState(false);

    // Handlers
    const handleImageUpload = (imageDataUrl: string) => {
        setUploadedImage(imageDataUrl);
        setResultImage(null);
        setProducts([]);
    };

    const handleImageRemove = () => {
        setUploadedImage(null);
        setResultImage(null);
        setProducts([]);
        setSelectedWorkflow(null);
    };

    const handleWorkflowSelect = (workflow: StudioWorkflow) => {
        if (workflow.comingSoon) return;

        if (workflow.id === 'before-after') {
            setShowComparison(!showComparison);
            return;
        }

        setSelectedWorkflow(workflow);
        setWorkflowParams({});
    };

    const handleRunWorkflow = async () => {
        if (!selectedWorkflow || !uploadedImage) return;

        setIsProcessing(true);

        try {
            const formData = new FormData();

            // Convert base64 to blob
            const response = await fetch(uploadedImage);
            const blob = await response.blob();
            formData.append('image', blob, 'upload.jpg');

            // Add workflow-specific parameters
            Object.keys(workflowParams).forEach(key => {
                formData.append(key, workflowParams[key]);
            });

            const API_BASE = (import.meta as any).env?.VITE_API_URL || 'http://localhost:8000/api/v1';
            const endpoint = `${API_BASE}${selectedWorkflow.endpoint}`;

            const res = await fetch(endpoint, {
                method: 'POST',
                body: formData,
            });

            if (!res.ok) throw new Error('Workflow failed');

            const data = await res.json();

            // Handle different workflow responses
            if (selectedWorkflow.tier === 'utilities' && selectedWorkflow.id === 'shop-the-look') {
                setProducts(data.products || []);
            } else {
                setResultImage(data.result_image || data.image_url);
                setAnalysisData(data.analysis || data.room_analysis || null);
            }

        } catch (error) {
            console.error('Workflow error:', error);
            alert('Workflow failed. Please try again.');
        } finally {
            setIsProcessing(false);
        }
    };

    const handleExportToGuide = async () => {
        if (!uploadedImage || !resultImage || !selectedWorkflow) {
            alert('Please complete a transformation first');
            return;
        }

        setIsExportingToGuide(true);

        try {
            const studioResult = {
                originalImageUrl: uploadedImage,
                transformedImageUrl: resultImage,
                workflowType: selectedWorkflow.id,
                workflowParams: workflowParams,
                analysis: analysisData,
                metadata: { timestamp: Date.now() },
            };

            const guideSession = await exportToGuide(studioResult);
            navigate(`/dashboard/unified-plan?session=${guideSession.guideSessionId}`);
        } catch (error) {
            console.error('Export to Guide failed:', error);
            alert('Failed to export to DIY Guide. Please try again.');
        } finally {
            setIsExportingToGuide(false);
        }
    };

    // Render
    return (
        <AppShell>
            <div className="max-w-7xl mx-auto px-4 py-8 space-y-8">

                {/* Header */}
                <div className="text-center space-y-2">
                    <h1 className="text-4xl font-bold text-gray-900 flex items-center justify-center gap-3">
                        <Wand2 className="w-10 h-10 text-blue-500" />
                        AI-Powered Design Studio
                    </h1>
                    <p className="text-lg text-gray-600">
                        Transform your space with professional-grade AI workflows
                    </p>
                </div>

                {/* Image Upload */}
                <ImageUploadZone
                    uploadedImage={uploadedImage}
                    onImageUpload={handleImageUpload}
                    onImageRemove={handleImageRemove}
                    disabled={isProcessing}
                />

                {/* Before/After Comparison */}
                {showComparison && uploadedImage && resultImage && (
                    <div className="bg-white rounded-xl border-2 border-gray-200 p-6">
                        <h3 className="text-lg font-semibold text-gray-900 mb-4">
                            Before/After Comparison
                        </h3>
                        <BeforeAfterView
                            beforeImage={uploadedImage}
                            afterImage={resultImage}
                        />
                    </div>
                )}

                {/* Workflow Selector */}
                {!showComparison && (
                    <div className="bg-white rounded-xl border-2 border-gray-200 p-6">
                        <h3 className="text-lg font-semibold text-gray-900 mb-4">
                            Select a Workflow
                        </h3>
                        <WorkflowSelector
                            workflows={WORKFLOWS}
                            selectedWorkflow={selectedWorkflow}
                            onSelectWorkflow={handleWorkflowSelect}
                            disabled={isProcessing}
                        />
                    </div>
                )}

                {/* Workflow Parameters & Run Button */}
                {selectedWorkflow && selectedWorkflow.requiresImage && selectedWorkflow.id !== 'before-after' && (
                    <div className="bg-white rounded-xl border-2 border-gray-200 p-6 space-y-4">
                        <h3 className="text-lg font-semibold text-gray-900">
                            {selectedWorkflow.name} Settings
                        </h3>

                        <WorkflowParameterPanel
                            workflow={selectedWorkflow}
                            params={workflowParams}
                            onParamsChange={setWorkflowParams}
                            disabled={isProcessing}
                        />

                        <button
                            onClick={handleRunWorkflow}
                            disabled={isProcessing || !uploadedImage}
                            className="w-full px-6 py-3 bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:bg-gray-400 disabled:cursor-not-allowed transition-colors font-medium"
                        >
                            {isProcessing ? (
                                <span className="flex items-center justify-center gap-2">
                                    <Loader2 className="w-5 h-5 animate-spin" />
                                    Processing...
                                </span>
                            ) : (
                                `Run ${selectedWorkflow.name}`
                            )}
                        </button>
                    </div>
                )}

                {/* Results Display */}
                {!showComparison && (
                    <ResultsDisplay
                        workflow={selectedWorkflow}
                        originalImage={uploadedImage}
                        resultImage={resultImage}
                        products={products}
                        analysisData={analysisData}
                        isExporting={isExportingToGuide}
                        onExportToGuide={handleExportToGuide}
                    />
                )}

            </div>
        </AppShell>
    );
}

// Wrap with ErrorBoundary for production error handling
export default function StudioHomePage() {
    return (
        <ErrorBoundary showDetails={import.meta.env.DEV}>
            <StudioHomePageContent />
        </ErrorBoundary>
    );
}
