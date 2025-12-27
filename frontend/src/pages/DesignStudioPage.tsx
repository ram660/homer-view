/**
 * Modern Design Studio Page
 * 
 * Comprehensive AI-powered design studio with:
 * - Left: Canvas controls (upload, styles, tools)
 * - Center: Transformation canvas (results, before/after, variations)
 * - Right: Insights panel (analysis, cost, tutorials, products)
 */

import { useState } from 'react';
import { AppShell } from '../components/layout/AppShell';
import { Wand2 } from 'lucide-react';
import { ErrorBoundary } from '../components/shared';
import { CanvasControl, TransformCanvas, InsightsPanel } from '../components/studio';

function DesignStudioPageContent() {
  const [uploadedFile, setUploadedFile] = useState<File | null>(null);
  const [uploadedPreview, setUploadedPreview] = useState<string | null>(null);
  const [referenceFiles, setReferenceFiles] = useState<File[]>([]);
  const [referencePreviews, setReferencePreviews] = useState<string[]>([]);
  const [customPrompt, setCustomPrompt] = useState('');
  const [selectedStyle, setSelectedStyle] = useState('modern');
  const [isProcessing, setIsProcessing] = useState(false);
  const [progress, setProgress] = useState(0);
  const [stage, setStage] = useState('');
  const [resultImage, setResultImage] = useState<string | null>(null);
  const [analysis, setAnalysis] = useState<any>(null);
  const [cost, setCost] = useState<any>(null);
  const [tutorials, setTutorials] = useState<any[]>([]);
  const [products, setProducts] = useState<any[]>([]);

  const handleImageUpload = (file: File, preview: string) => {
    setUploadedFile(file);
    setUploadedPreview(preview);
    setResultImage(null);
    setAnalysis(null);
    setCost(null);
    setTutorials([]);
    setProducts([]);
  };

  const handleReferenceImagesUpload = (files: File[], previews: string[]) => {
    setReferencePreviews(previews);
  };

  const handleImageRemove = () => {
    setUploadedFile(null);
    setUploadedPreview(null);
    setResultImage(null);
  };

  const handleReferenceRemove = (index: number) => {
    const newPreviews = [...referencePreviews];
    newPreviews[index] = '';
    setReferencePreviews(newPreviews);
  };

  const handleTransform = async () => {
    if (!uploadedFile) return;

    setIsProcessing(true);
    setProgress(10);
    setStage('Uploading...');

    try {
      // Build form data
      const formData = new FormData();
      formData.append('original_image', uploadedFile);
      
      // Add reference images if any
      referencePreviews.forEach((preview, index) => {
        if (preview) {
          // Note: We're using previews as placeholders, in production you'd upload actual files
          formData.append(`reference_${index}`, uploadedFile); // Placeholder
        }
      });

      // Build prompt combining custom prompt and style
      const fullPrompt = customPrompt 
        ? `${customPrompt}. Style: ${selectedStyle}` 
        : `Transform this room to ${selectedStyle} style`;
      
      formData.append('prompt', fullPrompt);
      formData.append('creativity', '0.7');

      setProgress(30);
      setStage('Transforming...');

      const response = await fetch('/api/v1/design/studio', {
        method: 'POST',
        body: formData,
      });

      if (!response.ok) {
        throw new Error(`Transformation failed: ${response.statusText}`);
      }

      setProgress(70);
      setStage('Processing results...');

      const data = await response.json();

      // Update result image
      if (data.image_url) {
        setResultImage(data.image_url);
      }

      // Extract metadata
      if (data.metadata) {
        // Cost estimate
        if (data.metadata.cost_estimate) {
          const costData = data.metadata.cost_estimate;
          setCost({
            materials: costData.materials_cost || 0,
            labor: costData.labor_cost || 0,
            diy_total: costData.total_project_cost || 0,
            pro_total: (costData.total_project_cost || 0) + (costData.labor_cost || 0),
            savings: costData.labor_cost || 0,
            savings_percent: costData.labor_cost 
              ? Math.round((costData.labor_cost / ((costData.total_project_cost || 0) + (costData.labor_cost || 0))) * 100) 
              : 0
          });
        }

        // Tutorial videos
        if (data.metadata.tutorial_videos && Array.isArray(data.metadata.tutorial_videos)) {
          setTutorials(data.metadata.tutorial_videos.map((video: any) => ({
            title: video.title,
            url: video.url,
            duration: video.duration || 'N/A',
            channel: video.channel_name || video.channel || 'YouTube',
            thumbnail: video.thumbnail_url || `https://img.youtube.com/vi/${extractYouTubeId(video.url)}/mqdefault.jpg`
          })));
        }

        // Product links
        if (data.metadata.product_links) {
          const productList: any[] = [];
          Object.entries(data.metadata.product_links).forEach(([category, items]: [string, any]) => {
            if (Array.isArray(items)) {
              items.forEach((item: any) => {
                productList.push({
                  name: item.product_name || item.name,
                  price: item.price || 0,
                  url: item.url,
                  store: item.store || 'Store',
                  image: item.image_url
                });
              });
            }
          });
          setProducts(productList);
        }

        // Room analysis (mock for now, can be enhanced with real data from backend)
        setAnalysis({
          room_type: data.metadata.room_type || 'Living Room',
          size: data.metadata.size || '15\' × 20\' (300 sq ft)',
          style: selectedStyle.charAt(0).toUpperCase() + selectedStyle.slice(1)
        });
      }

      setProgress(100);
      setStage('Complete!');
      
      // Reset progress after a delay
      setTimeout(() => {
        setProgress(0);
        setStage('');
      }, 2000);

    } catch (error) {
      console.error('Transformation error:', error);
      alert(`Transformation failed: ${error instanceof Error ? error.message : 'Unknown error'}`);
      setProgress(0);
      setStage('');
    } finally {
      setIsProcessing(false);
    }
  };

  const extractYouTubeId = (url: string): string => {
    const match = url.match(/(?:youtube\.com\/(?:[^\/]+\/.+\/|(?:v|e(?:mbed)?)\/|.*[?&]v=)|youtu\.be\/)([^"&?\/\s]{11})/);
    return match ? match[1] : '';
  };

  const handleDownload = () => {
    if (resultImage) {
      const link = document.createElement('a');
      link.href = resultImage;
      link.download = `transformed-${selectedStyle}-${Date.now()}.png`;
      link.click();
    }
  };

  return (
    <AppShell>
      {/* Header */}
      <div className="bg-gradient-to-r from-blue-600 to-purple-600 text-white py-6 px-8">
        <div className="w-full flex items-center justify-between">
          <div className="flex items-center gap-3">
            <Wand2 className="w-8 h-8" />
            <div>
              <h1 className="text-2xl font-bold">Design Studio</h1>
              <p className="text-sm text-blue-100">AI-Powered Home Transformation</p>
            </div>
          </div>
          <div className="flex gap-2">
            <button className="px-4 py-2 bg-white/20 hover:bg-white/30 rounded-lg text-sm font-medium transition-colors">
              Save Project
            </button>
            <button className="px-4 py-2 bg-white text-blue-600 hover:bg-blue-50 rounded-lg text-sm font-medium transition-colors">
              Export to Guide
            </button>
          </div>
        </div>
      </div>

      {/* 3-Panel Layout - FULL WIDTH */}
      {/* 3-Panel Layout - Flexible Page Scroll */}
      <div className="w-full max-w-[1920px] mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-8 items-start">
          
          {/* Left Panel - Canvas Control */}
          <div className="lg:col-span-4 xl:col-span-3 space-y-6">
            <CanvasControl
              onImageUpload={handleImageUpload}
              onReferenceImagesUpload={handleReferenceImagesUpload}
              onStyleSelect={setSelectedStyle}
              onCustomPromptChange={setCustomPrompt}
              selectedStyle={selectedStyle}
              uploadedImage={uploadedPreview}
              referenceImages={referencePreviews}
              customPrompt={customPrompt}
              onImageRemove={handleImageRemove}
              onReferenceRemove={handleReferenceRemove}
              disabled={isProcessing}
              onTransform={handleTransform}
            />
          </div>
          
          {/* Center Panel - Transformation Canvas */}
          <div className="lg:col-span-8 xl:col-span-6 space-y-6">
            <div className="min-h-[600px]">
              <TransformCanvas
                originalImage={uploadedPreview}
                resultImage={resultImage}
                isProcessing={isProcessing}
                progress={progress}
                stage={stage}
                onDownload={handleDownload}
              />
            </div>
          </div>
          
          {/* Right Panel - Insights */}
          <div className="lg:col-span-12 xl:col-span-3 space-y-6">
            <InsightsPanel
              analysis={analysis}
              cost={cost}
              tutorials={tutorials}
              products={products}
            />
          </div>
        </div>
      </div>
    </AppShell>
  );
}

export default function DesignStudioPage() {
  return (
    <ErrorBoundary showDetails={import.meta.env.DEV}>
      <DesignStudioPageContent />
    </ErrorBoundary>
  );
}
