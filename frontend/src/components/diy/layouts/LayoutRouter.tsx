/**
 * Layout Router
 * Automatically selects the appropriate layout based on guide mode
 */

import React, { useMemo, useState, useEffect } from 'react';
import { DIYGuide, ProjectDimensions, ImageContext } from '../../../hooks/useDIYStreaming';
import { detectGuideMode, getModeIcon, getModeColor } from '../../../utils/modeDetection';
import { AssemblyGuideLayout } from './AssemblyGuideLayout';
import { RenovationGuideLayout } from './RenovationGuideLayout';
import { RepairGuideLayout } from './RepairGuideLayout';
import { DIYGuideDisplay } from '../DIYGuideDisplay';
import { PrintLayout } from '../PrintLayout';
import { ShareButtons } from '../ShareButtons';

interface LayoutRouterProps {
  guide: DIYGuide;
  projectType?: string;
  stepImages?: Record<number, string>;
  dimensions?: ProjectDimensions;
  imageContexts?: ImageContext[];
  isStreaming?: boolean;
  completedSections?: Set<string>;
}

export const LayoutRouter: React.FC<LayoutRouterProps> = ({
  guide,
  projectType,
  stepImages: externalStepImages,
  dimensions,
  imageContexts,
  isStreaming,
  completedSections
}) => {
  const [showPrintView, setShowPrintView] = useState(false);
  const [stepImages, setStepImages] = useState<Record<number, string>>(externalStepImages || {});
  const [generatingImages, setGeneratingImages] = useState(false);
  const [isGeneratingPDF, setIsGeneratingPDF] = useState(false);

  const API_URL = (import.meta as any).env?.VITE_API_URL || 'http://localhost:8000';

  // PDF Download Handler
  const handleDownloadPDF = async () => {
    try {
      setIsGeneratingPDF(true);
      
      // Load logo as base64
      const logoResponse = await fetch('/assets/homerview-logo.png');
      const logoBlob = await logoResponse.blob();
      const logoBase64 = await new Promise<string>((resolve) => {
        const reader = new FileReader();
        reader.onloadend = () => {
          const base64 = reader.result as string;
          resolve(base64.split(',')[1]);
        };
        reader.readAsDataURL(logoBlob);
      });
      
      // Call PDF generation API
      const response = await fetch(`${API_URL}/api/v1/pdf/generate-guide`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          guide_data: guide,
          logo_base64: logoBase64
        }),
      });

      if (!response.ok) {
        throw new Error('PDF generation failed');
      }

      // Download the PDF
      const blob = await response.blob();
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `${guide.title.replace(/\s+/g, '_')}_HomerViewAI.pdf`;
      document.body.appendChild(a);
      a.click();
      window.URL.revokeObjectURL(url);
      document.body.removeChild(a);
      
      console.log('✅ PDF downloaded successfully');
    } catch (error) {
      console.error('Failed to generate PDF:', error);
      alert('Failed to generate PDF. Please try again.');
    } finally {
      setIsGeneratingPDF(false);
    }
  };

  // Early return if no guide data yet
  if (!guide) {
    return (
      <div className="layout-router">
        <div className="loading-message">
          <p>Loading guide...</p>
        </div>
      </div>
    );
  }

  // Auto-generate step images when guide is ready
  useEffect(() => {
    const generateStepImages = async () => {
      if (!guide || !guide.steps || guide.steps.length === 0 || generatingImages) return;

      // Don't regenerate if we already have images
      const maxImages = Math.min(6, guide.steps.length);
      if (Object.keys(stepImages).length >= maxImages) return;

      try {
        setGeneratingImages(true);
        const API_URL = (import.meta as any).env?.VITE_API_URL || '';
        console.log('🎨 Generating step images for guide...');

        const response = await fetch(`${API_URL}/api/v1/design/images/batch-generate-step-images`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            steps: guide.steps.map(step => ({
              step_number: step.step_number,
              title: step.title,
              instructions: step.instructions,
              difficulty: step.difficulty,
              safety_warnings: step.safety_warnings || [],
              common_mistakes: step.common_mistakes || [],
              pro_tips: step.pro_tips || []
            })),
            project_type: guide.project_type || projectType || 'general',
            max_images: 6
          })
        });

        if (response.ok) {
          const data = await response.json();
          console.log('✅ Received step images:', Object.keys(data.step_images || {}));

          // Convert string keys to numbers
          const normalizedImages: Record<number, string> = {};
          Object.entries(data.step_images || {}).forEach(([key, value]) => {
            normalizedImages[parseInt(key)] = value as string;
          });

          setStepImages(prev => ({...prev, ...normalizedImages}));
        } else {
          console.error('❌ Failed to generate step images:', response.status);
        }
      } catch (error) {
        console.error('Failed to generate step images:', error);
      } finally {
        setGeneratingImages(false);
      }
    };

    generateStepImages();
  }, [guide?.steps?.length]); // Only run when guide steps are available

  // Detect the guide mode
  const modeDetection = useMemo(() => {
    return detectGuideMode(guide, projectType);
  }, [guide, projectType]);

  const { mode, confidence, reason } = modeDetection;

  // Show mode badge
  const modeBadge = (
    <div className="mode-badge-container">
      <div 
        className="mode-badge" 
        style={{ 
          background: getModeColor(mode),
          borderColor: getModeColor(mode)
        }}
      >
        <span className="mode-icon">{getModeIcon(mode)}</span>
        <span className="mode-name">{mode.toUpperCase()} MODE</span>
        <span className="mode-confidence">{Math.round(confidence * 100)}% match</span>
      </div>
      <p className="mode-reason">{reason}</p>
    </div>
  );

  // Route to appropriate layout
  let layoutComponent;

  switch (mode) {
    case 'assembly':
      layoutComponent = (
        <AssemblyGuideLayout 
          guide={guide}
          stepImages={stepImages}
          dimensions={dimensions}
          imageContexts={imageContexts}
          isStreaming={isStreaming}
        />
      );
      break;

    case 'renovation':
      layoutComponent = (
        <RenovationGuideLayout 
          guide={guide}
          stepImages={stepImages}
          dimensions={dimensions}
          imageContexts={imageContexts}
          isStreaming={isStreaming}
        />
      );
      break;

    case 'repair':
      layoutComponent = (
        <RepairGuideLayout 
          guide={guide}
          stepImages={stepImages}
          dimensions={dimensions}
          imageContexts={imageContexts}
          isStreaming={isStreaming}
        />
      );
      break;

    case 'landscaping':
    case 'generic':
    default:
      // Fall back to the original DIYGuideDisplay for landscaping and generic
      layoutComponent = (
        <DIYGuideDisplay 
          guide={guide}
          dimensions={dimensions}
          imageContexts={imageContexts}
          isStreaming={isStreaming}
          completedSections={completedSections}
        />
      );
      break;
  }

  // If print view is active, show print layout
  if (showPrintView) {
    return (
      <div className="layout-router">
        <div className="no-print" style={{ marginBottom: '1rem', textAlign: 'center' }}>
          <button
            onClick={() => setShowPrintView(false)}
            style={{
              background: '#718096',
              color: 'white',
              border: 'none',
              padding: '0.75rem 1.5rem',
              borderRadius: '8px',
              cursor: 'pointer',
              fontSize: '1rem'
            }}
          >
            ← Back to Guide
          </button>
        </div>
        <PrintLayout guide={guide} stepImages={stepImages} />
        <style>{routerStyles}</style>
      </div>
    );
  }

  return (
    <div className="layout-router">
      {modeBadge}

      {/* Action Buttons */}
      <div className="action-buttons-container no-print">
        <ShareButtons guide={guide} stepImages={stepImages} />
        <button
          onClick={() => setShowPrintView(true)}
          className="print-toggle-button"
        >
          🖨️ Print View
        </button>
      </div>

      {layoutComponent}

      <style>{routerStyles}</style>
    </div>
  );
};

