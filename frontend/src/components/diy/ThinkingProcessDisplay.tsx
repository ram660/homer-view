/**
 * Thinking Process Display - Modern Gemini-Style
 * Shows AI's chain-of-thought reasoning in real-time
 */

import React, { useEffect, useRef } from 'react';
import type { ThinkingStep } from '../../hooks/useDIYStreaming';

interface ThinkingProcessDisplayProps {
  thinkingSteps: ThinkingStep[];
  currentPhase: string;
  currentMessage: string;
  progress: number;
  isActive: boolean;
}

const PHASE_LABELS: Record<string, { label: string; icon: string; color: string }> = {
  preparing: { label: 'Preparing', icon: '⚙️', color: '#718096' },
  analyzing: { label: 'Analyzing Images', icon: '🔍', color: '#4299e1' },
  researching: { label: 'Researching', icon: '🔬', color: '#9f7aea' },
  calculating: { label: 'Calculating', icon: '📐', color: '#ed8936' },
  generating: { label: 'Generating Guide', icon: '📝', color: '#48bb78' },
  generating_ui: { label: 'Creating Tools', icon: '🛠️', color: '#ed64a6' },
  generating_images: { label: 'Creating Visuals', icon: '🎨', color: '#f6ad55' },
  verifying: { label: 'Verifying', icon: '✓', color: '#38b2ac' },
  complete: { label: 'Complete', icon: '✨', color: '#48bb78' }
};

