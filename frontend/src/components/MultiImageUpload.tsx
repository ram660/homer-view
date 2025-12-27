import React, { useState, useRef } from 'react';
import { motion, AnimatePresence } from 'framer-motion';

interface MultiImageUploadProps {
  images: File[];
  onChange: (images: File[]) => void;
  maxImages?: number;
  maxSizeMB?: number;
}

export function MultiImageUpload({
  images,
  onChange,
  maxImages = 10,
  maxSizeMB = 5
}: MultiImageUploadProps) {
  const [previews, setPreviews] = useState<string[]>([]);
  const [dragActive, setDragActive] = useState(false);
  const fileInputRef = useRef<HTMLInputElement>(null);

  const validateAndAddFiles = (files: FileList | File[]) => {
    const fileArray = Array.from(files);
    
    // Check total count
    if (images.length + fileArray.length > maxImages) {
      alert(`Maximum ${maxImages} images allowed. You can upload ${maxImages - images.length} more.`);
      return;
    }

    // Validate each file
    const validFiles: File[] = [];
    for (const file of fileArray) {
      // Check file type
      if (!file.type.startsWith('image/')) {
        alert(`${file.name} is not an image file`);
        continue;
      }

      // Check file size
      const sizeMB = file.size / (1024 * 1024);
      if (sizeMB > maxSizeMB) {
        alert(`${file.name} is too large (${sizeMB.toFixed(1)}MB). Max ${maxSizeMB}MB per image.`);
        continue;
      }

      validFiles.push(file);
    }

    if (validFiles.length === 0) return;

    // Add to images
    const newImages = [...images, ...validFiles];
    onChange(newImages);

    // Generate previews
    validFiles.forEach(file => {
      const reader = new FileReader();
      reader.onloadend = () => {
        setPreviews(prev => [...prev, reader.result as string]);
      };
      reader.readAsDataURL(file);
    });
  };

  const handleFileSelect = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files.length > 0) {
      validateAndAddFiles(e.target.files);
    }
    // Reset input
    if (fileInputRef.current) {
      fileInputRef.current.value = '';
    }
  };

  const removeImage = (index: number) => {
    onChange(images.filter((_, i) => i !== index));
    setPreviews(previews.filter((_, i) => i !== index));
  };

  const handleDrag = (e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    if (e.type === 'dragenter' || e.type === 'dragover') {
      setDragActive(true);
    } else if (e.type === 'dragleave') {
      setDragActive(false);
    }
  };

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    setDragActive(false);

    if (e.dataTransfer.files && e.dataTransfer.files.length > 0) {
      validateAndAddFiles(e.dataTransfer.files);
    }
  };

  return (
    <div className="space-y-4">
      {/* Header */}
      <div className="flex justify-between items-center">
        <h3 className="text-lg font-semibold text-gray-900">
          Upload Images ({images.length}/{maxImages})
        </h3>
        <p className="text-sm text-gray-600">
          {images.length === 0 && 'Upload room photos from different angles'}
          {images.length > 0 && images.length < 3 && 'More photos = better accuracy'}
          {images.length >= 3 && '✓ Great! Multiple angles improve measurements'}
        </p>
      </div>

      {/* Drag & Drop Zone or Image Grid */}
      {images.length === 0 ? (
        <div
          className={`border-2 border-dashed rounded-lg p-12 text-center transition-colors ${
            dragActive
              ? 'border-blue-500 bg-blue-50'
              : 'border-gray-300 hover:border-gray-400'
          }`}
          onDragEnter={handleDrag}
          onDragLeave={handleDrag}
          onDragOver={handleDrag}
          onDrop={handleDrop}
        >
          <input
            ref={fileInputRef}
            type="file"
            accept="image/*"
            multiple
            onChange={handleFileSelect}
            className="hidden"
          />
          <div className="space-y-4">
            <div className="text-6xl">📸</div>
            <div>
              <p className="text-lg font-medium text-gray-900 mb-2">
                Drag & drop images here
              </p>
              <p className="text-sm text-gray-600 mb-4">
                or click to browse
              </p>
              <button
                onClick={() => fileInputRef.current?.click()}
                className="px-6 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors"
              >
                Choose Files
              </button>
            </div>
            <p className="text-xs text-gray-500">
              Up to {maxImages} images, {maxSizeMB}MB max per image
            </p>
          </div>
        </div>
      ) : (
        <div className="space-y-4">
          {/* Image Grid */}
          <div className="grid grid-cols-3 md:grid-cols-4 gap-4">
            <AnimatePresence>
              {previews.map((preview, idx) => (
                <motion.div
                  key={idx}
                  initial={{ opacity: 0, scale: 0.8 }}
                  animate={{ opacity: 1, scale: 1 }}
                  exit={{ opacity: 0, scale: 0.8 }}
                  className="relative group aspect-square"
                >
                  <img
                    src={preview}
                    alt={`Upload ${idx + 1}`}
                    className="w-full h-full object-cover rounded-lg border-2 border-gray-200"
                  />
                  {/* Remove Button */}
                  <button
                    onClick={() => removeImage(idx)}
                    className="absolute top-2 right-2 w-7 h-7 bg-red-600 text-white rounded-full opacity-0 group-hover:opacity-100 transition-opacity flex items-center justify-center hover:bg-red-700"
                  >
                    ×
                  </button>
                  {/* Image Number */}
                  <div className="absolute bottom-2 left-2 bg-black/70 text-white px-2 py-1 rounded text-xs font-medium">
                    {idx + 1}
                  </div>
                  {/* File Size */}
                  <div className="absolute bottom-2 right-2 bg-black/70 text-white px-2 py-1 rounded text-xs">
                    {(images[idx].size / 1024).toFixed(0)}KB
                  </div>
                </motion.div>
              ))}

              {/* Add More Button */}
              {images.length < maxImages && (
                <motion.div
                  initial={{ opacity: 0 }}
                  animate={{ opacity: 1 }}
                  className="aspect-square"
                >
                  <input
                    ref={fileInputRef}
                    type="file"
                    accept="image/*"
                    multiple
                    onChange={handleFileSelect}
                    className="hidden"
                  />
                  <button
                    onClick={() => fileInputRef.current?.click()}
                    className="w-full h-full border-2 border-dashed border-gray-300 rounded-lg hover:border-blue-500 hover:bg-blue-50 transition-colors flex flex-col items-center justify-center text-gray-600 hover:text-blue-600"
                  >
                    <span className="text-4xl mb-2">+</span>
                    <span className="text-sm font-medium">Add More</span>
                  </button>
                </motion.div>
              )}
            </AnimatePresence>
          </div>

          {/* Clear All Button */}
          {images.length > 0 && (
            <button
              onClick={() => {
                onChange([]);
                setPreviews([]);
              }}
              className="text-sm text-red-600 hover:text-red-700 font-medium"
            >
              Clear All
            </button>
          )}
        </div>
      )}

      {/* Tips */}
      <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
        <h4 className="font-semibold text-blue-900 mb-2">📷 Tips for Better Results:</h4>
        <ul className="text-sm text-blue-800 space-y-1">
          <li>• Take photos from different angles (corners, walls, ceiling)</li>
          <li>• Include reference objects (doors, outlets, furniture)</li>
          <li>• Ensure good lighting for accurate color/material detection</li>
          <li>• Capture the entire room when possible</li>
          {images.length >= 3 && (
            <li className="text-green-700 font-medium">
              ✓ {images.length} images uploaded - great for cross-validation!
            </li>
          )}
        </ul>
      </div>
    </div>
  );
}
