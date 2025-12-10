/**
 * Multi-Image Upload Component for DIY Projects
 * Supports drag-and-drop, image preview, and labeling
 */

import React, { useState, useCallback, useRef } from 'react';

interface ImageWithPreview {
  file: File;
  preview: string;
  label: string;
}

interface MultiImageUploadProps {
  onImagesChange: (files: File[]) => void;
  maxImages?: number;
  acceptedFormats?: string[];
}

export const MultiImageUpload: React.FC<MultiImageUploadProps> = ({
  onImagesChange,
  maxImages = 10,
  acceptedFormats = ['image/jpeg', 'image/png', 'image/webp']
}) => {
  const [images, setImages] = useState<ImageWithPreview[]>([]);
  const [isDragging, setIsDragging] = useState(false);
  const fileInputRef = useRef<HTMLInputElement>(null);

  const handleFiles = useCallback((files: FileList | null) => {
    if (!files) return;

    const validFiles: ImageWithPreview[] = [];
    const remainingSlots = maxImages - images.length;

    for (let i = 0; i < Math.min(files.length, remainingSlots); i++) {
      const file = files[i];
      
      if (!acceptedFormats.includes(file.type)) {
        alert(`File ${file.name} is not a valid image format`);
        continue;
      }

      const preview = URL.createObjectURL(file);
      const angleOptions = ['front', 'side', 'top', 'detail', 'overview'];
      const label = angleOptions[validFiles.length % angleOptions.length];

      validFiles.push({ file, preview, label });
    }

    if (validFiles.length > 0) {
      const newImages = [...images, ...validFiles];
      setImages(newImages);
      onImagesChange(newImages.map(img => img.file));
    }

    if (files.length > remainingSlots) {
      alert(`Maximum ${maxImages} images allowed. Only first ${remainingSlots} were added.`);
    }
  }, [images, maxImages, acceptedFormats, onImagesChange]);

  const handleDragOver = useCallback((e: React.DragEvent) => {
    e.preventDefault();
    setIsDragging(true);
  }, []);

  const handleDragLeave = useCallback((e: React.DragEvent) => {
    e.preventDefault();
    setIsDragging(false);
  }, []);

  const handleDrop = useCallback((e: React.DragEvent) => {
    e.preventDefault();
    setIsDragging(false);
    handleFiles(e.dataTransfer.files);
  }, [handleFiles]);

  const handleFileInput = useCallback((e: React.ChangeEvent<HTMLInputElement>) => {
    handleFiles(e.target.files);
  }, [handleFiles]);

  const handleRemoveImage = useCallback((index: number) => {
    URL.revokeObjectURL(images[index].preview);
    const newImages = images.filter((_, i) => i !== index);
    setImages(newImages);
    onImagesChange(newImages.map(img => img.file));
  }, [images, onImagesChange]);

  const handleLabelChange = useCallback((index: number, newLabel: string) => {
    const newImages = [...images];
    newImages[index].label = newLabel;
    setImages(newImages);
  }, [images]);

  const handleBrowseClick = () => {
    fileInputRef.current?.click();
  };

  return (
    <div className="multi-image-upload">
      {/* Drop Zone */}
      <div
        className={`upload-dropzone ${isDragging ? 'dragging' : ''} ${images.length >= maxImages ? 'disabled' : ''}`}
        onDragOver={handleDragOver}
        onDragLeave={handleDragLeave}
        onDrop={handleDrop}
        onClick={images.length < maxImages ? handleBrowseClick : undefined}
      >
        <input
          ref={fileInputRef}
          type="file"
          multiple
          accept={acceptedFormats.join(',')}
          onChange={handleFileInput}
          style={{ display: 'none' }}
        />
        
        <div className="upload-icon">
          <svg width="48" height="48" viewBox="0 0 24 24" fill="none">
            <path
              d="M7 18C5.17107 18.4117 4 19.0443 4 20C4 21.6569 7.58172 23 12 23C16.4183 23 20 21.6569 20 20C20 19.0443 18.8289 18.4117 17 18"
              stroke="currentColor"
              strokeWidth="2"
              strokeLinecap="round"
            />
            <path
              d="M12 15V3M12 3L16 7M12 3L8 7"
              stroke="currentColor"
              strokeWidth="2"
              strokeLinecap="round"
              strokeLinejoin="round"
            />
          </svg>
        </div>
        
        <div className="upload-text">
          {images.length >= maxImages ? (
            <p>Maximum {maxImages} images reached</p>
          ) : (
            <>
              <p className="primary">Drag & drop images here</p>
              <p className="secondary">or click to browse</p>
              <p className="hint">
                {images.length === 0 ? (
                  <>Up to {maxImages} images • JPG, PNG, WebP</>
                ) : (
                  <>{maxImages - images.length} more images allowed</>
                )}
              </p>
            </>
          )}
        </div>
      </div>

      {/* Image Grid */}
      {images.length > 0 && (
        <div className="image-grid">
          {images.map((img, index) => (
            <div key={index} className="image-card">
              <div className="image-preview">
                <img src={img.preview} alt={`Upload ${index + 1}`} />
                <button
                  className="remove-btn"
                  onClick={() => handleRemoveImage(index)}
                  aria-label="Remove image"
                >
                  <svg width="20" height="20" viewBox="0 0 24 24" fill="none">
                    <path
                      d="M18 6L6 18M6 6L18 18"
                      stroke="currentColor"
                      strokeWidth="2"
                      strokeLinecap="round"
                    />
                  </svg>
                </button>
              </div>
              
              <div className="image-label">
                <label htmlFor={`label-${index}`}>View:</label>
                <select
                  id={`label-${index}`}
                  value={img.label}
                  onChange={(e) => handleLabelChange(index, e.target.value)}
                >
                  <option value="front">Front View</option>
                  <option value="side">Side View</option>
                  <option value="top">Top/Overhead</option>
                  <option value="detail">Detail Shot</option>
                  <option value="overview">Wide Angle</option>
                  <option value="before">Before State</option>
                  <option value="after">After Goal</option>
                </select>
              </div>
              
              <div className="image-number">Image {index + 1}</div>
            </div>
          ))}
        </div>
      )}

      <style>{`
        .multi-image-upload {
          width: 100%;
        }

        .upload-dropzone {
          border: 2px dashed #cbd5e0;
          border-radius: 12px;
          padding: 3rem 2rem;
          text-align: center;
          cursor: pointer;
          transition: all 0.3s;
          background: #f7fafc;
        }

        .upload-dropzone:hover:not(.disabled) {
          border-color: #4299e1;
          background: #ebf8ff;
        }

        .upload-dropzone.dragging {
          border-color: #4299e1;
          background: #ebf8ff;
          transform: scale(1.02);
        }

        .upload-dropzone.disabled {
          cursor: not-allowed;
          opacity: 0.6;
        }

        .upload-icon {
          color: #4299e1;
          margin-bottom: 1rem;
        }

        .upload-text .primary {
          font-size: 1.125rem;
          font-weight: 600;
          color: #2d3748;
          margin-bottom: 0.5rem;
        }

        .upload-text .secondary {
          color: #718096;
          margin-bottom: 0.5rem;
        }

        .upload-text .hint {
          font-size: 0.875rem;
          color: #a0aec0;
        }

        .image-grid {
          display: grid;
          grid-template-columns: repeat(auto-fill, minmax(200px, 1fr));
          gap: 1rem;
          margin-top: 2rem;
        }

        .image-card {
          border-radius: 8px;
          overflow: hidden;
          border: 1px solid #e2e8f0;
          background: white;
          transition: transform 0.2s, box-shadow 0.2s;
        }

        .image-card:hover {
          transform: translateY(-2px);
          box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
        }

        .image-preview {
          position: relative;
          width: 100%;
          height: 150px;
          overflow: hidden;
          background: #f7fafc;
        }

        .image-preview img {
          width: 100%;
          height: 100%;
          object-fit: cover;
        }

        .remove-btn {
          position: absolute;
          top: 0.5rem;
          right: 0.5rem;
          width: 32px;
          height: 32px;
          border-radius: 50%;
          background: rgba(0, 0, 0, 0.6);
          color: white;
          border: none;
          cursor: pointer;
          display: flex;
          align-items: center;
          justify-content: center;
          transition: background 0.2s;
        }

        .remove-btn:hover {
          background: rgba(220, 38, 38, 0.9);
        }

        .image-label {
          padding: 0.75rem;
          display: flex;
          align-items: center;
          gap: 0.5rem;
        }

        .image-label label {
          font-size: 0.875rem;
          font-weight: 500;
          color: #4a5568;
        }

        .image-label select {
          flex: 1;
          padding: 0.375rem 0.5rem;
          border: 1px solid #e2e8f0;
          border-radius: 4px;
          font-size: 0.875rem;
          background: white;
          cursor: pointer;
        }

        .image-number {
          padding: 0.5rem 0.75rem;
          background: #f7fafc;
          font-size: 0.75rem;
          color: #718096;
          text-align: center;
          font-weight: 500;
        }
      `}</style>
    </div>
  );
};