export const ThinkingProcessDisplay: React.FC<ThinkingProcessDisplayProps> = ({
  thinkingSteps,
  currentPhase,
  currentMessage,
  progress,
  isActive
}) => {
  const containerRef = useRef<HTMLDivElement>(null);
  const [isExpanded, setIsExpanded] = React.useState(true);

  // Auto-scroll to latest thinking step
  useEffect(() => {
    if (containerRef.current && isActive) {
      const { scrollHeight, clientHeight } = containerRef.current;
      containerRef.current.scrollTo({
        top: scrollHeight - clientHeight,
        behavior: 'smooth'
      });
    }
  }, [thinkingSteps, isActive]);

  const phaseInfo = PHASE_LABELS[currentPhase] || PHASE_LABELS.preparing;

  return (
    <div className={`thinking-display ${isActive ? 'active' : 'inactive'}`}>
      {/* Header */}
      <div className="thinking-header" onClick={() => setIsExpanded(!isExpanded)}>
        <div className="header-left">
          <span className="phase-icon">{phaseInfo.icon}</span>
          <span className="phase-label">{phaseInfo.label}</span>
          {isActive && (
            <span className="thinking-indicator">
              <span className="dot"></span>
              <span className="dot"></span>
              <span className="dot"></span>
            </span>
          )}
        </div>
        
        <button className="expand-btn" aria-label={isExpanded ? 'Collapse' : 'Expand'}>
          <svg
            width="20"
            height="20"
            viewBox="0 0 24 24"
            fill="none"
            style={{ transform: isExpanded ? 'rotate(180deg)' : 'rotate(0deg)', transition: 'transform 0.3s' }}
          >
            <path d="M6 9L12 15L18 9" stroke="currentColor" strokeWidth="2" strokeLinecap="round"/>
          </svg>
        </button>
      </div>

      {/* Progress Bar */}
      <div className="progress-container">
        <div className="progress-bar">
          <div
            className="progress-fill"
            style={{
              width: `${progress * 100}%`,
              backgroundColor: phaseInfo.color,
              transition: 'width 0.5s ease-out'
            }}
          />
        </div>
        <div className="progress-text">{Math.round(progress * 100)}%</div>
      </div>

      {/* Current Message */}
      {isActive && currentMessage && (
        <div className="current-message" style={{ borderLeftColor: phaseInfo.color }}>
          <div className="message-icon">💭</div>
          <div className="message-text">{currentMessage}</div>
        </div>
      )}

      {/* Thinking Steps */}
      {isExpanded && (
        <div className="thinking-steps" ref={containerRef}>
          {thinkingSteps.length === 0 && !isActive && (
            <div className="empty-state">
              <p>No thinking process yet. Upload images and start generating to see the AI's reasoning.</p>
            </div>
          )}
          
          {thinkingSteps.map((step, index) => {
            const stepPhaseInfo = PHASE_LABELS[step.phase] || PHASE_LABELS.preparing;
            
            return (
              <div
                key={index}
                className="thinking-step"
                style={{ animationDelay: `${index * 50}ms` }}
              >
                <div className="step-icon" style={{ color: stepPhaseInfo.color }}>
                  {stepPhaseInfo.icon}
                </div>
                
                <div className="step-content">
                  <div className="step-phase">{stepPhaseInfo.label}</div>
                  <div className="step-reasoning">{step.reasoning}</div>
                  
                  {step.sources_consulted && step.sources_consulted.length > 0 && (
                    <div className="step-sources">
                      <div className="sources-label">Sources consulted:</div>
                      {step.sources_consulted.map((source, idx) => {
                        // Check if source is a valid URL
                        const isUrl = source.startsWith('http://') || source.startsWith('https://');
                        return isUrl ? (
                          <a
                            key={idx}
                            href={source}
                            target="_blank"
                            rel="noopener noreferrer"
                            className="source-link"
                          >
                            🔗 {new URL(source).hostname}
                          </a>
                        ) : (
                          <div key={idx} className="source-text">
                            📚 {source}
                          </div>
                        );
                      })}
                    </div>
                  )}
                  
                  {step.confidence !== undefined && (
                    <div className="step-confidence">
                      Confidence: {Math.round(step.confidence * 100)}%
                    </div>
                  )}
                </div>
              </div>
            );
          })}
        </div>
      )}

      <style>{`
        .thinking-display {
          background: white;
          border-radius: 12px;
          box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
          overflow: hidden;
          transition: all 0.3s;
        }

        .thinking-display.active {
          box-shadow: 0 4px 16px rgba(66, 153, 225, 0.2);
        }

        .thinking-header {
          display: flex;
          align-items: center;
          justify-content: space-between;
          padding: 1rem 1.5rem;
          background: #f7fafc;
          cursor: pointer;
          user-select: none;
        }

        .thinking-header:hover {
          background: #edf2f7;
        }

        .header-left {
          display: flex;
          align-items: center;
          gap: 0.75rem;
        }

        .phase-icon {
          font-size: 1.5rem;
        }

        .phase-label {
          font-weight: 600;
          color: #2d3748;
          font-size: 1rem;
        }

        .thinking-indicator {
          display: inline-flex;
          gap: 4px;
          margin-left: 0.5rem;
        }

        .thinking-indicator .dot {
          width: 6px;
          height: 6px;
          background: #4299e1;
          border-radius: 50%;
          animation: thinking-pulse 1.4s infinite;
        }

        .thinking-indicator .dot:nth-child(2) {
          animation-delay: 0.2s;
        }

        .thinking-indicator .dot:nth-child(3) {
          animation-delay: 0.4s;
        }

        @keyframes thinking-pulse {
          0%, 60%, 100% {
            opacity: 0.3;
            transform: scale(1);
          }
          30% {
            opacity: 1;
            transform: scale(1.2);
          }
        }

        .expand-btn {
          background: transparent;
          border: none;
          color: #718096;
          cursor: pointer;
          padding: 0.25rem;
          display: flex;
          align-items: center;
        }

        .expand-btn:hover {
          color: #2d3748;
        }

        .progress-container {
          padding: 0 1.5rem 1rem;
          background: #f7fafc;
          display: flex;
          align-items: center;
          gap: 1rem;
        }

        .progress-bar {
          flex: 1;
          height: 8px;
          background: #e2e8f0;
          border-radius: 4px;
          overflow: hidden;
        }

        .progress-fill {
          height: 100%;
          background: #4299e1;
          border-radius: 4px;
        }

        .progress-text {
          font-size: 0.875rem;
          font-weight: 600;
          color: #4a5568;
          min-width: 45px;
          text-align: right;
        }

        .current-message {
          padding: 1rem 1.5rem;
          background: #ebf8ff;
          border-left: 4px solid #4299e1;
          display: flex;
          align-items: center;
          gap: 0.75rem;
          animation: fadeInSlide 0.3s;
        }

        @keyframes fadeInSlide {
          from {
            opacity: 0;
            transform: translateX(-10px);
          }
          to {
            opacity: 1;
            transform: translateX(0);
          }
        }

        .message-icon {
          font-size: 1.25rem;
        }

        .message-text {
          color: #2c5282;
          font-weight: 500;
        }

        .thinking-steps {
          max-height: 400px;
          overflow-y: auto;
          padding: 1rem;
        }

        .empty-state {
          padding: 2rem;
          text-align: center;
          color: #718096;
        }

        .thinking-step {
          display: flex;
          gap: 1rem;
          margin-bottom: 1rem;
          padding: 1rem;
          background: #f7fafc;
          border-radius: 8px;
          animation: slideIn 0.3s;
        }

        @keyframes slideIn {
          from {
            opacity: 0;
            transform: translateY(10px);
          }
          to {
            opacity: 1;
            transform: translateY(0);
          }
        }

        .step-icon {
          font-size: 1.5rem;
          flex-shrink: 0;
        }

        .step-content {
          flex: 1;
        }

        .step-phase {
          font-weight: 600;
          color: #2d3748;
          font-size: 0.875rem;
          margin-bottom: 0.25rem;
        }

        .step-reasoning {
          color: #4a5568;
          font-size: 0.9375rem;
          line-height: 1.5;
          margin-bottom: 0.5rem;
        }

        .step-sources {
          margin-top: 0.5rem;
          padding-top: 0.5rem;
          border-top: 1px solid #e2e8f0;
        }

        .sources-label {
          font-size: 0.75rem;
          color: #718096;
          margin-bottom: 0.25rem;
          text-transform: uppercase;
          font-weight: 600;
          letter-spacing: 0.5px;
        }

        .source-link {
          display: inline-block;
          font-size: 0.875rem;
          color: #4299e1;
          text-decoration: none;
          margin-right: 1rem;
          margin-top: 0.25rem;
        }

        .source-link:hover {
          text-decoration: underline;
        }

        .step-confidence {
          font-size: 0.75rem;
          color: #718096;
          margin-top: 0.5rem;
        }
      `}</style>
    </div>
  );
};
