/**
 * ImageWithDownload - Reusable component that adds download functionality to images
 * 
 * Features:
 * - Hover-to-reveal download button
 * - Handles base64 and URL images
 * - Automatic filename generation
 */

import React, { useState } from 'react';
import { Download } from 'lucide-react';

interface ImageWithDownloadProps {
  src: string;
  alt: string;
  filename?: string;
  className?: string;
}

export const ImageWithDownload: React.FC<ImageWithDownloadProps> = ({
  src,
  alt,
  filename,
  className = ''
}) => {
  const [isHovered, setIsHovered] = useState(false);

  const handleDownload = async () => {
    try {
      let blob: Blob;

      if (src.startsWith('data:')) {
        // Handle base64 images
        const response = await fetch(src);
        blob = await response.blob();
      } else {
        // Handle URL images
        const response = await fetch(src);
        blob = await response.blob();
      }

      // Create download link
      const url = window.URL.createObjectURL(blob);
      const link = document.createElement('a');
      link.href = url;
      link.download = filename || `image-${Date.now()}.png`;
      document.body.appendChild(link);
      link.click();
      document.body.removeChild(link);
      window.URL.revokeObjectURL(url);
    } catch (error) {
      console.error('Failed to download image:', error);
    }
  };

  return (
    <div
      className="relative inline-block"
      onMouseEnter={() => setIsHovered(true)}
      onMouseLeave={() => setIsHovered(false)}
    >
      <img
        src={src}
        alt={alt}
        className={className}
      />
      
      {isHovered && (
        <button
          onClick={handleDownload}
          className="absolute top-2 right-2 bg-purple-600 hover:bg-purple-700 text-white p-2 rounded-lg shadow-lg transition-all transform hover:scale-105 flex items-center gap-2"
          title="Download image"
        >
          <Download size={16} />
          <span className="text-sm font-medium">Download</span>
        </button>
      )}
    </div>
  );
};

export default ImageWithDownload;
