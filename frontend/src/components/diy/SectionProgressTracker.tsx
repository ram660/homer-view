/**
 * Section Progress Tracker Component
 * Displays granular progress for each section during DIY guide generation
 */

import React from 'react';

export interface SectionStatus {
  section: string;
  label: string;
  icon: string;
  status: 'pending' | 'in_progress' | 'complete';
  progress?: { current: number; total: number };
}

interface SectionProgressTrackerProps {
  sections: SectionStatus[];
  currentPhase?: string;
}

export const SectionProgressTracker: React.FC<SectionProgressTrackerProps> = ({ 
  sections,
  currentPhase 
}) => {
  return (
    <div className="section-progress-tracker">
      <h3 className="tracker-title">📊 Generation Progress</h3>
      {currentPhase && (
        <p className="tracker-subtitle">Current: {currentPhase}</p>
      )}
      
      <div className="progress-list">
        {sections.map(section => (
          <div 
            key={section.section} 
            className={`progress-item status-${section.status}`}
          >
            <span className="progress-icon">{section.icon}</span>
            <span className="progress-label">{section.label}</span>
            
            {section.progress && (
              <span className="progress-count">
                ({section.progress.current}/{section.progress.total})
              </span>
            )}
            
            <span className="progress-status">
              {section.status === 'complete' && (
                <span className="status-badge complete">✓</span>
              )}
              {section.status === 'in_progress' && (
                <span className="status-badge in-progress">⏳</span>
              )}
              {section.status === 'pending' && (
                <span className="status-badge pending">⏸️</span>
              )}
            </span>
          </div>
        ))}
      </div>

      <style>{`
        .section-progress-tracker {
          background: white;
          border-radius: 12px;
          padding: 1.5rem;
          margin-bottom: 1.5rem;
          border: 1px solid #e2e8f0;
          box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
        }

        .tracker-title {
          font-size: 1.25rem;
          font-weight: 600;
          color: #2d3748;
          margin: 0 0 0.5rem 0;
        }

        .tracker-subtitle {
          font-size: 0.875rem;
          color: #718096;
          margin: 0 0 1rem 0;
        }

        .progress-list {
          display: flex;
          flex-direction: column;
          gap: 0.75rem;
        }

        .progress-item {
          display: flex;
          align-items: center;
          gap: 0.75rem;
          padding: 0.75rem 1rem;
          background: #f7fafc;
          border-radius: 8px;
          transition: all 0.3s ease;
        }

        .progress-item.status-in_progress {
          background: #ebf8ff;
          border-left: 3px solid #4299e1;
        }

        .progress-item.status-complete {
          background: #f0fff4;
          border-left: 3px solid #48bb78;
        }

        .progress-item.status-pending {
          background: #f7fafc;
          border-left: 3px solid #cbd5e0;
          opacity: 0.7;
        }

        .progress-icon {
          font-size: 1.25rem;
          min-width: 1.5rem;
          text-align: center;
        }

        .progress-label {
          flex: 1;
          font-weight: 500;
          color: #2d3748;
        }

        .progress-count {
          font-size: 0.875rem;
          color: #718096;
          font-weight: 500;
        }

        .progress-status {
          min-width: 2rem;
          text-align: center;
        }

        .status-badge {
          display: inline-flex;
          align-items: center;
          justify-content: center;
          width: 1.5rem;
          height: 1.5rem;
          border-radius: 50%;
          font-size: 0.875rem;
          font-weight: 600;
        }

        .status-badge.complete {
          background: #48bb78;
          color: white;
        }

        .status-badge.in-progress {
          background: #4299e1;
          color: white;
          animation: pulse 2s infinite;
        }

        .status-badge.pending {
          background: #cbd5e0;
          color: #718096;
        }

        @keyframes pulse {
          0%, 100% { opacity: 1; }
          50% { opacity: 0.6; }
        }

        /* Responsive */
        @media (max-width: 768px) {
          .progress-item {
            padding: 0.5rem 0.75rem;
            gap: 0.5rem;
          }

          .progress-label {
            font-size: 0.875rem;
          }

          .progress-count {
            font-size: 0.75rem;
          }
        }
      `}</style>
    </div>
  );
};

