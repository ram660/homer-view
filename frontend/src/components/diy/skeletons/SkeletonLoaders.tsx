/**
 * Skeleton Loader Components
 * Content-aware placeholders that match final layout with shimmer animations
 */

import React from 'react';

// Materials Section Skeleton
export const MaterialsSkeleton: React.FC = () => (
  <div className="skeleton-section">
    <div className="skeleton-header shimmer" />
    <div className="skeleton-grid">
      {[1, 2, 3, 4, 5, 6].map(i => (
        <div key={i} className="skeleton-material-card">
          <div className="skeleton-icon shimmer" />
          <div className="skeleton-text shimmer" />
          <div className="skeleton-text short shimmer" />
        </div>
      ))}
    </div>
    <style>{skeletonStyles}</style>
  </div>
);

// Tools Section Skeleton
export const ToolsSkeleton: React.FC = () => (
  <div className="skeleton-section">
    <div className="skeleton-header shimmer" />
    <div className="skeleton-list">
      {[1, 2, 3, 4, 5].map(i => (
        <div key={i} className="skeleton-tool-item">
          <div className="skeleton-icon-small shimmer" />
          <div className="skeleton-text shimmer" />
        </div>
      ))}
    </div>
    <style>{skeletonStyles}</style>
  </div>
);

// Single Step Skeleton
export const StepSkeleton: React.FC = () => (
  <div className="skeleton-step">
    <div className="skeleton-step-header shimmer" />
    <div className="skeleton-meta shimmer" />
    <div className="skeleton-image-placeholder shimmer" />
    <div className="skeleton-text-line shimmer" />
    <div className="skeleton-text-line shimmer" />
    <div className="skeleton-text-line short shimmer" />
    <style>{skeletonStyles}</style>
  </div>
);

// Multiple Steps Skeleton
export const StepsSkeleton: React.FC<{ count?: number }> = ({ count = 6 }) => (
  <div className="skeleton-steps">
    {Array.from({ length: count }).map((_, i) => (
      <StepSkeleton key={i} />
    ))}
    <style>{skeletonStyles}</style>
  </div>
);

// Safety Section Skeleton
export const SafetySkeleton: React.FC = () => (
  <div className="skeleton-section">
    <div className="skeleton-header shimmer" />
    <div className="skeleton-list">
      {[1, 2, 3].map(i => (
        <div key={i} className="skeleton-safety-item">
          <div className="skeleton-icon-warning shimmer" />
          <div className="skeleton-text-block">
            <div className="skeleton-text shimmer" />
            <div className="skeleton-text short shimmer" />
          </div>
        </div>
      ))}
    </div>
    <style>{skeletonStyles}</style>
  </div>
);

// Overview Section Skeleton
export const OverviewSkeleton: React.FC = () => (
  <div className="skeleton-section">
    <div className="skeleton-header shimmer" />
    <div className="skeleton-text-line shimmer" />
    <div className="skeleton-text-line shimmer" />
    <div className="skeleton-text-line short shimmer" />
    <div className="skeleton-stats-grid">
      {[1, 2, 3, 4].map(i => (
        <div key={i} className="skeleton-stat-card">
          <div className="skeleton-icon shimmer" />
          <div className="skeleton-text shimmer" />
        </div>
      ))}
    </div>
    <style>{skeletonStyles}</style>
  </div>
);

// Skeleton Styles
const skeletonStyles = `
  /* Shimmer Animation */
  .shimmer {
    background: linear-gradient(
      90deg,
      #f0f0f0 0%,
      #f8f8f8 50%,
      #f0f0f0 100%
    );
    background-size: 200% 100%;
    animation: shimmer 1.5s infinite;
    border-radius: 4px;
  }

  @keyframes shimmer {
    0% { background-position: -200% 0; }
    100% { background-position: 200% 0; }
  }

  /* Section Container */
  .skeleton-section {
    padding: 1.5rem;
    background: white;
    border-radius: 12px;
    margin-bottom: 1.5rem;
    border: 1px solid #e2e8f0;
  }

  /* Headers */
  .skeleton-header {
    height: 32px;
    width: 40%;
    margin-bottom: 16px;
  }

  .skeleton-step-header {
    height: 28px;
    width: 60%;
    margin-bottom: 12px;
  }

  .skeleton-meta {
    height: 16px;
    width: 40%;
    margin-bottom: 16px;
  }

  /* Grid Layouts */
  .skeleton-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(200px, 1fr));
    gap: 16px;
  }

  .skeleton-material-card {
    padding: 16px;
    background: #f7fafc;
    border-radius: 8px;
    border: 1px solid #e2e8f0;
  }

  .skeleton-icon {
    width: 48px;
    height: 48px;
    border-radius: 8px;
    margin-bottom: 12px;
  }

  .skeleton-icon-small {
    width: 32px;
    height: 32px;
    border-radius: 4px;
  }

  .skeleton-icon-warning {
    width: 40px;
    height: 40px;
    border-radius: 50%;
  }

  /* Text Elements */
  .skeleton-text {
    height: 16px;
    width: 80%;
    margin-bottom: 8px;
  }

  .skeleton-text.short {
    width: 60%;
  }

  .skeleton-text-line {
    height: 16px;
    width: 100%;
    margin-bottom: 8px;
  }

  .skeleton-text-line.short {
    width: 70%;
  }

  /* Lists */
  .skeleton-list {
    display: flex;
    flex-direction: column;
    gap: 12px;
  }

  .skeleton-tool-item {
    display: flex;
    align-items: center;
    gap: 12px;
    padding: 12px;
    background: #f7fafc;
    border-radius: 8px;
  }

  .skeleton-safety-item {
    display: flex;
    align-items: flex-start;
    gap: 16px;
    padding: 16px;
    background: #fff5f5;
    border-radius: 8px;
    border: 1px solid #feb2b2;
  }

  .skeleton-text-block {
    flex: 1;
  }

  /* Step Card */
  .skeleton-step {
    padding: 24px;
    background: white;
    border-radius: 12px;
    margin-bottom: 16px;
    border: 1px solid #e2e8f0;
  }

  .skeleton-image-placeholder {
    width: 100%;
    aspect-ratio: 16 / 9;
    border-radius: 8px;
    margin: 16px 0;
  }

  /* Stats Grid */
  .skeleton-stats-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(140px, 1fr));
    gap: 16px;
    margin-top: 16px;
  }

  .skeleton-stat-card {
    padding: 16px;
    background: rgba(255, 255, 255, 0.15);
    border-radius: 8px;
    display: flex;
    align-items: center;
    gap: 12px;
  }

  /* Responsive */
  @media (max-width: 768px) {
    .skeleton-grid {
      grid-template-columns: 1fr;
    }
    
    .skeleton-header {
      width: 60%;
    }
  }
`;

