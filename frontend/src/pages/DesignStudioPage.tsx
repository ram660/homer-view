/**
 * DesignStudioPage - Unified Professional Design Studio
 * 
 * Complete home design transformation platform with:
 * - Canvas-based inline editing with mask painting
 * - Before/After comparison slider
 * - Reference images for style guidance
 * - AI-powered cost analysis & recommendations
 * - Product links & YouTube tutorials
 * - Variations generation with different materials/colors
 * - DIY Guide integration
 * - Project saving & history
 */

import React, { useState, useRef, useEffect } from 'react';
import { TopNavigation } from '../components/layout/TopNavigation';
import { BeforeAfterView } from '../components/transformation/BeforeAfterView';
import { TransformationProgress, ProgressStep } from '../components/design-studio/TransformationProgress';
import { AnalysisCards } from '../components/design-studio/AnalysisCards';
import { useTransformation } from '../hooks/useTransformation';
import {
  Paintbrush,
  Eraser,
  Download,
  Upload,
  Sparkles,
  Image as ImageIcon,
  Sliders,
  RefreshCw,
  ZoomIn,
  ZoomOut,
  Home,
  Droplet,
  Hammer,
  TreeDeciduous,
  Palette,
  Wand2,
  Save,
  History,
  Menu,
  X,
  Grid3x3,
  DollarSign,
  ShoppingBag,
  Youtube,
  Play,
  ExternalLink,
  ArrowLeftRight,
  Layers,
  Loader,
  TrendingUp,
  Package,
  Clock,
  Search,
} from 'lucide-react';
import type { TransformationCostAnalysis } from '../types';

interface MaskPoint {
  x: number;
  y: number;
}

interface HistoryNode {
  id: string;
  imageUrl: string;
  prompt: string;
  timestamp: number;
  parent?: string;
}

const PRESET_PROMPTS = {
  kitchen: {
    modernWhite: 'Modern white kitchen with marble countertops and stainless steel appliances',
    farmhouseSink: 'Farmhouse kitchen with apron sink and shaker cabinets',
    industrialLoft: 'Industrial loft kitchen with exposed brick and black fixtures',
  },
  bathroom: {
    spalike: 'Spa-like bathroom with rainfall shower and natural stone tiles',
    modern: 'Modern minimalist bathroom with floating vanity and large mirror',
    vintage: 'Vintage bathroom with clawfoot tub and subway tiles',
  },
  exterior: {
    modernFarmhouse: 'Modern farmhouse exterior with black windows and board-and-batten siding',
    craftsman: 'Craftsman style exterior with stone accents and wide front porch',
    contemporary: 'Contemporary exterior with clean lines and metal siding',
  },
  landscaping: {
    lowMaintenance: 'Low-maintenance landscaping with native plants and gravel paths',
    lush: 'Lush garden with colorful flowers and curved walkways',
    modern: 'Modern minimalist landscaping with geometric planters',
  },
};

const formatCurrency = (value: any) => {
  const num = typeof value === 'number' ? value : Number(value);
  if (!Number.isFinite(num) || num <= 0) return '—';
  return `$${num.toLocaleString()}`;
};

const getYouTubeThumbnail = (video: any) => {
  const thumb = video?.thumbnail;
  if (typeof thumb === 'string' && thumb.trim()) return thumb;
  const videoId = video?.video_id || video?.videoId;
  if (typeof videoId === 'string' && videoId.trim()) {
    return `https://i.ytimg.com/vi/${videoId}/hqdefault.jpg`;
  }
  return '';
};

const getYouTubeUrl = (video: any) => {
  const url = video?.url;
  if (typeof url === 'string' && url.trim()) return url;
  const videoId = video?.video_id || video?.videoId;
  if (typeof videoId === 'string' && videoId.trim()) {
    return `https://www.youtube.com/watch?v=${videoId}`;
  }
  const q = video?.suggested_search || video?.title;
  if (typeof q === 'string' && q.trim()) {
    return `https://www.youtube.com/results?search_query=${encodeURIComponent(q)}`;
  }
  return '#';
};

const getProductLinksForMaterial = (productLinks: any, materialName: string) => {
  if (!productLinks || !materialName) return [];
  const direct = productLinks[materialName];
  if (Array.isArray(direct)) return direct;
  const keys = Object.keys(productLinks);
  const lower = materialName.toLowerCase();
  const matchKey = keys.find(k => k.toLowerCase() === lower) || keys.find(k => lower.includes(k.toLowerCase()) || k.toLowerCase().includes(lower));
  const fallback = matchKey ? productLinks[matchKey] : null;
  return Array.isArray(fallback) ? fallback : [];
};

const PROJECT_CATEGORIES = [
  { id: 'kitchen', label: 'Kitchen', icon: Home },
  { id: 'bathroom', label: 'Bathroom', icon: Droplet },
  { id: 'exterior', label: 'Exterior', icon: Hammer },
  { id: 'landscaping', label: 'Landscaping', icon: TreeDeciduous },
];

const CLASSIC_STYLES = [
  { id: 'modern', name: 'Modern', desc: 'Clean lines, minimalist' },
  { id: 'rustic', name: 'Rustic', desc: 'Warm, natural materials' },
  { id: 'coastal', name: 'Coastal', desc: 'Light, airy, beach-inspired' },
  { id: 'industrial', name: 'Industrial', desc: 'Urban loft aesthetic' },
  { id: 'traditional', name: 'Traditional', desc: 'Classic elegance' },
  { id: 'scandinavian', name: 'Scandinavian', desc: 'Functional, minimal' }
];


