/**
 * Mobile Navigation Component
 * Bottom navigation bar for mobile devices with quick actions
 */

import React, { useState, useEffect } from 'react';

interface MobileNavigationProps {
  currentStep?: number;
  totalSteps?: number;
  onStepChange?: (step: number) => void;
  onPrint?: () => void;
  onShare?: () => void;
}

export const MobileNavigation: React.FC<MobileNavigationProps> = ({
  currentStep = 0,
  totalSteps = 0,
  onStepChange,
  onPrint,
  onShare
}) => {
  const [isVisible, setIsVisible] = useState(true);
  const [lastScrollY, setLastScrollY] = useState(0);

  // Auto-hide on scroll down, show on scroll up
  useEffect(() => {
    const handleScroll = () => {
      const currentScrollY = window.scrollY;
      
      if (currentScrollY > lastScrollY && currentScrollY > 100) {
        // Scrolling down
        setIsVisible(false);
      } else {
        // Scrolling up
        setIsVisible(true);
      }
      
      setLastScrollY(currentScrollY);
    };

    window.addEventListener('scroll', handleScroll, { passive: true });
    return () => window.removeEventListener('scroll', handleScroll);
  }, [lastScrollY]);

  const handlePrevStep = () => {
    if (onStepChange && currentStep > 0) {
      onStepChange(currentStep - 1);
      // Scroll to top of step
      window.scrollTo({ top: 0, behavior: 'smooth' });
    }
  };

  const handleNextStep = () => {
    if (onStepChange && currentStep < totalSteps - 1) {
      onStepChange(currentStep + 1);
      // Scroll to top of step
      window.scrollTo({ top: 0, behavior: 'smooth' });
    }
  };

  const scrollToTop = () => {
    window.scrollTo({ top: 0, behavior: 'smooth' });
  };

  return (
    <div className={`mobile-nav ${isVisible ? 'visible' : 'hidden'}`}>
      <div className="mobile-nav-content">
        {/* Step Navigation */}
        {totalSteps > 0 && onStepChange && (
          <div className="step-nav-section">
            <button 
              className="nav-button"
              onClick={handlePrevStep}
              disabled={currentStep === 0}
            >
              ‹
            </button>
            <div className="step-indicator">
              <span className="current-step">{currentStep + 1}</span>
              <span className="step-divider">/</span>
              <span className="total-steps">{totalSteps}</span>
            </div>
            <button 
              className="nav-button"
              onClick={handleNextStep}
              disabled={currentStep === totalSteps - 1}
            >
              ›
            </button>
          </div>
        )}

        {/* Quick Actions */}
        <div className="quick-actions">
          <button className="action-button" onClick={scrollToTop} title="Scroll to top">
            ⬆️
          </button>
          
          {onShare && (
            <button className="action-button" onClick={onShare} title="Share">
              📤
            </button>
          )}
          
          {onPrint && (
            <button className="action-button" onClick={onPrint} title="Print">
              🖨️
            </button>
          )}
        </div>
      </div>

      <style>{mobileNavStyles}</style>
    </div>
  );
};

const mobileNavStyles = `
  .mobile-nav {
    position: fixed;
    bottom: 0;
    left: 0;
    right: 0;
    background: white;
    border-top: 1px solid #e2e8f0;
    box-shadow: 0 -4px 12px rgba(0, 0, 0, 0.1);
    z-index: 1000;
    transition: transform 0.3s ease;
    display: none;
  }

  .mobile-nav.visible {
    transform: translateY(0);
  }

  .mobile-nav.hidden {
    transform: translateY(100%);
  }

  .mobile-nav-content {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 0.75rem 1rem;
    max-width: 100%;
  }

  .step-nav-section {
    display: flex;
    align-items: center;
    gap: 1rem;
  }

  .nav-button {
    width: 44px;
    height: 44px;
    border-radius: 50%;
    border: 2px solid #4299e1;
    background: white;
    color: #4299e1;
    font-size: 1.5rem;
    display: flex;
    align-items: center;
    justify-content: center;
    cursor: pointer;
    transition: all 0.2s ease;
    -webkit-tap-highlight-color: transparent;
  }

  .nav-button:active {
    transform: scale(0.95);
    background: #ebf8ff;
  }

  .nav-button:disabled {
    opacity: 0.3;
    cursor: not-allowed;
  }

  .nav-button:disabled:active {
    transform: none;
    background: white;
  }

  .step-indicator {
    display: flex;
    align-items: baseline;
    gap: 0.25rem;
    font-weight: 600;
    color: #2d3748;
  }

  .current-step {
    font-size: 1.5rem;
    color: #4299e1;
  }

  .step-divider {
    font-size: 1rem;
    color: #cbd5e0;
  }

  .total-steps {
    font-size: 1rem;
    color: #718096;
  }

  .quick-actions {
    display: flex;
    gap: 0.5rem;
  }

  .action-button {
    width: 44px;
    height: 44px;
    border-radius: 50%;
    border: 1px solid #e2e8f0;
    background: #f7fafc;
    font-size: 1.25rem;
    display: flex;
    align-items: center;
    justify-content: center;
    cursor: pointer;
    transition: all 0.2s ease;
    -webkit-tap-highlight-color: transparent;
  }

  .action-button:active {
    transform: scale(0.95);
    background: #edf2f7;
  }

  /* Show only on mobile */
  @media (max-width: 768px) {
    .mobile-nav {
      display: block;
    }
  }

  @media print {
    .mobile-nav {
      display: none !important;
    }
  }
`;

