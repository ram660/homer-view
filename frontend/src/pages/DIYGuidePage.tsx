/**
 * DIY Guide Generation Page
 * Main page for creating streaming DIY guides with multi-image support
 * NO AUTHENTICATION REQUIRED - Open to all users
 *
 * SUPPORTS TWO ENTRY MODES:
 * 1. From Transform Studio: Receives transformation data (images, dimensions, materials, style)
 * 2. Direct Entry: User uploads images and describes project
 */

import React, { useState, useMemo } from 'react';
import { MultiImageUpload } from '../components/diy/MultiImageUpload';
import { ThinkingProcessDisplay } from '../components/diy/ThinkingProcessDisplay';
import { ImageAnalysisDisplay } from '../components/diy/ImageAnalysisDisplay';
import { EnhancedAnalysisCard } from '../components/diy/EnhancedAnalysisCard';
import { SectionProgressTracker, type SectionStatus } from '../components/diy/SectionProgressTracker';
import { LayoutRouter } from '../components/diy/layouts/LayoutRouter';
import { useDIYStreaming } from '../hooks/useDIYStreaming';

// Transformation data from Product 1 (Transform Studio)
export interface TransformationData {
  originalImage: string;  // Base64 or URL
  transformedImage: string;  // Base64 or URL
  dimensions?: {
    room_length_m: number;
    room_width_m: number;
    ceiling_height_m: number;
    floor_area_sqft: number;
  };
  materials?: Array<{
    type: string;
    name: string;
    current: boolean;
  }>;
  colors?: Array<{
    hex: string;
    name: string;
  }>;
  style?: string;  // "modern", "traditional", etc.
  transformPrompt?: string;
  complexity?: string;  // "easy", "medium", "hard"
  projectType?: string;  // "kitchen", "bathroom", etc.
}

interface DIYGuidePageProps {
  onBack?: () => void;
  transformationData?: TransformationData;  // NEW: Optional transformation data from Product 1
}

const PROJECT_TYPES = [
  { value: 'kitchen', label: '🍳 Kitchen', description: 'Countertops, backsplash, cabinets' },
  { value: 'bathroom', label: '🚿 Bathroom', description: 'Fixtures, tiling, vanity' },
  { value: 'garage', label: '🚗 Garage', description: 'Storage, flooring, organization' },
  { value: 'basement', label: '🏠 Basement', description: 'Finishing, moisture, egress' },
  { value: 'exterior', label: '🌳 Exterior', description: 'Siding, painting, landscaping' },
  { value: 'flooring', label: '📐 Flooring', description: 'Hardwood, tile, laminate' },
  { value: 'painting', label: '🎨 Painting', description: 'Walls, trim, cabinets' },
  { value: 'general', label: '🔧 General', description: 'Other home improvements' }
];

