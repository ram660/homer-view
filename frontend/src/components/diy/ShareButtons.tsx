/**
 * Share Buttons Component
 * Social media sharing, email, copy link, and PDF export
 */

import React, { useState } from 'react';
import { DIYGuide } from '../../hooks/useDIYStreaming';

interface ShareButtonsProps {
  guide: DIYGuide;
  stepImages?: Record<number, string>;
}

export const ShareButtons: React.FC<ShareButtonsProps> = ({ guide, stepImages = {} }) => {
  const [showShareMenu, setShowShareMenu] = useState(false);
  const [copySuccess, setCopySuccess] = useState(false);

  // Generate shareable URL (in production, this would be a real URL)
  const shareUrl = typeof window !== 'undefined' ? window.location.href : '';
  const shareTitle = guide.title;
  const shareDescription = guide.summary;

  const handleCopyLink = async () => {
    try {
      await navigator.clipboard.writeText(shareUrl);
      setCopySuccess(true);
      setTimeout(() => setCopySuccess(false), 2000);
    } catch (err) {
      console.error('Failed to copy link:', err);
    }
  };

  const handleShareFacebook = () => {
    const url = `https://www.facebook.com/sharer/sharer.php?u=${encodeURIComponent(shareUrl)}`;
    window.open(url, '_blank', 'width=600,height=400');
  };

  const handleShareTwitter = () => {
    const text = `${shareTitle} - ${shareDescription}`;
    const url = `https://twitter.com/intent/tweet?text=${encodeURIComponent(text)}&url=${encodeURIComponent(shareUrl)}`;
    window.open(url, '_blank', 'width=600,height=400');
  };

  const handleSharePinterest = () => {
    // Use the first step image or transformation image
    const imageUrl = guide.transformation_after_image || 
                     (stepImages && Object.values(stepImages)[0]) || 
                     '';
    const url = `https://pinterest.com/pin/create/button/?url=${encodeURIComponent(shareUrl)}&media=${encodeURIComponent(imageUrl)}&description=${encodeURIComponent(shareDescription)}`;
    window.open(url, '_blank', 'width=600,height=400');
  };

  const handleShareEmail = () => {
    const subject = encodeURIComponent(`Check out this DIY guide: ${shareTitle}`);
    const body = encodeURIComponent(`I found this helpful DIY guide:\n\n${shareTitle}\n${shareDescription}\n\n${shareUrl}`);
    window.location.href = `mailto:?subject=${subject}&body=${body}`;
  };

  const handleDownloadPDF = async () => {
    // In a real implementation, this would use a library like html2pdf or jsPDF
    // For now, we'll trigger the print dialog which can save as PDF
    alert('PDF export coming soon! For now, use the Print View and save as PDF from your browser.');
    window.print();
  };

  const handleNativeShare = async () => {
    if (navigator.share) {
      try {
        await navigator.share({
          title: shareTitle,
          text: shareDescription,
          url: shareUrl
        });
      } catch (err) {
        console.error('Error sharing:', err);
      }
    }
  };

  return (
    <div className="share-buttons-container">
      <button 
        className="share-toggle-button"
        onClick={() => setShowShareMenu(!showShareMenu)}
      >
        📤 Share
      </button>

      {showShareMenu && (
        <div className="share-menu">
          <div className="share-menu-header">
            <h3>Share this guide</h3>
            <button 
              className="close-button"
              onClick={() => setShowShareMenu(false)}
            >
              ✕
            </button>
          </div>

          <div className="share-options">
            {/* Native Share (mobile) */}
            {navigator.share && (
              <button className="share-option" onClick={handleNativeShare}>
                <span className="share-icon">📱</span>
                <span>Share</span>
              </button>
            )}

            {/* Copy Link */}
            <button className="share-option" onClick={handleCopyLink}>
              <span className="share-icon">🔗</span>
              <span>{copySuccess ? 'Copied!' : 'Copy Link'}</span>
            </button>

            {/* Facebook */}
            <button className="share-option facebook" onClick={handleShareFacebook}>
              <span className="share-icon">📘</span>
              <span>Facebook</span>
            </button>

            {/* Twitter */}
            <button className="share-option twitter" onClick={handleShareTwitter}>
              <span className="share-icon">🐦</span>
              <span>Twitter</span>
            </button>

            {/* Pinterest */}
            <button className="share-option pinterest" onClick={handleSharePinterest}>
              <span className="share-icon">📌</span>
              <span>Pinterest</span>
            </button>

            {/* Email */}
            <button className="share-option email" onClick={handleShareEmail}>
              <span className="share-icon">✉️</span>
              <span>Email</span>
            </button>

            {/* PDF Export */}
            <button className="share-option pdf" onClick={handleDownloadPDF}>
              <span className="share-icon">📄</span>
              <span>Save as PDF</span>
            </button>
          </div>
        </div>
      )}

      <style>{shareStyles}</style>
    </div>
  );
};

