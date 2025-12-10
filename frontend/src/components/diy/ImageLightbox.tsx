/**
 * Image Lightbox Component
 * Fullscreen image viewer with zoom, pan, and navigation
 */

import React, { useState, useEffect, useCallback } from 'react';

interface ImageLightboxProps {
  images: Array<{ url: string; title: string; stepNumber?: number }>;
  initialIndex?: number;
  isOpen: boolean;
  onClose: () => void;
}

export const ImageLightbox: React.FC<ImageLightboxProps> = ({
  images,
  initialIndex = 0,
  isOpen,
  onClose
}) => {
  const [currentIndex, setCurrentIndex] = useState(initialIndex);
  const [zoom, setZoom] = useState(1);
  const [pan, setPan] = useState({ x: 0, y: 0 });
  const [isDragging, setIsDragging] = useState(false);
  const [dragStart, setDragStart] = useState({ x: 0, y: 0 });

  const currentImage = images[currentIndex];

  // Reset zoom and pan when image changes
  useEffect(() => {
    setZoom(1);
    setPan({ x: 0, y: 0 });
  }, [currentIndex]);

  // Keyboard navigation
  useEffect(() => {
    if (!isOpen) return;

    const handleKeyDown = (e: KeyboardEvent) => {
      switch (e.key) {
        case 'Escape':
          onClose();
          break;
        case 'ArrowLeft':
          goToPrevious();
          break;
        case 'ArrowRight':
          goToNext();
          break;
        case '+':
        case '=':
          zoomIn();
          break;
        case '-':
          zoomOut();
          break;
        case '0':
          resetZoom();
          break;
      }
    };

    window.addEventListener('keydown', handleKeyDown);
    return () => window.removeEventListener('keydown', handleKeyDown);
  }, [isOpen, currentIndex, zoom]);

  const goToNext = useCallback(() => {
    setCurrentIndex((prev) => (prev + 1) % images.length);
  }, [images.length]);

  const goToPrevious = useCallback(() => {
    setCurrentIndex((prev) => (prev - 1 + images.length) % images.length);
  }, [images.length]);

  const zoomIn = () => {
    setZoom((prev) => Math.min(prev + 0.5, 5));
  };

  const zoomOut = () => {
    setZoom((prev) => Math.max(prev - 0.5, 1));
    if (zoom <= 1.5) {
      setPan({ x: 0, y: 0 });
    }
  };

  const resetZoom = () => {
    setZoom(1);
    setPan({ x: 0, y: 0 });
  };

  const handleMouseDown = (e: React.MouseEvent) => {
    if (zoom > 1) {
      setIsDragging(true);
      setDragStart({ x: e.clientX - pan.x, y: e.clientY - pan.y });
    }
  };

  const handleMouseMove = (e: React.MouseEvent) => {
    if (isDragging && zoom > 1) {
      setPan({
        x: e.clientX - dragStart.x,
        y: e.clientY - dragStart.y
      });
    }
  };

  const handleMouseUp = () => {
    setIsDragging(false);
  };

  const handleWheel = (e: React.WheelEvent) => {
    e.preventDefault();
    if (e.deltaY < 0) {
      zoomIn();
    } else {
      zoomOut();
    }
  };

  if (!isOpen) return null;

  return (
    <div className="lightbox-overlay" onClick={onClose}>
      <div className="lightbox-container" onClick={(e) => e.stopPropagation()}>
        {/* Close Button */}
        <button className="lightbox-close" onClick={onClose} title="Close (Esc)">
          ✕
        </button>

        {/* Navigation Arrows */}
        {images.length > 1 && (
          <>
            <button 
              className="lightbox-nav lightbox-nav-prev" 
              onClick={goToPrevious}
              title="Previous (←)"
            >
              ‹
            </button>
            <button 
              className="lightbox-nav lightbox-nav-next" 
              onClick={goToNext}
              title="Next (→)"
            >
              ›
            </button>
          </>
        )}

        {/* Image Container */}
        <div 
          className="lightbox-image-container"
          onMouseDown={handleMouseDown}
          onMouseMove={handleMouseMove}
          onMouseUp={handleMouseUp}
          onMouseLeave={handleMouseUp}
          onWheel={handleWheel}
          style={{ cursor: zoom > 1 ? (isDragging ? 'grabbing' : 'grab') : 'default' }}
        >
          <img
            src={currentImage.url}
            alt={currentImage.title}
            className="lightbox-image"
            style={{
              transform: `scale(${zoom}) translate(${pan.x / zoom}px, ${pan.y / zoom}px)`,
              transition: isDragging ? 'none' : 'transform 0.2s ease'
            }}
            draggable={false}
          />
        </div>

        {/* Image Info */}
        <div className="lightbox-info">
          <div className="lightbox-title">
            {currentImage.stepNumber && <span className="step-badge">Step {currentImage.stepNumber}</span>}
            {currentImage.title}
          </div>
          <div className="lightbox-counter">
            {currentIndex + 1} / {images.length}
          </div>
        </div>

        {/* Zoom Controls */}
        <div className="lightbox-controls">
          <button onClick={zoomOut} disabled={zoom <= 1} title="Zoom Out (-)">
            🔍−
          </button>
          <span className="zoom-level">{Math.round(zoom * 100)}%</span>
          <button onClick={zoomIn} disabled={zoom >= 5} title="Zoom In (+)">
            🔍+
          </button>
          <button onClick={resetZoom} disabled={zoom === 1} title="Reset (0)">
            ↺
          </button>
        </div>

        {/* Thumbnail Strip */}
        {images.length > 1 && (
          <div className="lightbox-thumbnails">
            {images.map((img, idx) => (
              <div
                key={idx}
                className={`thumbnail ${idx === currentIndex ? 'active' : ''}`}
                onClick={() => setCurrentIndex(idx)}
              >
                <img src={img.url} alt={`Thumbnail ${idx + 1}`} />
                {img.stepNumber && <span className="thumb-number">{img.stepNumber}</span>}
              </div>
            ))}
          </div>
        )}
      </div>

      <style>{lightboxStyles}</style>
    </div>
  );
};

