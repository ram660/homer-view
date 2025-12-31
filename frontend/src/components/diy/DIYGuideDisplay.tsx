/**
 * DIY Guide Display Component
 * Comprehensive display of the complete DIY guide with all sections
 */

import React, { useState, useEffect } from 'react';
import type { DIYGuide, ProjectDimensions, ImageContext } from '../../hooks/useDIYStreaming';
import { ImageAnalysisDisplay } from './ImageAnalysisDisplay';
import { BeforeAfterView } from '../transformation/BeforeAfterView';
import {
  MaterialsSkeleton,
  ToolsSkeleton,
  StepsSkeleton,
  SafetySkeleton,
  OverviewSkeleton
} from './skeletons/SkeletonLoaders';

const API_URL = (import.meta as any).env?.VITE_API_URL || 'http://localhost:8000';

interface DIYGuideDisplayProps {
  guide: DIYGuide;
  dimensions?: ProjectDimensions | null;
  imageContexts?: ImageContext[];
  isStreaming?: boolean;  // NEW: Whether guide is still being generated
  completedSections?: Set<string>;  // NEW: Which sections are complete
}

// Download Button Component
const DownloadButton: React.FC<{ imageUrl: string; filename: string }> = ({ imageUrl, filename }) => {
  const handleDownload = () => {
    const link = document.createElement('a');
    link.href = imageUrl;
    link.download = filename;
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
  };

  return (
    <button onClick={handleDownload} className="download-btn" title="Download image">
      📥 Download
    </button>
  );
};


