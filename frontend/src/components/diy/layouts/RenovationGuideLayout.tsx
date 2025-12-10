/**
 * Renovation Guide Layout
 * Optimized for renovation/remodel projects
 * Features: Before/after comparison, timeline view, material calculator
 */

import React, { useState } from 'react';
import { DIYGuide, ProjectDimensions, ImageContext } from '../../../hooks/useDIYStreaming';
import { ImageLightbox } from '../ImageLightbox';
import { ImageAnalysisDisplay } from '../ImageAnalysisDisplay';
import { EnhancedAnalysisCard } from '../EnhancedAnalysisCard';

interface RenovationGuideLayoutProps {
  guide: DIYGuide;
  stepImages?: Record<number, string>;
  dimensions?: ProjectDimensions;
  imageContexts?: ImageContext[];
  isStreaming?: boolean;
}

export const RenovationGuideLayout: React.FC<RenovationGuideLayoutProps> = ({ 
  guide, 
  stepImages = {},
  dimensions,
  imageContexts,
  isStreaming = false 
}) => {
  const [beforeAfterSlider, setBeforeAfterSlider] = useState(50);
  const [activeDay, setActiveDay] = useState(1);
  const [lightboxOpen, setLightboxOpen] = useState(false);
  const [lightboxIndex, setLightboxIndex] = useState(0);

  // Calculate project timeline (group steps by day)
  const timeline = calculateTimeline(guide.steps || []);

  // Calculate total cost
  const totalCost = guide.things_you_need?.estimated_total_cost || guide.estimated_cost_diy || 0;

  return (
    <div className="renovation-guide-layout">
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

      {/* Hero Section with Before/After */}
      <div className="renovation-hero">
        <h1 className="renovation-title">🏠 {guide.title}</h1>
        <p className="renovation-summary">{guide.summary}</p>

        {/* Before/After Slider */}
        {guide.transformation_before_image && guide.transformation_after_image && (
          <div className="before-after-container">
            <h2 className="section-title">Your Vision: Before & After</h2>
            <div className="before-after-slider">
              <div className="image-container">
                <img 
                  src={guide.transformation_before_image} 
                  alt="Before" 
                  className="before-image"
                />
                <div 
                  className="after-overlay" 
                  style={{ clipPath: `inset(0 ${100 - beforeAfterSlider}% 0 0)` }}
                >
                  <img 
                    src={guide.transformation_after_image} 
                    alt="After" 
                    className="after-image"
                  />
                </div>
                <div 
                  className="slider-handle" 
                  style={{ left: `${beforeAfterSlider}%` }}
                >
                  <div className="handle-line" />
                  <div className="handle-circle">⟷</div>
                </div>
              </div>
              <input 
                type="range" 
                min="0" 
                max="100" 
                value={beforeAfterSlider}
                onChange={(e) => setBeforeAfterSlider(Number(e.target.value))}
                className="slider-input"
              />
              <div className="slider-labels">
                <span>BEFORE</span>
                <span>AFTER</span>
              </div>
            </div>
          </div>
        )}

        {/* Project Stats */}
        <div className="project-stats">
          <div className="stat-card">
            <div className="stat-icon">⏱️</div>
            <div className="stat-value">{Math.ceil(guide.total_time_minutes / 60)}h</div>
            <div className="stat-label">Total Time</div>
          </div>
          <div className="stat-card">
            <div className="stat-icon">💰</div>
            <div className="stat-value">${totalCost.toFixed(0)}</div>
            <div className="stat-label">Estimated Cost</div>
          </div>
          <div className="stat-card">
            <div className="stat-icon">📊</div>
            <div className="stat-value">{guide.difficulty_level}/10</div>
            <div className="stat-label">Difficulty</div>
          </div>
          <div className="stat-card">
            <div className="stat-icon">📅</div>
            <div className="stat-value">{timeline.length}</div>
            <div className="stat-label">Days</div>
          </div>
        </div>
      </div>

      {/* Timeline View */}
      <div className="timeline-section">
        <h2 className="section-title">📅 Project Timeline</h2>
        <p className="section-subtitle">Break down your project day by day</p>

        <div className="timeline-tabs">
          {timeline.map((day, index) => (
            <button
              key={index}
              className={`timeline-tab ${activeDay === index + 1 ? 'active' : ''}`}
              onClick={() => setActiveDay(index + 1)}
            >
              Day {index + 1}
              <span className="tab-duration">{day.totalTime}h</span>
            </button>
          ))}
        </div>

        <div className="timeline-content">
          {timeline[activeDay - 1]?.steps.map((step: any, index: number) => (
            <div key={index} className="timeline-step">
              <div className="timeline-marker">{step.step_number}</div>
              <div className="timeline-step-content">
                <h3 className="timeline-step-title">{step.title}</h3>
                <p className="timeline-step-time">⏱️ {step.estimated_time_minutes} min</p>
                
                {stepImages[step.step_number] && (
                  <div
                    className="timeline-step-image-container clickable"
                    onClick={() => {
                      const imageIndex = Object.keys(stepImages).indexOf(step.step_number.toString());
                      setLightboxIndex(imageIndex);
                      setLightboxOpen(true);
                    }}
                    title="Click to enlarge"
                  >
                    <img
                      src={stepImages[step.step_number]}
                      alt={step.title}
                      className="timeline-step-image"
                    />
                    <div className="image-zoom-hint">🔍 Click to zoom</div>
                  </div>
                )}

                <ol className="timeline-step-instructions">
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
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Building Code Compliance */}
      {guide.building_codes_checked && guide.building_codes_checked.length > 0 && (
        <div className="building-codes-section">
          <h2 className="section-title">📋 Building Code Compliance</h2>
          <p className="section-subtitle">Important code requirements for your project</p>
          <div className="code-requirements-grid">
            {guide.building_codes_checked.map((code: any, idx: number) => (
              <div key={idx} className="code-requirement-card">
                <div className="code-reference">{code.code_reference || code}</div>
                {code.requirement && (
                  <div className="code-requirement">{code.requirement}</div>
                )}
                {code.why_it_matters && (
                  <div className="code-reason">
                    <span className="reason-icon">ℹ️</span>
                    {code.why_it_matters}
                  </div>
                )}
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Professional Recommendations */}
      {(guide.when_to_call_professional || guide.permits_required || guide.skill_level_required) && (
        <div className="professional-section">
          <h2 className="section-title">👷 Professional Guidance</h2>

          {guide.skill_level_required && (
            <div className="skill-level-card">
              <div className="skill-level-label">Skill Level Required:</div>
              <div className="skill-level-value">{guide.skill_level_required}</div>
            </div>
          )}

          {guide.permits_required && (
            <div className="permits-card">
              <div className="permits-header">
                <span className="permits-icon">📄</span>
                <span className="permits-title">Permits Required</span>
              </div>
              {guide.permit_details && (
                <div className="permits-details">{guide.permit_details}</div>
              )}
            </div>
          )}

          {guide.when_to_call_professional && guide.when_to_call_professional.length > 0 && (
            <div className="call-pro-card">
              <h3 className="call-pro-title">⚠️ When to Call a Professional</h3>
              <ul className="call-pro-list">
                {guide.when_to_call_professional.map((situation: string, idx: number) => (
                  <li key={idx}>{situation}</li>
                ))}
              </ul>
            </div>
          )}
        </div>
      )}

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

      {/* Complete Things You Need Section */}
      {guide.things_you_need && (
        <div className="things-you-need-section">
          <h2 className="section-title">🛠️ Everything You Need Before Starting</h2>
          <p className="section-subtitle">Gather these materials, tools, and safety gear before you begin</p>

          {/* Cost Summary */}
          {guide.things_you_need.estimated_total_cost && (
            <div className="cost-summary-card">
              <div className="cost-summary-content">
                <div className="cost-item">
                  <span className="cost-label">Total Estimated Cost:</span>
                  <span className="cost-value">${guide.things_you_need.estimated_total_cost.toFixed(2)}</span>
                </div>
                <div className="cost-comparison">
                  <div className="cost-item-small">
                    <span className="cost-label-small">DIY:</span>
                    <span className="cost-value-small">${guide.estimated_cost_diy.toFixed(0)}</span>
                  </div>
                  <div className="cost-item-small">
                    <span className="cost-label-small">Professional:</span>
                    <span className="cost-value-small">${guide.estimated_cost_professional.toFixed(0)}</span>
                  </div>
                  <div className="savings-badge">
                    Save ${(guide.estimated_cost_professional - guide.estimated_cost_diy).toFixed(0)}!
                  </div>
                </div>
              </div>
            </div>
          )}

          {/* Materials */}
          {guide.things_you_need.materials && guide.things_you_need.materials.length > 0 && (
            <div className="materials-subsection">
              <h3 className="subsection-title">📦 Materials</h3>
              <div className="materials-grid">
                {guide.things_you_need.materials.map((material: any, idx: number) => (
                  <div key={idx} className="material-card">
                    <div className="material-header">
                      <div className="material-name">{material.item || material.name}</div>
                      {material.estimated_cost && (
                        <div className="material-cost">${material.estimated_cost.toFixed(2)}</div>
                      )}
                    </div>
                    {material.quantity && (
                      <div className="material-quantity">Qty: {material.quantity}</div>
                    )}
                    {material.purpose && (
                      <div className="material-purpose">{material.purpose}</div>
                    )}

                    {/* Standard Product Links */}
                    <div style={{ display: 'flex', gap: '0.5rem', marginTop: '0.75rem', flexWrap: 'wrap' }}>
                      <a
                        href={`https://www.homedepot.ca/search?q=${encodeURIComponent(material.item || material.name)}`}
                        target="_blank"
                        rel="noopener noreferrer"
                        style={{
                          background: '#f96302',
                          color: 'white',
                          padding: '0.375rem 0.75rem',
                          borderRadius: '6px',
                          fontSize: '0.8125rem',
                          fontWeight: '600',
                          textDecoration: 'none',
                          display: 'inline-flex',
                          alignItems: 'center',
                          gap: '0.25rem'
                        }}
                      >
                        🏠 Home Depot
                      </a>
                      <a
                        href={`https://www.lowes.ca/search?searchTerm=${encodeURIComponent(material.item || material.name)}`}
                        target="_blank"
                        rel="noopener noreferrer"
                        style={{
                          background: '#004990',
                          color: 'white',
                          padding: '0.375rem 0.75rem',
                          borderRadius: '6px',
                          fontSize: '0.8125rem',
                          fontWeight: '600',
                          textDecoration: 'none',
                          display: 'inline-flex',
                          alignItems: 'center',
                          gap: '0.25rem'
                        }}
                      >
                        🔨 Lowes
                      </a>
                      <a
                        href={`https://www.amazon.ca/s?k=${encodeURIComponent(material.item || material.name)}`}
                        target="_blank"
                        rel="noopener noreferrer"
                        style={{
                          background: '#ff9900',
                          color: '#232f3e',
                          padding: '0.375rem 0.75rem',
                          borderRadius: '6px',
                          fontSize: '0.8125rem',
                          fontWeight: '600',
                          textDecoration: 'none',
                          display: 'inline-flex',
                          alignItems: 'center',
                          gap: '0.25rem'
                        }}
                      >
                        📦 Amazon
                      </a>
                    </div>

                    {/* Product Links */}
                    {material.supplier_links && material.supplier_links.length > 0 && (
                      <div className="supplier-links">
                        <div className="supplier-links-label">Buy from:</div>
                        {material.supplier_links.map((link: any, linkIdx: number) => (
                          <a
                            key={linkIdx}
                            href={link.url}
                            target="_blank"
                            rel="noopener noreferrer"
                            className="supplier-link"
                          >
                            <span className="supplier-name">{link.name}</span>
                            {link.price && <span className="supplier-price">${link.price.toFixed(2)}</span>}
                            {link.in_stock && <span className="in-stock-badge">In Stock</span>}
                            <svg className="external-link-icon" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor">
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
          )}

          {/* Tools */}
          {guide.things_you_need.tools && guide.things_you_need.tools.length > 0 && (
            <div className="tools-subsection">
              <h3 className="subsection-title">🔧 Tools</h3>
              <div className="tools-grid">
                {guide.things_you_need.tools.map((tool: any, idx: number) => (
                  <div key={idx} className={`tool-card ${tool.required ? 'required' : 'optional'}`}>
                    <div className="tool-header">
                      <div className="tool-name">
                        {tool.name}
                        {tool.required && <span className="required-badge">Required</span>}
                      </div>
                    </div>

                    {tool.alternative && (
                      <div className="tool-alternative">
                        <span className="alternative-label">Alternative:</span> {tool.alternative}
                      </div>
                    )}

                    {tool.can_rent && (
                      <div className="rental-info">
                        <span className="rental-icon">🏪</span>
                        <span className="rental-text">
                          Can rent: ${tool.rental_cost_per_day}/day
                        </span>
                      </div>
                    )}

                    {tool.purchase_cost_range && (
                      <div className="purchase-cost">
                        Purchase: {tool.purchase_cost_range}
                      </div>
                    )}

                    {tool.recommendation && (
                      <div className="tool-recommendation">
                        💡 {tool.recommendation}
                      </div>
                    )}
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* Safety Equipment */}
          {guide.things_you_need.safety_equipment && guide.things_you_need.safety_equipment.length > 0 && (
            <div className="safety-equipment-subsection">
              <h3 className="subsection-title">🦺 Safety Equipment</h3>
              <div className="safety-equipment-grid">
                {guide.things_you_need.safety_equipment.map((gear: any, idx: number) => (
                  <div key={idx} className={`safety-gear-card ${gear.required ? 'required' : ''}`}>
                    <div className="safety-gear-name">
                      {gear.name}
                      {gear.required && <span className="required-badge">Required</span>}
                    </div>
                    {gear.note && (
                      <div className="safety-gear-note">{gear.note}</div>
                    )}
                  </div>
                ))}
              </div>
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

      <style>{renovationStyles}</style>
    </div>
  );
};

// Helper function to group steps by day
function calculateTimeline(steps: any[]): Array<{ day: number; steps: any[]; totalTime: number }> {
  const timeline: Array<{ day: number; steps: any[]; totalTime: number }> = [];
  let currentDay = 1;
  let currentDayTime = 0;
  let currentDaySteps: any[] = [];
  
  const MAX_HOURS_PER_DAY = 8;

  steps.forEach((step) => {
    const stepTime = step.estimated_time_minutes || 30;
    
    if (currentDayTime + stepTime > MAX_HOURS_PER_DAY * 60 && currentDaySteps.length > 0) {
      timeline.push({
        day: currentDay,
        steps: currentDaySteps,
        totalTime: Math.round(currentDayTime / 60)
      });
      currentDay++;
      currentDayTime = 0;
      currentDaySteps = [];
    }
    
    currentDaySteps.push(step);
    currentDayTime += stepTime;
  });

  if (currentDaySteps.length > 0) {
    timeline.push({
      day: currentDay,
      steps: currentDaySteps,
      totalTime: Math.round(currentDayTime / 60)
    });
  }

  return timeline.length > 0 ? timeline : [{ day: 1, steps, totalTime: Math.round(steps.reduce((sum, s) => sum + (s.estimated_time_minutes || 30), 0) / 60) }];
}

const renovationStyles = `
  .renovation-guide-layout {
    max-width: 1200px;
    margin: 0 auto;
    padding: 2rem;
    background: #f7fafc;
  }

  .renovation-hero {
    background: white;
    border-radius: 16px;
    padding: 2rem;
    margin-bottom: 2rem;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  }

  .renovation-title {
    font-size: 2.5rem;
    font-weight: 700;
    color: #2d3748;
    margin-bottom: 0.5rem;
    text-align: center;
  }

  .renovation-summary {
    font-size: 1.25rem;
    color: #718096;
    text-align: center;
    margin-bottom: 2rem;
  }

  .before-after-container {
    margin: 2rem 0;
  }

  .section-title {
    font-size: 1.75rem;
    font-weight: 600;
    color: #2d3748;
    margin-bottom: 0.5rem;
  }

  .section-subtitle {
    color: #718096;
    margin-bottom: 1.5rem;
  }

  .before-after-slider {
    position: relative;
    margin: 1.5rem 0;
  }

  .image-container {
    position: relative;
    width: 100%;
    aspect-ratio: 16/9;
    border-radius: 12px;
    overflow: hidden;
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
  }

  .before-image, .after-image {
    width: 100%;
    height: 100%;
    object-fit: cover;
    display: block;
  }

  .after-overlay {
    position: absolute;
    top: 0;
    left: 0;
    width: 100%;
    height: 100%;
  }

  .slider-handle {
    position: absolute;
    top: 0;
    bottom: 0;
    width: 4px;
    background: white;
    cursor: ew-resize;
    transform: translateX(-50%);
    z-index: 10;
  }

  .handle-line {
    width: 100%;
    height: 100%;
    background: white;
    box-shadow: 0 0 8px rgba(0, 0, 0, 0.3);
  }

  .handle-circle {
    position: absolute;
    top: 50%;
    left: 50%;
    transform: translate(-50%, -50%);
    width: 48px;
    height: 48px;
    background: white;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 1.5rem;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.2);
  }

  .slider-input {
    width: 100%;
    margin-top: 1rem;
    cursor: ew-resize;
  }

  .slider-labels {
    display: flex;
    justify-content: space-between;
    margin-top: 0.5rem;
    font-weight: 600;
    color: #4a5568;
  }

  .project-stats {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
    gap: 1rem;
    margin-top: 2rem;
  }

  .stat-card {
    background: #f7fafc;
    border-radius: 12px;
    padding: 1.5rem;
    text-align: center;
    border: 2px solid #e2e8f0;
  }

  .stat-icon {
    font-size: 2rem;
    margin-bottom: 0.5rem;
  }

  .stat-value {
    font-size: 1.75rem;
    font-weight: 700;
    color: #2d3748;
    margin-bottom: 0.25rem;
  }

  .stat-label {
    font-size: 0.875rem;
    color: #718096;
  }

  .timeline-section {
    background: white;
    border-radius: 16px;
    padding: 2rem;
    margin-bottom: 2rem;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  }

  .timeline-tabs {
    display: flex;
    gap: 0.5rem;
    margin-bottom: 2rem;
    overflow-x: auto;
    padding-bottom: 0.5rem;
  }

  .timeline-tab {
    padding: 0.75rem 1.5rem;
    background: #f7fafc;
    border: 2px solid #e2e8f0;
    border-radius: 8px;
    cursor: pointer;
    transition: all 0.2s ease;
    white-space: nowrap;
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 0.25rem;
  }

  .timeline-tab:hover {
    border-color: #48bb78;
    background: #f0fff4;
  }

  .timeline-tab.active {
    background: #48bb78;
    border-color: #48bb78;
    color: white;
  }

  .tab-duration {
    font-size: 0.75rem;
    opacity: 0.8;
  }

  .timeline-content {
    position: relative;
    padding-left: 2rem;
  }

  .timeline-step {
    position: relative;
    margin-bottom: 2rem;
    padding-bottom: 2rem;
    border-left: 3px solid #e2e8f0;
  }

  .timeline-step:last-child {
    border-left-color: transparent;
  }

  .timeline-marker {
    position: absolute;
    left: -1.5rem;
    top: 0;
    width: 2.5rem;
    height: 2.5rem;
    background: #48bb78;
    color: white;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    font-weight: 700;
    box-shadow: 0 2px 8px rgba(72, 187, 120, 0.3);
  }

  .timeline-step-content {
    padding-left: 1.5rem;
  }

  .timeline-step-title {
    font-size: 1.25rem;
    font-weight: 600;
    color: #2d3748;
    margin-bottom: 0.5rem;
  }

  .timeline-step-time {
    color: #718096;
    margin-bottom: 1rem;
  }

  .timeline-step-image-container {
    position: relative;
    width: 100%;
    max-width: 600px;
    margin: 1rem 0;
    border-radius: 8px;
    overflow: hidden;
  }

  .timeline-step-image-container.clickable {
    cursor: pointer;
    transition: transform 0.2s ease, box-shadow 0.2s ease;
  }

  .timeline-step-image-container.clickable:hover {
    transform: scale(1.02);
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
  }

  .timeline-step-image-container.clickable:hover .image-zoom-hint {
    opacity: 1;
  }

  .timeline-step-image {
    width: 100%;
    border-radius: 8px;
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

  .timeline-step-instructions {
    margin: 1rem 0;
    padding-left: 1.5rem;
  }

  .timeline-step-instructions li {
    margin-bottom: 0.5rem;
    color: #4a5568;
    line-height: 1.6;
  }

  .materials-section {
    background: white;
    border-radius: 16px;
    padding: 2rem;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  }

  .materials-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(200px, 1fr));
    gap: 1rem;
  }

  .material-card {
    background: #f7fafc;
    border-radius: 8px;
    padding: 1rem;
    border: 1px solid #e2e8f0;
  }

  .material-name {
    font-weight: 600;
    color: #2d3748;
    margin-bottom: 0.5rem;
  }

  .material-quantity {
    font-size: 0.875rem;
    color: #718096;
  }

  .material-cost {
    font-size: 1.125rem;
    font-weight: 700;
    color: #48bb78;
    margin-top: 0.5rem;
  }

  .pro-tips {
    margin-top: 1rem;
    padding: 1rem;
    background: #f0fdf4;
    border-left: 3px solid #48bb78;
    border-radius: 4px;
  }

  .pro-tips h4 {
    font-size: 0.875rem;
    font-weight: 600;
    color: #166534;
    margin-bottom: 0.5rem;
  }

  .pro-tips ul {
    margin: 0;
    padding-left: 1.5rem;
    color: #14532d;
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

  .step-video-tutorial {
    margin-top: 1rem;
    padding: 1rem;
    background: #f0f9ff;
    border-left: 3px solid #0ea5e9;
    border-radius: 4px;
  }

  .step-video-tutorial h4 {
    font-size: 0.875rem;
    font-weight: 600;
    color: #075985;
    margin-bottom: 0.5rem;
  }

  .step-video-link {
    display: inline-flex;
    align-items: center;
    gap: 0.5rem;
    padding: 0.5rem 1rem;
    background: white;
    border: 1px solid #0ea5e9;
    border-radius: 6px;
    color: #0284c7;
    text-decoration: none;
    font-weight: 500;
    transition: all 0.2s;
  }

  .step-video-link:hover {
    background: #0ea5e9;
    color: white;
  }

  .play-icon {
    color: #dc2626;
  }

  .step-video-link:hover .play-icon {
    color: white;
  }

  .external-icon {
    margin-left: auto;
  }

  .hero-section {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    padding: 3rem 2rem;
    border-radius: 16px;
    margin-bottom: 2rem;
    color: white;
  }

  .hero-title {
    font-size: 2.5rem;
    font-weight: 800;
    margin-bottom: 1rem;
    color: white !important;
    text-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
  }

  .hero-subtitle {
    font-size: 1.25rem;
    margin-bottom: 2rem;
    opacity: 0.95;
    color: white !important;
  }

  .hero-stats {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
    gap: 1.5rem;
    margin-bottom: 1.5rem;
  }

  .stat-card {
    background: rgba(255, 255, 255, 0.15);
    backdrop-filter: blur(10px);
    padding: 1.5rem;
    border-radius: 12px;
    text-align: center;
    border: 1px solid rgba(255, 255, 255, 0.2);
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

  /* Things You Need Section */
  .things-you-need-section {
    background: white;
    border-radius: 16px;
    padding: 2rem;
    margin-bottom: 2rem;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  }

  .cost-summary-card {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    border-radius: 12px;
    padding: 1.5rem;
    margin-bottom: 2rem;
    color: white;
  }

  .cost-summary-content {
    display: flex;
    flex-direction: column;
    gap: 1rem;
  }

  .cost-item {
    display: flex;
    justify-content: space-between;
    align-items: center;
  }

  .cost-label {
    font-size: 1.125rem;
    font-weight: 500;
  }

  .cost-value {
    font-size: 2rem;
    font-weight: 700;
  }

  .cost-comparison {
    display: flex;
    gap: 1rem;
    align-items: center;
    flex-wrap: wrap;
  }

  .cost-item-small {
    display: flex;
    gap: 0.5rem;
    align-items: center;
    background: rgba(255, 255, 255, 0.2);
    padding: 0.5rem 1rem;
    border-radius: 8px;
  }

  .cost-label-small {
    font-size: 0.875rem;
  }

  .cost-value-small {
    font-size: 1.125rem;
    font-weight: 600;
  }

  .savings-badge {
    background: #10b981;
    padding: 0.5rem 1rem;
    border-radius: 8px;
    font-weight: 600;
    font-size: 0.875rem;
  }

  .materials-subsection,
  .tools-subsection,
  .safety-equipment-subsection {
    margin-top: 2rem;
  }

  .subsection-title {
    font-size: 1.25rem;
    font-weight: 600;
    color: #2d3748;
    margin-bottom: 1rem;
  }

  .material-header {
    display: flex;
    justify-content: space-between;
    align-items: start;
    margin-bottom: 0.5rem;
  }

  .material-purpose {
    font-size: 0.875rem;
    color: #718096;
    margin-top: 0.25rem;
  }

  .supplier-links {
    margin-top: 1rem;
    padding-top: 1rem;
    border-top: 1px solid #e2e8f0;
  }

  .supplier-links-label {
    font-size: 0.75rem;
    color: #718096;
    margin-bottom: 0.5rem;
    text-transform: uppercase;
    font-weight: 600;
  }

  .supplier-link {
    display: flex;
    align-items: center;
    gap: 0.5rem;
    padding: 0.5rem;
    margin-bottom: 0.25rem;
    background: #f7fafc;
    border-radius: 6px;
    text-decoration: none;
    color: #2563eb;
    font-size: 0.875rem;
    transition: background 0.2s;
  }

  .supplier-link:hover {
    background: #e0e7ff;
  }

  .supplier-name {
    font-weight: 500;
  }

  .supplier-price {
    font-weight: 600;
    color: #059669;
  }

  .in-stock-badge {
    font-size: 0.75rem;
    background: #d1fae5;
    color: #059669;
    padding: 2px 6px;
    border-radius: 4px;
  }

  .external-link-icon {
    margin-left: auto;
  }

  .tools-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
    gap: 1rem;
  }

  .tool-card {
    background: #f7fafc;
    border-radius: 8px;
    padding: 1rem;
    border: 2px solid #e2e8f0;
  }

  .tool-card.required {
    border-color: #f59e0b;
    background: #fffbeb;
  }

  .tool-header {
    margin-bottom: 0.75rem;
  }

  .tool-name {
    font-weight: 600;
    color: #2d3748;
    display: flex;
    align-items: center;
    gap: 0.5rem;
  }

  .required-badge {
    font-size: 0.75rem;
    background: #fef3c7;
    color: #92400e;
    padding: 2px 8px;
    border-radius: 4px;
    font-weight: 500;
  }

  .tool-alternative {
    font-size: 0.875rem;
    color: #718096;
    margin-bottom: 0.5rem;
  }

  .alternative-label {
    font-weight: 600;
    color: #4a5568;
  }

  .rental-info {
    display: flex;
    align-items: center;
    gap: 0.5rem;
    font-size: 0.875rem;
    color: #059669;
    background: #d1fae5;
    padding: 0.5rem;
    border-radius: 6px;
    margin-bottom: 0.5rem;
  }

  .rental-icon {
    font-size: 1rem;
  }

  .purchase-cost {
    font-size: 0.875rem;
    color: #718096;
    margin-bottom: 0.5rem;
  }

  .tool-recommendation {
    font-size: 0.875rem;
    color: #4a5568;
    background: #f0fdf4;
    padding: 0.5rem;
    border-radius: 6px;
    border-left: 3px solid #10b981;
  }

  .safety-equipment-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(200px, 1fr));
    gap: 1rem;
  }

  .safety-gear-card {
    background: #fef2f2;
    border: 2px solid #fecaca;
    border-radius: 8px;
    padding: 1rem;
  }

  .safety-gear-card.required {
    border-color: #dc2626;
    background: #fee2e2;
  }

  .safety-gear-name {
    font-weight: 600;
    color: #991b1b;
    display: flex;
    align-items: center;
    gap: 0.5rem;
    margin-bottom: 0.5rem;
  }

  .safety-gear-note {
    font-size: 0.875rem;
    color: #7f1d1d;
  }

  /* Building Codes Section */
  .building-codes-section {
    background: white;
    border-radius: 16px;
    padding: 2rem;
    margin-bottom: 2rem;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  }

  .code-requirements-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
    gap: 1rem;
  }

  .code-requirement-card {
    background: #eff6ff;
    border-left: 4px solid #3b82f6;
    border-radius: 8px;
    padding: 1rem;
  }

  .code-reference {
    font-weight: 700;
    color: #1e40af;
    font-size: 0.875rem;
    margin-bottom: 0.5rem;
  }

  .code-requirement {
    color: #1e3a8a;
    margin-bottom: 0.5rem;
    font-size: 0.9375rem;
  }

  .code-reason {
    display: flex;
    gap: 0.5rem;
    font-size: 0.875rem;
    color: #475569;
    background: white;
    padding: 0.5rem;
    border-radius: 6px;
    margin-top: 0.5rem;
  }

  .reason-icon {
    flex-shrink: 0;
  }

  /* Professional Section */
  .professional-section {
    background: white;
    border-radius: 16px;
    padding: 2rem;
    margin-bottom: 2rem;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  }

  .skill-level-card {
    background: linear-gradient(135deg, #06b6d4 0%, #0891b2 100%);
    color: white;
    padding: 1.5rem;
    border-radius: 12px;
    margin-bottom: 1rem;
    display: flex;
    justify-content: space-between;
    align-items: center;
  }

  .skill-level-label {
    font-size: 1rem;
    font-weight: 500;
  }

  .skill-level-value {
    font-size: 1.5rem;
    font-weight: 700;
  }

  .permits-card {
    background: #fef3c7;
    border: 2px solid #fbbf24;
    border-radius: 12px;
    padding: 1.5rem;
    margin-bottom: 1rem;
  }

  .permits-header {
    display: flex;
    align-items: center;
    gap: 0.75rem;
    margin-bottom: 0.75rem;
  }

  .permits-icon {
    font-size: 1.5rem;
  }

  .permits-title {
    font-size: 1.25rem;
    font-weight: 600;
    color: #92400e;
  }

  .permits-details {
    color: #78350f;
    line-height: 1.6;
  }

  .call-pro-card {
    background: #fef2f2;
    border: 2px solid #fca5a5;
    border-radius: 12px;
    padding: 1.5rem;
  }

  .call-pro-title {
    font-size: 1.125rem;
    font-weight: 600;
    color: #991b1b;
    margin-bottom: 1rem;
  }

  .call-pro-list {
    margin: 0;
    padding-left: 1.5rem;
    color: #7f1d1d;
  }

  .call-pro-list li {
    margin-bottom: 0.5rem;
    line-height: 1.6;
  }

  @media (max-width: 768px) {
    .renovation-guide-layout {
      padding: 1rem;
    }

    .renovation-title {
      font-size: 1.75rem;
    }

    .project-stats {
      grid-template-columns: repeat(2, 1fr);
    }

    .timeline-content {
      padding-left: 1rem;
    }

    /* Enhanced touch targets for mobile */
    .timeline-tab {
      min-width: 60px;
      min-height: 60px;
      font-size: 1rem;
    }

    /* Improve slider usability on mobile */
    .slider-input {
      height: 44px;
      cursor: pointer;
    }

    /* Add padding for mobile navigation */
    .renovation-guide-layout {
      padding-bottom: 5rem;
    }

    /* Full-width images on mobile */
    .before-after-container,
    .timeline-step-image-container {
      margin-left: -1rem;
      margin-right: -1rem;
      border-radius: 0;
    }

    /* Improve readability */
    .timeline-step-instructions li {
      font-size: 1rem;
      line-height: 1.8;
      margin-bottom: 0.75rem;
    }

    /* Sticky timeline tabs */
    .timeline-tabs {
      position: sticky;
      top: 0;
      background: white;
      z-index: 10;
      padding: 1rem 0;
      margin: 0 -1rem;
      box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
    }
  }
`;