const lightboxStyles = `
  .lightbox-overlay {
    position: fixed;
    top: 0;
    left: 0;
    right: 0;
    bottom: 0;
    background: rgba(0, 0, 0, 0.95);
    z-index: 9999;
    display: flex;
    align-items: center;
    justify-content: center;
    animation: fadeIn 0.2s ease;
  }

  @keyframes fadeIn {
    from { opacity: 0; }
    to { opacity: 1; }
  }

  .lightbox-container {
    position: relative;
    width: 100%;
    height: 100%;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
  }

  .lightbox-close {
    position: absolute;
    top: 1rem;
    right: 1rem;
    width: 48px;
    height: 48px;
    background: rgba(255, 255, 255, 0.1);
    border: 2px solid rgba(255, 255, 255, 0.3);
    border-radius: 50%;
    color: white;
    font-size: 1.5rem;
    cursor: pointer;
    z-index: 10;
    transition: all 0.2s ease;
    display: flex;
    align-items: center;
    justify-content: center;
  }

  .lightbox-close:hover {
    background: rgba(255, 255, 255, 0.2);
    border-color: rgba(255, 255, 255, 0.5);
    transform: scale(1.1);
  }

  .lightbox-nav {
    position: absolute;
    top: 50%;
    transform: translateY(-50%);
    width: 64px;
    height: 64px;
    background: rgba(255, 255, 255, 0.1);
    border: 2px solid rgba(255, 255, 255, 0.3);
    border-radius: 50%;
    color: white;
    font-size: 3rem;
    cursor: pointer;
    z-index: 10;
    transition: all 0.2s ease;
    display: flex;
    align-items: center;
    justify-content: center;
    line-height: 1;
  }

  .lightbox-nav:hover {
    background: rgba(255, 255, 255, 0.2);
    border-color: rgba(255, 255, 255, 0.5);
    transform: translateY(-50%) scale(1.1);
  }

  .lightbox-nav-prev {
    left: 2rem;
  }

  .lightbox-nav-next {
    right: 2rem;
  }

  .lightbox-image-container {
    flex: 1;
    display: flex;
    align-items: center;
    justify-content: center;
    overflow: hidden;
    width: 100%;
    max-width: 90vw;
    max-height: 70vh;
    margin: 2rem 0;
  }

  .lightbox-image {
    max-width: 100%;
    max-height: 100%;
    object-fit: contain;
    user-select: none;
  }

  .lightbox-info {
    position: absolute;
    bottom: 120px;
    left: 50%;
    transform: translateX(-50%);
    background: rgba(0, 0, 0, 0.8);
    padding: 1rem 2rem;
    border-radius: 8px;
    color: white;
    text-align: center;
    max-width: 80%;
    z-index: 10;
  }

  .lightbox-title {
    font-size: 1.125rem;
    font-weight: 600;
    margin-bottom: 0.5rem;
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 0.75rem;
  }

  .step-badge {
    background: #4299e1;
    padding: 0.25rem 0.75rem;
    border-radius: 12px;
    font-size: 0.875rem;
  }

  .lightbox-counter {
    font-size: 0.875rem;
    opacity: 0.8;
  }

  .lightbox-controls {
    position: absolute;
    bottom: 2rem;
    left: 50%;
    transform: translateX(-50%);
    display: flex;
    gap: 0.5rem;
    align-items: center;
    background: rgba(0, 0, 0, 0.8);
    padding: 0.75rem 1.5rem;
    border-radius: 24px;
    z-index: 10;
  }

  .lightbox-controls button {
    background: rgba(255, 255, 255, 0.1);
    border: 1px solid rgba(255, 255, 255, 0.3);
    border-radius: 8px;
    color: white;
    padding: 0.5rem 1rem;
    cursor: pointer;
    transition: all 0.2s ease;
    font-size: 1rem;
  }

  .lightbox-controls button:hover:not(:disabled) {
    background: rgba(255, 255, 255, 0.2);
    border-color: rgba(255, 255, 255, 0.5);
  }

  .lightbox-controls button:disabled {
    opacity: 0.3;
    cursor: not-allowed;
  }

  .zoom-level {
    color: white;
    font-weight: 600;
    min-width: 60px;
    text-align: center;
  }

  .lightbox-thumbnails {
    position: absolute;
    top: 1rem;
    left: 50%;
    transform: translateX(-50%);
    display: flex;
    gap: 0.5rem;
    max-width: 80%;
    overflow-x: auto;
    padding: 0.5rem;
    background: rgba(0, 0, 0, 0.6);
    border-radius: 8px;
    z-index: 10;
  }

  .lightbox-thumbnails::-webkit-scrollbar {
    height: 4px;
  }

  .lightbox-thumbnails::-webkit-scrollbar-thumb {
    background: rgba(255, 255, 255, 0.3);
    border-radius: 2px;
  }

  .thumbnail {
    position: relative;
    width: 80px;
    height: 60px;
    border-radius: 4px;
    overflow: hidden;
    cursor: pointer;
    border: 2px solid transparent;
    transition: all 0.2s ease;
    flex-shrink: 0;
  }

  .thumbnail:hover {
    border-color: rgba(255, 255, 255, 0.5);
    transform: scale(1.05);
  }

  .thumbnail.active {
    border-color: #4299e1;
    box-shadow: 0 0 8px rgba(66, 153, 225, 0.5);
  }

  .thumbnail img {
    width: 100%;
    height: 100%;
    object-fit: cover;
  }

  .thumb-number {
    position: absolute;
    top: 2px;
    left: 2px;
    background: rgba(0, 0, 0, 0.7);
    color: white;
    padding: 2px 6px;
    border-radius: 4px;
    font-size: 0.75rem;
    font-weight: 600;
  }

  @media (max-width: 768px) {
    .lightbox-nav {
      width: 48px;
      height: 48px;
      font-size: 2rem;
    }

    .lightbox-nav-prev {
      left: 0.5rem;
    }

    .lightbox-nav-next {
      right: 0.5rem;
    }

    .lightbox-close {
      width: 40px;
      height: 40px;
      font-size: 1.25rem;
    }

    .lightbox-info {
      bottom: 100px;
      padding: 0.75rem 1rem;
    }

    .lightbox-title {
      font-size: 1rem;
      flex-direction: column;
      gap: 0.5rem;
    }

    .lightbox-controls {
      bottom: 1rem;
      padding: 0.5rem 1rem;
      gap: 0.25rem;
    }

    .lightbox-controls button {
      padding: 0.375rem 0.75rem;
      font-size: 0.875rem;
    }

    .zoom-level {
      min-width: 50px;
      font-size: 0.875rem;
    }

    .lightbox-thumbnails {
      max-width: 90%;
      padding: 0.25rem;
    }

    .thumbnail {
      width: 60px;
      height: 45px;
    }
  }
`;