export const DIYGuidePage: React.FC<DIYGuidePageProps> = ({ onBack, transformationData }) => {
  const [images, setImages] = useState<File[]>([]);
  const [transformationPrompt, setTransformationPrompt] = useState(
    transformationData?.transformPrompt || ''
  );
  const [projectType, setProjectType] = useState(
    transformationData?.projectType || 'kitchen'
  );

  // Prepare context from transformation data
  const transformationContext = transformationData ? {
    from_transformation: true,
    original_image: transformationData.originalImage,
    transformed_image: transformationData.transformedImage,
    dimensions: transformationData.dimensions,
    style: transformationData.style,
    complexity: transformationData.complexity
  } : undefined;

  // Prepare materials from transformation data
  const transformationMaterials = transformationData?.materials || [];

  const {
    guide,
    isStreaming,
    isComplete,
    progress,
    currentPhase,
    currentMessage,
    thinkingSteps,
    uiComponents,
    dimensions,
    imageContexts,
    completedSections,  // NEW: Get completed sections
    error,
    startStreaming,
    cancelStreaming
  } = useDIYStreaming({
    images,
    transformationPrompt,
    projectType,
    materials: transformationMaterials,
    context: transformationContext
  });

  const handleGenerate = () => {
    // If coming from transformation, images are optional
    if (!transformationData && images.length === 0) {
      alert('Please upload at least one image');
      return;
    }
    if (!transformationPrompt.trim()) {
      alert('Please describe your project');
      return;
    }
    startStreaming();
  };

  // Can generate if:
  // 1. Coming from transformation (has transformationData) and has description, OR
  // 2. Direct entry: has images and description
  const canGenerate = (
    (transformationData && transformationPrompt.trim().length > 0) ||
    (images.length > 0 && transformationPrompt.trim().length > 0)
  ) && !isStreaming;

  // Compute section statuses for progress tracker
  const sectionStatuses = useMemo((): SectionStatus[] => {
    const statuses: SectionStatus[] = [
      {
        section: 'analyzing',
        label: 'Analyzing Images',
        icon: '🔍',
        status: completedSections.has('dimensions') ? 'complete' :
                currentPhase === 'analyzing' ? 'in_progress' : 'pending'
      },
      {
        section: 'materials',
        label: 'Materials & Tools',
        icon: '📦',
        status: completedSections.has('materials') || completedSections.has('overview') ? 'complete' :
                currentPhase === 'generating' ? 'in_progress' : 'pending'
      },
      {
        section: 'steps',
        label: 'Step-by-Step Guide',
        icon: '📋',
        status: completedSections.has('steps') || completedSections.has('overview') ? 'complete' :
                currentPhase === 'generating' ? 'in_progress' : 'pending',
        progress: guide?.steps ? { current: guide.steps.length, total: guide.steps.length } : undefined
      },
      {
        section: 'images',
        label: 'Visual Guides',
        icon: '🎨',
        status: completedSections.has('complete') ? 'complete' :
                currentPhase === 'generating_images' ? 'in_progress' : 'pending',
        progress: guide?.steps ? {
          current: Object.keys({}).length,
          total: Math.min(6, guide.steps.length)
        } : undefined
      },
      {
        section: 'verification',
        label: 'Verification',
        icon: '✓',
        status: completedSections.has('complete') ? 'complete' :
                currentPhase === 'verifying' ? 'in_progress' : 'pending'
      }
    ];
    return statuses;
  }, [completedSections, currentPhase, guide]);

  return (
    <div className="diy-guide-page">
      {/* Header */}
      <header className="page-header">
        {onBack && (
          <button className="back-btn" onClick={onBack}>
            <svg width="20" height="20" viewBox="0 0 24 24" fill="none">
              <path d="M19 12H5M5 12L12 19M5 12L12 5" stroke="currentColor" strokeWidth="2" strokeLinecap="round"/>
            </svg>
            Back
          </button>
        )}
        <div className="header-content">
          <div className="brand-header">
            <img src="/assets/homerview-logo.png" alt="HomerView AI" className="brand-logo" />
          </div>
          <h1>🛠️ DIY Guide Generator</h1>
          <p>Upload images and get step-by-step renovation guidance powered by AI</p>
        </div>
      </header>

      {/* Transformation Header - Only if coming from Product 1 */}
      {transformationData && (
        <div className="transformation-header">
          <div className="transformation-banner">
            <div className="banner-content">
              <h2 className="banner-title">🎯 You're Building This Design</h2>
              <p className="banner-subtitle">
                {transformationData.style ? `${transformationData.style.charAt(0).toUpperCase() + transformationData.style.slice(1)} Style` : ''}
                {transformationData.projectType ? ` ${transformationData.projectType.charAt(0).toUpperCase() + transformationData.projectType.slice(1)} Renovation` : ''}
              </p>
            </div>
          </div>

          <div className="transformation-comparison">
            <div className="comparison-container">
              {/* Before Image */}
              <div className="comparison-image before">
                <img src={transformationData.originalImage} alt="Before" />
                <div className="image-label before-label">Before</div>
              </div>

              {/* Arrow */}
              <div className="comparison-arrow">
                <svg width="48" height="48" viewBox="0 0 24 24" fill="none">
                  <path d="M5 12h14m0 0l-6-6m6 6l-6 6" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
                </svg>
              </div>

              {/* After Image */}
              <div className="comparison-image after">
                <img src={transformationData.transformedImage} alt="After - Your Goal" />
                <div className="image-label after-label">Your Goal</div>
              </div>
            </div>

            {/* Quick Stats */}
            {(transformationData.dimensions || transformationData.style || transformationData.complexity) && (
              <div className="transformation-stats">
                {transformationData.dimensions && (
                  <div className="stat-item">
                    <span className="stat-label">Room Size</span>
                    <span className="stat-value">
                      {transformationData.dimensions.room_length_m}' × {transformationData.dimensions.room_width_m}'
                    </span>
                  </div>
                )}
                {transformationData.style && (
                  <div className="stat-item">
                    <span className="stat-label">Style</span>
                    <span className="stat-value">{transformationData.style}</span>
                  </div>
                )}
                {transformationData.complexity && (
                  <div className="stat-item">
                    <span className="stat-label">Complexity</span>
                    <span className="stat-value">{transformationData.complexity}</span>
                  </div>
                )}
              </div>
            )}

            {/* Detected Materials */}
            {transformationData.materials && transformationData.materials.length > 0 && (
              <div className="detected-materials">
                <h4>📦 Current Materials Detected</h4>
                <div className="materials-list">
                  {transformationData.materials.map((material, index) => (
                    <div key={index} className="material-chip">
                      {material.name}
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>
        </div>
      )}

      {/* Main Content */}
      <div className="page-content">
        {/* Left Column - Input */}
        <div className="input-section">
          {/* Show message if coming from transformation */}
          {transformationData && (
            <div className="section-card info-card">
              <div className="info-icon">✨</div>
              <h3>Building Your Transformation</h3>
              <p>
                We've pre-filled your project details based on the transformation.
                You can add more images or adjust the description below.
              </p>
            </div>
          )}

          <div className="section-card">
            <h2>1. Upload Project Images {transformationData ? '(Optional)' : ''}</h2>
            <p className="section-description">
              {transformationData
                ? 'Add more photos from different angles for better accuracy (optional)'
                : 'Add multiple photos from different angles for better dimension accuracy'
              }
            </p>
            <MultiImageUpload onImagesChange={setImages} maxImages={10} />
          </div>

          <div className="section-card">
            <h2>2. Select Project Type</h2>
            <div className="project-type-grid">
              {PROJECT_TYPES.map((type) => (
                <button
                  key={type.value}
                  className={`project-type-btn ${projectType === type.value ? 'selected' : ''}`}
                  onClick={() => setProjectType(type.value)}
                >
                  <span className="type-label">{type.label}</span>
                  <span className="type-description">{type.description}</span>
                </button>
              ))}
            </div>
          </div>

          <div className="section-card">
            <h2>3. Describe Your Project</h2>
            <textarea
              className="project-description"
              placeholder="e.g., Install subway tile backsplash behind the stove, remove old tiles first, modern white grout"
              value={transformationPrompt}
              onChange={(e) => setTransformationPrompt(e.target.value)}
              rows={4}
              disabled={isStreaming}
            />
          </div>
          
          {/* Action Buttons */}
          <div className="action-buttons">
            {isStreaming ? (
              <button className="btn btn-cancel" onClick={cancelStreaming}>
                <span>⏸️</span>
                Cancel Generation
              </button>
            ) : (
              <button
                className="btn btn-primary"
                onClick={handleGenerate}
                disabled={!canGenerate}
              >
                <span>✨</span>
                {isComplete ? 'Generate Another Guide' : 'Generate DIY Guide'}
              </button>
            )}
          </div>
        </div>

        {/* Right Column - Output */}
        <div className="output-section">
          {/* Spatial Analysis - Shows First */}
          {dimensions && (
            <div className="output-card">
              <ImageAnalysisDisplay
                dimensions={dimensions}
                imageContexts={imageContexts}
              />
            </div>
          )}

          {/* Enhanced Analysis Card - Show all 50+ data points */}
          {guide?.generation_metadata?.enhanced_analysis && (
            <div className="output-card">
              <EnhancedAnalysisCard enhancedAnalysis={guide.generation_metadata.enhanced_analysis} />
            </div>
          )}

          {/* Section Progress Tracker */}
          {isStreaming && (
            <SectionProgressTracker
              sections={sectionStatuses}
              currentPhase={currentPhase}
            />
          )}

          {/* Thinking Process */}
          {(isStreaming || thinkingSteps.length > 0) && (
            <div className="output-card">
              <ThinkingProcessDisplay
                thinkingSteps={thinkingSteps}
                currentPhase={currentPhase}
                currentMessage={currentMessage}
                progress={progress}
                isActive={isStreaming}
              />
            </div>
          )}

          {/* Error Display */}
          {error && (
            <div className="output-card error-card">
              <h3>❌ Error</h3>
              <p>{error}</p>
              <button className="btn btn-secondary" onClick={() => window.location.reload()}>
                Reload Page
              </button>
            </div>
          )}

          {/* Generated UI Components */}
          {uiComponents.length > 0 && (
            <div className="output-card">
              <h3>🧮 Interactive Tools</h3>
              {uiComponents.map((component, index) => (
                <div key={index} className="ui-component-wrapper">
                  <h4>{component.title}</h4>
                  <p className="component-description">{component.description}</p>
                  <div
                    dangerouslySetInnerHTML={{ __html: component.html_code }}
                  />
                  {component.javascript_code && (
                    <script dangerouslySetInnerHTML={{ __html: component.javascript_code }} />
                  )}
                </div>
              ))}
            </div>
          )}

          {/* Guide Display - Show during streaming for progressive reveal */}
          {guide && (
            <div className="output-card">
              <LayoutRouter
                guide={guide}
                projectType={projectType}
                dimensions={dimensions}
                imageContexts={imageContexts}
                isStreaming={isStreaming}
                completedSections={completedSections}
              />
            </div>
          )}

          {/* Empty State */}
          {!isStreaming && !guide && !error && (
            <div className="output-card empty-state">
              <div className="empty-icon">📋</div>
              <h3>Your DIY Guide Will Appear Here</h3>
              <p>Upload images, describe your project, and click "Generate DIY Guide" to get started.</p>
              <div className="features-list">
                <div className="feature-item">
                  <span className="feature-icon">✨</span>
                  <span>Real-time AI thinking process</span>
                </div>
                <div className="feature-item">
                  <span className="feature-icon">📐</span>
                  <span>Automatic dimension extraction</span>
                </div>
                <div className="feature-item">
                  <span className="feature-icon">🧮</span>
                  <span>Interactive calculators & tools</span>
                </div>
                <div className="feature-item">
                  <span className="feature-icon">🔍</span>
                  <span>BC building code verification</span>
                </div>
              </div>
            </div>
          )}
        </div>
      </div>

      <style>{`
        .diy-guide-page {
          min-height: 100vh;
          background: linear-gradient(to bottom, #f7fafc 0%, #e2e8f0 100%);
        }

        .page-header {
          background: white;
          padding: 2rem;
          box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
        }

        .back-btn {
          display: inline-flex;
          align-items: center;
          gap: 0.5rem;
          padding: 0.5rem 1rem;
          background: transparent;
          border: 1px solid #e2e8f0;
          border-radius: 6px;
          color: #4a5568;
          cursor: pointer;
          font-size: 0.875rem;
          margin-bottom: 1rem;
          transition: all 0.2s;
        }

        .back-btn:hover {
          background: #f7fafc;
          border-color: #cbd5e0;
        }

        .header-content h1 {
          font-size: 2rem;
          color: #1a202c;
          margin-bottom: 0.5rem;
        }

        .header-content p {
          color: #718096;
          font-size: 1rem;
        }

        .brand-header {
          text-align: center;
          margin-bottom: 1.5rem;
        }

        .brand-logo {
          max-width: 400px;
          width: 100%;
          height: auto;
        }

        @media (max-width: 768px) {
          .brand-logo {
            max-width: 280px;
          }
        }

        .page-content {
          max-width: 1200px;
          margin: 0 auto;
          padding: 2rem;
        }

        .input-section {
          width: 100%;
          margin-bottom: 2rem;
        }

        .output-section {
          width: 100%;
        }

        @media (max-width: 768px) {
          .page-content {
            padding: 1rem;
          }
        }

        .section-card, .output-card {
          background: white;
          border-radius: 12px;
          padding: 1.5rem;
          box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
          margin-bottom: 1.5rem;
        }

        .info-card {
          background: linear-gradient(135deg, #ebf8ff 0%, #e6fffa 100%);
          border: 2px solid #4299e1;
          text-align: center;
        }

        .info-icon {
          font-size: 3rem;
          margin-bottom: 0.5rem;
        }

        .info-card h3 {
          font-size: 1.25rem;
          color: #2c5282;
          margin-bottom: 0.5rem;
        }

        .info-card p {
          color: #2d3748;
          font-size: 0.9375rem;
        }

        .section-card h2 {
          font-size: 1.25rem;
          color: #2d3748;
          margin-bottom: 0.5rem;
        }

        .section-description {
          color: #718096;
          font-size: 0.875rem;
          margin-bottom: 1rem;
        }

        .project-type-grid {
          display: grid;
          grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
          gap: 0.75rem;
        }

        .project-type-btn {
          padding: 1rem;
          border: 2px solid #e2e8f0;
          border-radius: 8px;
          background: white;
          cursor: pointer;
          text-align: left;
          transition: all 0.2s;
        }

        .project-type-btn:hover {
          border-color: #cbd5e0;
          background: #f7fafc;
        }

        .project-type-btn.selected {
          border-color: #4299e1;
          background: #ebf8ff;
        }

        .type-label {
          display: block;
          font-weight: 600;
          color: #2d3748;
          margin-bottom: 0.25rem;
        }

        .type-description {
          display: block;
          font-size: 0.875rem;
          color: #718096;
        }

        .project-description {
          width: 100%;
          padding: 0.75rem;
          border: 1px solid #e2e8f0;
          border-radius: 8px;
          font-family: inherit;
          font-size: 0.9375rem;
          resize: vertical;
        }

        .project-description:focus {
          outline: none;
          border-color: #4299e1;
          box-shadow: 0 0 0 3px rgba(66, 153, 225, 0.1);
        }

        .action-buttons {
          display: flex;
          gap: 1rem;
        }

        .btn {
          flex: 1;
          padding: 1rem 1.5rem;
          border-radius: 8px;
          border: none;
          font-weight: 600;
          font-size: 1rem;
          cursor: pointer;
          display: flex;
          align-items: center;
          justify-content: center;
          gap: 0.5rem;
          transition: all 0.2s;
        }

        .btn-primary {
          background: linear-gradient(135deg, #4299e1 0%, #3182ce 100%);
          color: white;
        }

        .btn-primary:hover:not(:disabled) {
          transform: translateY(-1px);
          box-shadow: 0 4px 12px rgba(66, 153, 225, 0.3);
        }

        .btn-primary:disabled {
          background: #cbd5e0;
          cursor: not-allowed;
        }

        .btn-cancel {
          background: #fc8181;
          color: white;
        }

        .btn-cancel:hover {
          background: #f56565;
        }

        .btn-secondary {
          background: #edf2f7;
          color: #4a5568;
        }

        .error-card {
          background: #fff5f5;
          border: 2px solid #fc8181;
        }

        .error-card h3 {
          color: #c53030;
        }

        .empty-state {
          text-align: center;
          padding: 3rem 2rem;
        }

        .empty-icon {
          font-size: 4rem;
          margin-bottom: 1rem;
        }

        .empty-state h3 {
          color: #2d3748;
          margin-bottom: 0.5rem;
        }

        .empty-state p {
          color: #718096;
          margin-bottom: 2rem;
        }

        .features-list {
          display: flex;
          flex-direction: column;
          gap: 0.75rem;
          align-items: flex-start;
          margin: 0 auto;
          max-width: 300px;
        }

        .feature-item {
          display: flex;
          align-items: center;
          gap: 0.75rem;
          font-size: 0.9375rem;
          color: #4a5568;
        }

        .feature-icon {
          font-size: 1.25rem;
        }

        .ui-component-wrapper {
          margin-bottom: 1.5rem;
          padding: 1rem;
          background: #f7fafc;
          border-radius: 8px;
        }

        .component-description {
          color: #718096;
          font-size: 0.875rem;
          margin-bottom: 1rem;
        }

        /* Transformation Header Styles */
        .transformation-header {
          background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
          color: white;
          margin-bottom: 2rem;
        }

        .transformation-banner {
          padding: 2rem;
          text-align: center;
        }

        .banner-content {
          max-width: 800px;
          margin: 0 auto;
        }

        .banner-title {
          font-size: 2rem;
          font-weight: 700;
          margin-bottom: 0.5rem;
          text-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
        }

        .banner-subtitle {
          font-size: 1.125rem;
          opacity: 0.95;
        }

        .transformation-comparison {
          background: white;
          padding: 2rem;
          border-radius: 12px 12px 0 0;
        }

        .comparison-container {
          display: flex;
          align-items: center;
          justify-content: center;
          gap: 2rem;
          margin-bottom: 2rem;
          flex-wrap: wrap;
        }

        .comparison-image {
          position: relative;
          flex: 1;
          min-width: 250px;
          max-width: 400px;
          border-radius: 12px;
          overflow: hidden;
          box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
        }

        .comparison-image img {
          width: 100%;
          height: auto;
          display: block;
        }

        .image-label {
          position: absolute;
          top: 1rem;
          padding: 0.5rem 1rem;
          border-radius: 6px;
          font-weight: 600;
          font-size: 0.875rem;
          text-transform: uppercase;
          letter-spacing: 0.5px;
        }

        .before-label {
          left: 1rem;
          background: rgba(0, 0, 0, 0.7);
          color: white;
        }

        .after-label {
          right: 1rem;
          background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
          color: white;
        }

        .comparison-arrow {
          color: #667eea;
          flex-shrink: 0;
        }

        .transformation-stats {
          display: flex;
          justify-content: center;
          gap: 2rem;
          padding: 1.5rem;
          background: #f7fafc;
          border-radius: 8px;
          margin-bottom: 1.5rem;
          flex-wrap: wrap;
        }

        .stat-item {
          display: flex;
          flex-direction: column;
          align-items: center;
          gap: 0.25rem;
        }

        .stat-label {
          font-size: 0.875rem;
          color: #718096;
          text-transform: uppercase;
          letter-spacing: 0.5px;
        }

        .stat-value {
          font-size: 1.125rem;
          font-weight: 600;
          color: #2d3748;
          text-transform: capitalize;
        }

        .detected-materials {
          padding: 1.5rem;
          background: #f7fafc;
          border-radius: 8px;
        }

        .detected-materials h4 {
          font-size: 1rem;
          color: #2d3748;
          margin-bottom: 1rem;
        }

        .materials-list {
          display: flex;
          flex-wrap: wrap;
          gap: 0.5rem;
        }

        .material-chip {
          padding: 0.5rem 1rem;
          background: white;
          border: 1px solid #e2e8f0;
          border-radius: 20px;
          font-size: 0.875rem;
          color: #4a5568;
        }

        @media (max-width: 768px) {
          .banner-title {
            font-size: 1.5rem;
          }

          .comparison-container {
            flex-direction: column;
            gap: 1rem;
          }

          .comparison-arrow {
            transform: rotate(90deg);
          }

          .transformation-stats {
            flex-direction: column;
            gap: 1rem;
          }
        }
      `}</style>
    </div>
  );
};
