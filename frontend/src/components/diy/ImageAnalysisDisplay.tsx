/**
 * Image Analysis Display Component
 * Shows spatial analysis with dimensions, measurements, and annotations
 */

import React from 'react';
import type { ProjectDimensions, ImageContext } from '../../hooks/useDIYStreaming';

interface ImageAnalysisDisplayProps {
  dimensions: ProjectDimensions;
  imageContexts: ImageContext[];
  sourceImages?: string[]; // base64 images
}

export const ImageAnalysisDisplay: React.FC<ImageAnalysisDisplayProps> = ({
  dimensions,
  imageContexts,
  sourceImages = []
}) => {
  const getConfidenceColor = (confidence: number) => {
    if (confidence >= 0.8) return '#48bb78'; // green
    if (confidence >= 0.5) return '#ed8936'; // orange
    return '#fc8181'; // red
  };

  const getConfidenceLabel = (confidence: number) => {
    if (confidence >= 0.8) return 'High';
    if (confidence >= 0.5) return 'Medium';
    return 'Low';
  };

  return (
    <div className="image-analysis-display">
      <h3 className="analysis-title">📐 Spatial Analysis & Measurements</h3>

      {/* Confidence Badge */}
      <div 
        className="confidence-badge"
        style={{ 
          backgroundColor: getConfidenceColor(dimensions.measurements_confidence),
          color: 'white'
        }}
      >
        <span className="confidence-label">
          {getConfidenceLabel(dimensions.measurements_confidence)} Confidence
        </span>
        <span className="confidence-value">
          {Math.round(dimensions.measurements_confidence * 100)}%
        </span>
      </div>

      {/* Dimensions Grid */}
      <div className="dimensions-grid">
        <div className="dimension-card primary">
          <div className="dimension-icon">📏</div>
          <div className="dimension-content">
            <div className="dimension-label">Room Size</div>
            <div className="dimension-value">
              {dimensions.room_length_m?.toFixed(2) || '?'}m × {dimensions.room_width_m?.toFixed(2) || '?'}m
            </div>
          </div>
        </div>

        <div className="dimension-card">
          <div className="dimension-icon">📐</div>
          <div className="dimension-content">
            <div className="dimension-label">Total Area</div>
            <div className="dimension-value">
              {dimensions.total_area_sqm?.toFixed(2) || '?'} m²
            </div>
            <div className="dimension-sub">
              ({((dimensions.total_area_sqm || 0) * 10.764).toFixed(1)} ft²)
            </div>
          </div>
        </div>

        <div className="dimension-card">
          <div className="dimension-icon">⬆️</div>
          <div className="dimension-content">
            <div className="dimension-label">Ceiling Height</div>
            <div className="dimension-value">
              {dimensions.ceiling_height_m?.toFixed(2) || '?'} m
            </div>
            <div className="dimension-sub">
              ({((dimensions.ceiling_height_m || 0) * 3.281).toFixed(1)} ft)
            </div>
          </div>
        </div>

        {dimensions.wall_areas_sqm && Object.keys(dimensions.wall_areas_sqm).length > 0 && (
          <div className="dimension-card wide">
            <div className="dimension-icon">🧱</div>
            <div className="dimension-content">
              <div className="dimension-label">Wall Areas</div>
              <div className="wall-areas">
                {Object.entries(dimensions.wall_areas_sqm).map(([wall, area]) => (
                  <div key={wall} className="wall-area-item">
                    <span className="wall-name">{wall.replace('_', ' ')}</span>
                    <span className="wall-value">{area.toFixed(2)} m²</span>
                  </div>
                ))}
              </div>
            </div>
          </div>
        )}
      </div>

      {/* Measurement Method & Reference Objects */}
      <div className="measurement-info">
        <div className="info-section">
          <h4>🔍 Measurement Method</h4>
          <p className="method-description">
            {dimensions.measurement_method || 'Visual estimation'}
          </p>
        </div>

        {dimensions.reference_objects && dimensions.reference_objects.length > 0 && (
          <div className="info-section">
            <h4>📌 Reference Objects Used</h4>
            <div className="reference-chips">
              {dimensions.reference_objects.map((obj, idx) => (
                <span key={idx} className="reference-chip">
                  {obj.replace('_', ' ')}
                </span>
              ))}
            </div>
          </div>
        )}
      </div>

      {/* Image Contexts */}
      {imageContexts.length > 0 && (
        <div className="image-contexts">
          <h4>📸 Image Analysis Details</h4>
          <div className="contexts-grid">
            {imageContexts.map((context, idx) => (
              <div key={idx} className="context-card">
                {sourceImages[idx] && (
                  <div className="context-image">
                    <img src={sourceImages[idx]} alt={`View ${idx + 1}`} />
                    <div className="image-overlay">
                      <span className="image-number">#{idx + 1}</span>
                    </div>
                  </div>
                )}
                <div className="context-details">
                  <div className="context-angle">
                    📷 {context.angle_description}
                  </div>
                  <div className="context-quality">
                    Quality: {Math.round(context.quality_score * 100)}%
                  </div>
                  {context.detected_features.length > 0 && (
                    <div className="context-features">
                      <strong>Detected:</strong>
                      <div className="feature-tags">
                        {context.detected_features.slice(0, 3).map((feature, fidx) => (
                          <span key={fidx} className="feature-tag">{feature}</span>
                        ))}
                      </div>
                    </div>
                  )}
                  {context.spatial_reference && (
                    <div className="context-spatial">
                      <strong>Spatial:</strong> {context.spatial_reference}
                    </div>
                  )}
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Notes */}
      {dimensions.notes && (
        <div className="analysis-notes">
          <div className="notes-icon">💡</div>
          <div className="notes-content">
            <strong>Analysis Notes:</strong>
            <p>{dimensions.notes}</p>
          </div>
        </div>
      )}

      <style>{`
        .image-analysis-display {
          background: white;
          border-radius: 12px;
          padding: 1.5rem;
          box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
        }

        .analysis-title {
          font-size: 1.5rem;
          color: #2d3748;
          margin-bottom: 1rem;
        }

        .confidence-badge {
          display: inline-flex;
          align-items: center;
          gap: 0.75rem;
          padding: 0.5rem 1rem;
          border-radius: 20px;
          font-weight: 600;
          margin-bottom: 1.5rem;
        }

        .confidence-value {
          font-size: 1.125rem;
        }

        .dimensions-grid {
          display: grid;
          grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
          gap: 1rem;
          margin-bottom: 1.5rem;
        }

        .dimension-card {
          background: #f7fafc;
          border-radius: 8px;
          padding: 1rem;
          display: flex;
          align-items: center;
          gap: 0.75rem;
          border: 2px solid #e2e8f0;
          transition: all 0.2s;
        }

        .dimension-card:hover {
          border-color: #4299e1;
          background: #ebf8ff;
        }

        .dimension-card.primary {
          background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
          color: white;
          border: none;
        }

        .dimension-card.wide {
          grid-column: 1 / -1;
        }

        .dimension-icon {
          font-size: 2rem;
        }

        .dimension-content {
          flex: 1;
        }

        .dimension-label {
          font-size: 0.875rem;
          opacity: 0.8;
          margin-bottom: 0.25rem;
        }

        .dimension-value {
          font-size: 1.5rem;
          font-weight: 700;
        }

        .dimension-sub {
          font-size: 0.875rem;
          opacity: 0.7;
          margin-top: 0.25rem;
        }

        .wall-areas {
          display: grid;
          grid-template-columns: repeat(2, 1fr);
          gap: 0.5rem;
          margin-top: 0.5rem;
        }

        .wall-area-item {
          display: flex;
          justify-content: space-between;
          padding: 0.25rem 0.5rem;
          background: white;
          border-radius: 4px;
          font-size: 0.875rem;
        }

        .wall-name {
          text-transform: capitalize;
        }

        .wall-value {
          font-weight: 600;
        }

        .measurement-info {
          display: grid;
          grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
          gap: 1rem;
          margin-bottom: 1.5rem;
        }

        .info-section h4 {
          color: #2d3748;
          margin-bottom: 0.5rem;
          font-size: 1rem;
        }

        .method-description {
          color: #4a5568;
          font-size: 0.9375rem;
        }

        .reference-chips {
          display: flex;
          flex-wrap: wrap;
          gap: 0.5rem;
        }

        .reference-chip {
          padding: 0.375rem 0.75rem;
          background: #e6fffa;
          color: #234e52;
          border-radius: 12px;
          font-size: 0.875rem;
          font-weight: 500;
          text-transform: capitalize;
        }

        .image-contexts h4 {
          color: #2d3748;
          margin-bottom: 1rem;
        }

        .contexts-grid {
          display: grid;
          grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
          gap: 1rem;
        }

        .context-card {
          border: 1px solid #e2e8f0;
          border-radius: 8px;
          overflow: hidden;
          background: white;
        }

        .context-image {
          position: relative;
          width: 100%;
          height: 150px;
          overflow: hidden;
          background: #f7fafc;
        }

        .context-image img {
          width: 100%;
          height: 100%;
          object-fit: cover;
        }

        .image-overlay {
          position: absolute;
          top: 0.5rem;
          right: 0.5rem;
          background: rgba(0, 0, 0, 0.7);
          color: white;
          padding: 0.25rem 0.5rem;
          border-radius: 4px;
          font-size: 0.75rem;
          font-weight: 600;
        }

        .context-details {
          padding: 0.75rem;
        }

        .context-angle {
          font-weight: 600;
          color: #2d3748;
          margin-bottom: 0.25rem;
        }

        .context-quality {
          font-size: 0.875rem;
          color: #718096;
          margin-bottom: 0.5rem;
        }

        .context-features,
        .context-spatial {
          font-size: 0.875rem;
          margin-top: 0.5rem;
          color: #4a5568;
        }

        .feature-tags {
          display: flex;
          flex-wrap: wrap;
          gap: 0.25rem;
          margin-top: 0.25rem;
        }

        .feature-tag {
          padding: 0.125rem 0.5rem;
          background: #edf2f7;
          border-radius: 8px;
          font-size: 0.75rem;
        }

        .analysis-notes {
          background: #fffaf0;
          border-left: 4px solid #ed8936;
          padding: 1rem;
          border-radius: 8px;
          display: flex;
          gap: 0.75rem;
        }

        .notes-icon {
          font-size: 1.5rem;
        }

        .notes-content {
          flex: 1;
        }

        .notes-content strong {
          color: #744210;
        }

        .notes-content p {
          color: #7c2d12;
          margin-top: 0.25rem;
        }
      `}</style>
    </div>
  );
};