export const DIYGuideDisplay: React.FC<DIYGuideDisplayProps> = ({
  guide,
  dimensions,
  imageContexts = [],
  isStreaming = false,  // NEW
  completedSections = new Set()  // NEW
}) => {
  const [expandedSections, setExpandedSections] = useState<Set<string>>(new Set(['overview', 'steps', 'materials', 'tools', 'youtube']));
  const [stepImages, setStepImages] = useState<Record<number, string>>({});
  const [generatingImages, setGeneratingImages] = useState(false);
  const [updatedMaterials, setUpdatedMaterials] = useState(guide.materials);
  const [retryCount, setRetryCount] = useState(0);

  // Debug: Log when stepImages changes
  useEffect(() => {
    console.log('🎨 STEP IMAGES STATE UPDATED:', {
      count: Object.keys(stepImages).length,
      steps: Object.keys(stepImages),
      sample: stepImages[1]?.substring(0, 50) + '...'
    });
  }, [stepImages]);

  // Auto-generate step images for complex steps
  useEffect(() => {
    const generateImagesForComplexSteps = async () => {
      if (!guide || !guide.steps || guide.steps.length === 0 || generatingImages) return;

      // Don't regenerate if we already have images for all steps (or max 6)
      const maxImages = Math.min(6, guide.steps.length);
      if (Object.keys(stepImages).length >= maxImages && retryCount === 0) return;

      try {
        setGeneratingImages(true);
        console.log('🎨 Requesting step images from:', `${API_URL}/api/v1/design/images/batch-generate-step-images`);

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
            project_type: guide.project_type || 'general',
            max_images: 6
          })
        });

        if (response.ok) {
          const data = await response.json();
          console.log('🖼️ RECEIVED STEP IMAGES:', Object.keys(data.step_images || {}));

          // Convert string keys to numbers for proper lookup
          const normalizedImages: Record<number, string> = {};
          Object.entries(data.step_images || {}).forEach(([key, value]) => {
            normalizedImages[parseInt(key)] = value as string;
          });

          console.log('🔄 Normalized step images:', Object.keys(normalizedImages));
          setStepImages(prev => ({ ...prev, ...normalizedImages }));
        } else {
          console.error('❌ Failed to generate images:', response.status, await response.text());
        }
      } catch (error) {
        console.error('Failed to generate step images:', error);
      } finally {
        setGeneratingImages(false);
      }
    };

    // Trigger when guide steps are populated or retry is requested
    if (guide && guide.steps && guide.steps.length > 0) {
      generateImagesForComplexSteps();
    }
  }, [guide?.steps?.length, retryCount]);

  const handleRetryImages = () => {
    setStepImages({}); // Clear existing
    setRetryCount(prev => prev + 1); // Trigger effect
  };



  // Fetch real-time pricing for materials
  useEffect(() => {
    const fetchRealTimePricing = async () => {
      if (!guide || !guide.materials || guide.materials.length === 0) return;

      try {
        const response = await fetch(`${API_URL}/api/v1/materials/batch-lookup-price`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            materials: guide.materials.map(m => ({
              name: m.item,
              quantity: m.quantity
            }))
          })
        });

        if (response.ok) {
          const data = await response.json();
          setUpdatedMaterials(data.materials || guide.materials);
        }
      } catch (error) {
        console.error('Failed to fetch real-time pricing:', error);
      }
    };

    if (guide) {
      fetchRealTimePricing();
    }
  }, [guide?.title]);

  const toggleSection = (section: string) => {
    const newExpanded = new Set(expandedSections);
    if (newExpanded.has(section)) {
      newExpanded.delete(section);
    } else {
      newExpanded.add(section);
    }
    setExpandedSections(newExpanded);
  };

  const formatTime = (minutes: number) => {
    const hours = Math.floor(minutes / 60);
    const mins = minutes % 60;
    return hours > 0 ? `${hours}h ${mins}m` : `${mins}min`;
  };

  const formatCurrency = (amount: number | undefined) => {
    if (amount === undefined || amount === null) {
      return 'N/A';
    }
    return `$${amount.toFixed(2)} CAD`;
  };

  const [isGeneratingPDF, setIsGeneratingPDF] = useState(false);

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
          resolve(base64.split(',')[1]); // Remove data:image/png;base64, prefix
        };
        reader.readAsDataURL(logoBlob);
      });

      // Call PDF generation API
      const response = await fetch(`${API_URL}/api/v1/pdf/generate-guide`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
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

  return (
    <div className="diy-guide-display" id="diy-guide-content">
      {/* Header */}
      <div className="guide-header">
        <div className="header-content">
          <h1 className="guide-title">{guide.title}</h1>
          <p className="guide-summary">{guide.summary}</p>
        </div>
        <button onClick={handleDownloadPDF} className="download-pdf-btn" disabled={isGeneratingPDF}>
          {isGeneratingPDF ? '⏳ Generating PDF...' : '📄 Download PDF Guide'}
        </button>

        <div className="guide-stats">
          <div className="stat">
            <span className="stat-icon">⏱️</span>
            <div className="stat-content">
              <div className="stat-value">{formatTime(guide.total_time_minutes)}</div>
              <div className="stat-label">Estimated Time</div>
            </div>
          </div>

          <div className="stat">
            <span className="stat-icon">📊</span>
            <div className="stat-content">
              <div className="stat-value">{guide.difficulty_level}/10</div>
              <div className="stat-label">Difficulty</div>
            </div>
          </div>

          <div className="stat">
            <span className="stat-icon">💰</span>
            <div className="stat-content">
              <div className="stat-value">{formatCurrency(guide.estimated_cost_diy)}</div>
              <div className="stat-label">DIY Cost</div>
            </div>
          </div>

          <div className="stat">
            <span className="stat-icon">👷</span>
            <div className="stat-content">
              <div className="stat-value">{formatCurrency(guide.estimated_cost_professional)}</div>
              <div className="stat-label">Professional</div>
            </div>
          </div>
        </div>

        <div className="savings-badge">
          💵 Save {formatCurrency(guide.estimated_cost_professional - guide.estimated_cost_diy)} by doing it yourself!
        </div>
      </div>

      {/* ============================================
          PROFESSIONAL FEATURES - Things You'll Need
          ============================================ */}
      {(completedSections.has('materials') || completedSections.has('overview') || guide.things_you_need) ? (
        guide.things_you_need && (
          <div className="things-you-need-section">
            <h2 className="things-title">🛠️ Things You'll Need</h2>
            <p className="things-subtitle">Gather everything before starting to avoid mid-project trips to the store</p>

            {/* Materials */}
            {guide.things_you_need.materials && guide.things_you_need.materials.length > 0 && (
              <div className="things-category">
                <h3>📦 Materials</h3>
                <div className="things-grid">
                  {guide.things_you_need.materials.map((material: any, idx: number) => (
                    <div key={idx} className="thing-item material-item">
                      <div className="thing-header">
                        <strong>{material.item || material.name}</strong>
                        {material.estimated_cost && (
                          <span className="thing-cost">${material.estimated_cost.toFixed(2)}</span>
                        )}
                      </div>
                      <div className="thing-quantity">{material.quantity}</div>
                      {material.purpose && <div className="thing-purpose">{material.purpose}</div>}
                      {material.alternatives && material.alternatives.length > 0 && (
                        <div className="thing-alternatives">
                          💡 Alternative: {material.alternatives[0]}
                        </div>
                      )}
                      {/* Product Links */}
                      <div className="product-links">
                        <a
                          href={`https://www.homedepot.ca/search?q=${encodeURIComponent(material.item || material.name)}`}
                          target="_blank"
                          rel="noopener noreferrer"
                          className="product-link home-depot"
                        >
                          🏠 Home Depot
                        </a>
                        <a
                          href={`https://www.lowes.ca/search?searchTerm=${encodeURIComponent(material.item || material.name)}`}
                          target="_blank"
                          rel="noopener noreferrer"
                          className="product-link lowes"
                        >
                          🔨 Lowes
                        </a>
                        <a
                          href={`https://www.amazon.ca/s?k=${encodeURIComponent(material.item || material.name)}`}
                          target="_blank"
                          rel="noopener noreferrer"
                          className="product-link amazon"
                        >
                          📦 Amazon
                        </a>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            )}

            {/* Tools */}
            {guide.things_you_need.tools && guide.things_you_need.tools.length > 0 && (
              <div className="things-category">
                <h3>🔧 Tools</h3>
                <div className="things-grid">
                  {guide.things_you_need.tools.map((tool: any, idx: number) => (
                    <div key={idx} className="thing-item tool-item">
                      <div className="thing-header">
                        <strong>{tool.name}</strong>
                        {tool.can_rent && tool.rental_cost_per_day && (
                          <span className="rental-badge">${tool.rental_cost_per_day}/day</span>
                        )}
                      </div>
                      {tool.alternative && (
                        <div className="tool-alternative">Alternative: {tool.alternative}</div>
                      )}
                      {tool.recommendation && (
                        <div className="tool-recommendation">💡 {tool.recommendation}</div>
                      )}
                      {tool.purchase_cost_range && (
                        <div className="tool-cost">Buy: {tool.purchase_cost_range}</div>
                      )}
                    </div>
                  ))}
                </div>
              </div>
            )}

            {/* Safety Equipment */}
            {guide.things_you_need.safety_equipment && guide.things_you_need.safety_equipment.length > 0 && (
              <div className="things-category">
                <h3>⚠️ Safety Equipment (Required)</h3>
                <div className="safety-grid">
                  {guide.things_you_need.safety_equipment.map((gear: any, idx: number) => (
                    <div key={idx} className="safety-item">
                      <div className="safety-header">
                        {gear.required && <span className="required-badge">REQUIRED</span>}
                        <strong>{gear.name}</strong>
                      </div>
                      {gear.note && <div className="safety-note">{gear.note}</div>}
                    </div>
                  ))}
                </div>
              </div>
            )}

            {guide.things_you_need.estimated_total_cost && (
              <div className="total-cost-estimate">
                <strong>Estimated Total Cost:</strong> ${guide.things_you_need.estimated_total_cost.toFixed(2)}
              </div>
            )}
          </div>
        )
      ) : isStreaming ? (
        <MaterialsSkeleton />
      ) : null}

      {/* ============================================
          PERMITS & PROFESSIONAL GUIDANCE
          ============================================ */}

      {/* Skill Level Badge */}
      {guide.skill_level_required && (
        <div className="skill-level-badge">
          <span className="skill-icon">📊</span>
          <span className="skill-text">{guide.skill_level_required}</span>
        </div>
      )}

      {/* Permits Required Banner */}
      {guide.permits_required && (
        <div className="permits-banner">
          <div className="permits-icon">📋</div>
          <div className="permits-content">
            <strong>PERMIT REQUIRED</strong>
            {guide.permit_details && <p>{guide.permit_details}</p>}
          </div>
        </div>
      )}

      {/* When to Call Professional */}
      {guide.when_to_call_professional && guide.when_to_call_professional.length > 0 && (
        <div className="call-pro-section">
          <h3>📞 When to Call a Professional</h3>
          <p className="call-pro-intro">Consider hiring a licensed contractor if you encounter:</p>
          <ul className="call-pro-list">
            {guide.when_to_call_professional.map((situation: string, idx: number) => (
              <li key={idx}>{situation}</li>
            ))}
          </ul>
        </div>
      )}

      {/* Before/After Transformation Preview with Interactive Slider */}
      {guide.transformation_before_image && guide.transformation_after_image && (
        <div className="transformation-preview">
          <h2 className="transformation-title">🎨 Your Vision: Before & After</h2>
          <p className="transformation-subtitle">Drag the slider to compare before and after - see your completed project!</p>

          <div className="transformation-comparison">
            <BeforeAfterView
              beforeImage={guide.transformation_before_image}
              afterImage={guide.transformation_after_image}
              title=""
            />
          </div>

          {guide.transformation_prompt && (
            <div className="transformation-description">
              <strong>Transformation:</strong> {guide.transformation_prompt}
            </div>
          )}

          <div className="transformation-download-buttons">
            {guide.transformation_before_image && (
              <DownloadButton
                imageUrl={guide.transformation_before_image}
                filename={`${guide.title.replace(/[^a-z0-9]/gi, '_')}_before.png`}
              />
            )}
            {guide.transformation_after_image && (
              <DownloadButton
                imageUrl={guide.transformation_after_image}
                filename={`${guide.title.replace(/[^a-z0-9]/gi, '_')}_after.png`}
              />
            )}
          </div>
        </div>
      )}

      {/* Renovation Progress Journey */}
      {guide.progress_images && guide.progress_images.length > 0 && (
        <div className="progress-visualization-section">
          <h2 className="progress-title">🔨 Renovation Progress Journey</h2>
          <p className="progress-subtitle">See how your project evolves from start to finish</p>

          <div className="progress-images-grid">
            {guide.progress_images.map((progressImg: any, idx: number) => (
              <div key={idx} className="progress-image-card">
                <div className="progress-stage-label">{progressImg.stage}</div>
                <img
                  src={progressImg.image_url}
                  alt={progressImg.stage}
                  className="progress-image"
                />
                <div className="progress-percentage">{progressImg.completion_percentage}% Complete</div>
                <DownloadButton
                  imageUrl={progressImg.image_url}
                  filename={`${guide.title.replace(/[^a-z0-9]/gi, '_')}_progress_${idx + 1}.png`}
                />
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Spatial Analysis & Room Measurements */}
      {dimensions && (
        <div className="spatial-analysis-card">
          <h2 className="spatial-title">📐 Spatial Analysis & Measurements</h2>
          <p className="spatial-subtitle">AI-analyzed dimensions and material calculations</p>

          <div className="spatial-grid">
            <div className="spatial-metric primary">
              <div className="metric-icon">📏</div>
              <div className="metric-content">
                <div className="metric-label">Room Dimensions</div>
                <div className="metric-value">
                  {dimensions.room_length_m?.toFixed(1) || '?'}m × {dimensions.room_width_m?.toFixed(1) || '?'}m
                </div>
                <div className="metric-sub">
                  {((dimensions.room_length_m || 0) * 3.281).toFixed(1)}ft × {((dimensions.room_width_m || 0) * 3.281).toFixed(1)}ft
                </div>
              </div>
            </div>

            <div className="spatial-metric">
              <div className="metric-icon">📐</div>
              <div className="metric-content">
                <div className="metric-label">Total Area</div>
                <div className="metric-value">{dimensions.total_area_sqm?.toFixed(2) || '?'} m²</div>
                <div className="metric-sub">{((dimensions.total_area_sqm || 0) * 10.764).toFixed(1)} ft²</div>
              </div>
            </div>

            <div className="spatial-metric">
              <div className="metric-icon">⬆️</div>
              <div className="metric-content">
                <div className="metric-label">Ceiling Height</div>
                <div className="metric-value">{dimensions.ceiling_height_m?.toFixed(2) || '?'} m</div>
                <div className="metric-sub">{((dimensions.ceiling_height_m || 0) * 3.281).toFixed(1)} ft</div>
              </div>
            </div>

            <div className="spatial-metric">
              <div className="metric-icon">✅</div>
              <div className="metric-content">
                <div className="metric-label">Confidence</div>
                <div className="metric-value">{Math.round((dimensions.measurements_confidence || 0) * 100)}%</div>
                <div className="metric-sub">{dimensions.measurement_method || 'Visual estimation'}</div>
              </div>
            </div>
          </div>

          {imageContexts && imageContexts.length > 0 && (
            <div className="detected-features">
              <h3>🔍 Detected Features & Materials</h3>
              <div className="features-grid">
                {imageContexts.map((ctx: any, idx: number) => (
                  <div key={idx} className="feature-card">
                    <div className="feature-angle">📷 {ctx.angle_description}</div>
                    {ctx.detected_features && ctx.detected_features.length > 0 && (
                      <div className="feature-tags">
                        {ctx.detected_features.slice(0, 5).map((feature: string, fidx: number) => (
                          <span key={fidx} className="feature-tag">{feature}</span>
                        ))}
                      </div>
                    )}
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      )}

      {/* AI Visual Intelligence Showcase */}
      {dimensions && imageContexts.length > 0 && (
        <div className="visual-intelligence-section">
          <div className="section-badge">
            ✨ <strong>AI Visual Intelligence</strong> - What ChatGPT Can't Do
          </div>
          <ImageAnalysisDisplay
            dimensions={dimensions}
            imageContexts={imageContexts}
          />
        </div>
      )}

      {/* Steps Section */}
      {(completedSections.has('steps') || completedSections.has('overview') || guide.steps?.length > 0) ? (
        <div className="guide-section">
          <button className="section-header" onClick={() => toggleSection('steps')}>
            <span className="section-title">📋 Step-by-Step Instructions ({guide.steps?.length || 0} steps)</span>
            <span className={`expand-icon ${expandedSections.has('steps') ? 'expanded' : ''}`}>▼</span>
          </button>

          {expandedSections.has('steps') && (
            <div className="section-content">
              {guide.steps?.map((step, index) => (
                <div key={index} className="step-card">
                  <h4>{step.step_number}. {step.title}</h4>
                  <p className="step-meta">⏱️ {step.estimated_time_minutes || step.time_minutes || 30}min | Difficulty: {step.difficulty || 'medium'}</p>

                  {/* Step Description */}
                  {step.description && (
                    <p className="step-description">{step.description}</p>
                  )}
                  {stepImages[step.step_number] && (
                    <div className="step-image-container">
                      <img
                        src={(() => {
                          const url = stepImages[step.step_number];
                          console.log(`🖼️ Rendering image for step ${step.step_number}:`, {
                            hasImage: !!url,
                            urlType: url?.startsWith('data:') ? 'base64' : url?.startsWith('http') ? 'external' : 'unknown',
                            urlLength: url?.length
                          });
                          // Base64 data URI - use as is
                          if (url?.startsWith('data:image/')) {
                            return url;
                          }
                          // GCS or external URL - use as is
                          if (url?.startsWith('http://') || url?.startsWith('https://')) {
                            return url;
                          }
                          // Relative path - prepend API URL
                          if (url?.startsWith('/')) {
                            return `${API_URL}${url}`;
                          }
                          // Fallback
                          return url;
                        })()}
                        alt={`Step ${step.step_number}: ${step.title}`}
                        className="step-image"
                        onError={(e) => {
                          const url = stepImages[step.step_number];
                          console.error(`❌ Failed to load step ${step.step_number} image:`, {
                            urlType: url?.startsWith('data:') ? 'base64' : url?.startsWith('http') ? 'external' : 'relative',
                            urlPreview: url?.substring(0, 100)
                          });
                        }}
                        onLoad={() => console.log(`✅ Loaded step ${step.step_number} image`)}
                      />
                      <div className="ai-generated-badge">
                        ✨ AI-Generated Visual Guide
                      </div>
                    </div>
                  )}


                  {/* Loading state for hard/expert steps */}
                  {generatingImages && !stepImages[step.step_number] &&
                    (step.difficulty === 'hard' || step.difficulty === 'expert') && (
                      <div className="image-generating">
                        <div className="spinner"></div>
                        <span>Generating visual guide with Nano Banana Pro...</span>
                      </div>
                    )}

                  <ol>
                    {step.instructions.map((inst: string, idx: number) => (
                      <li key={idx}>{inst}</li>
                    ))}
                  </ol>

                  {/* Visual Checkpoint */}
                  {step.visual_checkpoint && (
                    <div className="visual-checkpoint">
                      <div className="checkpoint-header">
                        <span className="checkpoint-icon">✅</span>
                        <strong>Success Check</strong>
                      </div>
                      <p>{step.visual_checkpoint}</p>
                    </div>
                  )}

                  {/* Code Requirements */}
                  {step.code_requirements && step.code_requirements.length > 0 && (
                    <div className="code-requirements">
                      <div className="code-header">
                        <span className="code-icon">📖</span>
                        <strong>Building Code Requirements</strong>
                      </div>
                      {step.code_requirements.map((code: any, codeIdx: number) => (
                        <div key={codeIdx} className="code-requirement">
                          <div className="code-reference">{code.code_reference}</div>
                          <div className="code-text">{code.requirement}</div>
                          <div className="code-why">{code.why_it_matters}</div>
                        </div>
                      ))}
                    </div>
                  )}

                  {/* YouTube Video Embedding */}
                  {step.video_tutorial_url && (
                    <div className="video-tutorial">
                      <h5>📺 Video Tutorial for this Step</h5>
                      <iframe
                        width="100%"
                        height="315"
                        src={step.video_tutorial_url.replace('watch?v=', 'embed/')}
                        frameBorder="0"
                        allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture"
                        allowFullScreen
                      ></iframe>
                    </div>
                  )}

                  {/* Pro Tips */}
                  {step.pro_tips && step.pro_tips.length > 0 && (
                    <div className="pro-tips">
                      <h5>💡 Pro Tips</h5>
                      <ul>
                        {step.pro_tips.map((tip: string, idx: number) => (
                          <li key={idx}>{tip}</li>
                        ))}
                      </ul>
                    </div>
                  )}

                  {/* Safety Warnings */}
                  {step.safety_warnings && step.safety_warnings.length > 0 && (
                    <div className="safety-warnings">
                      <h5>⚠️ Safety Warnings</h5>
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
          )}
        </div>
      ) : isStreaming ? (
        <StepsSkeleton count={6} />
      ) : null}

      {/* YouTube Video Tutorials Section */}
      {guide.references && guide.references.filter((ref: any) => ref.type === 'youtube_video').length > 0 && (
        <div className="guide-section">
          <button className="section-header" onClick={() => toggleSection('youtube')}>
            <span className="section-title">🎬 Video Tutorials ({guide.references.filter((ref: any) => ref.type === 'youtube_video').length})</span>
            <span className={`expand-icon ${expandedSections.has('youtube') ? 'expanded' : ''}`}>▼</span>
          </button>
          {expandedSections.has('youtube') && (
            <div className="section-content">
              <p className="youtube-intro">Watch these helpful tutorials for additional guidance:</p>
              <div className="youtube-grid">
                {guide.references
                  .filter((ref: any) => ref.type === 'youtube_video')
                  .map((video: any, idx: number) => (
                    <a
                      key={idx}
                      href={video.url}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="youtube-card"
                    >
                      <div className="youtube-thumbnail-wrapper">
                        <img
                          src={video.thumbnail || video.thumbnail_medium || video.thumbnail_default}
                          alt={video.title}
                          className="youtube-thumbnail"
                        />
                        <div className="youtube-play-overlay">
                          <svg className="youtube-play-icon" viewBox="0 0 68 48" fill="none">
                            <path d="M66.52,7.74c-0.78-2.93-2.49-5.41-5.42-6.19C55.79,.13,34,0,34,0S12.21,.13,6.9,1.55 C3.97,2.33,2.27,4.81,1.48,7.74C0.06,13.05,0,24,0,24s0.06,10.95,1.48,16.26c0.78,2.93,2.49,5.41,5.42,6.19 C12.21,47.87,34,48,34,48s21.79-0.13,27.1-1.55c2.93-0.78,4.64-3.26,5.42-6.19C67.94,34.95,68,24,68,24S67.94,13.05,66.52,7.74z" fill="#FF0000" />
                            <path d="M 45,24 27,14 27,34" fill="#FFFFFF" />
                          </svg>
                        </div>
                        {video.duration && (
                          <div className="youtube-duration">{video.duration}</div>
                        )}
                      </div>
                      <div className="youtube-info">
                        <h4 className="youtube-title">{video.title}</h4>
                        <p className="youtube-channel">
                          {video.channel}
                          {video.is_trusted && <span className="trusted-badge">✓ Trusted</span>}
                        </p>
                        {video.views && (
                          <p className="youtube-views">{(video.views / 1000).toFixed(0)}K views</p>
                        )}
                      </div>
                    </a>
                  ))}
              </div>
            </div>
          )}
        </div>
      )}

      {/* References & Sources Section */}
      {guide.references && guide.references.filter((ref: any) => ref.type !== 'youtube_video').length > 0 && (
        <div className="guide-section">
          <button className="section-header" onClick={() => toggleSection('references')}>
            <span className="section-title">📚 References & Sources ({guide.references.filter((ref: any) => ref.type !== 'youtube_video').length})</span>
            <span className={`expand-icon ${expandedSections.has('references') ? 'expanded' : ''}`}>▼</span>
          </button>
          {expandedSections.has('references') && (
            <div className="section-content">
              <p className="references-intro">Building codes, manufacturer guidelines, and trusted sources consulted:</p>
              {guide.references
                .filter((ref: any) => ref.type !== 'youtube_video')
                .map((ref: any, idx: number) => (
                  <div key={idx} className="reference-item">
                    <a href={ref.url} target="_blank" rel="noopener noreferrer">
                      🔗 {ref.title}
                    </a>
                  </div>
                ))}
            </div>
          )}
        </div>
      )}

      {/* Visual Guide Gallery - At the END after all steps */}
      <div className="visual-guide-gallery">
        <h2 className="gallery-title">🎨 Complete Visual Reference Guide</h2>

        {generatingImages && (
          <div className="gallery-loading">
            <div className="loading-spinner"></div>
            <p>Generating {guide.steps.length} AI-powered instructional diagrams...</p>
            <div className="loading-progress">
              <div className="progress-bar" style={{ width: `${(Object.keys(stepImages).length / Math.min(6, guide.steps.length)) * 100}%` }}></div>
            </div>
            <p className="loading-count">{Object.keys(stepImages).length} of {Math.min(6, guide.steps.length)} complete</p>
          </div>
        )}

        {Object.keys(stepImages).length > 0 && (
          <>
            <p className="gallery-subtitle">
              Review all {Object.keys(stepImages).length} AI-generated instructional diagrams
            </p>

            <div className="gallery-grid">
              {Object.entries(stepImages)
                .sort(([a], [b]) => parseInt(a) - parseInt(b))
                .map(([stepNum, imageUrl]) => {
                  const step = guide.steps.find(s => s.step_number === parseInt(stepNum));
                  return (
                    <div key={stepNum} className="gallery-item">
                      <div className="gallery-image-wrapper">
                        <img
                          src={(() => {
                            const url = imageUrl;
                            // Base64 data URI - use as is
                            if (url?.startsWith('data:image/')) return url;
                            // GCS or external URL - use as is
                            if (url?.startsWith('http://') || url?.startsWith('https://')) return url;
                            // Relative path - prepend API URL
                            if (url?.startsWith('/')) return `${API_URL}${url}`;
                            // Fallback
                            return url;
                          })()}
                          alt={step ? `Step ${stepNum}: ${step.title}` : `Step ${stepNum}`}
                          className="gallery-image"
                          onError={(e) => {
                            console.error('❌ Failed to load gallery image for step', stepNum, {
                              urlType: imageUrl?.startsWith('data:') ? 'base64' : imageUrl?.startsWith('http') ? 'external' : 'relative'
                            });
                            e.currentTarget.style.display = 'none';
                          }}
                          onLoad={() => console.log('✅ Loaded gallery image for step', stepNum)}
                        />
                        <div className="gallery-step-badge">Step {stepNum}</div>
                      </div>
                      {step && (
                        <div className="gallery-caption">
                          <strong>{step.title}</strong>
                          <p className="gallery-difficulty">
                            {step.difficulty} • {step.estimated_time_minutes}min
                          </p>
                        </div>
                      )}
                    </div>
                  );
                })}
            </div>
          </>
        )}

        {!generatingImages && Object.keys(stepImages).length === 0 && (
          <p className="gallery-empty">Visual diagrams will appear here after generation completes...</p>
        )}
      </div>

      <style>{`
        .diy-guide-display {
          width: 100%;
        }

        .guide-header {
          background: linear-gradient(135deg, #F85A2E 0%, #E04418 100%);
          color: white;
          padding: 2rem;
          border-radius: 12px;
          margin-bottom: 1.5rem;
          display: flex;
          justify-content: space-between;
          align-items: flex-start;
          flex-wrap: wrap;
          gap: 1rem;
        }

        .header-content {
          flex: 1;
          min-width: 300px;
        }

        .download-pdf-btn {
          background: white;
          color: #F85A2E;
          border: none;
          padding: 0.75rem 1.5rem;
          border-radius: 8px;
          font-weight: 600;
          cursor: pointer;
          display: flex;
          align-items: center;
          gap: 0.5rem;
          transition: all 0.2s;
          box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        }

        .download-pdf-btn:hover {
          transform: translateY(-2px);
          box-shadow: 0 6px 8px rgba(0,0,0,0.15);
          background: #f7fafc;
        }

        .guide-title {
          font-size: 2rem;
          margin-bottom: 0.5rem;
        }

        .guide-summary {
          font-size: 1.125rem;
          opacity: 0.95;
          margin-bottom: 1.5rem;
        }

        .guide-stats {
          display: grid;
          grid-template-columns: repeat(auto-fit, minmax(140px, 1fr));
          gap: 1rem;
          margin-bottom: 1rem;
        }

        .stat {
          background: rgba(255, 255, 255, 0.15);
          padding: 1rem;
          border-radius: 8px;
          display: flex;
          align-items: center;
          gap: 0.75rem;
        }

        .stat-icon {
          font-size: 1.5rem;
        }

        .stat-value {
          font-size: 1.25rem;
          font-weight: 700;
        }

        .stat-label {
          font-size: 0.75rem;
          opacity: 0.9;
        }

        .savings-badge {
          background: rgba(72, 187, 120, 0.9);
          padding: 0.75rem 1rem;
          border-radius: 6px;
          text-align: center;
          font-weight: 600;
        }

        .guide-section {
          background: white;
          border-radius: 8px;
          margin-bottom: 1rem;
          overflow: hidden;
          border: 1px solid #e2e8f0;
        }

        .section-header {
          width: 100%;
          padding: 1rem 1.5rem;
          background: #f7fafc;
          border: none;
          display: flex;
          align-items: center;
          justify-content: space-between;
          cursor: pointer;
          transition: background 0.2s;
        }

        .section-header:hover {
          background: #edf2f7;
        }

        .section-title {
          font-size: 1.125rem;
          font-weight: 600;
          color: #2d3748;
        }

        .expand-icon {
          transition: transform 0.3s;
        }

        .expand-icon.expanded {
          transform: rotate(180deg);
        }

        .section-content {
          padding: 1.5rem;
        }

        .step-card {
          padding: 1.5rem;
          background: #f7fafc;
          border-radius: 8px;
          margin-bottom: 1rem;
        }

        .step-card h4 {
          margin-bottom: 0.5rem;
        }

        .step-meta {
          color: #F85A2E;
          font-size: 0.875rem;
          font-weight: 500;
          margin-bottom: 0.75rem;
        }

        .step-description {
          color: #4a5568;
          line-height: 1.6;
          margin-bottom: 1rem;
          padding: 0.75rem;
          background: white;
          border-radius: 6px;
          border-left: 3px solid #F85A2E;
        }

        /* Visual Intelligence Section */
        .visual-intelligence-section {
          margin: 1.5rem 0;
          background: linear-gradient(135deg, #f0f9ff 0%, #e0f2fe 100%);
          border-radius: 12px;
          padding: 1.5rem;
          border: 2px solid #0ea5e9;
        }

        .section-badge {
          display: inline-block;
          background: linear-gradient(135deg, #F85A2E 0%, #E04418 100%);
          color: white;
          padding: 0.5rem 1rem;
          border-radius: 20px;
          font-size: 0.875rem;
          font-weight: 600;
          margin-bottom: 1rem;
          box-shadow: 0 4px 12px rgba(248, 90, 46, 0.3);
        }

        /* Step Images */
        .step-image-container {
          position: relative;
          margin: 1rem 0;
          border-radius: 12px;
          overflow: hidden;
          box-shadow: 0 4px 16px rgba(0, 0, 0, 0.15);
        }

        .step-image {
          width: 100%;
          height: auto;
          display: block;
        }

        .ai-generated-badge {
          position: absolute;
          top: 12px;
          right: 12px;
          background: linear-gradient(135deg, #F85A2E 0%, #E04418 100%);
          color: white;
          padding: 0.5rem 1rem;
          border-radius: 20px;
          font-size: 0.75rem;
          font-weight: 600;
          box-shadow: 0 2px 8px rgba(0, 0, 0, 0.3);
          backdrop-filter: blur(8px);
        }

        .image-generating {
          display: flex;
          align-items: center;
          justify-content: center;
          gap: 0.75rem;
          padding: 2rem;
          background: linear-gradient(135deg, #f3f4f6 0%, #e5e7eb 100%);
          border-radius: 12px;
          margin: 1rem 0;
          color: #6b7280;
        }

        .spinner {
          width: 24px;
          height: 24px;
          border: 3px solid #e5e7eb;
          border-top-color: #F85A2E;
          border-radius: 50%;
          animation: spin 1s linear infinite;
        }

        @keyframes spin {
          to { transform: rotate(360deg); }
        }

        /* YouTube Video Tutorial */
        .video-tutorial {
          margin: 1.5rem 0;
          padding: 1.5rem;
          background: linear-gradient(135deg, #f0f9ff 0%, #e0f2fe 100%);
          border-radius: 12px;
          border-left: 4px solid #0ea5e9;
        }

        .video-tutorial h5 {
          margin: 0 0 1rem 0;
          color: #0c4a6e;
          font-size: 1rem;
          font-weight: 600;
        }

        .video-tutorial iframe {
          border-radius: 8px;
          box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
        }

        /* Pro Tips */
        .pro-tips {
          margin: 1.5rem 0;
          padding: 1.5rem;
          background: linear-gradient(135deg, #fef3c7 0%, #fde68a 100%);
          border-radius: 12px;
          border-left: 4px solid #f59e0b;
        }

        .pro-tips h5 {
          margin: 0 0 0.75rem 0;
          color: #92400e;
          font-size: 1rem;
          font-weight: 600;
        }

        .pro-tips ul {
          margin: 0;
          padding-left: 1.5rem;
          color: #78350f;
        }

        .pro-tips li {
          margin-bottom: 0.5rem;
          line-height: 1.6;
        }

        /* Safety Warnings */
        .safety-warnings {
          margin: 1.5rem 0;
          padding: 1.5rem;
          background: linear-gradient(135deg, #fee2e2 0%, #fecaca 100%);
          border-radius: 12px;
          border-left: 4px solid #dc2626;
        }

        .safety-warnings h5 {
          margin: 0 0 0.75rem 0;
          color: #991b1b;
          font-size: 1rem;
          font-weight: 600;
        }

        .safety-warnings ul {
          margin: 0;
          padding-left: 1.5rem;
          color: #7f1d1d;
        }

        .safety-warnings li {
          margin-bottom: 0.5rem;
          line-height: 1.6;
          font-weight: 500;
        }

        /* YouTube Video Grid */
        .youtube-intro {
          color: #4b5563;
          font-size: 0.9375rem;
          margin-bottom: 1.5rem;
          font-style: italic;
        }

        .youtube-grid {
          display: grid;
          grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
          gap: 1.5rem;
        }

        .youtube-card {
          display: block;
          background: white;
          border-radius: 12px;
          overflow: hidden;
          box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
          transition: all 0.3s ease;
          text-decoration: none;
          color: inherit;
        }

        .youtube-card:hover {
          transform: translateY(-4px);
          box-shadow: 0 8px 24px rgba(0, 0, 0, 0.15);
        }

        .youtube-thumbnail-wrapper {
          position: relative;
          width: 100%;
          padding-bottom: 56.25%; /* 16:9 aspect ratio */
          background: #000;
          overflow: hidden;
        }

        .youtube-thumbnail {
          position: absolute;
          top: 0;
          left: 0;
          width: 100%;
          height: 100%;
          object-fit: cover;
        }

        .youtube-play-overlay {
          position: absolute;
          top: 50%;
          left: 50%;
          transform: translate(-50%, -50%);
          width: 68px;
          height: 48px;
          opacity: 0.9;
          transition: opacity 0.3s ease, transform 0.3s ease;
        }

        .youtube-card:hover .youtube-play-overlay {
          opacity: 1;
          transform: translate(-50%, -50%) scale(1.1);
        }

        .youtube-play-icon {
          width: 100%;
          height: 100%;
          filter: drop-shadow(0 2px 8px rgba(0, 0, 0, 0.3));
        }

        .youtube-duration {
          position: absolute;
          bottom: 8px;
          right: 8px;
          background: rgba(0, 0, 0, 0.8);
          color: white;
          padding: 2px 6px;
          border-radius: 4px;
          font-size: 0.75rem;
          font-weight: 600;
        }

        .youtube-info {
          padding: 1rem;
        }

        .youtube-title {
          font-size: 0.9375rem;
          font-weight: 600;
          color: #1a202c;
          margin: 0 0 0.5rem 0;
          line-height: 1.4;
          display: -webkit-box;
          -webkit-line-clamp: 2;
          -webkit-box-orient: vertical;
          overflow: hidden;
        }

        .youtube-channel {
          font-size: 0.875rem;
          color: #718096;
          margin: 0 0 0.25rem 0;
          display: flex;
          align-items: center;
          gap: 0.5rem;
        }

        .trusted-badge {
          display: inline-flex;
          align-items: center;
          background: #10b981;
          color: white;
          font-size: 0.75rem;
          padding: 2px 6px;
          border-radius: 4px;
          font-weight: 600;
        }

        .youtube-views {
          font-size: 0.8125rem;
          color: #a0aec0;
          margin: 0;
        }

        /* References Section */
        .references-intro {
          color: #4b5563;
          font-size: 0.9375rem;
          margin-bottom: 1rem;
          font-style: italic;
        }

        .reference-item {
          padding: 0.75rem;
          margin-bottom: 0.5rem;
          background: #f3f4f6;
          border-radius: 6px;
          transition: all 0.2s;
        }

        .reference-item:hover {
          background: #e5e7eb;
          transform: translateX(4px);
        }

        .reference-item a {
          color: #2563eb;
          text-decoration: none;
          font-weight: 500;
        }

        .reference-item a:hover {
          text-decoration: underline;
        }

        /* ============================================
           PROFESSIONAL FEATURES STYLING
           ============================================ */

        /* Things You'll Need Section */
        .things-you-need-section {
          background: linear-gradient(135deg, #F85A2E 0%, #E04418 100%);
          color: white;
          padding: 2rem;
          border-radius: 12px;
          margin-bottom: 1.5rem;
        }

        .things-title {
          font-size: 1.75rem;
          margin-bottom: 0.5rem;
          font-weight: 700;
        }

        .things-subtitle {
          opacity: 0.9;
          margin-bottom: 1.5rem;
          font-size: 1rem;
        }

        .things-category {
          margin-top: 1.5rem;
        }

        .things-category h3 {
          font-size: 1.25rem;
          margin-bottom: 1rem;
          font-weight: 600;
        }

        .things-grid, .safety-grid {
          display: grid;
          grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
          gap: 1rem;
        }

        .thing-item, .safety-item {
          background: rgba(255, 255, 255, 0.15);
          backdrop-filter: blur(10px);
          padding: 1rem;
          border-radius: 8px;
          border: 1px solid rgba(255, 255, 255, 0.2);
          transition: all 0.3s;
        }

        .thing-item:hover, .safety-item:hover {
          background: rgba(255, 255, 255, 0.25);
          transform: translateY(-2px);
        }

        .thing-header, .safety-header {
          display: flex;
          justify-content: space-between;
          align-items: center;
          margin-bottom: 0.5rem;
        }

        .thing-cost, .rental-badge {
          background: rgba(34, 197, 94, 0.3);
          color: #fff;
          padding: 0.25rem 0.75rem;
          border-radius: 12px;
          font-size: 0.875rem;
          font-weight: 600;
        }

        .required-badge {
          background: rgba(239, 68, 68, 0.3);
          color: #fff;
          padding: 0.25rem 0.5rem;
          border-radius: 4px;
          font-size: 0.75rem;
          font-weight: 700;
          margin-right: 0.5rem;
        }

        .thing-quantity, .thing-purpose, .safety-note,
        .thing-alternatives, .tool-alternative, .tool-recommendation, .tool-cost {
          font-size: 0.875rem;
          opacity: 0.9;
          margin-top: 0.25rem;
        }

        .total-cost-estimate {
          margin-top: 1.5rem;
          padding: 1rem;
          background: rgba(255, 255, 255, 0.2);
          border-radius: 8px;
          text-align: center;
          font-size: 1.125rem;
        }

        /* Skill Level Badge */
        .skill-level-badge {
          display: inline-flex;
          align-items: center;
          gap: 0.5rem;
          background: linear-gradient(135deg, #3b82f6 0%, #1d4ed8 100%);
          color: white;
          padding: 0.75rem 1.5rem;
          border-radius: 8px;
          margin-bottom: 1rem;
          font-weight: 600;
        }

        /* Permits Banner */
        .permits-banner {
          display: flex;
          align-items: flex-start;
          gap: 1rem;
          background: linear-gradient(135deg, #f59e0b 0%, #d97706 100%);
          color: white;
          padding: 1.25rem;
          border-radius: 8px;
          margin-bottom: 1.5rem;
          border-left: 4px solid #92400e;
        }

        .permits-icon {
          font-size: 2rem;
        }

        .permits-content strong {
          font-size: 1.125rem;
          display: block;
          margin-bottom: 0.5rem;
        }

        /* When to Call Professional */
        .call-pro-section {
          background: #f9fafb;
          border: 2px solid #3b82f6;
          border-radius: 8px;
          padding: 1.5rem;
          margin-bottom: 1.5rem;
        }

        .call-pro-section h3 {
          color: #1e40af;
          margin-bottom: 0.5rem;
        }

        .call-pro-list {
          list-style: none;
          padding: 0;
        }

        .call-pro-list li {
          padding: 0.75rem;
          margin-bottom: 0.5rem;
          background: white;
          border-left: 4px solid #3b82f6;
          border-radius: 4px;
        }

        .call-pro-list li::before {
          content: "👷 ";
        }

        /* Visual Checkpoint */
        .visual-checkpoint {
          background: linear-gradient(135deg, #d1fae5 0%, #a7f3d0 100%);
          border-left: 4px solid #10b981;
          border-radius: 8px;
          padding: 1rem;
          margin-top: 1rem;
        }

        .checkpoint-header {
          display: flex;
          align-items: center;
          gap: 0.5rem;
          margin-bottom: 0.5rem;
          color: #065f46;
        }

        .visual-checkpoint p {
          margin: 0;
          color: #047857;
        }

        /* Code Requirements */
        .code-requirements {
          background: linear-gradient(135deg, #fef3c7 0%, #fde68a 100%);
          border-left: 4px solid #f59e0b;
          border-radius: 8px;
          padding: 1rem;
          margin-top: 1rem;
        }

        .code-header {
          display: flex;
          align-items: center;
          gap: 0.5rem;
          margin-bottom: 0.75rem;
          color: #92400e;
          font-weight: 600;
        }

        .code-requirement {
          margin-top: 0.75rem;
          padding: 0.75rem;
          background: rgba(255, 255, 255, 0.6);
          border-radius: 6px;
        }

        .code-reference {
          font-weight: 700;
          color: #92400e;
          margin-bottom: 0.25rem;
        }

        .code-text {
          color: #78350f;
          margin-bottom: 0.5rem;
        }

        .code-why {
          color: #a16207;
          font-size: 0.875rem;
          font-style: italic;
        }
        
        /* Before/After Transformation Preview */
        .transformation-preview {
          background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
          color: white;
          padding: 2rem;
          border-radius: 12px;
          margin-bottom: 1.5rem;
        }

        .transformation-title {
          font-size: 1.75rem;
          margin-bottom: 0.5rem;
          font-weight: 700;
        }

        .transformation-subtitle {
          opacity: 0.9;
          margin-bottom: 1.5rem;
        }

        .transformation-comparison {
          display: grid;
          grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
          gap: 1.5rem;
          margin-bottom: 1rem;
        }

        .transformation-image-container {
          position: relative;
          border-radius: 8px;
          overflow: hidden;
          background: rgba(255, 255, 255, 0.1);
          border: 2px solid rgba(255, 255, 255, 0.3);
        }

        .transformation-label {
          position: absolute;
          top: 1rem;
          left: 1rem;
          padding: 0.5rem 1rem;
          border-radius: 6px;
          font-weight: 700;
          font-size: 0.875rem;
          z-index: 10;
          backdrop-filter: blur(10px);
        }

        .before-label {
          background: rgba(100, 100, 100, 0.9);
          color: white;
        }

        .after-label {
          background: rgba(34, 197, 94, 0.9);
          color: white;
        }

        .transformation-image {
          width: 100%;
          height: auto;
          display: block;
          transition: transform 0.3s;
        }

        .transformation-image:hover {
          transform: scale(1.02);
        }

        .transformation-description {
          background: rgba(255, 255, 255, 0.2);
          padding: 1rem;
          border-radius: 8px;
          font-size: 0.9375rem;
        }
        
        /* Visual Guide Gallery */
        .visual-guide-gallery {
          background: linear-gradient(135deg, #F85A2E 0%, #E04418 100%);
          color: white;
          padding: 2rem;
          border-radius: 12px;
          margin-bottom: 1.5rem;
        }

        .gallery-title {
          font-size: 1.75rem;
          margin-bottom: 0.5rem;
          font-weight: 700;
        }

        .gallery-subtitle {
          opacity: 0.9;
          margin-bottom: 1.5rem;
          font-size: 1rem;
        }

        .gallery-grid {
          display: grid;
          grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
          gap: 1.5rem;
        }

        .gallery-item {
          background: rgba(255, 255, 255, 0.1);
          border-radius: 12px;
          overflow: hidden;
          backdrop-filter: blur(10px);
          border: 2px solid rgba(255, 255, 255, 0.2);
          transition: transform 0.3s, box-shadow 0.3s;
        }

        .gallery-item:hover {
          transform: translateY(-5px);
          box-shadow: 0 10px 30px rgba(0, 0, 0, 0.3);
        }

        .gallery-image-wrapper {
          position: relative;
          width: 100%;
          height: 220px;
          background: rgba(0, 0, 0, 0.2);
          overflow: hidden;
        }

        .gallery-image {
          width: 100%;
          height: 100%;
          object-fit: cover;
          transition: transform 0.3s;
        }

        .gallery-item:hover .gallery-image {
          transform: scale(1.05);
        }

        .gallery-step-badge {
          position: absolute;
          top: 1rem;
          right: 1rem;
          background: rgba(34, 197, 94, 0.95);
          color: white;
          padding: 0.5rem 1rem;
          border-radius: 20px;
          font-weight: 700;
          font-size: 0.875rem;
          box-shadow: 0 2px 8px rgba(0, 0, 0, 0.2);
        }

        .gallery-caption {
          padding: 1rem;
        }

        .gallery-caption strong {
          display: block;
          font-size: 1rem;
          margin-bottom: 0.5rem;
          line-height: 1.4;
        }

        .gallery-difficulty {
          font-size: 0.875rem;
          opacity: 0.8;
          margin: 0;
        }

        @media (max-width: 768px) {
          .gallery-grid {
            grid-template-columns: 1fr;
          }
        }
        
        /* Spatial Analysis Card */
        .spatial-analysis-card {
          background: linear-gradient(135deg, #1e3a8a 0%, #3b82f6 100%);
          color: white;
          padding: 2rem;
          border-radius: 12px;
          margin-bottom: 1.5rem;
        }

        .spatial-title {
          font-size: 1.75rem;
          margin-bottom: 0.5rem;
          font-weight: 700;
        }

        .spatial-subtitle {
          opacity: 0.9;
          margin-bottom: 1.5rem;
          font-size: 1rem;
        }

        .spatial-grid {
          display: grid;
          grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
          gap: 1rem;
          margin-bottom: 1.5rem;
        }

        .spatial-metric {
          background: rgba(255, 255, 255, 0.15);
          border-radius: 12px;
          padding: 1.25rem;
          display: flex;
          align-items: center;
          gap: 1rem;
          border: 2px solid rgba(255, 255, 255, 0.25);
          transition: all 0.3s;
        }

        .spatial-metric:hover {
          background: rgba(255, 255, 255, 0.25);
          transform: translateY(-3px);
          box-shadow: 0 8px 20px rgba(0, 0, 0, 0.2);
        }

        .spatial-metric.primary {
          background: rgba(34, 197, 94, 0.2);
          border-color: rgba(34, 197, 94, 0.4);
        }

        .metric-icon {
          font-size: 2rem;
        }

        .metric-content {
          flex: 1;
        }

        .metric-label {
          font-size: 0.875rem;
          opacity: 0.9;
          margin-bottom: 0.25rem;
        }

        .metric-value {
          font-size: 1.5rem;
          font-weight: 700;
          line-height: 1.2;
        }

        .metric-sub {
          font-size: 0.875rem;
          opacity: 0.8;
          margin-top: 0.25rem;
        }

        .detected-features {
          margin-top: 1.5rem;
        }

        .detected-features h3 {
          font-size: 1.25rem;
          margin-bottom: 1rem;
        }

        .features-grid {
          display: grid;
          grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
          gap: 1rem;
        }

        .feature-card {
          background: rgba(255, 255, 255, 0.1);
          border-radius: 8px;
          padding: 1rem;
          border: 1px solid rgba(255, 255, 255, 0.2);
        }

        .feature-angle {
          font-weight: 600;
          margin-bottom: 0.75rem;
          font-size: 0.9375rem;
        }

        .feature-tags {
          display: flex;
          flex-wrap: wrap;
          gap: 0.5rem;
        }

        .feature-tag {
          background: rgba(255, 255, 255, 0.2);
          padding: 0.375rem 0.75rem;
          border-radius: 16px;
          font-size: 0.875rem;
          font-weight: 500;
          text-transform: capitalize;
        }

        @media (max-width: 768px) {
          .spatial-grid {
            grid-template-columns: 1fr;
          }
        }
        
        /* Product Links */
        .product-links {
          display: flex;
          gap: 0.5rem;
          margin-top: 0.75rem;
          flex-wrap: wrap;
        }

        .product-link {
          padding: 0.375rem 0.75rem;
          border-radius: 6px;
          font-size: 0.8125rem;
          font-weight: 600;
          text-decoration: none;
          transition: all 0.2s;
          display: inline-flex;
          align-items: center;
          gap: 0.25rem;
        }

        .product-link.home-depot {
          background: #f96302;
          color: white;
        }

        .product-link.home-depot:hover {
          background: #d65502;
          transform: translateY(-2px);
          box-shadow: 0 4px 8px rgba(249, 99, 2, 0.3);
        }

        .product-link.lowes {
          background: #004990;
          color: white;
        }

        .product-link.lowes:hover {
          background: #003670;
          transform: translateY(-2px);
          box-shadow: 0 4px 8px rgba(0, 73, 144, 0.3);
        }

        .product-link.amazon {
          background: #ff9900;
          color: #232f3e;
        }

        .product-link.amazon:hover {
          background: #f08804;
          transform: translateY(-2px);
          box-shadow: 0 4px 8px rgba(255, 153, 0, 0.3);
        }

        /* Gallery Loading States */
        .gallery-loading {
          text-align: center;
          padding: 3rem 2rem;
        }

        .loading-spinner {
          width: 60px;
          height: 60px;
          border: 5px solid rgba(255, 255, 255, 0.3);
          border-top-color: white;
          border-radius: 50%;
          animation: spin 1s linear infinite;
          margin: 0 auto 1.5rem;
        }

        @keyframes spin {
          to { transform: rotate(360deg); }
        }

        .loading-progress {
          width: 100%;
          max-width: 400px;
          height: 8px;
          background: rgba(255, 255, 255, 0.2);
          border-radius: 4px;
          margin: 1rem auto;
          overflow: hidden;
        }

        .progress-bar {
          height: 100%;
          background: linear-gradient(90deg, #22c55e, #10b981);
          transition: width 0.3s ease;
        }

        .loading-count {
          font-size: 0.9375rem;
          opacity: 0.9;
          margin-top: 0.5rem;
        }

        .gallery-empty {
          text-align: center;
          opacity: 0.7;
          padding: 2rem;
          font-style: italic;
        }

        /* Download Button */
        .download-btn {
          background: linear-gradient(135deg, #F85A2E 0%, #E04418 100%);
          color: white;
          border: none;
          padding: 0.5rem 1rem;
          border-radius: 6px;
          cursor: pointer;
          font-size: 0.875rem;
          font-weight: 500;
          margin-top: 0.75rem;
          transition: all 0.3s ease;
          display: inline-flex;
          align-items: center;
          gap: 0.5rem;
        }

        .download-btn:hover {
          transform: translateY(-2px);
          box-shadow: 0 4px 12px rgba(102, 126, 234, 0.4);
        }

        /* Progress Images Section */
        .progress-visualization-section {
          background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
          padding: 2rem;
          border-radius: 12px;
          margin: 2rem 0;
        }

       .progress-title {
          font-size: 1.75rem;
          margin-bottom: 0.5rem;
          color: #2d3748;
        }

        .progress-subtitle {
          color: #4a5568;
          margin-bottom: 1.5rem;
        }

        .progress-images-grid {
          display: grid;
          grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
          gap: 1.5rem;
        }

        .progress-image-card {
          background: white;
          border-radius: 12px;
          overflow: hidden;
          box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
          padding: 1rem;
          text-align: center;
        }

        .progress-stage-label {
          font-weight: 700;
          font-size: 1.125rem;
          color: #2d3748;
          margin-bottom: 1rem;
        }

        .progress-image {
          width: 100%;
          height: auto;
          border-radius: 8px;
          margin-bottom: 0.75rem;
        }

        }

        .feature-tags {
          display: flex;
          flex-wrap: wrap;
          gap: 0.5rem;
        }

        .feature-tag {
          background: rgba(255, 255, 255, 0.2);
          padding: 0.375rem 0.75rem;
          border-radius: 16px;
          font-size: 0.875rem;
          font-weight: 500;
          text-transform: capitalize;
        }

        @media (max-width: 768px) {
          .spatial-grid {
            grid-template-columns: 1fr;
          }
        }
        
        /* Product Links */
        .product-links {
          display: flex;
          gap: 0.5rem;
          margin-top: 0.75rem;
          flex-wrap: wrap;
        }

        .product-link {
          padding: 0.375rem 0.75rem;
          border-radius: 6px;
          font-size: 0.8125rem;
          font-weight: 600;
          text-decoration: none;
          transition: all 0.2s;
          display: inline-flex;
          align-items: center;
          gap: 0.25rem;
        }

        .product-link.home-depot {
          background: #f96302;
          color: white;
        }

        .product-link.home-depot:hover {
          background: #d65502;
          transform: translateY(-2px);
          box-shadow: 0 4px 8px rgba(249, 99, 2, 0.3);
        }

        .product-link.lowes {
          background: #004990;
          color: white;
        }

        .product-link.lowes:hover {
          background: #003670;
          transform: translateY(-2px);
          box-shadow: 0 4px 8px rgba(0, 73, 144, 0.3);
        }

        .product-link.amazon {
          background: #ff9900;
          color: #232f3e;
        }

        .product-link.amazon:hover {
          background: #f08804;
          transform: translateY(-2px);
          box-shadow: 0 4px 8px rgba(255, 153, 0, 0.3);
        }

        /* Gallery Loading States */
        .gallery-loading {
          text-align: center;
          padding: 3rem 2rem;
        }

        .loading-spinner {
          width: 60px;
          height: 60px;
          border: 5px solid rgba(255, 255, 255, 0.3);
          border-top-color: white;
          border-radius: 50%;
          animation: spin 1s linear infinite;
          margin: 0 auto 1.5rem;
        }

        @keyframes spin {
          to { transform: rotate(360deg); }
        }

        .loading-progress {
          width: 100%;
          max-width: 400px;
          height: 8px;
          background: rgba(255, 255, 255, 0.2);
          border-radius: 4px;
          margin: 1rem auto;
          overflow: hidden;
        }

        .progress-bar {
          height: 100%;
          background: linear-gradient(90deg, #22c55e, #10b981);
          transition: width 0.3s ease;
        }

        .loading-count {
          font-size: 0.9375rem;
          opacity: 0.9;
          margin-top: 0.5rem;
        }

        .gallery-empty {
          text-align: center;
          opacity: 0.7;
          padding: 2rem;
          font-style: italic;
        }

        /* Download Button */
        .download-btn {
          background: linear-gradient(135deg, #F85A2E 0%, #E04418 100%);
          color: white;
          border: none;
          padding: 0.5rem 1rem;
          border-radius: 6px;
          cursor: pointer;
          font-size: 0.875rem;
          font-weight: 500;
          margin-top: 0.75rem;
          transition: all 0.3s ease;
          display: inline-flex;
          align-items: center;
          gap: 0.5rem;
        }

        .download-btn:hover {
          transform: translateY(-2px);
          box-shadow: 0 4px 12px rgba(248, 90, 46, 0.4);
        }

        /* Progress Images Section */
        .progress-visualization-section {
          background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
          padding: 2rem;
          border-radius: 12px;
          margin: 2rem 0;
        }

       .progress-title {
          font-size: 1.75rem;
          margin-bottom: 0.5rem;
          color: #2d3748;
        }

        .progress-subtitle {
          color: #4a5568;
          margin-bottom: 1.5rem;
        }

        .progress-images-grid {
          display: grid;
          grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
          gap: 1.5rem;
        }

        .progress-image-card {
          background: white;
          border-radius: 12px;
          overflow: hidden;
          box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
          padding: 1rem;
          text-align: center;
        }

        .progress-stage-label {
          font-weight: 700;
          font-size: 1.125rem;
          color: #2d3748;
          margin-bottom: 1rem;
        }

        .progress-image {
          width: 100%;
          height: auto;
          border-radius: 8px;
          margin-bottom: 0.75rem;
        }

        .progress-percentage {
          font-size: 0.875rem;
          color: #F85A2E;
          font-weight: 600;
          margin-bottom: 0.75rem;
          gap: 1rem;
        }
      
      `}</style>
    </div>
  );
};

export default DIYGuideDisplay;