const shareStyles = `
  .share-buttons-container {
    position: relative;
    display: inline-block;
  }

  .share-toggle-button {
    background: #48bb78;
    color: white;
    border: none;
    padding: 0.75rem 1.5rem;
    border-radius: 8px;
    font-size: 0.875rem;
    font-weight: 600;
    cursor: pointer;
    box-shadow: 0 2px 8px rgba(72, 187, 120, 0.3);
    transition: all 0.2s ease;
  }

  .share-toggle-button:hover {
    background: #38a169;
    transform: translateY(-2px);
    box-shadow: 0 4px 12px rgba(72, 187, 120, 0.4);
  }

  .share-menu {
    position: absolute;
    top: calc(100% + 0.5rem);
    right: 0;
    background: white;
    border-radius: 12px;
    box-shadow: 0 8px 24px rgba(0, 0, 0, 0.15);
    padding: 1.5rem;
    min-width: 280px;
    z-index: 1000;
    animation: slideDown 0.2s ease;
  }

  @keyframes slideDown {
    from {
      opacity: 0;
      transform: translateY(-10px);
    }
    to {
      opacity: 1;
      transform: translateY(0);
    }
  }

  .share-menu-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 1rem;
    padding-bottom: 0.75rem;
    border-bottom: 1px solid #e2e8f0;
  }

  .share-menu-header h3 {
    margin: 0;
    font-size: 1.125rem;
    font-weight: 600;
    color: #2d3748;
  }

  .close-button {
    background: none;
    border: none;
    font-size: 1.25rem;
    color: #718096;
    cursor: pointer;
    padding: 0;
    width: 24px;
    height: 24px;
    display: flex;
    align-items: center;
    justify-content: center;
    border-radius: 4px;
    transition: all 0.2s ease;
  }

  .close-button:hover {
    background: #f7fafc;
    color: #2d3748;
  }

  .share-options {
    display: grid;
    grid-template-columns: repeat(2, 1fr);
    gap: 0.75rem;
  }

  .share-option {
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 0.5rem;
    padding: 1rem;
    background: #f7fafc;
    border: 1px solid #e2e8f0;
    border-radius: 8px;
    cursor: pointer;
    transition: all 0.2s ease;
    font-size: 0.875rem;
    font-weight: 500;
    color: #2d3748;
  }

  .share-option:hover {
    background: #edf2f7;
    border-color: #cbd5e0;
    transform: translateY(-2px);
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  }

  .share-icon {
    font-size: 1.5rem;
  }

  .share-option.facebook:hover {
    background: #e7f3ff;
    border-color: #3b5998;
  }

  .share-option.twitter:hover {
    background: #e8f5fd;
    border-color: #1da1f2;
  }

  .share-option.pinterest:hover {
    background: #fef0f0;
    border-color: #e60023;
  }

  .share-option.email:hover {
    background: #fff5e6;
    border-color: #f59e0b;
  }

  .share-option.pdf:hover {
    background: #fef5e7;
    border-color: #ed8936;
  }

  @media (max-width: 768px) {
    .share-menu {
      position: fixed;
      top: auto;
      bottom: 0;
      left: 0;
      right: 0;
      border-radius: 12px 12px 0 0;
      min-width: auto;
      max-height: 80vh;
      overflow-y: auto;
    }

    .share-options {
      grid-template-columns: repeat(2, 1fr);
    }
  }

  @media print {
    .share-buttons-container {
      display: none !important;
    }
  }
`;

