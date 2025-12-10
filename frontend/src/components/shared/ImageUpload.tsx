import React, { useCallback } from 'react';
import { Upload, Image as ImageIcon } from 'lucide-react';
import type { UploadedImage } from '../../types';

interface ImageUploadProps {
  onImageUpload: (image: UploadedImage) => void;
  accept?: string;
  maxSize?: number; // in MB
}

export const ImageUpload: React.FC<ImageUploadProps> = ({
  onImageUpload,
  accept = 'image/*',
  maxSize = 10,
}) => {
  const handleFileChange = useCallback(
    (event: React.ChangeEvent<HTMLInputElement>) => {
      const file = event.target.files?.[0];
      if (!file) return;

      // Validate file size
      if (file.size > maxSize * 1024 * 1024) {
        alert(`File size must be less than ${maxSize}MB`);
        return;
      }

      // Create preview
      const preview = URL.createObjectURL(file);
      onImageUpload({ file, preview });
    },
    [onImageUpload, maxSize]
  );

  const handleDrop = useCallback(
    (event: React.DragEvent<HTMLDivElement>) => {
      event.preventDefault();
      const file = event.dataTransfer.files[0];
      if (!file) return;

      if (!file.type.startsWith('image/')) {
        alert('Please upload an image file');
        return;
      }

      if (file.size > maxSize * 1024 * 1024) {
        alert(`File size must be less than ${maxSize}MB`);
        return;
      }

      const preview = URL.createObjectURL(file);
      onImageUpload({ file, preview });
    },
    [onImageUpload, maxSize]
  );

  const handleDragOver = (event: React.DragEvent<HTMLDivElement>) => {
    event.preventDefault();
  };

  return (
    <div
      className="border-2 border-dashed border-gray-300 rounded-lg p-12 text-center hover:border-primary-500 transition-colors cursor-pointer bg-white"
      onDrop={handleDrop}
      onDragOver={handleDragOver}
      onClick={() => document.getElementById('file-upload')?.click()}
    >
      <div className="flex flex-col items-center gap-4">
        <div className="w-16 h-16 bg-primary-50 rounded-full flex items-center justify-center">
          <Upload className="w-8 h-8 text-primary-500" />
        </div>
        <div>
          <p className="text-lg font-semibold text-gray-900">Upload Home Image</p>
          <p className="text-sm text-gray-500 mt-1">
            Drag and drop or click to browse
          </p>
          <p className="text-xs text-gray-400 mt-2">
            Max {maxSize}MB • PNG, JPG, WEBP
          </p>
        </div>
      </div>
      <input
        id="file-upload"
        type="file"
        accept={accept}
        onChange={handleFileChange}
        className="hidden"
      />
    </div>
  );
};