export const DesignStudioPage: React.FC = () => {
  // Initialize transformation hook
  const {
    isGenerating: isTransforming,
    progress: streamProgress,
    progressSteps,
    currentStepId,
    transform
  } = useTransformation();

  // Local UI progress + loading state (used for non-SSE endpoints like /design/studio)
  const [progressMessage, setProgress] = useState('');
  const [isStudioGenerating, setIsStudioGenerating] = useState(false);
  const isGenerating = isTransforming || isStudioGenerating;
  const progress = streamProgress || progressMessage;

  // State
  const [originalImage, setOriginalImage] = useState<string>('');
  const [currentImage, setCurrentImage] = useState<string>('');
  const [transformedImage, setTransformedImage] = useState<string | null>(null);
  const [prompt, setPrompt] = useState('');
  const [followUpPrompt, setFollowUpPrompt] = useState('');
  const [maskPath, setMaskPath] = useState<MaskPoint[]>([]);
  const [brushSize, setBrushSize] = useState(20);
  const [isDrawing, setIsDrawing] = useState(false);
  const [history, setHistory] = useState<HistoryNode[]>([]);
  const [currentHistoryId, setCurrentHistoryId] = useState<string | null>(null);
  const [referenceImages, setReferenceImages] = useState<File[]>([]);
  const [creativity, setCreativity] = useState(0.7);
  const [seed, setSeed] = useState<number | null>(null);
  const [selectedCategory, setSelectedCategory] = useState<string>('kitchen');
  const [selectedStyle, setSelectedStyle] = useState('modern');
  const [zoom, setZoom] = useState(1);
  const [showHistory, setShowHistory] = useState(true);
  const [showSidebar, setShowSidebar] = useState(true);
  const [variations, setVariations] = useState<string[]>([]);
  const [selectedVariation, setSelectedVariation] = useState<number | null>(null);
  const [isGeneratingVariations, setIsGeneratingVariations] = useState(false);
  const [selectedMaterial, setSelectedMaterial] = useState<string>('all');
  const [selectedColor, setSelectedColor] = useState<string>('original');
  const [editMode, setEditMode] = useState<'generate' | 'paint' | 'erase' | 'compare'>('generate');
  const [showBeforeAfter, setShowBeforeAfter] = useState(false);

  // Cost Analysis & Recommendations
  const [costAnalysis, setCostAnalysis] = useState<TransformationCostAnalysis | null>(null);
  const [isAnalyzingCosts, setIsAnalyzingCosts] = useState(false);

  // Spatial Analysis & Detection
  const [spatialAnalysis, setSpatialAnalysis] = useState<any>(null);
  const [detectedObjects, setDetectedObjects] = useState<any[]>([]);
  const [materialsDetected, setMaterialsDetected] = useState<any[]>([]);
  const [colorsDetected, setColorsDetected] = useState<any[]>([]);
  const [_transformationMetadata, setTransformationMetadata] = useState<any>(null);

  // Resizable panels state
  const [leftSidebarWidth, setLeftSidebarWidth] = useState(320);
  const [rightSidebarWidth, setRightSidebarWidth] = useState(400);
  const [activeBottomTab, setActiveBottomTab] = useState<'variations' | 'analysis' | 'recommendations' | 'workflow'>('variations');
  const [isResizingLeft, setIsResizingLeft] = useState(false);
  const [isResizingRight, setIsResizingRight] = useState(false);

  // Image file for API calls
  const [imageFile, setImageFile] = useState<File | null>(null);

  const canvasRef = useRef<HTMLCanvasElement>(null);
  const imageRef = useRef<HTMLImageElement>(null);
  const fileInputRef = useRef<HTMLInputElement>(null);
  const refImageInputRef = useRef<HTMLInputElement>(null);

  // Redraw canvas when image changes
  useEffect(() => {
    if (currentImage && imageRef.current && canvasRef.current) {
      const canvas = canvasRef.current;
      const ctx = canvas.getContext('2d');
      if (ctx) {
        ctx.clearRect(0, 0, canvas.width, canvas.height);
        setMaskPath([]);
      }
    }
  }, [currentImage]);

  // Canvas drawing for mask mode
  const startDrawing = (e: React.MouseEvent<HTMLCanvasElement>) => {
    if (editMode !== 'paint' && editMode !== 'erase') return;
    setIsDrawing(true);
    const canvas = canvasRef.current;
    if (!canvas) return;

    const rect = canvas.getBoundingClientRect();
    const scaleX = canvas.width / rect.width;
    const scaleY = canvas.height / rect.height;
    const x = (e.clientX - rect.left) * scaleX;
    const y = (e.clientY - rect.top) * scaleY;
    setMaskPath([{ x, y }]);
  };

  const draw = (e: React.MouseEvent<HTMLCanvasElement>) => {
    if (!isDrawing || (editMode !== 'paint' && editMode !== 'erase')) return;
    const canvas = canvasRef.current;
    if (!canvas) return;

    const rect = canvas.getBoundingClientRect();
    const scaleX = canvas.width / rect.width;
    const scaleY = canvas.height / rect.height;
    const x = (e.clientX - rect.left) * scaleX;
    const y = (e.clientY - rect.top) * scaleY;

    setMaskPath(prev => [...prev, { x, y }]);

    // Draw on canvas
    const ctx = canvas.getContext('2d');
    if (!ctx) return;

    ctx.strokeStyle = editMode === 'paint' ? 'rgba(147, 51, 234, 0.4)' : 'rgba(255, 255, 255, 0.8)';
    ctx.lineWidth = brushSize;
    ctx.lineCap = 'round';
    ctx.lineJoin = 'round';

    if (maskPath.length > 0) {
      const last = maskPath[maskPath.length - 1];
      ctx.beginPath();
      ctx.moveTo(last.x, last.y);
      ctx.lineTo(x, y);
      ctx.stroke();
    }
  };

  const stopDrawing = () => {
    setIsDrawing(false);
  };

  const clearMask = () => {
    setMaskPath([]);
    const canvas = canvasRef.current;
    if (canvas) {
      const ctx = canvas.getContext('2d');
      ctx?.clearRect(0, 0, canvas.width, canvas.height);
    }
  };

  const handleImageUpload = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;

    const reader = new FileReader();
    reader.onload = (event) => {
      const imageUrl = event.target?.result as string;
      setOriginalImage(imageUrl);
      setCurrentImage(imageUrl);
      setImageFile(file);
      setEditMode('generate');
      setShowBeforeAfter(false);
      setTransformedImage(null);
      setCostAnalysis(null);
      setVariations([]);
    };
    reader.readAsDataURL(file);
  };

  const handleTransform = async () => {
    if (!currentImage || !imageFile) return;

    try {
      // Build enhanced prompt with style and material preferences
      let enhancedPrompt = prompt || `Transform to ${selectedStyle} style`;
      if (selectedMaterial !== 'all') {
        enhancedPrompt += ` using ${selectedMaterial} materials`;
      }
      if (selectedColor !== 'original') {
        enhancedPrompt += ` with ${selectedColor} color palette`;
      }

      // Use the transformation hook for SSE streaming
      const result = await transform(imageFile, selectedStyle, enhancedPrompt);

      if (!result) {
        throw new Error('Transformation failed');
      }

      // Update UI with results
      setTransformedImage(result.transformedImage);
      setCurrentImage(result.transformedImage);
      setShowBeforeAfter(true);
      setEditMode('compare');

      // Store comprehensive metadata
      setSpatialAnalysis(result.spatialAnalysis || null);
      setDetectedObjects(result.objects || []);
      setMaterialsDetected(result.materials || []);

      // Set cost analysis from result
      if (result.costAnalysis) {
        setCostAnalysis(result.costAnalysis);
        setActiveBottomTab('analysis');
      }

      // Add to history
      const newNode: HistoryNode = {
        id: Date.now().toString(),
        imageUrl: result.transformedImage,
        prompt: enhancedPrompt,
        timestamp: Date.now(),
        parent: currentHistoryId || undefined,
      };

      setHistory(prev => [...prev, newNode]);
      setCurrentHistoryId(newNode.id);
    } catch (error) {
      console.error('\u274c Transformation failed:', error);
    }
  };

  const handleRefImageUpload = (e: React.ChangeEvent<HTMLInputElement>) => {
    const files = Array.from(e.target.files || []);
    setReferenceImages(prev => [...prev, ...files].slice(0, 2)); // Max 2 ref images
  };

  // Advanced mode generation with mask support (for inline editing)
  const handleAdvancedGenerate = async () => {
    setIsStudioGenerating(true);
    setProgress('Generating with advanced controls...');

    try {
      const formData = new FormData();
      formData.append('prompt', prompt);
      formData.append('creativity', creativity.toString());
      if (seed !== null) {
        formData.append('seed', seed.toString());
      }

      if (currentImage) {
        // Convert base64 to blob
        const blob = await fetch(currentImage).then(r => r.blob());
        formData.append('original_image', blob);

        if (maskPath.length > 0) {
          // Create mask image from canvas
          const maskCanvas = canvasRef.current;
          if (maskCanvas) {
            const maskBlob = await new Promise<Blob>((resolve) => {
              maskCanvas.toBlob((blob) => {
                resolve(blob!);
              });
            });
            formData.append('mask', maskBlob);
          }
        }
      }

      // Add reference images
      referenceImages.forEach((file, i) => {
        formData.append(`reference_${i}`, file);
      });

      // TODO: Update this endpoint when backend design studio API is ready
      const response = await fetch('/api/v1/design/studio', {
        method: 'POST',
        body: formData,
      });

      if (!response.ok) {
        throw new Error('Generation failed');
      }

      const data = await response.json();

      // Add to history
      const newNode: HistoryNode = {
        id: Date.now().toString(),
        imageUrl: data.image_url,
        prompt,
        timestamp: Date.now(),
        parent: currentHistoryId || undefined,
      };

      setHistory(prev => [...prev, newNode]);
      setCurrentHistoryId(newNode.id);
      setCurrentImage(data.image_url);
      clearMask();
      setProgress('Complete!');

    } catch (error) {
      console.error('Generation error:', error);
      setProgress('Generation failed.');
    } finally {
      setIsStudioGenerating(false);
    }
  };

  const handleConversationalEdit = async () => {
    if (!followUpPrompt.trim() || !currentImage) return;

    setIsStudioGenerating(true);
    setProgress('Applying changes...');

    try {
      const formData = new FormData();
      formData.append('prompt', followUpPrompt.trim());
      formData.append('creativity', creativity.toString());
      if (seed !== null) {
        formData.append('seed', seed.toString());
      }

      const blob = await fetch(currentImage).then(r => r.blob());
      const file = new File([blob], 'current.png', { type: blob.type || 'image/png' });
      formData.append('original_image', file);

      referenceImages.forEach((refFile, i) => {
        formData.append(`reference_${i}`, refFile);
      });

      const response = await fetch('/api/v1/design/studio', {
        method: 'POST',
        body: formData,
      });

      if (!response.ok) {
        throw new Error('Edit failed');
      }

      const data = await response.json();
      if (!data?.image_url) {
        throw new Error('No image returned');
      }

      const imageUrl = data.image_url as string;
      setTransformedImage(imageUrl);
      setCurrentImage(imageUrl);
      setShowBeforeAfter(true);
      setEditMode('compare');

      const newNode: HistoryNode = {
        id: Date.now().toString(),
        imageUrl,
        prompt: followUpPrompt.trim(),
        timestamp: Date.now(),
        parent: currentHistoryId || undefined,
      };

      setHistory(prev => [...prev, newNode]);
      setCurrentHistoryId(newNode.id);
      setFollowUpPrompt('');
      clearMask();
      setProgress('Complete!');
    } catch (error) {
      console.error('Conversational edit failed:', error);
      setProgress('Edit failed. Please try again.');
    } finally {
      setIsStudioGenerating(false);
    }
  };

  const handleGenerate = async () => {
    console.log('handleGenerate called', { editMode, prompt, currentImage: !!currentImage });

    if (editMode === 'paint' || editMode === 'erase') {
      // Inline editing with mask
      await handleAdvancedGenerate();
    } else {
      // Full transformation
      await handleTransform();
    }
  };

  const handleDownload = () => {
    if (!currentImage) return;

    const link = document.createElement('a');
    link.href = currentImage;
    link.download = `homeview-design-${Date.now()}.png`;
    link.click();
  };

  const handleGenerateVariations = async () => {
    if (!transformedImage) return;

    setIsGeneratingVariations(true);
    try {
      // Build variation prompt with current settings
      let variationPrompt = `Create similar design variations with different ${selectedColor} colors`;
      if (selectedMaterial !== 'all') {
        variationPrompt += ` and ${selectedMaterial} materials`;
      }
      variationPrompt += `, maintaining ${selectedStyle} style`;

      // Variations feature - create multiple similar transformations
      setProgress('Generating variations...');

      // For now, just create a placeholder message
      // TODO: Implement batch transformation endpoint in backend
      await new Promise(resolve => setTimeout(resolve, 1000));
      setProgress('Variations feature coming soon! Use the transform button multiple times with different settings.');

      // Placeholder - would call transform endpoint 4 times with slight variations
      // const variationUrls = [];
      // setVariations(variationUrls);
    } catch (error) {
      console.error('Variation generation failed:', error);
      setProgress('Variation generation failed. Try again.');
    } finally {
      setIsGeneratingVariations(false);
    }
  };

  const analyzeCosts = async () => {
    if (!transformedImage || !imageFile) return;

    setIsAnalyzingCosts(true);
    setActiveBottomTab('analysis');
    console.log('🔍 Starting cost analysis...');

    try {
      // Use chat API for cost analysis
      setProgress('Analyzing renovation costs...');

      // Create a mock analysis for now
      // TODO: Integrate with actual cost estimation service
      const analysis: TransformationCostAnalysis = {
        changes_detected: [],
        materials_needed: [],
        labor_breakdown: [],
        timeline: {
          total_weeks: 0,
          phases: [],
        },
        cost_summary: {
          materials_total: 0,
          labor_total: 0,
          permits_fees: 0,
          contingency: 0,
          total_min: 0,
          total_max: 0,
          most_likely: 0,
        },
        contractor_types_needed: [],
        difficulty_level: 'Unknown',
        key_considerations: ['Open DIY Guide for a detailed plan and estimates.'],
      };

      console.log('✅ Cost analysis received:', analysis);
      setCostAnalysis(analysis);
    } catch (error) {
      console.error('❌ Cost analysis failed:', error);
      setProgress('Cost analysis failed. Try again.');
    } finally {
      setIsAnalyzingCosts(false);
    }
  };

  const applyPreset = (presetKey: string) => {
    const presets = PRESET_PROMPTS[selectedCategory as keyof typeof PRESET_PROMPTS];
    if (presets) {
      setPrompt(presets[presetKey as keyof typeof presets]);
    }
  };

  const loadHistoryNode = (node: HistoryNode) => {
    setCurrentImage(node.imageUrl);
    setCurrentHistoryId(node.id);
    setPrompt(node.prompt);
  };

  // Keyboard shortcuts
  useEffect(() => {
    const handleKeyDown = (e: KeyboardEvent) => {
      if ((e.metaKey || e.ctrlKey) && e.key === 'Enter') {
        e.preventDefault();
        if (prompt.trim() && !isGenerating) {
          handleGenerate().catch(err => console.error('Generate error:', err));
        }
      }
      if (e.key === 'e') {
        setEditMode('erase');
      }
      if (e.key === 'p') {
        setEditMode('paint');
      }
      if (e.key === 'g') {
        setEditMode('generate');
      }
      if (e.key === 'h') {
        setShowHistory(!showHistory);
      }
    };

    window.addEventListener('keydown', handleKeyDown);
    return () => window.removeEventListener('keydown', handleKeyDown);
  }, [prompt, isGenerating, showHistory]);

  // Resize handlers
  useEffect(() => {
    const handleMouseMove = (e: MouseEvent) => {
      if (isResizingLeft) {
        const newWidth = Math.min(Math.max(e.clientX, 240), 480);
        setLeftSidebarWidth(newWidth);
      } else if (isResizingRight) {
        const newWidth = Math.min(Math.max(window.innerWidth - e.clientX, 240), 480);
        setRightSidebarWidth(newWidth);
      }
    };

    const handleMouseUp = () => {
      setIsResizingLeft(false);
      setIsResizingRight(false);
    };

    if (isResizingLeft || isResizingRight) {
      document.addEventListener('mousemove', handleMouseMove);
      document.addEventListener('mouseup', handleMouseUp);
      return () => {
        document.removeEventListener('mousemove', handleMouseMove);
        document.removeEventListener('mouseup', handleMouseUp);
      };
    }
  }, [isResizingLeft, isResizingRight]);

  return (
    <div className="min-h-screen bg-white font-sans">
      <TopNavigation />
      <div className="flex h-[calc(100vh-64px)] bg-gray-50 overflow-y-auto">
        {/* Sidebar Toggle Button */}
        <button
          onClick={() => setShowSidebar(!showSidebar)}
          className="fixed top-4 left-4 z-50 p-2 bg-white rounded-lg shadow-lg hover:bg-gray-50 transition-colors"
          title={showSidebar ? "Hide Sidebar" : "Show Sidebar"}
        >
          {showSidebar ? <X className="w-5 h-5" /> : <Menu className="w-5 h-5" />}
        </button>

        {/* Left Panel - Tools & Controls - Resizable */}
        {showSidebar && (
          <div className="relative flex-shrink-0 bg-white border-r border-gray-200" style={{ width: `${leftSidebarWidth}px` }}>
            <div className="p-6 pt-16">
              <h1 className="text-2xl font-bold text-gray-900 mb-2 flex items-center gap-2">
                <Sparkles className="w-6 h-6 text-purple-500" />
                Design Studio
              </h1>
              <p className="text-sm text-gray-600 mb-6">Professional AI-powered design studio</p>
            </div>

            {/* Edit Tools - Segmented Control */}
            <div className="mb-6">
              <label className="block text-sm font-medium text-gray-700 mb-3">Tools</label>
              <div className="flex bg-gray-100 rounded-lg p-1">
                <button
                  onClick={() => {
                    setEditMode('generate');
                    setShowBeforeAfter(false);
                  }}
                  className={`flex-1 py-2 rounded-md text-xs font-medium transition-all flex items-center justify-center gap-1 ${editMode === 'generate'
                    ? 'bg-white text-purple-600 shadow-sm'
                    : 'text-gray-600 hover:text-gray-900'
                    }`}
                >
                  <Wand2 className="w-4 h-4" />
                  <span>Gen</span>
                </button>
                <button
                  onClick={() => setEditMode('paint')}
                  disabled={!currentImage}
                  className={`flex-1 py-2 rounded-md text-xs font-medium transition-all flex items-center justify-center gap-1 ${editMode === 'paint'
                    ? 'bg-white text-purple-600 shadow-sm'
                    : 'text-gray-600 hover:text-gray-900'
                    } disabled:opacity-40 disabled:cursor-not-allowed`}
                >
                  <Paintbrush className="w-4 h-4" />
                  <span>Paint</span>
                </button>
                <button
                  onClick={() => setEditMode('erase')}
                  disabled={!currentImage}
                  className={`flex-1 py-2 rounded-md text-xs font-medium transition-all flex items-center justify-center gap-1 ${editMode === 'erase'
                    ? 'bg-white text-purple-600 shadow-sm'
                    : 'text-gray-600 hover:text-gray-900'
                    } disabled:opacity-40 disabled:cursor-not-allowed`}
                >
                  <Eraser className="w-4 h-4" />
                  <span>Erase</span>
                </button>
                <button
                  onClick={() => {
                    setEditMode('compare');
                    if (originalImage && transformedImage) {
                      setShowBeforeAfter(true);
                    }
                  }}
                  disabled={!transformedImage}
                  className={`flex-1 py-2 rounded-md text-xs font-medium transition-all flex items-center justify-center gap-1 ${editMode === 'compare'
                    ? 'bg-white text-purple-600 shadow-sm'
                    : 'text-gray-600 hover:text-gray-900'
                    } disabled:opacity-40 disabled:cursor-not-allowed`}
                >
                  <ArrowLeftRight className="w-4 h-4" />
                  <span>Compare</span>
                </button>
              </div>
            </div>

            {/* Reference Images - Collapsible */}
            <details className="mb-6 group">
              <summary className="flex items-center justify-between cursor-pointer text-sm font-medium text-gray-700 mb-2">
                <span className="flex items-center gap-2">
                  <Upload className="w-4 h-4" />
                  Reference Images (Optional)
                </span>
                <span className="text-gray-400 group-open:rotate-180 transition-transform text-xs">
                  {referenceImages.length}/2 ▼
                </span>
              </summary>

              <div className="mt-3">
                <input
                  ref={refImageInputRef}
                  type="file"
                  accept="image/*"
                  multiple
                  onChange={handleRefImageUpload}
                  className="hidden"
                />
                <button
                  onClick={() => refImageInputRef.current?.click()}
                  disabled={referenceImages.length >= 2}
                  className="w-full px-4 py-2 border-2 border-dashed border-gray-300 rounded-lg hover:border-purple-500 transition-colors text-sm text-gray-600 flex items-center justify-center gap-2 disabled:opacity-50 disabled:cursor-not-allowed"
                >
                  <Upload className="w-4 h-4" />
                  {referenceImages.length === 0 ? 'Upload Reference' : 'Add Another'}
                </button>

                {referenceImages.length > 0 && (
                  <div className="mt-3 grid grid-cols-2 gap-2">
                    {referenceImages.map((file, i) => (
                      <div key={i} className="relative group/img">
                        <img
                          src={URL.createObjectURL(file)}
                          alt={`Ref ${i + 1}`}
                          className="w-full h-20 object-cover rounded-lg border-2 border-gray-200"
                        />
                        <button
                          onClick={() => setReferenceImages(prev => prev.filter((_, idx) => idx !== i))}
                          className="absolute -top-2 -right-2 bg-red-500 text-white rounded-full w-6 h-6 flex items-center justify-center text-sm hover:bg-red-600 opacity-0 group-hover/img:opacity-100 transition-opacity"
                        >
                          ×
                        </button>
                      </div>
                    ))}
                  </div>
                )}
              </div>
            </details>

            {/* Advanced Controls */}
            <details className="mb-6 group">
              <summary className="flex items-center justify-between cursor-pointer text-sm font-medium text-gray-700">
                <span className="flex items-center gap-2">
                  <Sliders className="w-4 h-4" />
                  Advanced Settings
                </span>
                <span className="text-gray-400 group-open:rotate-180 transition-transform text-xs">▼</span>
              </summary>

              <div className="mt-4 space-y-4 bg-gray-50 rounded-lg p-4">
                {/* Creativity Slider */}
                <div>
                  <div className="flex items-center justify-between mb-2">
                    <label className="text-xs font-medium text-gray-700">Creativity</label>
                    <span className="text-xs font-semibold text-purple-600">{creativity.toFixed(1)}</span>
                  </div>
                  <input
                    type="range"
                    min="0"
                    max="1"
                    step="0.1"
                    value={creativity}
                    onChange={(e) => setCreativity(parseFloat(e.target.value))}
                    className="w-full h-2 bg-gray-200 rounded-lg appearance-none cursor-pointer accent-purple-500"
                  />
                  <div className="flex justify-between text-xs text-gray-500 mt-1">
                    <span>🎯 Precise</span>
                    <span>🎨 Creative</span>
                  </div>
                </div>

                {/* Seed */}
                <div>
                  <label className="block text-xs font-medium text-gray-700 mb-2">
                    Seed <span className="text-gray-400">(for reproducibility)</span>
                  </label>
                  <input
                    type="number"
                    value={seed || ''}
                    onChange={(e) => setSeed(e.target.value ? parseInt(e.target.value) : null)}
                    placeholder="Random"
                    className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-purple-500 focus:border-transparent text-sm bg-white"
                  />
                </div>
              </div>
            </details>

            {/* Brush Controls (when in paint/erase mode) */}
            {(editMode === 'paint' || editMode === 'erase') && currentImage && (
              <div className="mb-6 p-4 bg-purple-50 border border-purple-200 rounded-lg">
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Brush Size: {brushSize}px
                </label>
                <input
                  type="range"
                  min="5"
                  max="100"
                  value={brushSize}
                  onChange={(e) => setBrushSize(parseInt(e.target.value))}
                  className="w-full"
                />
                <button
                  onClick={clearMask}
                  className="mt-3 w-full px-3 py-2 bg-white border border-purple-300 rounded-lg text-sm text-purple-700 hover:bg-purple-50"
                >
                  Clear Mask
                </button>
              </div>
            )}

            {/* Project Type */}
            <div className="mb-6">
              <label className="block text-sm font-medium text-gray-700 mb-2 flex items-center gap-2">
                <Home className="w-4 h-4" />
                Project Type
              </label>
              <div className="grid grid-cols-2 gap-2">
                {PROJECT_CATEGORIES.map(cat => {
                  const Icon = cat.icon;
                  return (
                    <button
                      key={cat.id}
                      onClick={() => setSelectedCategory(cat.id)}
                      className={`px-3 py-2 rounded-lg text-sm font-medium transition-colors flex items-center gap-2 ${selectedCategory === cat.id
                        ? 'bg-purple-500 text-white'
                        : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
                        }`}
                    >
                      <Icon className="w-4 h-4" />
                      {cat.label}
                    </button>
                  );
                })}
              </div>
            </div>

            {/* Design Style */}
            <div className="mb-6">
              <label className="block text-sm font-medium text-gray-700 mb-2 flex items-center gap-2">
                <Palette className="w-4 h-4" />
                Design Style
              </label>
              <div className="grid grid-cols-2 gap-2">
                {CLASSIC_STYLES.map((style) => (
                  <button
                    key={style.id}
                    onClick={() => setSelectedStyle(style.id)}
                    className={`p-3 rounded-lg border-2 transition-all text-left ${selectedStyle === style.id
                      ? 'border-purple-500 bg-purple-50'
                      : 'border-gray-200 hover:border-gray-300'
                      }`}
                  >
                    <p className="font-semibold text-gray-900 text-sm">{style.name}</p>
                    <p className="text-xs text-gray-600">{style.desc}</p>
                  </button>
                ))}
              </div>
            </div>

            {/* Materials & Colors */}
            <div className="mb-6 bg-gray-50 rounded-lg p-4">
              <h3 className="text-sm font-semibold text-gray-900 mb-3">Preferences</h3>

              <div className="mb-3">
                <label className="block text-xs font-medium text-gray-600 mb-2">
                  Materials
                </label>
                <select
                  value={selectedMaterial}
                  onChange={(e) => setSelectedMaterial(e.target.value)}
                  className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-purple-500 focus:border-transparent text-sm bg-white"
                >
                  <option value="all">All Materials</option>
                  <option value="wood">🪵 Wood/Natural</option>
                  <option value="stone">🪨 Stone/Marble</option>
                  <option value="metal">⚙️ Metal/Stainless</option>
                  <option value="glass">💎 Glass</option>
                  <option value="tile">🔲 Tile/Ceramic</option>
                  <option value="concrete">🏗️ Concrete</option>
                </select>
              </div>

              <div>
                <label className="block text-xs font-medium text-gray-600 mb-2">
                  Color Palette
                </label>
                <div className="grid grid-cols-3 gap-2">
                  {['original', 'neutral', 'warm', 'cool', 'bold', 'monochrome'].map((color) => (
                    <button
                      key={color}
                      onClick={() => setSelectedColor(color)}
                      className={`px-3 py-2 rounded-lg text-xs font-medium transition-all capitalize ${selectedColor === color
                        ? 'bg-purple-500 text-white'
                        : 'bg-white text-gray-700 hover:bg-gray-100 border border-gray-200'
                        }`}
                    >
                      {color}
                    </button>
                  ))}
                </div>
              </div>
            </div>

            {/* Prompt Section */}
            <div className="mb-6">
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Description
              </label>
              <textarea
                value={prompt}
                onChange={(e) => setPrompt(e.target.value)}
                placeholder="Describe your design vision..."
                className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-purple-500 focus:border-transparent resize-none text-sm"
                rows={4}
              />
            </div>

            {/* Conversational editing after first generation */}
            {transformedImage && (
              <div className="mb-6">
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Refine this design
                </label>
                <div className="space-y-2">
                  <input
                    value={followUpPrompt}
                    onChange={(e) => setFollowUpPrompt(e.target.value)}
                    placeholder="e.g., make cabinets walnut, add pendant lights"
                    className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-purple-500 focus:border-transparent text-sm"
                  />
                  <button
                    onClick={handleConversationalEdit}
                    disabled={isGenerating || !followUpPrompt.trim()}
                    className={`w-full py-2.5 rounded-lg font-medium transition-all flex items-center justify-center gap-2 ${isGenerating || !followUpPrompt.trim()
                      ? 'bg-gray-200 text-gray-400 cursor-not-allowed'
                      : 'bg-white border border-purple-300 text-purple-700 hover:bg-purple-50'
                      }`}
                  >
                    <Wand2 className="w-4 h-4" />
                    Apply changes
                  </button>
                </div>
              </div>
            )}

            {/* Preset Quick Actions */}
            {selectedCategory && PRESET_PROMPTS[selectedCategory as keyof typeof PRESET_PROMPTS] && (
              <div className="mb-6 bg-purple-50 rounded-lg p-3">
                <p className="text-xs font-medium text-purple-900 mb-2">✨ Quick Prompts</p>
                <div className="flex flex-wrap gap-2">
                  {Object.keys(PRESET_PROMPTS[selectedCategory as keyof typeof PRESET_PROMPTS]).map(key => (
                    <button
                      key={key}
                      onClick={() => applyPreset(key)}
                      className="text-xs px-3 py-1.5 bg-white text-purple-700 rounded-md hover:bg-purple-100 border border-purple-200 font-medium transition-colors"
                    >
                      {key.replace(/([A-Z])/g, ' $1').trim()}
                    </button>
                  ))}
                </div>
              </div>
            )}

            {/* Action Buttons */}
            <div className="space-y-3">
              <button
                onClick={handleGenerate}
                disabled={!currentImage || isGenerating}
                className={`w-full py-3 rounded-lg font-medium transition-all flex items-center justify-center gap-2 ${!currentImage || isGenerating
                  ? 'bg-gray-200 text-gray-400 cursor-not-allowed'
                  : 'bg-gradient-to-r from-purple-500 to-indigo-600 text-white hover:from-purple-600 hover:to-indigo-700 shadow-lg hover:shadow-xl'
                  }`}
              >
                {isGenerating ? (
                  <>
                    <Loader className="w-5 h-5 animate-spin" />
                    Generating...
                  </>
                ) : (
                  <>
                    <Wand2 className="w-5 h-5" />
                    Generate Design
                  </>
                )}
              </button>

              {/* Get Renovation Plan Button */}
              {transformedImage && !costAnalysis && (
                <button
                  onClick={analyzeCosts}
                  disabled={isAnalyzingCosts}
                  className="w-full py-3 rounded-lg font-medium transition-all flex items-center justify-center gap-2 bg-gradient-to-r from-green-500 to-emerald-600 text-white hover:from-green-600 hover:to-emerald-700 shadow-lg hover:shadow-xl"
                >
                  {isAnalyzingCosts ? (
                    <>
                      <Loader className="w-5 h-5 animate-spin" />
                      Analyzing...
                    </>
                  ) : (
                    <>
                      <DollarSign className="w-5 h-5" />
                      Get Renovation Plan
                    </>
                  )}
                </button>
              )}

              {currentImage && (
                <button
                  onClick={handleGenerateVariations}
                  disabled={isGeneratingVariations}
                  className="w-full py-2.5 rounded-lg font-medium bg-purple-100 text-purple-700 hover:bg-purple-200 flex items-center justify-center gap-2 transition-colors"
                >
                  {isGeneratingVariations ? (
                    <>
                      <Loader className="w-4 h-4 animate-spin" />
                      Creating Variations...
                    </>
                  ) : (
                    <>
                      <Layers className="w-4 h-4" />
                      Generate Variations
                    </>
                  )}
                </button>
              )}
            </div>

            {progress && (
              <div className="bg-blue-50 border border-blue-200 rounded-lg p-3 text-sm text-blue-900 mb-3">
                {progress}
              </div>
            )}

            {/* Upload Image Section */}
            <div className="border-t border-gray-200 pt-4 mt-auto">
              <input
                ref={fileInputRef}
                type="file"
                accept="image/*"
                onChange={handleImageUpload}
                className="hidden"
              />

              {!currentImage ? (
                <div className="text-center">
                  <button
                    onClick={() => fileInputRef.current?.click()}
                    className="w-full px-6 py-4 bg-gradient-to-r from-purple-500 to-indigo-600 text-white rounded-lg hover:from-purple-600 hover:to-indigo-700 transition-all shadow-lg hover:shadow-xl flex items-center justify-center gap-3 font-medium"
                  >
                    <Upload className="w-5 h-5" />
                    Upload Image to Start
                  </button>
                  <p className="text-xs text-gray-500 mt-2">
                    Or drag & drop an image
                  </p>
                </div>
              ) : (
                <button
                  onClick={() => fileInputRef.current?.click()}
                  className="w-full px-4 py-2.5 border-2 border-gray-300 rounded-lg hover:border-purple-500 hover:bg-purple-50 transition-colors text-sm flex items-center justify-center gap-2 text-gray-700 font-medium"
                >
                  <Upload className="w-4 h-4" />
                  Change Image
                </button>
              )}

              <p className="text-xs text-gray-400 text-center mt-3">
                ⌨️ Cmd/Ctrl + Enter to generate
              </p>
            </div>

            {/* Resize Handle */}
            <div
              className="absolute top-0 right-0 w-1 h-full cursor-ew-resize hover:bg-purple-400 bg-gray-200 transition-colors"
              onMouseDown={() => setIsResizingLeft(true)}
            />
          </div>
        )}

        {/* Center Panel - Canvas */}
        <div className="flex-1 flex flex-col bg-gray-100">
          {/* Toolbar */}
          <div className="bg-white border-b border-gray-200 px-4 py-3 flex items-center justify-between flex-shrink-0">
            <div className="flex items-center gap-2">
              <button
                onClick={handleDownload}
                disabled={!currentImage}
                className="px-3 py-2 border border-gray-300 rounded-lg hover:bg-gray-50 disabled:opacity-50 disabled:cursor-not-allowed transition-colors text-sm flex items-center gap-2"
              >
                <Download className="w-4 h-4" />
                Download
              </button>
              <button
                disabled={!currentImage}
                className="px-3 py-2 border border-gray-300 rounded-lg hover:bg-gray-50 disabled:opacity-50 disabled:cursor-not-allowed transition-colors text-sm flex items-center gap-2"
              >
                <Save className="w-4 h-4" />
                Save to Project
              </button>

              {/* Variations Button */}
              {currentImage && !isGeneratingVariations && variations.length === 0 && (
                <button
                  onClick={handleGenerateVariations}
                  disabled={isGenerating}
                  className="px-3 py-2 bg-purple-500 text-white rounded-lg hover:bg-purple-600 disabled:opacity-50 disabled:cursor-not-allowed transition-colors text-sm flex items-center gap-2"
                >
                  <Grid3x3 className="w-4 h-4" />
                  Generate Variations
                </button>
              )}

              {isGeneratingVariations && (
                <div className="flex items-center gap-2 text-sm text-purple-600">
                  <RefreshCw className="w-4 h-4 animate-spin" />
                  Creating variations...
                </div>
              )}
            </div>

            <div className="flex items-center gap-2">
              <button
                onClick={() => setZoom(prev => Math.max(0.5, prev - 0.25))}
                className="p-2 border border-gray-300 rounded-lg hover:bg-gray-50 transition-colors"
              >
                <ZoomOut className="w-4 h-4" />
              </button>
              <span className="text-sm text-gray-600 min-w-[60px] text-center">
                {(zoom * 100).toFixed(0)}%
              </span>
              <button
                onClick={() => setZoom(prev => Math.min(3, prev + 0.25))}
                className="p-2 border border-gray-300 rounded-lg hover:bg-gray-50 transition-colors"
              >
                <ZoomIn className="w-4 h-4" />
              </button>
              <button
                onClick={() => setShowHistory(!showHistory)}
                className={`p-2 border rounded-lg transition-colors ml-2 ${showHistory ? 'bg-purple-50 border-purple-300' : 'border-gray-300 hover:bg-gray-50'
                  }`}
              >
                <History className="w-4 h-4" />
              </button>
            </div>
          </div>

          {/* Canvas Area */}
          <div className="flex-1 flex items-center justify-center p-8">
            {showBeforeAfter && originalImage && transformedImage ? (
              <div className="w-full max-w-4xl">
                <BeforeAfterView
                  beforeImage={originalImage}
                  afterImage={transformedImage}
                />
              </div>
            ) : currentImage ? (
              <div className="relative" style={{ transform: `scale(${zoom})`, transformOrigin: 'center' }}>
                <img
                  ref={imageRef}
                  src={currentImage}
                  alt="Current design"
                  className="max-w-full max-h-[calc(100vh-200px)] rounded-lg shadow-lg"
                  onLoad={(e) => {
                    const img = e.target as HTMLImageElement;
                    if (canvasRef.current) {
                      canvasRef.current.width = img.naturalWidth;
                      canvasRef.current.height = img.naturalHeight;
                    }
                  }}
                />
                {(editMode === 'paint' || editMode === 'erase') && (
                  <canvas
                    ref={canvasRef}
                    onMouseDown={startDrawing}
                    onMouseMove={draw}
                    onMouseUp={stopDrawing}
                    onMouseLeave={stopDrawing}
                    className="absolute top-0 left-0 cursor-crosshair"
                    style={{
                      width: imageRef.current?.width || '100%',
                      height: imageRef.current?.height || '100%',
                    }}
                  />
                )}
              </div>
            ) : (
              <div className="w-full max-w-xl mx-auto">
                <div className="border-2 border-dashed border-gray-300 rounded-2xl p-12 text-center bg-white/50 backdrop-blur-sm hover:border-purple-400 transition-colors">
                  <div className="mb-6">
                    <div className="w-20 h-20 mx-auto bg-gradient-to-br from-purple-100 to-indigo-100 rounded-full flex items-center justify-center mb-4">
                      <ImageIcon className="w-10 h-10 text-purple-500" />
                    </div>
                    <h3 className="text-xl font-semibold text-gray-900 mb-2">Start Your Design</h3>
                    <p className="text-sm text-gray-600 mb-6">Upload a photo of your space to begin the transformation</p>
                  </div>
                  <button
                    onClick={() => fileInputRef.current?.click()}
                    className="px-8 py-3 bg-gradient-to-r from-purple-500 to-indigo-600 text-white rounded-lg hover:from-purple-600 hover:to-indigo-700 transition-all shadow-lg hover:shadow-xl font-medium inline-flex items-center gap-2"
                  >
                    <Upload className="w-5 h-5" />
                    Choose Image
                  </button>
                  <p className="text-xs text-gray-400 mt-4">or drag and drop your image here</p>
                </div>
              </div>
            )}
          </div>

          {/* Bottom Panel - Variations, Analysis, Recommendations, Next Steps */}
          {transformedImage && (
            <div className="border-t border-gray-200 bg-white flex flex-col">
              {/* Tabs */}
              <div className="flex border-b border-gray-200 px-4 bg-gray-50 flex-shrink-0">
                {[
                  { id: 'variations' as const, label: 'Variations', icon: Grid3x3 },
                  { id: 'analysis' as const, label: 'Analysis & Materials', icon: DollarSign },
                  { id: 'recommendations' as const, label: 'Products & Videos', icon: ShoppingBag },
                  { id: 'workflow' as const, label: 'Next Steps', icon: Layers }
                ].map(tab => {
                  const Icon = tab.icon;
                  return (
                    <button
                      key={tab.id}
                      onClick={() => setActiveBottomTab(tab.id)}
                      className={`px-4 py-3 text-sm font-medium transition-colors flex items-center gap-2 border-b-2 ${activeBottomTab === tab.id
                        ? 'text-purple-600 border-purple-600'
                        : 'text-gray-600 hover:text-gray-900 border-transparent'
                        }`}
                    >
                      <Icon className="w-4 h-4" />
                      {tab.label}
                    </button>
                  );
                })}
              </div>

              {/* Tab Content */}
              <div className="p-4">
                {/* Variations Tab */}
                {activeBottomTab === 'variations' && (
                  <div>
                    {variations.length > 0 ? (
                      <div>
                        <div className="flex items-center justify-between mb-4">
                          <h3 className="text-sm font-semibold text-gray-900">Design Variations ({variations.length})</h3>
                          <button onClick={() => setVariations([])} className="text-xs text-gray-500 hover:text-gray-700">Clear</button>
                        </div>
                        <div className="grid grid-cols-6 gap-3">
                          {variations.map((variation, index) => (
                            <button
                              key={index}
                              onClick={() => {
                                setCurrentImage(variation);
                                setSelectedVariation(index);
                              }}
                              className={`relative rounded-lg overflow-hidden border-2 transition-all ${selectedVariation === index ? 'border-purple-500 ring-2 ring-purple-200' : 'border-gray-200 hover:border-gray-300'
                                }`}
                            >
                              <img src={variation} alt={`Variation ${index + 1}`} className="w-full aspect-square object-cover" />
                              <div className="absolute top-1 right-1 bg-white/90 rounded px-2 py-1 text-xs font-medium">{index + 1}</div>
                            </button>
                          ))}
                        </div>
                      </div>
                    ) : (
                      <div className="text-center py-12">
                        <Grid3x3 className="w-12 h-12 mx-auto mb-3 text-gray-300" />
                        <p className="text-sm text-gray-600 mb-4">Generate variations to explore different designs</p>
                        <button onClick={handleGenerateVariations} disabled={isGeneratingVariations} className="px-4 py-2 bg-purple-500 text-white rounded-lg hover:bg-purple-600 text-sm">
                          {isGeneratingVariations ? 'Generating...' : 'Generate 6 Variations'}
                        </button>
                      </div>
                    )}
                  </div>
                )}

                {/* Analysis Tab */}
                {activeBottomTab === 'analysis' && (
                  <div>
                    {spatialAnalysis || detectedObjects.length > 0 || costAnalysis ? (
                      <div className="space-y-4">
                        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
                          {/* Spatial Analysis */}
                          {spatialAnalysis && (
                            <div className="bg-gradient-to-br from-blue-50 to-indigo-50 rounded-lg p-4 border border-blue-200">
                              <h4 className="font-semibold text-sm text-blue-900 mb-2 flex items-center gap-2">
                                <Sparkles className="w-4 h-4" />
                                Spatial Analysis
                              </h4>
                              {spatialAnalysis.dimensions ? (
                                <div className="space-y-1 text-sm text-blue-900">
                                  <p className="text-xs text-blue-800"><strong>Room:</strong> {spatialAnalysis.room_type || 'Unknown'}</p>
                                  <p className="text-xs text-blue-800"><strong>Area:</strong> {spatialAnalysis.dimensions.area_sqm?.toFixed(1) || 'N/A'}m²</p>
                                  <p className="text-xs text-blue-800"><strong>Dimensions:</strong> {spatialAnalysis.dimensions.width_m?.toFixed(1) || '?'}m × {spatialAnalysis.dimensions.length_m?.toFixed(1) || '?'}m</p>
                                  <p className="text-xs text-blue-800"><strong>Ceiling:</strong> {spatialAnalysis.dimensions.ceiling_height_m?.toFixed(1) || '?'}m</p>
                                </div>
                              ) : (
                                <p className="text-xs text-blue-800">No dimension data yet.</p>
                              )}
                            </div>
                          )}

                          {/* Detected Objects */}
                          {detectedObjects.length > 0 && (
                            <div className="bg-gradient-to-br from-green-50 to-emerald-50 rounded-lg p-4 border border-green-200">
                              <h4 className="font-semibold text-sm text-green-900 mb-2">Objects Detected</h4>
                              <div className="space-y-1 text-xs text-green-800">
                                {detectedObjects.slice(0, 8).map((obj, i) => (
                                  <div key={i} className="flex items-center justify-between gap-2">
                                    <span className="truncate">{obj.object}</span>
                                    <span className="text-green-700 whitespace-nowrap">{obj.location}</span>
                                  </div>
                                ))}
                              </div>
                            </div>
                          )}

                          {/* Materials Detected */}
                          {materialsDetected.length > 0 && (
                            <div className="bg-gradient-to-br from-amber-50 to-orange-50 rounded-lg p-4 border border-amber-200">
                              <h4 className="font-semibold text-sm text-amber-900 mb-2">Materials</h4>
                              <div className="space-y-1 text-xs text-amber-800">
                                {materialsDetected.slice(0, 8).map((mat, i) => (
                                  <div key={i} className="flex items-center justify-between gap-2">
                                    <span className="font-medium whitespace-nowrap">{mat.surface}:</span>
                                    <span className="truncate">{mat.material}</span>
                                  </div>
                                ))}
                              </div>
                            </div>
                          )}

                          {/* Colors Detected */}
                          {colorsDetected.length > 0 && (
                            <div className="bg-gradient-to-br from-purple-50 to-pink-50 rounded-lg p-4 border border-purple-200">
                              <h4 className="font-semibold text-sm text-purple-900 mb-2">Color Palette</h4>
                              <div className="space-y-1 text-xs text-purple-800">
                                {colorsDetected.slice(0, 8).map((color, i) => (
                                  <div key={i} className="flex items-center gap-2">
                                    <div className="w-4 h-4 rounded border border-gray-300" style={{ backgroundColor: color.hex_estimate || '#ccc' }} />
                                    <span className="truncate">{color.color_name}</span>
                                  </div>
                                ))}
                              </div>
                            </div>
                          )}
                        </div>

                        {/* Cost Summary */}
                        {costAnalysis?.cost_summary && (
                          <div className="bg-gradient-to-br from-purple-50 to-indigo-50 rounded-xl p-6 border-2 border-purple-200 shadow-sm">
                            <div className="flex items-center justify-between mb-4">
                              <h4 className="text-lg font-bold text-gray-900 flex items-center gap-2">
                                <div className="p-2 bg-purple-500 rounded-lg">
                                  <DollarSign className="w-5 h-5 text-white" />
                                </div>
                                Cost Summary
                              </h4>
                              <span className="text-xs px-3 py-1 bg-purple-200 text-purple-800 rounded-full font-medium">Estimates</span>
                            </div>
                            <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
                              <div className="bg-white rounded-xl p-4 border-2 border-gray-200 hover:border-purple-400 transition-all transform hover:scale-105 cursor-default">
                                <p className="text-xs font-medium text-gray-600 mb-1">Materials</p>
                                <p className="text-xl font-bold text-gray-900">{formatCurrency(costAnalysis.cost_summary.materials_total)}</p>
                                <div className="mt-2 h-1 bg-purple-200 rounded-full overflow-hidden">
                                  <div className="h-full bg-purple-500 rounded-full" style={{ width: '100%' }}></div>
                                </div>
                              </div>
                              <div className="bg-white rounded-xl p-4 border-2 border-gray-200 hover:border-blue-400 transition-all transform hover:scale-105 cursor-default">
                                <p className="text-xs font-medium text-gray-600 mb-1">Labor</p>
                                <p className="text-xl font-bold text-gray-900">{formatCurrency(costAnalysis.cost_summary.labor_total)}</p>
                                <div className="mt-2 h-1 bg-blue-200 rounded-full overflow-hidden">
                                  <div className="h-full bg-blue-500 rounded-full" style={{ width: '100%' }}></div>
                                </div>
                              </div>
                              <div className="bg-white rounded-xl p-4 border-2 border-gray-200 hover:border-amber-400 transition-all transform hover:scale-105 cursor-default">
                                <p className="text-xs font-medium text-gray-600 mb-1">Permits & Fees</p>
                                <p className="text-xl font-bold text-gray-900">{formatCurrency(costAnalysis.cost_summary.permits_fees)}</p>
                                <div className="mt-2 h-1 bg-amber-200 rounded-full overflow-hidden">
                                  <div className="h-full bg-amber-500 rounded-full" style={{ width: '50%' }}></div>
                                </div>
                              </div>
                              <div className="bg-gradient-to-br from-purple-500 to-indigo-600 rounded-xl p-4 border-2 border-purple-600 transform hover:scale-105 transition-all shadow-lg cursor-default">
                                <p className="text-xs font-medium text-purple-100 mb-1">Total Range</p>
                                <p className="text-lg font-bold text-white">{formatCurrency(costAnalysis.cost_summary.total_min)} - {formatCurrency(costAnalysis.cost_summary.total_max)}</p>
                                <div className="mt-2 flex items-center gap-1 text-xs text-purple-100">
                                  <TrendingUp className="w-3 h-3" />
                                  <span>Estimated budget</span>
                                </div>
                              </div>
                            </div>
                          </div>
                        )}

                        <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
                          {/* Materials Needed */}
                          {costAnalysis?.materials_needed?.length ? (
                            <div className="bg-white rounded-xl p-5 border-2 border-gray-200 hover:border-purple-300 transition-colors shadow-sm">
                              <h4 className="font-bold text-gray-900 mb-4 flex items-center gap-2">
                                <Package className="w-5 h-5 text-purple-600" />
                                Materials Needed
                                <span className="ml-auto text-xs px-2 py-1 bg-gray-100 text-gray-600 rounded-full">{costAnalysis.materials_needed.length} items</span>
                              </h4>
                              <div className="space-y-2">
                                {costAnalysis.materials_needed.map((item, i) => (
                                  <div key={i} className="group flex items-start justify-between gap-3 text-sm p-3 bg-gradient-to-r from-gray-50 to-white rounded-lg border-2 border-gray-200 hover:border-purple-300 hover:shadow-md transition-all">
                                    <div className="min-w-0 flex-1">
                                      <p className="font-semibold text-gray-900 truncate group-hover:text-purple-700 transition-colors">{item.material}</p>
                                      <div className="flex items-center gap-2 mt-1">
                                        <span className="text-xs px-2 py-0.5 bg-purple-100 text-purple-700 rounded font-medium">{item.quantity} {item.unit}</span>
                                        {item.category && <span className="text-xs text-gray-500">• {item.category}</span>}
                                      </div>
                                    </div>
                                    <div className="text-right">
                                      <p className="font-bold text-purple-700 whitespace-nowrap">{formatCurrency((item as any).total_cost)}</p>
                                      {(item as any).cost_per_unit && (
                                        <p className="text-xs text-gray-500 mt-0.5">${(item as any).cost_per_unit}/{item.unit}</p>
                                      )}
                                    </div>
                                  </div>
                                ))}
                              </div>
                            </div>
                          ) : null}

                          {/* Labor Breakdown */}
                          {costAnalysis?.labor_breakdown?.length ? (
                            <div className="bg-white rounded-xl p-5 border-2 border-gray-200 hover:border-blue-300 transition-colors shadow-sm">
                              <h4 className="font-bold text-gray-900 mb-4 flex items-center gap-2">
                                <Hammer className="w-5 h-5 text-blue-600" />
                                Labor Breakdown
                                <span className="ml-auto text-xs px-2 py-1 bg-gray-100 text-gray-600 rounded-full">{costAnalysis.labor_breakdown.length} tasks</span>
                              </h4>
                              <div className="space-y-2">
                                {costAnalysis.labor_breakdown.map((item, i) => (
                                  <div key={i} className="group flex items-start justify-between gap-3 text-sm p-3 bg-gradient-to-r from-blue-50 to-white rounded-lg border-2 border-gray-200 hover:border-blue-300 hover:shadow-md transition-all">
                                    <div className="min-w-0 flex-1">
                                      <p className="font-semibold text-gray-900 truncate group-hover:text-blue-700 transition-colors">{(item as any).trade ? `${(item as any).trade}: ` : ''}{item.task}</p>
                                      <div className="flex items-center gap-2 mt-1">
                                        <span className="inline-flex items-center gap-1 text-xs px-2 py-0.5 bg-blue-100 text-blue-700 rounded font-medium">
                                          <Clock className="w-3 h-3" />
                                          {item.hours}h @ ${item.rate_per_hour}/h
                                        </span>
                                        {(item as any).complexity && <span className="text-xs text-gray-500">• {(item as any).complexity}</span>}
                                      </div>
                                    </div>
                                    <p className="font-bold text-blue-700 whitespace-nowrap">{formatCurrency((item as any).total_cost)}</p>
                                  </div>
                                ))}
                              </div>
                            </div>
                          ) : null}
                        </div>
                      </div>
                    ) : (
                      <div className="text-center py-12">
                        <DollarSign className="w-12 h-12 mx-auto mb-3 text-gray-300" />
                        <p className="text-sm text-gray-600 mb-4">Transform an image to see comprehensive analysis</p>
                      </div>
                    )}
                  </div>
                )}

                {/* Recommendations Tab - Products & Videos */}
                {activeBottomTab === 'recommendations' && (
                  <div className="space-y-6">
                    {costAnalysis && ((costAnalysis.tutorial_videos && costAnalysis.tutorial_videos.length > 0) || (costAnalysis.materials_needed && costAnalysis.materials_needed.length > 0)) ? (
                      <>
                        {/* Tutorial Videos Section */}
                        {costAnalysis.tutorial_videos && costAnalysis.tutorial_videos.length > 0 && (
                          <div className="space-y-4">
                            <div className="flex items-center justify-between">
                              <h4 className="text-xl font-bold text-gray-900 flex items-center gap-2">
                                <div className="p-2 bg-red-100 rounded-lg">
                                  <Youtube className="w-6 h-6 text-red-600" />
                                </div>
                                DIY Tutorial Videos
                              </h4>
                              <span className="text-sm text-gray-500">{costAnalysis.tutorial_videos.length} helpful videos</span>
                            </div>
                            <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-4">
                              {costAnalysis.tutorial_videos.map((video, i) => {
                                const videoData = video as any;
                                const url = getYouTubeUrl(videoData);
                                const thumbnail = getYouTubeThumbnail(videoData);
                                return (
                                  <a
                                    key={i}
                                    href={url}
                                    target="_blank"
                                    rel="noopener noreferrer"
                                    className="group bg-white border-2 border-gray-200 rounded-xl overflow-hidden hover:border-red-400 hover:shadow-xl transition-all duration-300 transform hover:-translate-y-1"
                                  >
                                    <div className="relative aspect-video bg-gradient-to-br from-gray-100 to-gray-200">
                                      {thumbnail ? (
                                        <img src={thumbnail} alt={videoData.title || 'Tutorial video'} className="w-full h-full object-cover group-hover:scale-105 transition-transform duration-300" />
                                      ) : (
                                        <div className="w-full h-full flex items-center justify-center text-gray-400">
                                          <Youtube className="w-12 h-12" />
                                        </div>
                                      )}
                                      {/* Play button overlay with pulse effect */}
                                      <div className="absolute inset-0 flex items-center justify-center bg-black/10 group-hover:bg-black/20 transition-colors">
                                        <div className="relative">
                                          <div className="absolute inset-0 bg-red-500 rounded-full animate-ping opacity-75"></div>
                                          <div className="relative w-16 h-16 rounded-full bg-gradient-to-br from-red-500 to-red-600 flex items-center justify-center shadow-lg group-hover:scale-110 transition-transform">
                                            <Play className="w-7 h-7 text-white ml-1" />
                                          </div>
                                        </div>
                                      </div>
                                      {/* Duration badge if available */}
                                      {videoData.duration && (
                                        <div className="absolute bottom-2 right-2 px-2 py-1 bg-black/80 text-white text-xs rounded font-medium">
                                          {videoData.duration}
                                        </div>
                                      )}
                                    </div>
                                    <div className="p-4">
                                      <p className="font-semibold text-sm text-gray-900 line-clamp-2 mb-2 group-hover:text-red-600 transition-colors">{videoData.title || 'Tutorial'}</p>
                                      <div className="flex items-center justify-between text-xs">
                                        <span className="text-gray-600 truncate">{videoData.channel || videoData.topic || 'YouTube'}</span>
                                        <span className="inline-flex items-center gap-1 text-red-600 font-medium group-hover:gap-2 transition-all">
                                          Watch <ExternalLink className="w-3.5 h-3.5" />
                                        </span>
                                      </div>
                                    </div>
                                  </a>
                                );
                              })}
                            </div>
                          </div>
                        )}

                        {/* Product Links Section */}
                        {costAnalysis.materials_needed && costAnalysis.materials_needed.length > 0 && (
                          <div className="space-y-4">
                            <div className="flex items-center justify-between">
                              <h4 className="text-xl font-bold text-gray-900 flex items-center gap-2">
                                <div className="p-2 bg-purple-100 rounded-lg">
                                  <ShoppingBag className="w-6 h-6 text-purple-600" />
                                </div>
                                Shop Materials
                              </h4>
                              <span className="text-sm text-gray-500">
                                {costAnalysis.materials_needed.filter((m: any) => {
                                  const links = getProductLinksForMaterial((costAnalysis as any).product_links, m.material);
                                  return links.length > 0;
                                }).length} items
                              </span>
                            </div>
                            <div className="space-y-4">
                              {costAnalysis.materials_needed.map((material, i) => {
                                const links = getProductLinksForMaterial((costAnalysis as any).product_links, material.material);
                                if (!links.length) return null;
                                
                                const getRetailerStyle = (retailer: string) => {
                                  const name = (retailer || '').toLowerCase();
                                  if (name.includes('home depot')) return { bg: 'bg-orange-50', border: 'border-orange-200', text: 'text-orange-700', hover: 'hover:bg-orange-100' };
                                  if (name.includes('lowe')) return { bg: 'bg-blue-50', border: 'border-blue-200', text: 'text-blue-700', hover: 'hover:bg-blue-100' };
                                  if (name.includes('amazon')) return { bg: 'bg-yellow-50', border: 'border-yellow-200', text: 'text-yellow-900', hover: 'hover:bg-yellow-100' };
                                  return { bg: 'bg-gray-50', border: 'border-gray-200', text: 'text-gray-700', hover: 'hover:bg-gray-100' };
                                };
                                
                                return (
                                  <div key={i} className="bg-white border-2 border-gray-200 rounded-xl p-4 hover:border-purple-300 transition-all duration-200 hover:shadow-lg">
                                    <div className="flex items-start justify-between gap-3 mb-3">
                                      <div className="flex-1">
                                        <p className="font-bold text-gray-900 mb-1">{material.material}</p>
                                        <div className="flex items-center gap-3 text-sm text-gray-600">
                                          <span className="inline-flex items-center gap-1">
                                            <Package className="w-4 h-4" />
                                            {material.quantity} {material.unit}
                                          </span>
                                          {(material as any).total_cost && (
                                            <span className="inline-flex items-center gap-1 text-purple-700 font-semibold">
                                              <DollarSign className="w-4 h-4" />
                                              {formatCurrency((material as any).total_cost)}
                                            </span>
                                          )}
                                        </div>
                                      </div>
                                    </div>
                                    <div className="grid grid-cols-1 sm:grid-cols-3 gap-2">
                                      {links.map((link: any, j: number) => {
                                        const style = getRetailerStyle(link.retailer);
                                        const hasImage = link.image && link.image !== null;
                                        
                                        return (
                                          <a
                                            key={j}
                                            href={link.url}
                                            target="_blank"
                                            rel="noopener noreferrer"
                                            className={`group relative overflow-hidden rounded-lg border-2 ${style.border} ${style.hover} transition-all transform hover:scale-105 hover:shadow-md`}
                                          >
                                            {/* Product Image Background */}
                                            {hasImage ? (
                                              <div className="aspect-square w-full overflow-hidden bg-white">
                                                <img
                                                  src={link.image}
                                                  alt={`${material.material} at ${link.retailer}`}
                                                  className="w-full h-full object-cover group-hover:scale-110 transition-transform duration-300"
                                                  onError={(e) => {
                                                    // Fallback to placeholder on image load error
                                                    (e.target as HTMLImageElement).style.display = 'none';
                                                  }}
                                                />
                                              </div>
                                            ) : (
                                              <div className={`aspect-square w-full flex items-center justify-center ${style.bg}`}>
                                                <Package className={`w-12 h-12 ${style.text} opacity-30`} />
                                              </div>
                                            )}
                                            
                                            {/* Retailer Badge Overlay */}
                                            <div className={`absolute bottom-0 left-0 right-0 p-2 ${style.bg} bg-opacity-95 backdrop-blur-sm border-t-2 ${style.border}`}>
                                              <div className="flex items-center justify-between gap-2">
                                                <span className={`font-semibold text-sm ${style.text} truncate`}>{link.retailer || 'Retailer'}</span>
                                                <ExternalLink className={`w-4 h-4 ${style.text} flex-shrink-0 group-hover:translate-x-0.5 group-hover:-translate-y-0.5 transition-transform`} />
                                              </div>
                                            </div>
                                          </a>
                                        );
                                      })}
                                    </div>
                                  </div>
                                );
                              })}
                            </div>
                          </div>
                        )}
                      </>
                    ) : (
                      <div className="text-center py-12">
                        <ShoppingBag className="w-12 h-12 mx-auto mb-3 text-gray-300" />
                        <p className="text-sm text-gray-600">Transform an image to see product recommendations and tutorial videos</p>
                      </div>
                    )}
                  </div>
                )}

                {/* Workflow Tab */}
                {activeBottomTab === 'workflow' && (
                  <div>
                    <h3 className="font-semibold text-gray-900 mb-4">Next Steps</h3>
                    <div className="space-y-3">
                      <div className="flex items-start gap-3 p-3 bg-gray-50 rounded-lg">
                        <div className="w-6 h-6 rounded-full bg-purple-500 text-white flex items-center justify-center text-xs font-bold">1</div>
                        <div className="flex-1">
                          <h4 className="text-sm font-medium text-gray-900">Refine your design</h4>
                          <p className="text-xs text-gray-600 mt-1">Use the "Refine this design" input to make adjustments</p>
                        </div>
                      </div>
                      <div className="flex items-start gap-3 p-3 bg-gray-50 rounded-lg">
                        <div className="w-6 h-6 rounded-full bg-purple-500 text-white flex items-center justify-center text-xs font-bold">2</div>
                        <div className="flex-1">
                          <h4 className="text-sm font-medium text-gray-900">Explore variations</h4>
                          <p className="text-xs text-gray-600 mt-1">Generate multiple design options in the Variations tab</p>
                        </div>
                      </div>
                      <div className="flex items-start gap-3 p-3 bg-gray-50 rounded-lg">
                        <div className="w-6 h-6 rounded-full bg-purple-500 text-white flex items-center justify-center text-xs font-bold">3</div>
                        <div className="flex-1">
                          <h4 className="text-sm font-medium text-gray-900">Get cost analysis</h4>
                          <p className="text-xs text-gray-600 mt-1">Click "Get Renovation Plan" to see detailed costs</p>
                        </div>
                      </div>
                      <div className="flex items-start gap-3 p-3 bg-gray-50 rounded-lg">
                        <div className="w-6 h-6 rounded-full bg-purple-500 text-white flex items-center justify-center text-xs font-bold">4</div>
                        <div className="flex-1">
                          <h4 className="text-sm font-medium text-gray-900">Start your DIY guide</h4>
                          <p className="text-xs text-gray-600 mt-1">Get step-by-step instructions and shopping lists</p>
                        </div>
                      </div>
                    </div>
                  </div>
                )}
              </div>
            </div>
          )}
        </div>

        {/* Right Panel - Progress & Analysis - Resizable */}
        {showHistory && (
          <div className="relative flex-shrink-0 bg-white border-l border-gray-200 flex flex-col" style={{ width: `${rightSidebarWidth}px` }}>
            {/* Resize Handle */}
            <div
              className="absolute top-0 left-0 w-1 h-full cursor-ew-resize hover:bg-purple-400 bg-gray-200 transition-colors"
              onMouseDown={() => setIsResizingRight(true)}
            />

            {/* Show TransformationProgress during generation */}
            {isGenerating && (
              <div className="p-4">
                <TransformationProgress
                  steps={progressSteps}
                  currentStepId={currentStepId}
                  overallProgress={progressSteps.filter(s => s.status === 'complete').length / progressSteps.length * 100}
                />
              </div>
            )}

            {/* Show AnalysisCards after transformation complete */}
            {!isGenerating && transformedImage && (
              <div className="flex-1 overflow-y-auto">
                <AnalysisCards
                  costAnalysis={costAnalysis}
                  spatialAnalysis={spatialAnalysis}
                  detectedObjects={detectedObjects}
                  tutorials={costAnalysis?.tutorial_videos || []}
                  productLinks={costAnalysis?.product_links || {}}
                />
              </div>
            )}

            {/* Show History when idle */}
            {!isGenerating && !transformedImage && (
              <>
                <div className="p-4 border-b border-gray-200">
                  <h2 className="text-lg font-semibold text-gray-900 flex items-center gap-2">
                    <History className="w-5 h-5" />
                    Design History
                  </h2>
                </div>

                <div className="flex-1 p-4 overflow-y-auto">
                  {history.length === 0 ? (
                    <div className="text-center py-12">
                      <History className="w-12 h-12 mx-auto mb-3 text-gray-300" />
                      <p className="text-sm text-gray-500">Your design history will appear here</p>
                    </div>
                  ) : (
                    <div className="space-y-3">
                      {history.slice().reverse().map(node => (
                        <button
                          key={node.id}
                          onClick={() => loadHistoryNode(node)}
                          className={`w-full text-left p-3 rounded-lg transition-all ${currentHistoryId === node.id
                            ? 'bg-purple-50 border-2 border-purple-500 shadow-sm'
                            : 'bg-gray-50 border-2 border-transparent hover:bg-gray-100'
                            }`}
                        >
                          <img
                            src={node.imageUrl}
                            alt={node.prompt}
                            className="w-full h-32 object-cover rounded-lg mb-2"
                          />
                          <p className="text-xs text-gray-600 line-clamp-2 mb-1">{node.prompt}</p>
                          <p className="text-xs text-gray-400">
                            {new Date(node.timestamp).toLocaleTimeString()}
                          </p>
                        </button>
                      ))}
                    </div>
                  )}
                </div>
              </>
            )}
          </div>
        )}
      </div>
    </div>
  );
};