const routerStyles = `
  .layout-router {
    width: 100%;
    position: relative;
  }

  .action-buttons-container {
    position: absolute;
    top: 0;
    right: 0;
    z-index: 100;
    display: flex;
    gap: 0.75rem;
    align-items: center;
  }

  .print-toggle-button {
    background: #4299e1;
    color: white;
    border: none;
    padding: 0.75rem 1.5rem;
    border-radius: 8px;
    font-size: 0.875rem;
    font-weight: 600;
    cursor: pointer;
    box-shadow: 0 2px 8px rgba(66, 153, 225, 0.3);
    transition: all 0.2s ease;
  }

  .print-toggle-button:hover {
    background: #3182ce;
    transform: translateY(-2px);
    box-shadow: 0 4px 12px rgba(66, 153, 225, 0.4);
  }

  .mode-badge-container {
    margin-bottom: 1.5rem;
    text-align: center;
  }

  .mode-badge {
    display: inline-flex;
    align-items: center;
    gap: 0.75rem;
    padding: 0.75rem 1.5rem;
    border-radius: 24px;
    border: 2px solid;
    color: white;
    font-weight: 600;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.15);
    margin-bottom: 0.5rem;
  }

  .mode-icon {
    font-size: 1.5rem;
  }

  .mode-name {
    font-size: 0.875rem;
    letter-spacing: 0.5px;
  }

  .mode-confidence {
    font-size: 0.75rem;
    opacity: 0.9;
    background: rgba(255, 255, 255, 0.2);
    padding: 0.25rem 0.5rem;
    border-radius: 12px;
  }

  .mode-reason {
    font-size: 0.875rem;
    color: #718096;
    margin: 0.5rem 0 0 0;
  }

  @media (max-width: 768px) {
    .mode-badge {
      flex-wrap: wrap;
      justify-content: center;
      padding: 0.5rem 1rem;
    }

    .mode-name {
      font-size: 0.75rem;
    }

    .mode-confidence {
      font-size: 0.625rem;
    }
  }
`;

