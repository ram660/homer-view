/**
 * Repair Guide Layout
 * Optimized for repair/maintenance projects
 * Features: Safety warnings prominent, troubleshooting flowchart, code compliance
 */

import React, { useState } from 'react';
import { DIYGuide, ProjectDimensions, ImageContext } from '../../../hooks/useDIYStreaming';
import { ImageLightbox } from '../ImageLightbox';
import { ImageAnalysisDisplay } from '../ImageAnalysisDisplay';
import { EnhancedAnalysisCard } from '../EnhancedAnalysisCard';

interface RepairGuideLayoutProps {
  guide: DIYGuide;
  stepImages?: Record<number, string>;
  dimensions?: ProjectDimensions;
  imageContexts?: ImageContext[];
  isStreaming?: boolean;
}

export const RepairGuideLayout: React.FC<RepairGuideLayoutProps> = ({ 
  guide, 
  stepImages = {},
  dimensions,
  imageContexts,
  isStreaming = false 
}) => {
  const [expandedTroubleshooting, setExpandedTroubleshooting] = useState(false);
  const [lightboxOpen, setLightboxOpen] = useState(false);
  const [lightboxIndex, setLightboxIndex] = useState(0);

  return (
    <div className="repair-guide-layout">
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

      {/* Critical Safety Banner - Always at Top */}
      <div className="critical-safety-banner">
        <div className="safety-header">
          <div className="safety-icon-large">⚠️</div>
          <div>
            <h2 className="safety-title">SAFETY FIRST - READ BEFORE STARTING</h2>
            <p className="safety-subtitle">This repair involves potential hazards. Follow all safety precautions.</p>
          </div>
        </div>

        {guide.safety_overview && guide.safety_overview.length > 0 && (
          <div className="safety-warnings">
            {guide.safety_overview.map((item: any, idx: number) => (
              <div key={idx} className="safety-warning-item">
                <span className="warning-icon">⚠️</span>
                <span className="warning-text">{item.warning || item}</span>
              </div>
            ))}
          </div>
        )}

        {guide.required_ppe && guide.required_ppe.length > 0 && (
          <div className="ppe-section">
            <h3 className="ppe-title">Required Personal Protective Equipment (PPE):</h3>
            <div className="ppe-list">
              {guide.required_ppe.map((ppe: string, idx: number) => (
                <div key={idx} className="ppe-item">
                  <span className="ppe-icon">🛡️</span>
                  <span>{ppe}</span>
                </div>
              ))}
            </div>
          </div>
        )}
      </div>

      {/* Title and Overview */}
      <div className="repair-header">
        <h1 className="repair-title">🔨 {guide.title}</h1>
        <p className="repair-summary">{guide.summary}</p>

        <div className="repair-stats">
          <div className="stat">
            <span className="stat-icon">⏱️</span>
            <span className="stat-value">{guide.total_time_minutes} min</span>
          </div>
          <div className="stat">
            <span className="stat-icon">📊</span>
            <span className="stat-value">Difficulty: {guide.difficulty_level}/10</span>
          </div>
          <div className="stat">
            <span className="stat-icon">💰</span>
            <span className="stat-value">${guide.estimated_cost_diy?.toFixed(0) || 'N/A'}</span>
          </div>
        </div>
      </div>

      {/* Code Compliance Badges */}
      {guide.building_codes_checked && guide.building_codes_checked.length > 0 && (
        <div className="code-compliance-section">
          <h3 className="code-title">✓ Code Compliance Checked</h3>
          <div className="code-badges">
            {guide.building_codes_checked.map((code: string, idx: number) => (
              <div key={idx} className="code-badge">
                <span className="badge-icon">✓</span>
                <span>{code}</span>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* When to Call a Professional */}
      {guide.when_to_call_professional && guide.when_to_call_professional.length > 0 && (
        <div className="call-pro-banner">
          <div className="call-pro-icon">📞</div>
          <div className="call-pro-content">
            <h3>When to Call a Licensed Professional</h3>
            <ul>
              {guide.when_to_call_professional.map((situation: string, idx: number) => (
                <li key={idx}>{situation}</li>
              ))}
            </ul>
          </div>
        </div>
      )}

      {/* Tools and Materials */}
      <div className="tools-materials-section">
        {guide.things_you_need?.tools && guide.things_you_need.tools.length > 0 && (
          <div className="tools-box">
            <h3>🔧 Required Tools</h3>
            <ul>
              {guide.things_you_need.tools.map((tool: any, idx: number) => (
                <li key={idx}>{tool.name || tool}</li>
              ))}
            </ul>
          </div>
        )}

        {guide.things_you_need?.materials && guide.things_you_need.materials.length > 0 && (
          <div className="materials-box">
            <h3>📦 Required Materials</h3>
            <ul>
              {guide.things_you_need.materials.map((material: any, idx: number) => (
                <li key={idx}>
                  <div style={{ marginBottom: '0.5rem' }}>
                    {material.name || material.item}
                    {material.quantity && ` (${material.quantity})`}
                  </div>
                  {/* Product Purchase Links */}
                  <div style={{ display: 'flex', gap: '0.5rem', marginTop: '0.5rem', flexWrap: 'wrap' }}>
                    <a
                      href={`https://www.homedepot.ca/search?q=${encodeURIComponent(material.name || material.item)}`}
                      target="_blank"
                      rel="noopener noreferrer"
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
                </li>
              ))}
            </ul>
          </div>
        )}
      </div>

      {/* Repair Steps */}
      <div className="repair-steps-section">
        <h2 className="steps-title">🔧 Repair Instructions</h2>
        
        {guide.steps?.map((step: any, index: number) => (
          <div key={index} className="repair-step">
            <div className="step-header">
              <div className="step-number">Step {step.step_number || index + 1}</div>
              <h3 className="step-title">{step.title}</h3>
            </div>

            <div className="step-meta">
              <span>⏱️ {step.estimated_time_minutes || 15} min</span>
              <span>📊 {step.difficulty || 'Medium'}</span>
            </div>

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

            <ol className="step-instructions">
              {step.instructions?.map((instruction: string, idx: number) => (
                <li key={idx}>{instruction}</li>
              ))}
            </ol>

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

            {/* Safety Warnings */}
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

            {step.safety_notes && step.safety_notes.length > 0 && (
              <div className="step-safety-notes">
                <strong>⚠️ Safety Notes:</strong>
                <ul>
                  {step.safety_notes.map((note: string, idx: number) => (
                    <li key={idx}>{note}</li>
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

      {/* Troubleshooting Section */}
      {guide.troubleshooting && guide.troubleshooting.length > 0 && (
        <div className="troubleshooting-section">
          <button 
            className="troubleshooting-header"
            onClick={() => setExpandedTroubleshooting(!expandedTroubleshooting)}
          >
            <h3>🔍 Troubleshooting Guide</h3>
            <span className={`expand-icon ${expandedTroubleshooting ? 'expanded' : ''}`}>▼</span>
          </button>

          {expandedTroubleshooting && (
            <div className="troubleshooting-content">
              {guide.troubleshooting.map((item: any, idx: number) => (
                <div key={idx} className="troubleshooting-item">
                  <div className="problem">
                    <strong>Problem:</strong> {item.problem || item.issue}
                  </div>
                  <div className="solution">
                    <strong>Solution:</strong> {item.solution || item.fix}
                  </div>
                </div>
              ))}
            </div>
          )}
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

      <style>{repairStyles}</style>
    </div>
  );
};

const repairStyles = `
  .repair-guide-layout {
    max-width: 1000px;
    margin: 0 auto;
    padding: 2rem;
  }

  .critical-safety-banner {
    background: linear-gradient(135deg, #fed7d7 0%, #feb2b2 100%);
    border: 3px solid #fc8181;
    border-radius: 12px;
    padding: 2rem;
    margin-bottom: 2rem;
    box-shadow: 0 4px 12px rgba(252, 129, 129, 0.3);
  }

  .safety-header {
    display: flex;
    gap: 1rem;
    margin-bottom: 1.5rem;
  }

  .safety-icon-large {
    font-size: 3rem;
  }

  .safety-title {
    font-size: 1.5rem;
    font-weight: 700;
    color: #742a2a;
    margin: 0 0 0.25rem 0;
  }

  .safety-subtitle {
    color: #9b2c2c;
    margin: 0;
  }

  .safety-warnings {
    background: white;
    border-radius: 8px;
    padding: 1rem;
    margin-bottom: 1rem;
  }

  .safety-warning-item {
    display: flex;
    gap: 0.75rem;
    padding: 0.75rem;
    margin-bottom: 0.5rem;
    background: #fff5f5;
    border-left: 4px solid #fc8181;
    border-radius: 4px;
  }

  .warning-icon {
    font-size: 1.25rem;
  }

  .warning-text {
    flex: 1;
    color: #742a2a;
    font-weight: 500;
  }

  .ppe-section {
    background: white;
    border-radius: 8px;
    padding: 1rem;
  }

  .ppe-title {
    font-size: 1.125rem;
    font-weight: 600;
    color: #2d3748;
    margin-bottom: 0.75rem;
  }

  .ppe-list {
    display: flex;
    flex-wrap: wrap;
    gap: 0.75rem;
  }

  .ppe-item {
    display: flex;
    align-items: center;
    gap: 0.5rem;
    padding: 0.5rem 1rem;
    background: #f7fafc;
    border-radius: 8px;
    border: 1px solid #e2e8f0;
  }

  .ppe-icon {
    font-size: 1.25rem;
  }

  .repair-header {
    background: white;
    border-radius: 12px;
    padding: 2rem;
    margin-bottom: 2rem;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  }

  .repair-title {
    font-size: 2rem;
    font-weight: 700;
    color: #2d3748;
    margin-bottom: 0.5rem;
  }

  .repair-summary {
    font-size: 1.125rem;
    color: #718096;
    margin-bottom: 1.5rem;
  }

  .repair-stats {
    display: flex;
    gap: 2rem;
    flex-wrap: wrap;
  }

  .stat {
    display: flex;
    align-items: center;
    gap: 0.5rem;
  }

  .stat-icon {
    font-size: 1.5rem;
  }

  .stat-value {
    font-weight: 600;
    color: #2d3748;
  }

  .code-compliance-section {
    background: #f0fff4;
    border: 2px solid #48bb78;
    border-radius: 12px;
    padding: 1.5rem;
    margin-bottom: 2rem;
  }

  .code-title {
    font-size: 1.25rem;
    font-weight: 600;
    color: #22543d;
    margin-bottom: 1rem;
  }

  .code-badges {
    display: flex;
    flex-wrap: wrap;
    gap: 0.75rem;
  }

  .code-badge {
    display: flex;
    align-items: center;
    gap: 0.5rem;
    padding: 0.5rem 1rem;
    background: white;
    border-radius: 8px;
    border: 1px solid #48bb78;
  }

  .badge-icon {
    color: #48bb78;
    font-weight: 700;
  }

  .call-pro-banner {
    display: flex;
    gap: 1rem;
    background: #ebf8ff;
    border-left: 4px solid #4299e1;
    border-radius: 8px;
    padding: 1.5rem;
    margin-bottom: 2rem;
  }

  .call-pro-icon {
    font-size: 2rem;
  }

  .call-pro-content h3 {
    font-size: 1.25rem;
    font-weight: 600;
    color: #2c5282;
    margin-bottom: 0.75rem;
  }

  .call-pro-content ul {
    margin: 0;
    padding-left: 1.5rem;
    color: #2d3748;
  }

  .call-pro-content li {
    margin-bottom: 0.5rem;
  }

  .tools-materials-section {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
    gap: 1.5rem;
    margin-bottom: 2rem;
  }

  .tools-box, .materials-box {
    background: white;
    border-radius: 12px;
    padding: 1.5rem;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  }

  .tools-box h3, .materials-box h3 {
    font-size: 1.25rem;
    font-weight: 600;
    color: #2d3748;
    margin-bottom: 1rem;
  }

  .tools-box ul, .materials-box ul {
    margin: 0;
    padding-left: 1.5rem;
  }

  .tools-box li, .materials-box li {
    margin-bottom: 0.5rem;
    color: #4a5568;
  }

  .repair-steps-section {
    margin-bottom: 2rem;
  }

  .steps-title {
    font-size: 1.75rem;
    font-weight: 600;
    color: #2d3748;
    margin-bottom: 1.5rem;
  }

  .repair-step {
    background: white;
    border-radius: 12px;
    padding: 1.5rem;
    margin-bottom: 1.5rem;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
    border-left: 4px solid #ed8936;
  }

  .step-header {
    margin-bottom: 0.75rem;
  }

  .step-number {
    display: inline-block;
    background: #ed8936;
    color: white;
    padding: 0.25rem 0.75rem;
    border-radius: 4px;
    font-weight: 600;
    font-size: 0.875rem;
    margin-bottom: 0.5rem;
  }

  .step-title {
    font-size: 1.25rem;
    font-weight: 600;
    color: #2d3748;
    margin: 0.5rem 0;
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
    margin: 1rem 0;
    padding-left: 1.5rem;
  }

  .step-instructions li {
    margin-bottom: 0.5rem;
    color: #4a5568;
    line-height: 1.6;
  }

  .step-safety-notes {
    background: #fff5f5;
    border-left: 4px solid #fc8181;
    border-radius: 4px;
    padding: 1rem;
    margin-top: 1rem;
  }

  .step-safety-notes strong {
    color: #742a2a;
  }

  .step-safety-notes ul {
    margin: 0.5rem 0 0 0;
    padding-left: 1.5rem;
  }

  .step-safety-notes li {
    color: #9b2c2c;
    margin-bottom: 0.25rem;
  }

  .troubleshooting-section {
    background: white;
    border-radius: 12px;
    overflow: hidden;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  }

  .troubleshooting-header {
    width: 100%;
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 1.5rem;
    background: #f7fafc;
    border: none;
    cursor: pointer;
    transition: background 0.2s ease;
  }

  .troubleshooting-header:hover {
    background: #edf2f7;
  }

  .troubleshooting-header h3 {
    font-size: 1.5rem;
    font-weight: 600;
    color: #2d3748;
    margin: 0;
  }

  .expand-icon {
    font-size: 1.25rem;
    transition: transform 0.3s ease;
  }

  .expand-icon.expanded {
    transform: rotate(180deg);
  }

  .troubleshooting-content {
    padding: 1.5rem;
  }

  .troubleshooting-item {
    padding: 1rem;
    margin-bottom: 1rem;
    background: #f7fafc;
    border-radius: 8px;
    border-left: 4px solid #4299e1;
  }

  .troubleshooting-item:last-child {
    margin-bottom: 0;
  }

  .problem {
    margin-bottom: 0.5rem;
    color: #2d3748;
  }

  .solution {
    color: #4a5568;
  }

  .pro-tips {
    margin-top: 1rem;
    padding: 1rem;
    background: #fef3c7;
    border-left: 3px solid #f59e0b;
    border-radius: 4px;
  }

  .pro-tips h4 {
    font-size: 0.875rem;
    font-weight: 600;
    color: #92400e;
    margin-bottom: 0.5rem;
  }

  .pro-tips ul {
    margin: 0;
    padding-left: 1.5rem;
    color: #78350f;
  }

  .step-safety-warnings {
    margin-top: 1rem;
    padding: 1rem;
    background: #fee2e2;
    border-left: 3px solid #ef4444;
    border-radius: 4px;
  }

  .step-safety-warnings h4 {
    font-size: 0.875rem;
    font-weight: 600;
    color: #991b1b;
    margin-bottom: 0.5rem;
  }

  .step-safety-warnings ul {
    margin: 0;
    padding-left: 1.5rem;
    color: #7f1d1d;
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
    .repair-guide-layout {
      padding: 1rem;
    }

    .repair-title {
      font-size: 1.5rem;
    }

    .tools-materials-section {
      grid-template-columns: 1fr;
    }

    /* Enhanced touch targets for mobile */
    .troubleshooting-toggle {
      min-height: 56px;
      font-size: 1rem;
    }

    /* Add padding for mobile navigation */
    .repair-guide-layout {
      padding-bottom: 5rem;
    }

    /* Full-width images on mobile */
    .step-image-container {
      margin-left: -1.5rem;
      margin-right: -1.5rem;
      border-radius: 0;
    }

    /* Improve readability */
    .step-instructions li {
      font-size: 1rem;
      line-height: 1.8;
      margin-bottom: 0.75rem;
    }

    /* Sticky safety banner on mobile */
    .critical-safety-banner {
      position: sticky;
      top: 0;
      z-index: 10;
      margin: -1rem -1rem 1.5rem -1rem;
      border-radius: 0;
      box-shadow: 0 2px 8px rgba(237, 137, 54, 0.2);
    }

    /* Improve PPE grid on mobile */
    .ppe-grid {
      grid-template-columns: repeat(2, 1fr);
      gap: 0.75rem;
    }

    /* Better spacing for safety notes */
    .step-safety-notes {
      margin-left: -1.5rem;
      margin-right: -1.5rem;
      padding: 1.25rem;
      border-radius: 0;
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
