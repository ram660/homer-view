/**
 * Enhanced Analysis Card Component
 * Displays all enhanced image analysis data (50+ data points)
 * Including damage assessment, safety hazards, materials, costs, skills
 */

import React, { useState } from 'react';

interface EnhancedAnalysisCardProps {
  enhancedAnalysis: any; // The enhanced_analysis object from backend
}

export const EnhancedAnalysisCard: React.FC<EnhancedAnalysisCardProps> = ({ enhancedAnalysis }) => {
  const [expandedSection, setExpandedSection] = useState<string | null>('scene');

  if (!enhancedAnalysis) return null;

  const toggleSection = (section: string) => {
    setExpandedSection(expandedSection === section ? null : section);
  };

  const getSeverityColor = (severity: number) => {
    if (severity >= 8) return '#fc8181'; // High
    if (severity >= 5) return '#ed8936'; // Medium
    return '#f6e05e'; // Low
  };

  const getRiskColor = (risk: string) => {
    const riskLower = risk?.toLowerCase() || '';
    if (riskLower.includes('high') || riskLower.includes('critical')) return '#fc8181';
    if (riskLower.includes('medium') || riskLower.includes('moderate')) return '#ed8936';
    return '#48bb78';
  };

  return (
    <div className="enhanced-analysis-card">
      <h2 className="analysis-card-title">🔬 Enhanced Image Analysis</h2>
      <p className="analysis-card-subtitle">
        AI-powered deep analysis with {enhancedAnalysis.overall_confidence_score ? Math.round(enhancedAnalysis.overall_confidence_score * 100) + '%' : 'high'} confidence
      </p>

      {/* Scene Classification */}
      {enhancedAnalysis.scene && (
        <div className="analysis-section">
          <button 
            className={`section-header ${expandedSection === 'scene' ? 'expanded' : ''}`}
            onClick={() => toggleSection('scene')}
          >
            <span className="section-icon">🏠</span>
            <span className="section-title">Scene Classification</span>
            <span className="section-badge">{enhancedAnalysis.scene.current_condition || 'Analyzed'}</span>
            <span className="expand-icon">{expandedSection === 'scene' ? '−' : '+'}</span>
          </button>
          {expandedSection === 'scene' && (
            <div className="section-content">
              <div className="analysis-grid">
                <div className="analysis-item">
                  <span className="item-label">Room Type:</span>
                  <span className="item-value">{enhancedAnalysis.scene.room_type}</span>
                </div>
                {enhancedAnalysis.scene.room_subtype && (
                  <div className="analysis-item">
                    <span className="item-label">Sub-type:</span>
                    <span className="item-value">{enhancedAnalysis.scene.room_subtype}</span>
                  </div>
                )}
                {enhancedAnalysis.scene.era_style && (
                  <div className="analysis-item">
                    <span className="item-label">Style/Era:</span>
                    <span className="item-value">{enhancedAnalysis.scene.era_style}</span>
                  </div>
                )}
                <div className="analysis-item">
                  <span className="item-label">Condition Score:</span>
                  <span className="item-value">{enhancedAnalysis.scene.condition_score}/10</span>
                </div>
                {enhancedAnalysis.scene.photo_quality && (
                  <div className="analysis-item">
                    <span className="item-label">Photo Quality:</span>
                    <span className="item-value">{Math.round(enhancedAnalysis.scene.photo_quality * 100)}%</span>
                  </div>
                )}
              </div>
            </div>
          )}
        </div>
      )}

      {/* Damage Assessment */}
      {enhancedAnalysis.damage && enhancedAnalysis.damage.damages && enhancedAnalysis.damage.damages.length > 0 && (
        <div className="analysis-section">
          <button 
            className={`section-header ${expandedSection === 'damage' ? 'expanded' : ''}`}
            onClick={() => toggleSection('damage')}
          >
            <span className="section-icon">⚠️</span>
            <span className="section-title">Damage Assessment</span>
            <span className="section-badge">{enhancedAnalysis.damage.damages.length} issues</span>
            <span className="expand-icon">{expandedSection === 'damage' ? '−' : '+'}</span>
          </button>
          {expandedSection === 'damage' && (
            <div className="section-content">
              {enhancedAnalysis.damage.damages.map((damage: any, idx: number) => (
                <div key={idx} className="damage-card">
                  <div className="damage-header">
                    <span className="damage-id">{damage.damage_id}</span>
                    <span 
                      className="damage-severity"
                      style={{ backgroundColor: getSeverityColor(damage.severity_score) }}
                    >
                      Severity: {damage.severity_score}/10
                    </span>
                  </div>
                  <div className="damage-type">{damage.damage_type}</div>
                  <div className="damage-description">{damage.description}</div>
                  {damage.location && (
                    <div className="damage-location">
                      📍 {damage.location.location_description}
                      {damage.location.estimated_area_sqm && (
                        <span> ({damage.location.estimated_area_sqm} m²)</span>
                      )}
                    </div>
                  )}
                  <div className="damage-urgency">
                    ⏱️ {damage.urgency} | 🔧 {damage.repair_complexity}
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      )}

      {/* Safety Hazards */}
      {enhancedAnalysis.safety && (
        <div className="analysis-section">
          <button 
            className={`section-header ${expandedSection === 'safety' ? 'expanded' : ''}`}
            onClick={() => toggleSection('safety')}
          >
            <span className="section-icon">🦺</span>
            <span className="section-title">Safety Hazards</span>
            <span 
              className="section-badge"
              style={{ backgroundColor: getRiskColor(enhancedAnalysis.safety.overall_risk_level) }}
            >
              {enhancedAnalysis.safety.overall_risk_level || 'LOW'}
            </span>
            <span className="expand-icon">{expandedSection === 'safety' ? '−' : '+'}</span>
          </button>
          {expandedSection === 'safety' && (
            <div className="section-content">
              {enhancedAnalysis.safety.critical_hazards && enhancedAnalysis.safety.critical_hazards.length > 0 && (

                <div className="hazards-group">
                  <h4 className="hazards-title">⛔ Critical Hazards</h4>
                  {enhancedAnalysis.safety.critical_hazards.map((hazard: any, idx: number) => (
                    <div key={idx} className="hazard-card critical">
                      <div className="hazard-header">
                        <span className="hazard-id">{hazard.hazard_id}</span>
                        <span className="hazard-type">{hazard.hazard_type}</span>
                      </div>
                      <div className="hazard-description">{hazard.description}</div>
                      <div className="hazard-action">🚨 {hazard.immediate_action}</div>
                      {hazard.requires_professional && (
                        <div className="hazard-pro">👷 Professional Required</div>
                      )}
                    </div>
                  ))}
                </div>
              )}
              
              {enhancedAnalysis.safety.required_ppe && enhancedAnalysis.safety.required_ppe.length > 0 && (
                <div className="ppe-section">
                  <h4 className="ppe-title">Required PPE:</h4>
                  <div className="ppe-chips">
                    {enhancedAnalysis.safety.required_ppe.map((ppe: string, idx: number) => (
                      <span key={idx} className="ppe-chip">{ppe}</span>
                    ))}
                  </div>
                </div>
              )}
            </div>
          )}
        </div>
      )}

      {/* Materials Analysis */}
      {enhancedAnalysis.materials && enhancedAnalysis.materials.surfaces && enhancedAnalysis.materials.surfaces.length > 0 && (
        <div className="analysis-section">
          <button 
            className={`section-header ${expandedSection === 'materials' ? 'expanded' : ''}`}
            onClick={() => toggleSection('materials')}
          >
            <span className="section-icon">🧱</span>
            <span className="section-title">Materials Identified</span>
            <span className="section-badge">{enhancedAnalysis.materials.surfaces.length} types</span>
            <span className="expand-icon">{expandedSection === 'materials' ? '−' : '+'}</span>
          </button>
          {expandedSection === 'materials' && (
            <div className="section-content">
              <div className="materials-grid">
                {enhancedAnalysis.materials.surfaces.map((surface: any, idx: number) => (
                  <div key={idx} className="material-item">
                    <div className="material-category">{surface.surface_type}</div>
                    <div className="material-details">
                      <div>{surface.primary_material} ({surface.finish})</div>
                      {surface.age_estimate && <div className="material-age">~{surface.age_estimate} years old</div>}
                      {surface.condition && <div className="material-condition">Condition: {surface.condition}</div>}
                      {surface.color_hex && (
                        <div className="material-color">
                          <span 
                            className="color-swatch" 
                            style={{ backgroundColor: surface.color_hex }}
                          />
                          {surface.color_name || surface.color_hex}
                        </div>
                      )}
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      )}

      {/* Project Dimensions */}
      {(enhancedAnalysis.scene?.dimensions || enhancedAnalysis.dimensions) && (
        <div className="analysis-section">
          <button 
            className={`section-header ${expandedSection === 'dimensions' ? 'expanded' : ''}`}
            onClick={() => toggleSection('dimensions')}
          >
            <span className="section-icon">📐</span>
            <span className="section-title">Project Dimensions</span>
            <span className="section-badge">Measured</span>
            <span className="expand-icon">{expandedSection === 'dimensions' ? '−' : '+'}</span>
          </button>
          {expandedSection === 'dimensions' && (
            <div className="section-content">
              {(() => {
                const dims = enhancedAnalysis.dimensions || enhancedAnalysis.scene?.dimensions || {};
                return (
                  <div className="dimensions-display">
                    {dims.room_length_m && dims.room_width_m && (
                      <div className="dimension-row">
                        <span className="dim-icon">📏</span>
                        <span className="dim-label">Room Size:</span>
                        <span className="dim-value">{dims.room_length_m.toFixed(2)}m × {dims.room_width_m.toFixed(2)}m</span>
                      </div>
                    )}
                    {dims.total_area_sqm && (
                      <div className="dimension-row">
                        <span className="dim-icon">⬜</span>
                        <span className="dim-label">Total Area:</span>
                        <span className="dim-value">{dims.total_area_sqm.toFixed(2)} m² ({(dims.total_area_sqm * 10.764).toFixed(1)} ft²)</span>
                      </div>
                    )}
                    {dims.ceiling_height_m && (
                      <div className="dimension-row">
                        <span className="dim-icon">⬆️</span>
                        <span className="dim-label">Ceiling Height:</span>
                        <span className="dim-value">{dims.ceiling_height_m.toFixed(2)} m ({(dims.ceiling_height_m * 3.281).toFixed(1)} ft)</span>
                      </div>
                    )}
                    {dims.reference_objects && dims.reference_objects.length > 0 && (
                      <div className="dimension-row">
                        <span className="dim-icon">🔍</span>
                        <span className="dim-label">Reference Objects:</span>
                        <div className="reference-objects">
                          {dims.reference_objects.map((obj: string, idx: number) => (
                            <span key={idx} className="reference-chip">{obj}</span>
                          ))}
                        </div>
                      </div>
                    )}
                    {dims.measurement_method && (
                      <div className="dimension-row">
                        <span className="dim-icon">📊</span>
                        <span className="dim-label">Method:</span>
                        <span className="dim-value">{dims.measurement_method}</span>
                      </div>
                    )}
                    {dims.measurements_confidence && (
                      <div className="dimension-row">
                        <span className="dim-icon">✓</span>
                        <span className="dim-label">Confidence:</span>
                        <span className="dim-value">{Math.round(dims.measurements_confidence * 100)}%</span>
                      </div>
                    )}
                  </div>
                );
              })()}
            </div>
          )}
        </div>
      )}

      {/* Colors Detected */}
      {enhancedAnalysis.materials && enhancedAnalysis.materials.colors_detected && enhancedAnalysis.materials.colors_detected.length > 0 && (
        <div className="analysis-section">
          <button 
            className={`section-header ${expandedSection === 'colors' ? 'expanded' : ''}`}
            onClick={() => toggleSection('colors')}
          >
            <span className="section-icon">🎨</span>
            <span className="section-title">Colors Detected</span>
            <span className="section-badge">{enhancedAnalysis.materials.colors_detected.length} colors</span>
            <span className="expand-icon">{expandedSection === 'colors' ? '−' : '+'}</span>
          </button>
          {expandedSection === 'colors' && (
            <div className="section-content">
              <div className="colors-palette">
                {enhancedAnalysis.materials.colors_detected.map((color: any, idx: number) => (
                  <div key={idx} className="color-card">
                    <div 
                      className="color-preview" 
                      style={{ backgroundColor: color.hex || color.color_hex || '#cccccc' }}
                    />
                    <div className="color-info">
                      <div className="color-name">{color.name || color.color_name || 'Unknown'}</div>
                      <div className="color-hex">{color.hex || color.color_hex}</div>
                      {color.surface_type && (
                        <div className="color-location">Used on: {color.surface_type}</div>
                      )}
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      )}

      {/* Cost Pre-Estimation */}
      {enhancedAnalysis.cost && (
        <div className="analysis-section">
          <button 
            className={`section-header ${expandedSection === 'cost' ? 'expanded' : ''}`}
            onClick={() => toggleSection('cost')}
          >
            <span className="section-icon">💰</span>
            <span className="section-title">Cost Pre-Estimation</span>
            <span className="section-badge">
              ${typeof enhancedAnalysis.cost.diy_total?.typical === 'number' ? enhancedAnalysis.cost.diy_total.typical : 'N/A'}
            </span>
            <span className="expand-icon">{expandedSection === 'cost' ? '−' : '+'}</span>
          </button>
          {expandedSection === 'cost' && (
            <div className="section-content">
              <div className="cost-comparison">
                <div className="cost-column">
                  <h4>DIY Estimate</h4>
                  {enhancedAnalysis.cost.diy_total && (
                    <div className="cost-range">
                      <div>Min: ${enhancedAnalysis.cost.diy_total.min}</div>
                      <div className="cost-typical">Typical: ${enhancedAnalysis.cost.diy_total.typical}</div>
                      <div>Max: ${enhancedAnalysis.cost.diy_total.max}</div>
                    </div>
                  )}
                </div>
                <div className="cost-column">
                  <h4>Professional</h4>
                  {enhancedAnalysis.cost.professional_total && (
                    <div className="cost-value">${enhancedAnalysis.cost.professional_total}</div>
                  )}
                </div>
              </div>
              {enhancedAnalysis.cost.savings_potential && (
                <div className="cost-savings">
                  💵 Potential Savings: ${enhancedAnalysis.cost.savings_potential}
                </div>
              )}
            </div>
          )}
        </div>
      )}

      {/* Skill Level Assessment */}
      {enhancedAnalysis.skill && (
        <div className="analysis-section">
          <button 
            className={`section-header ${expandedSection === 'skill' ? 'expanded' : ''}`}
            onClick={() => toggleSection('skill')}
          >
            <span className="section-icon">🎯</span>
            <span className="section-title">Skill Assessment</span>
            <span className="section-badge">{enhancedAnalysis.skill.overall_skill_required}/10</span>
            <span className="expand-icon">{expandedSection === 'skill' ? '−' : '+'}</span>
          </button>
          {expandedSection === 'skill' && (
            <div className="section-content">
              <div className="skill-overview">
                <div className="skill-item">
                  <span>DIY Suitable:</span>
                  <span className={enhancedAnalysis.skill.diy_suitable ? 'badge-yes' : 'badge-no'}>
                    {enhancedAnalysis.skill.diy_suitable ? '✓ Yes' : '✗ No'}
                  </span>
                </div>
                {enhancedAnalysis.skill.recommended_experience && (
                  <div className="skill-item">
                    <span>Recommended Experience:</span>
                    <span>{enhancedAnalysis.skill.recommended_experience}</span>
                  </div>
                )}
                {enhancedAnalysis.skill.time_commitment && (
                  <div className="skill-item">
                    <span>Time Commitment:</span>
                    <span>{enhancedAnalysis.skill.time_commitment.total_hours_estimate}h over {enhancedAnalysis.skill.time_commitment.days_span} days</span>
                  </div>
                )}
              </div>
            </div>
          )}
        </div>
      )}

      <style>{`
        .enhanced-analysis-card {
          background: white;
          border-radius: 16px;
          padding: 2rem;
          margin-bottom: 2rem;
          box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
        }

        .analysis-card-title {
          font-size: 1.75rem;
          color: #2d3748;
          margin-bottom: 0.5rem;
        }

        .analysis-card-subtitle {
          color: #718096;
          margin-bottom: 1.5rem;
        }

        .analysis-section {
          margin-bottom: 1rem;
          border: 1px solid #e2e8f0;
          border-radius: 8px;
          overflow: hidden;
        }

        .section-header {
          width: 100%;
          display: flex;
          align-items: center;
          gap: 0.75rem;
          padding: 1rem;
          background: #f7fafc;
          border: none;
          cursor: pointer;
          transition: background 0.2s;
          text-align: left;
        }

        .section-header:hover {
          background: #edf2f7;
        }

        .section-header.expanded {
          background: #4299e1;
          color: white;
        }

        .section-icon {
          font-size: 1.5rem;
        }

        .section-title {
          flex: 1;
          font-weight: 600;
          font-size: 1.125rem;
        }

        .section-badge {
          padding: 0.25rem 0.75rem;
          background: white;
          color: #2d3748;
          border-radius: 12px;
          font-size: 0.875rem;
          font-weight: 600;
        }

        .section-header.expanded .section-badge {
          background: rgba(255, 255, 255, 0.9);
          color: #2d3748;
        }

        .expand-icon {
          font-size: 1.5rem;
          font-weight: 700;
        }

        .section-content {
          padding: 1.5rem;
          background: white;
        }

        .analysis-grid {
          display: grid;
          grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
          gap: 1rem;
        }

        .analysis-item {
          display: flex;
          flex-direction: column;
          gap: 0.25rem;
        }

        .item-label {
          font-size: 0875rem;
          color: #718096;
          font-weight: 500;
        }

        .item-value {
          font-size: 1.125rem;
          color: #2d3748;
          font-weight: 600;
        }

        .damage-card, .hazard-card {
          background: #f7fafc;
          padding: 1rem;
          border-radius: 8px;
margin-bottom: 1rem;
          border-left: 4px solid #ed8936;
        }

        .hazard-card.critical {
          border-left-color: #fc8181;
          background: #fff5f5;
        }

        .damage-header, .hazard-header {
          display: flex;
          justify-content: space-between;
          margin-bottom: 0.5rem;
        }

        .damage-id, .hazard-id {
          font-weight: 700;
          color: #4a5568;
        }

        .damage-severity {
          padding: 0.25rem 0.75rem;
          border-radius: 12px;
          color: white;
          font-size: 0.875rem;
          font-weight: 600;
        }

        .damage-type, .hazard-type {
          font-weight: 600;
          color: #2d3748;
          margin-bottom: 0.5rem;
        }

        .damage-description, .hazard-description {
          color: #4a5568;
          margin-bottom: 0.5rem;
        }

        .damage-location, .damage-urgency, .hazard-action, .hazard-pro {
          font-size: 0.875rem;
          color: #718096;
          margin-top: 0.25rem;
        }

        .hazard-action {
          color: #c53030;
          font-weight: 600;
        }

        .hazard-pro {
          color: #7c2d12;
          font-weight: 600;
        }

        .ppe-section {
          margin-top: 1rem;
          padding-top: 1rem;
          border-top: 1px solid #e2e8f0;
        }

        .ppe-title {
          color: #2d3748;
          margin-bottom: 0.5rem;
        }

        .ppe-chips {
          display: flex;
          flex-wrap: wrap;
          gap: 0.5rem;
        }

        .ppe-chip {
          padding: 0.375rem 0.75rem;
          background: #c6f6d5;
          color: #22543d;
          border-radius: 12px;
          font-size: 0.875rem;
        }

        .materials-grid {
          display: grid;
          gap: 1rem;
        }

        .material-item {
          background: #f7fafc;
          padding: 1rem;
          border-radius: 8px;
        }

        .material-category {
          font-weight: 700;
          color: #319795;
          text-transform: capitalize;
          margin-bottom: 0.5rem;
        }

        .material-details {
          color: #4a5568;
        }

        .material-age, .material-condition {
          font-size: 0.875rem;
          color: #718096;
          margin-top: 0.25rem;
        }

        .cost-comparison {
          display: grid;
          grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
          gap: 1rem;
          margin-bottom: 1rem;
        }

        .cost-column h4 {
          color: #2d3748;
          margin-bottom: 0.75rem;
        }

        .cost-range div {
          padding: 0.25rem 0;
          color: #4a5568;
        }

        .cost-typical {
          font-weight: 700;
          font-size: 1.125rem;
          color: #48bb78 !important;
        }

        .cost-value {
          font-size: 1.5rem;
          font-weight: 700;
          color: #4299e1;
        }

        .cost-savings {
          background: #c6f6d5;
          padding: 1rem;
          border-radius: 8px;
          color: #22543d;
          font-weight: 600;
          text-align: center;
        }

        .skill-overview {
          display: flex;
          flex-direction: column;
          gap: 0.75rem;
        }

        .skill-item {
          display: flex;
          justify-content: space-between;
          align-items: center;
          padding: 0.75rem;
          background: #f7fafc;
          border-radius: 8px;
        }

        .badge-yes {
          background: #c6f6d5;
          color: #22543d;
          padding: 0.25rem 0.75rem;
          border-radius: 12px;
          font-weight: 600;
        }

        .badge-no {
          background: #fed7d7;
          color: #742a2a;
          padding: 0.25rem 0.75rem;
          border-radius: 12px;
          font-weight: 600;
        }

        .hazards-group {
          margin-bottom: 1rem;
        }

        .hazards-title {
          color: #c53030;
          margin-bottom: 0.75rem;
        }

        /* Dimensions Display */
        .dimensions-display {
          display: flex;
          flex-direction: column;
          gap: 1rem;
        }

        .dimension-row {
          display: flex;
          align-items: center;
          gap: 0.75rem;
          padding: 0.75rem;
          background: #f7fafc;
          border-radius: 8px;
        }

        .dim-icon {
          font-size: 1.5rem;
        }

        .dim-label {
          font-weight: 600;
          color: #4a5568;
          min-width: 140px;
        }

        .dim-value {
          color: #2d3748;
          font-weight: 500;
        }

        .reference-objects {
          display: flex;
          flex-wrap: wrap;
          gap: 0.5rem;
        }

        .reference-chip {
          padding: 0.25rem 0.75rem;
          background: #e6fffa;
          color: #234e52;
          border-radius: 12px;
          font-size: 0.875rem;
          text-transform: capitalize;
        }

        /* Colors Palette */
        .colors-palette {
          display: grid;
          grid-template-columns: repeat(auto-fill, minmax(150px, 1fr));
          gap: 1rem;
        }

        .color-card {
          display: flex;
          flex-direction: column;
          border: 1px solid #e2e8f0;
          border-radius: 8px;
          overflow: hidden;
        }

        .color-preview {
          width: 100%;
          height: 80px;
          border: 1px solid #e2e8f0;
        }

        .color-info {
          padding: 0.75rem;
          background: white;
        }

        .color-name {
          font-weight: 600;
          color: #2d3748;
          margin-bottom: 0.25rem;
        }

        .color-hex {
          font-size: 0.875rem;
          color: #718096;
          font-family: monospace;
          margin-bottom: 0.25rem;
        }

        .color-location {
          font-size: 0.75rem;
          color: #a0aec0;
          font-style: italic;
        }

        /* Material Color Swatch */
        .material-color {
          display: flex;
          align-items: center;
          gap: 0.5rem;
          margin-top: 0.5rem;
          font-size: 0.875rem;
          color: #4a5568;
        }

        .color-swatch {
          width: 24px;
          height: 24px;
          border-radius: 4px;
          border: 1px solid #cbd5e0;
          display: inline-block;
        }
      `}</style>
    </div>
  );
};

