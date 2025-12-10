/**
 * Assembly Guide Layout
 * Optimized for assembly/installation projects
 * Features: Parts checklist, linear progression, step-by-step focus
 */

import React, { useState } from 'react';
import { DIYGuide, ProjectDimensions, ImageContext } from '../../../hooks/useDIYStreaming';
import { ImageLightbox } from '../ImageLightbox';
import { ImageAnalysisDisplay } from '../ImageAnalysisDisplay';
import { EnhancedAnalysisCard } from '../EnhancedAnalysisCard';

interface AssemblyGuideLayoutProps {
  guide: DIYGuide;
  stepImages?: Record<number, string>;
  dimensions?: ProjectDimensions;
  imageContexts?: ImageContext[];
  isStreaming?: boolean;
}

export const AssemblyGuideLayout: React.FC<AssemblyGuideLayoutProps> = ({ 
  guide, 
  stepImages = {},
  dimensions,
  imageContexts,
  isStreaming = false 
}) => {
  const [currentStep, setCurrentStep] = useState(0);
  const [completedSteps, setCompletedSteps] = useState<Set<number>>(new Set());
  const [checkedParts, setCheckedParts] = useState<Set<string>>(new Set());
  const [lightboxOpen, setLightboxOpen] = useState(false);
  const [lightboxIndex, setLightboxIndex] = useState(0);

  const toggleStepComplete = (stepIndex: number) => {
    const newCompleted = new Set(completedSteps);
    if (newCompleted.has(stepIndex)) {
      newCompleted.delete(stepIndex);
    } else {
      newCompleted.add(stepIndex);
    }
    setCompletedSteps(newCompleted);
  };

  const togglePartChecked = (partName: string) => {
    const newChecked = new Set(checkedParts);
    if (newChecked.has(partName)) {
      newChecked.delete(partName);
    } else {
      newChecked.add(partName);
    }
    setCheckedParts(newChecked);
  };

  const progressPercentage = guide.steps?.length 
    ? Math.round((completedSteps.size / guide.steps.length) * 100)
    : 0;

  return (
    <div className="assembly-guide-layout">
      {/* Spatial Analysis */}
      {dimensions && (
        <div className="analysis-section" style={{ marginBottom: '2rem' }}>
          <ImageAnalysisDisplay
            dimensions={dimensions}
            imageContexts={imageContexts || []}
          />
        </div>
      )}

      {/* Enhanced Analysis Card */}
      {guide.generation_metadata?.enhanced_analysis && (
        <div className="analysis-section" style={{ marginBottom: '2rem' }}>
          <EnhancedAnalysisCard enhancedAnalysis={guide.generation_metadata.enhanced_analysis} />
        </div>
      )}

      {/* Header with Progress */}
      <div className="assembly-header">
        <h1 className="assembly-title">🔧 {guide.title}</h1>
        <p className="assembly-summary">{guide.summary}</p>
        
        <div className="assembly-progress-bar">
          <div className="progress-fill" style={{ width: `${progressPercentage}%` }} />
          <span className="progress-text">
            {completedSteps.size} / {guide.steps?.length || 0} steps complete ({progressPercentage}%)
          </span>
        </div>
      </div>

      {/* Parts Checklist - "What's in the Box" */}
      {guide.things_you_need?.materials && guide.things_you_need.materials.length > 0 && (
        <div className="parts-checklist">
          <h2 className="checklist-title">📦 What's in the Box</h2>
          <p className="checklist-subtitle">Check off each part as you identify it</p>
          
          <div className="parts-grid">
            {guide.things_you_need.materials.map((material: any, idx: number) => (
              <div 
                key={idx} 
                className={`part-item ${checkedParts.has(material.name) ? 'checked' : ''}`}
                onClick={() => togglePartChecked(material.name)}
              >
                <div className="part-checkbox">
                  {checkedParts.has(material.name) ? '✓' : ' '}
                </div>
                <div className="part-details">
                  <div className="part-name">{material.name || material.item}</div>
                  <div className="part-quantity">{material.quantity || 'Qty: 1'}</div>
                  
                  {/* Product Purchase Links */}
                  <div style={{ display: 'flex', gap: '0.5rem', marginTop: '0.5rem', flexWrap: 'wrap' }}>
                    <a
                      href={`https://www.homedepot.ca/search?q=${encodeURIComponent(material.name || material.item)}`}
                      target="_blank"
                      rel="noopener noreferrer"
                      onClick={(e) => e.stopPropagation()}
                      style={{
                        background: '#f96302',
                        color: 'white',
                        padding: '0.25rem 0.5rem',
                        borderRadius: '4px',
                        fontSize: '0.75rem',
                        fontWeight: '600',
                        textDecoration: 'none'
                      }}
                    >
                      🏠 Home Depot
                    </a>
                    <a
                      href={`https://www.lowes.ca/search?searchTerm=${encodeURIComponent(material.name || material.item)}`}
                      target="_blank"
                      rel="noopener noreferrer"
                      onClick={(e) => e.stopPropagation()}
                      style={{
                        background: '#004990',
                        color: 'white',
                        padding: '0.25rem 0.5rem',
                        borderRadius: '4px',
                        fontSize: '0.75rem',
                        fontWeight: '600',
                        textDecoration: 'none'
                      }}
                    >
                      🔨 Lowes
                    </a>
                    <a
                      href={`https://www.amazon.ca/s?k=${encodeURIComponent(material.name || material.item)}`}
                      target="_blank"
                      rel="noopener noreferrer"
                      onClick={(e) => e.stopPropagation()}
                      style={{
                        background: '#ff9900',
                        color: '#232f3e',
                        padding: '0.25rem 0.5rem',
                        borderRadius: '4px',
                        fontSize: '0.75rem',
                        fontWeight: '600',
                        textDecoration: 'none'
                      }}
                    >
                      📦 Amazon
                    </a>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Tools Needed */}
      {guide.things_you_need?.tools && guide.things_you_need.tools.length > 0 && (
        <div className="tools-section">
          <h2 className="tools-title">🔨 Tools You'll Need</h2>
          <div className="tools-list">
            {guide.things_you_need.tools.map((tool: any, idx: number) => (
              <div key={idx} className="tool-item">
                <span className="tool-icon">🔧</span>
                <span className="tool-name">{tool.name || tool}</span>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Safety First */}
      {guide.safety_overview && guide.safety_overview.length > 0 && (
        <div className="safety-banner">
          <div className="safety-icon">⚠️</div>
          <div className="safety-content">
            <h3>Safety First</h3>
            <ul>
              {guide.safety_overview.slice(0, 3).map((item: any, idx: number) => (
                <li key={idx}>{item.warning || item}</li>
              ))}
            </ul>
          </div>
        </div>
      )}

      {/* Step-by-Step Instructions */}
      <div className="assembly-steps">
        <h2 className="steps-title">📋 Assembly Instructions</h2>

        {guide.steps?.map((step: any, index: number) => (
          <div
            key={index}
            className={`assembly-step ${completedSteps.has(index) ? 'completed' : ''} ${currentStep === index ? 'active' : ''}`}
          >
            <div className="step-header">
              <div className="step-number-badge">{step.step_number || index + 1}</div>
              <h3 className="step-title">{step.title}</h3>
              <button
                className="step-checkbox-btn"
                onClick={() => toggleStepComplete(index)}
                aria-label={completedSteps.has(index) ? 'Mark incomplete' : 'Mark complete'}
              >
                {completedSteps.has(index) ? '✓' : '○'}
              </button>
            </div>

            <div className="step-meta">
              <span className="step-time">⏱️ {step.estimated_time_minutes || 5} min</span>
              <span className="step-difficulty">📊 {step.difficulty || 'Medium'}</span>
            </div>

            {/* Step Image */}
            {stepImages[step.step_number] && (
              <div
                className="step-image-container clickable"
                onClick={() => {
                  const imageIndex = Object.keys(stepImages).indexOf(step.step_number.toString());
                  setLightboxIndex(imageIndex);
                  setLightboxOpen(true);
                }}
                title="Click to enlarge"
              >
                <img src={stepImages[step.step_number]} alt={step.title} className="step-image" />
                <div className="image-zoom-hint">🔍 Click to zoom</div>
              </div>
            )}

            {/* Step Instructions */}
            <ol className="step-instructions">
              {step.instructions?.map((instruction: string, idx: number) => (
                <li key={idx}>{instruction}</li>
              ))}
            </ol>

            {/* Step-specific YouTube Tutorial */}
            {step.video_tutorial_url && (
              <div className="step-video-tutorial">
                <h4>🎬 Video Tutorial for This Step:</h4>
                <a
                  href={step.video_tutorial_url}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="step-video-link"
                >
                  <svg className="play-icon" width="24" height="24" viewBox="0 0 24 24" fill="currentColor">
                    <path d="M8 5v14l11-7z"/>
                  </svg>
                  <span>Watch how to do this step</span>
                  <svg className="external-icon" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M10 6H6a2 2 0 00-2 2v10a2 2 0 002 2h10a2 2 0 002-2v-4M14 4h6m0 0v6m0-6L10 14" />
                  </svg>
                </a>
              </div>
            )}

            {/* Pro Tips */}
            {step.pro_tips && step.pro_tips.length > 0 && (
              <div className="pro-tips">
                <h4>💡 Pro Tips:</h4>
                <ul>
                  {step.pro_tips.map((tip: string, idx: number) => (
                    <li key={idx}>{tip}</li>
                  ))}
                </ul>
              </div>
            )}

            {/* Safety Warnings for this step */}
            {step.safety_warnings && step.safety_warnings.length > 0 && (
              <div className="step-safety-warnings">
                <h4>⚠️ Safety:</h4>
                <ul>
                  {step.safety_warnings.map((warning: string, idx: number) => (
                    <li key={idx}>{warning}</li>
                  ))}
                </ul>
              </div>
            )}
          </div>
        ))}
      </div>

      {/* YouTube Video Tutorials */}
      {guide.references && guide.references.length > 0 && (
        <div className="youtube-section">
          <h2 className="section-title">🎬 Video Tutorials</h2>
          <p className="section-subtitle">Watch these helpful tutorials for additional guidance</p>
          <div className="video-grid">
            {guide.references.map((ref: any, idx: number) => (
              <a
                key={idx}
                href={ref.url}
                target="_blank"
                rel="noopener noreferrer"
                className="video-card"
              >
                {ref.thumbnail && (
                  <img src={ref.thumbnail} alt={ref.title} className="video-thumbnail" />
                )}
                <div className="video-info">
                  <h3 className="video-title">{ref.title}</h3>
                  <p className="video-channel">{ref.channel || 'YouTube'}</p>
                  {ref.is_trusted_channel && (
                    <span className="trusted-badge">✓ Trusted Channel</span>
                  )}
                </div>
              </a>
            ))}
          </div>
        </div>
      )}

      {/* Image Lightbox */}
      {Object.keys(stepImages).length > 0 && (
        <ImageLightbox
          images={Object.entries(stepImages).map(([stepNum, url]) => {
            const step = guide.steps?.find(s => s.step_number === parseInt(stepNum));
            return {
              url,
              title: step?.title || `Step ${stepNum}`,
              stepNumber: parseInt(stepNum)
            };
          })}
          initialIndex={lightboxIndex}
          isOpen={lightboxOpen}
          onClose={() => setLightboxOpen(false)}
        />
      )}

      <style>{assemblyStyles}</style>
    </div>
  );
};

const assemblyStyles = `
  .assembly-guide-layout {
    max-width: 900px;
    margin: 0 auto;
    padding: 2rem;
  }

  .assembly-header {
    text-align: center;
    margin-bottom: 2rem;
  }

  .assembly-title {
    font-size: 2rem;
    font-weight: 700;
    color: #2d3748;
    margin-bottom: 0.5rem;
  }

  .assembly-summary {
    font-size: 1.125rem;
    color: #718096;
    margin-bottom: 1.5rem;
  }

  .assembly-progress-bar {
    position: relative;
    width: 100%;
    height: 40px;
    background: #e2e8f0;
    border-radius: 20px;
    overflow: hidden;
  }

  .progress-fill {
    height: 100%;
    background: linear-gradient(90deg, #4299e1 0%, #3182ce 100%);
    transition: width 0.3s ease;
  }

  .progress-text {
    position: absolute;
    top: 50%;
    left: 50%;
    transform: translate(-50%, -50%);
    font-weight: 600;
    color: #2d3748;
    font-size: 0.875rem;
  }

  .parts-checklist {
    background: white;
    border-radius: 12px;
    padding: 1.5rem;
    margin-bottom: 2rem;
    border: 2px solid #4299e1;
  }

  .checklist-title {
    font-size: 1.5rem;
    font-weight: 600;
    color: #2d3748;
    margin-bottom: 0.5rem;
  }

  .checklist-subtitle {
    color: #718096;
    margin-bottom: 1rem;
  }

  .parts-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(250px, 1fr));
    gap: 0.75rem;
  }

  .part-item {
    display: flex;
    align-items: center;
    gap: 0.75rem;
    padding: 0.75rem;
    background: #f7fafc;
    border-radius: 8px;
    border: 2px solid #e2e8f0;
    cursor: pointer;
    transition: all 0.2s ease;
  }

  .part-item:hover {
    border-color: #4299e1;
    background: #ebf8ff;
  }

  .part-item.checked {
    background: #c6f6d5;
    border-color: #48bb78;
  }

  .part-checkbox {
    width: 20px;
    height: 20px;
    cursor: pointer;
  }

  .part-info {
    flex: 1;
    display: flex;
    flex-direction: column;
  }

  .part-name {
    font-weight: 500;
    color: #2d3748;
  }

  .part-quantity {
    font-size: 0.875rem;
    color: #718096;
  }

  .tools-section {
    background: white;
    border-radius: 12px;
    padding: 1.5rem;
    margin-bottom: 2rem;
    border: 1px solid #e2e8f0;
  }

  .tools-title {
    font-size: 1.5rem;
    font-weight: 600;
    color: #2d3748;
    margin-bottom: 1rem;
  }

  .tools-list {
    display: flex;
    flex-wrap: wrap;
    gap: 0.75rem;
  }

  .tool-item {
    display: flex;
    align-items: center;
    gap: 0.5rem;
    padding: 0.5rem 1rem;
    background: #f7fafc;
    border-radius: 8px;
    border: 1px solid #e2e8f0;
  }

  .tool-icon {
    font-size: 1.25rem;
  }

  .tool-name {
    font-weight: 500;
    color: #2d3748;
  }

  .safety-banner {
    display: flex;
    gap: 1rem;
    padding: 1.5rem;
    background: #fef5e7;
    border-left: 4px solid #f59e0b;
    border-radius: 8px;
    margin-bottom: 2rem;
  }

  .safety-icon {
    font-size: 2rem;
  }

  .safety-content h3 {
    font-size: 1.25rem;
    font-weight: 600;
    color: #2d3748;
    margin-bottom: 0.5rem;
  }

  .safety-content ul {
    margin: 0;
    padding-left: 1.5rem;
    color: #4a5568;
  }

  .assembly-steps {
    margin-top: 2rem;
  }

  .steps-title {
    font-size: 1.75rem;
    font-weight: 600;
    color: #2d3748;
    margin-bottom: 1.5rem;
  }

  .assembly-step {
    background: white;
    border-radius: 12px;
    padding: 1.5rem;
    margin-bottom: 1.5rem;
    border: 2px solid #e2e8f0;
    transition: all 0.3s ease;
  }

  .assembly-step.active {
    border-color: #4299e1;
    box-shadow: 0 4px 12px rgba(66, 153, 225, 0.2);
  }

  .assembly-step.completed {
    background: #f0fff4;
    border-color: #48bb78;
  }

  .step-header {
    display: flex;
    align-items: center;
    gap: 1rem;
    margin-bottom: 0.75rem;
  }

  .step-number-badge {
    width: 40px;
    height: 40px;
    background: #4299e1;
    color: white;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    font-weight: 700;
    font-size: 1.125rem;
  }

  .assembly-step.completed .step-number-badge {
    background: #48bb78;
  }

  .step-title {
    flex: 1;
    font-size: 1.25rem;
    font-weight: 600;
    color: #2d3748;
    margin: 0;
  }

  .step-checkbox-btn {
    width: 32px;
    height: 32px;
    border-radius: 50%;
    border: 2px solid #cbd5e0;
    background: white;
    cursor: pointer;
    font-size: 1.25rem;
    display: flex;
    align-items: center;
    justify-content: center;
    transition: all 0.2s ease;
  }

  .step-checkbox-btn:hover {
    border-color: #4299e1;
    background: #ebf8ff;
  }

  .assembly-step.completed .step-checkbox-btn {
    background: #48bb78;
    border-color: #48bb78;
    color: white;
  }

  .step-meta {
    display: flex;
    gap: 1rem;
    margin-bottom: 1rem;
    font-size: 0.875rem;
    color: #718096;
  }

  .step-image-container {
    position: relative;
    width: 100%;
    margin: 1rem 0;
    border-radius: 8px;
    overflow: hidden;
  }

  .step-image-container.clickable {
    cursor: pointer;
    transition: transform 0.2s ease, box-shadow 0.2s ease;
  }

  .step-image-container.clickable:hover {
    transform: scale(1.02);
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
  }

  .step-image-container.clickable:hover .image-zoom-hint {
    opacity: 1;
  }

  .step-image {
    width: 100%;
    height: auto;
    display: block;
  }

  .image-zoom-hint {
    position: absolute;
    bottom: 0.5rem;
    right: 0.5rem;
    background: rgba(0, 0, 0, 0.7);
    color: white;
    padding: 0.375rem 0.75rem;
    border-radius: 4px;
    font-size: 0.875rem;
    opacity: 0;
    transition: opacity 0.2s ease;
    pointer-events: none;
  }

  .step-instructions {
    margin: 1rem 0 0 0;
    padding-left: 1.5rem;
  }

  .step-instructions li {
    margin-bottom: 0.5rem;
    color: #4a5568;
    line-height: 1.6;
  }

  .pro-tips {
    margin-top: 1rem;
    padding: 1rem;
    background: #f0f9ff;
    border-left: 3px solid #3b82f6;
    border-radius: 4px;
  }

  .pro-tips h4 {
    font-size: 0.875rem;
    font-weight: 600;
    color: #1e40af;
    margin-bottom: 0.5rem;
  }

  .pro-tips ul {
    margin: 0;
    padding-left: 1.5rem;
    color: #1e3a8a;
  }

  .step-safety-warnings {
    margin-top: 1rem;
    padding: 1rem;
    background: #fef5e7;
    border-left: 3px solid #f59e0b;
    border-radius: 4px;
  }

  .step-safety-warnings h4 {
    font-size: 0.875rem;
    font-weight: 600;
    color: #92400e;
    margin-bottom: 0.5rem;
  }

  .step-safety-warnings ul {
    margin: 0;
    padding-left: 1.5rem;
    color: #78350f;
  }

  .youtube-section {
    margin-top: 3rem;
    padding: 2rem;
    background: #f9fafb;
    border-radius: 12px;
  }

  .section-title {
    font-size: 1.5rem;
    font-weight: 700;
    color: #2d3748;
    margin-bottom: 0.5rem;
  }

  .section-subtitle {
    color: #718096;
    margin-bottom: 1.5rem;
  }

  .video-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
    gap: 1.5rem;
  }

  .video-card {
    display: block;
    background: white;
    border-radius: 8px;
    overflow: hidden;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
    transition: transform 0.2s, box-shadow 0.2s;
    text-decoration: none;
    color: inherit;
  }

  .video-card:hover {
    transform: translateY(-4px);
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
  }

  .video-thumbnail {
    width: 100%;
    height: 180px;
    object-fit: cover;
  }

  .video-info {
    padding: 1rem;
  }

  .video-title {
    font-size: 1rem;
    font-weight: 600;
    color: #2d3748;
    margin-bottom: 0.5rem;
    line-height: 1.4;
  }

  .video-channel {
    font-size: 0.875rem;
    color: #718096;
    margin-bottom: 0.5rem;
  }

  .trusted-badge {
    display: inline-block;
    font-size: 0.75rem;
    color: #059669;
    background: #d1fae5;
    padding: 2px 8px;
    border-radius: 12px;
    font-weight: 500;
  }

  @media (max-width: 768px) {
    .assembly-guide-layout {
      padding: 1rem;
    }

    .parts-grid {
      grid-template-columns: 1fr;
    }

    .assembly-title {
      font-size: 1.5rem;
    }

    /* Enhanced touch targets for mobile */
    .part-checkbox,
    .step-checkbox-btn {
      min-width: 44px;
      min-height: 44px;
    }

    /* Improve readability on mobile */
    .step-instructions li {
      font-size: 1rem;
      line-height: 1.8;
      margin-bottom: 0.75rem;
    }

    /* Add padding for mobile navigation */
    .assembly-guide-layout {
      padding-bottom: 5rem;
    }

    /* Optimize images for mobile */
    .step-image-container {
      margin: 1.5rem -1rem;
      border-radius: 0;
    }

    /* Improve progress bar visibility */
    .progress-bar-container {
      position: sticky;
      top: 0;
      background: white;
      z-index: 10;
      padding: 1rem;
      margin: -1rem -1rem 1rem -1rem;
      box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
    }
  }
  .step-video-tutorial {
    margin-top: 1rem;
    padding: 1rem;
    background: #f0f9ff;
    border: 1px solid #bae6fd;
    border-radius: 8px;
  }

  .step-video-tutorial h4 {
    font-size: 0.875rem;
    font-weight: 600;
    color: #0369a1;
    margin-bottom: 0.5rem;
  }

  .step-video-link {
    display: flex;
    align-items: center;
    gap: 0.5rem;
    color: #0284c7;
    font-weight: 600;
    text-decoration: none;
    transition: color 0.2s;
  }

  .step-video-link:hover {
    color: #0369a1;
    text-decoration: underline;
  }

  .play-icon {
    width: 20px;
    height: 20px;
  }

  .external-icon {
    width: 14px;
    height: 14px;
    opacity: 0.7;
  }
`;

