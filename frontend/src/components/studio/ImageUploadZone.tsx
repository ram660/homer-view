/**
 * ImageUploadZone - Drag-and-drop image upload with preview
 * 
 * Features:
 * - Drag-and-drop support
 * - Click to upload
 * - Image preview with remove option
 * - File validation (size, type)
 */

import React, { useRef, useState } from 'react';
import { Upload, X, Image as ImageIcon } from 'lucide-react';

interface ImageUploadZoneProps {
    uploadedImage: string | null;
    onImageUpload: (imageDataUrl: string) => void;
    onImageRemove: () => void;
    disabled?: boolean;
    maxSizeMB?: number;
}

export const ImageUploadZone: React.FC<ImageUploadZoneProps> = ({
    uploadedImage,
    onImageUpload,
    onImageRemove,
    disabled = false,
    maxSizeMB = 10,
}) => {
    const fileInputRef = useRef<HTMLInputElement>(null);
    const [isDragging, setIsDragging] = useState(false);

    const handleFileSelect = (file: File) => {
        // Validate file size
        if (file.size > maxSizeMB * 1024 * 1024) {
            alert(`File size must be less than ${maxSizeMB}MB`);
            return;
        }

        // Validate file type
        if (!file.type.startsWith('image/')) {
            alert('Please upload an image file');
            return;
        }

        // Convert to data URL
        const reader = new FileReader();
        reader.onload = (e) => {
            const dataUrl = e.target?.result as string;
            onImageUpload(dataUrl);
        };
        reader.readAsDataURL(file);
    };

    const handleFileInput = (e: React.ChangeEvent<HTMLInputElement>) => {
        const file = e.target.files?.[0];
        if (file) handleFileSelect(file);
    };

    const handleDragOver = (e: React.DragEvent) => {
        e.preventDefault();
        if (!disabled) setIsDragging(true);
    };

    const handleDragLeave = (e: React.DragEvent) => {
        e.preventDefault();
        setIsDragging(false);
    };

    const handleDrop = (e: React.DragEvent) => {
        e.preventDefault();
        setIsDragging(false);

        if (disabled) return;

        const file = e.dataTransfer.files[0];
        if (file) handleFileSelect(file);
    };

    const handleClick = () => {
        if (!disabled) fileInputRef.current?.click();
    };

    if (uploadedImage) {
        return (
            <div className="relative group">
                <img
                    src={uploadedImage}
                    alt="Uploaded"
                    className="w-full h-64 object-cover rounded-xl border-2 border-gray-200"
                />
                <button
                    onClick={onImageRemove}
                    disabled={disabled}
                    className="absolute top-2 right-2 p-2 bg-red-500 text-white rounded-lg hover:bg-red-600 transition-colors opacity-0 group-hover:opacity-100 disabled:opacity-50"
                >
                    <X className="w-4 h-4" />
                </button>
                <div className="absolute bottom-2 left-2 bg-black/50 text-white text-xs px-2 py-1 rounded">
                    Click to change
                </div>
                <input
                    ref={fileInputRef}
                    type="file"
                    accept="image/*"
                    onChange={handleFileInput}
                    className="hidden"
                    disabled={disabled}
                />
            </div>
        );
    }

    return (
        <div
            onClick={handleClick}
            onDragOver={handleDragOver}
            onDragLeave={handleDragLeave}
            onDrop={handleDrop}
            className={`
                relative border-2 border-dashed rounded-xl p-8 text-center cursor-pointer transition-all duration-200
                ${isDragging
                    ? 'border-blue-500 bg-blue-50 scale-105'
                    : 'border-gray-300 bg-gray-50 hover:border-blue-400 hover:bg-blue-50'
                }
                ${disabled ? 'opacity-50 cursor-not-allowed' : ''}
            `}
        >
            <div className="flex flex-col items-center gap-3">
                <div className={`
                    p-4 rounded-full
                    ${isDragging ? 'bg-blue-500 text-white' : 'bg-gray-200 text-gray-600'}
                `}>
                    {isDragging ? (
                        <ImageIcon className="w-8 h-8" />
                    ) : (
                        <Upload className="w-8 h-8" />
                    )}
                </div>
                <div>
                    <p className="text-sm font-semibold text-gray-900">
                        {isDragging ? 'Drop image here' : 'Upload an image'}
                    </p>
                    <p className="text-xs text-gray-600 mt-1">
                        Drag & drop or click to browse (max {maxSizeMB}MB)
                    </p>
                </div>
            </div>
            <input
                ref={fileInputRef}
                type="file"
                accept="image/*"
                onChange={handleFileInput}
                className="hidden"
                disabled={disabled}
            />
        </div>
    );
};

