import { useState, useCallback } from 'react';
import { useDropzone } from 'react-dropzone';
import { Upload, Image as ImageIcon, X, Sparkles, Plus, ChevronDown, ChevronRight, Settings2 } from 'lucide-react';

interface CanvasControlProps {
  onImageUpload: (file: File, preview: string) => void;
  onReferenceImagesUpload: (files: File[], previews: string[]) => void;
  onStyleSelect: (style: string) => void;
  onCustomPromptChange: (prompt: string) => void;
  selectedStyle: string;
  uploadedImage: string | null;
  referenceImages: string[];
  customPrompt: string;
  onImageRemove: () => void;
  onReferenceRemove: (index: number) => void;
  disabled?: boolean;
  onTransform: () => void;
}

const STYLES = [
  { id: 'modern', name: 'Modern', icon: '🏢' },
  { id: 'farmhouse', name: 'Farmhouse', icon: '🏡' },
  { id: 'industrial', name: 'Industrial', icon: '⚙️' },
  { id: 'traditional', name: 'Traditional', icon: '🏛️' },
  { id: 'minimalist', name: 'Minimalist', icon: '⬜' },
  { id: 'coastal', name: 'Coastal', icon: '🌊' },
  { id: 'scandinavian', name: 'Scandinavian', icon: '❄️' },
  { id: 'bohemian', name: 'Bohemian', icon: '🌺' },
];

export function CanvasControl({
  onImageUpload,
  onReferenceImagesUpload,
  onStyleSelect,
  onCustomPromptChange,
  selectedStyle,
  uploadedImage,
  referenceImages,
  customPrompt,
  onImageRemove,
  onReferenceRemove,
  disabled = false,
  onTransform
}: CanvasControlProps) {
  const [isDragActive, setIsDragActive] = useState(false);
  // Accordion states
  const [isRefOpen, setIsRefOpen] = useState(false);
  const [isPromptOpen, setIsPromptOpen] = useState(false);

  const onDrop = useCallback((acceptedFiles: File[]) => {
    if (acceptedFiles.length > 0 && !disabled) {
      const file = acceptedFiles[0];
      const preview = URL.createObjectURL(file);
      onImageUpload(file, preview);
    }
  }, [onImageUpload, disabled]);

  const { getRootProps, getInputProps } = useDropzone({
    onDrop,
    accept: { 'image/*': ['.png', '.jpg', '.jpeg', '.webp'] },
    multiple: false,
    disabled,
    onDragEnter: () => setIsDragActive(true),
    onDragLeave: () => setIsDragActive(false),
  });

  const handleReferenceUpload = (e: React.ChangeEvent<HTMLInputElement>, index: number) => {
    const file = e.target.files?.[0];
    if (file && !disabled) {
      const preview = URL.createObjectURL(file);
      const newPreviews = [...referenceImages];
      newPreviews[index] = preview;
      onReferenceImagesUpload([file], newPreviews);
    }
  };

  return (
    <div className="bg-white rounded-xl border border-gray-200 flex flex-col overflow-hidden shadow-sm">
      {/* Header */}
      <div className="p-5 border-b border-gray-100 bg-gray-50/50">
        <h3 className="text-lg font-semibold flex items-center gap-2 text-gray-800">
          <ImageIcon className="w-5 h-5 text-blue-600" />
          <span>Control Panel</span>
        </h3>
      </div>

      {/* Content Flow (No internal scroll) */}
      <div className="p-5 space-y-6">
        
        {/* 1. Main Image Upload */}
        <section>
          <label className="block text-sm font-semibold text-gray-700 mb-3">
            Original Image
          </label>
          
          {uploadedImage ? (
            <div className="relative group overflow-hidden rounded-xl border-2 border-gray-100 shadow-sm transition-all hover:shadow-md">
              <img
                src={uploadedImage}
                alt="Uploaded"
                className="w-full h-48 object-cover bg-gray-50"
              />
              <div className="absolute inset-0 bg-black/40 opacity-0 group-hover:opacity-100 transition-opacity flex items-center justify-center">
                 <button
                  onClick={onImageRemove}
                  className="p-2 bg-white text-red-600 rounded-full hover:bg-red-50 transition-colors transform hover:scale-110"
                  title="Remove Image"
                >
                  <X className="w-5 h-5" />
                </button>
              </div>
            </div>
          ) : (
            <div
              {...getRootProps()}
              className={`border-2 border-dashed rounded-xl p-8 text-center cursor-pointer transition-all duration-200 ${
                isDragActive
                  ? 'border-blue-500 bg-blue-50/50'
                  : 'border-gray-300 hover:border-blue-400 hover:bg-gray-50'
              } ${disabled ? 'opacity-50 cursor-not-allowed' : ''}`}
            >
              <input {...getInputProps()} />
              <div className={`w-12 h-12 rounded-full mx-auto mb-3 flex items-center justify-center ${
                isDragActive ? 'bg-blue-100 text-blue-600' : 'bg-gray-100 text-gray-500'
              }`}>
                <Upload className="w-6 h-6" />
              </div>
              <p className="text-sm font-medium text-gray-700">
                {isDragActive ? 'Drop image here' : 'Click or drop image'}
              </p>
              <p className="text-xs text-gray-400 mt-1">
                PNG, JPG, WEBP
              </p>
            </div>
          )}
        </section>

        <hr className="border-gray-100" />

        {/* 2. Style Selection */}
        <section>
          <label className="block text-sm font-semibold text-gray-700 mb-3">
            Select Style
          </label>
          <div className="grid grid-cols-2 gap-2">
            {STYLES.map((style) => (
              <button
                key={style.id}
                onClick={() => onStyleSelect(style.id)}
                disabled={disabled}
                className={`p-3 rounded-lg border text-left transition-all duration-200 group relative overflow-hidden ${
                  selectedStyle === style.id
                    ? 'border-blue-500 bg-blue-50 ring-1 ring-blue-500/50'
                    : 'border-gray-200 hover:border-blue-300 hover:bg-gray-50'
                } ${disabled ? 'opacity-50 cursor-not-allowed' : ''}`}
              >
                <div className="flex items-center gap-3 relative z-10">
                  <span className="text-xl group-hover:scale-110 transition-transform duration-200">{style.icon}</span>
                  <span className={`text-sm font-medium ${
                    selectedStyle === style.id ? 'text-blue-700' : 'text-gray-700'
                  }`}>{style.name}</span>
                </div>
              </button>
            ))}
          </div>
        </section>

        <hr className="border-gray-100" />

        {/* 3. Advanced Options (Collapsible) */}
        <section className="space-y-3">
          <h4 className="flex items-center gap-2 text-xs font-bold text-gray-400 uppercase tracking-wider">
            <Settings2 className="w-3 h-3" />
            Advanced Options
          </h4>

          {/* Reference Images Accordion */}
          <div className="border border-gray-200 rounded-lg overflow-hidden">
            <button
              onClick={() => setIsRefOpen(!isRefOpen)}
              className="w-full flex items-center justify-between p-3 bg-gray-50/50 hover:bg-gray-50 transition-colors text-sm font-medium text-gray-700"
            >
              <span className="flex items-center gap-2">
                <ImageIcon className="w-4 h-4 text-gray-400" />
                Reference Images
              </span>
              {isRefOpen ? <ChevronDown className="w-4 h-4 text-gray-400" /> : <ChevronRight className="w-4 h-4 text-gray-400" />}
            </button>
            
            {isRefOpen && (
              <div className="p-3 bg-white border-t border-gray-200 animate-in slide-in-from-top-2 duration-200">
                <div className="grid grid-cols-3 gap-2">
                  {[0, 1, 2].map((index) => (
                    <div key={index} className="aspect-square relative group">
                      {referenceImages[index] ? (
                        <>
                          <img
                            src={referenceImages[index]}
                            alt={`Ref ${index + 1}`}
                            className="w-full h-full object-cover rounded-md border border-gray-200"
                          />
                          <button
                            onClick={() => onReferenceRemove(index)}
                            className="absolute top-1 right-1 p-1 bg-red-500 text-white rounded opacity-0 group-hover:opacity-100 transition-opacity"
                          >
                            <X className="w-3 h-3" />
                          </button>
                        </>
                      ) : (
                        <label className="block w-full h-full border border-dashed border-gray-300 rounded-md hover:border-blue-400 hover:bg-blue-50 cursor-pointer transition-all flex items-center justify-center">
                          <input
                            type="file"
                            accept="image/*"
                            onChange={(e) => handleReferenceUpload(e, index)}
                            className="hidden"
                            disabled={disabled}
                          />
                          <Plus className="w-4 h-4 text-gray-400" />
                        </label>
                      )}
                    </div>
                  ))}
                </div>
                <p className="text-xs text-gray-500 mt-2">Add images to guide the style/structure.</p>
              </div>
            )}
          </div>

          {/* Custom Prompt Accordion */}
          <div className="border border-gray-200 rounded-lg overflow-hidden">
            <button
              onClick={() => setIsPromptOpen(!isPromptOpen)}
              className="w-full flex items-center justify-between p-3 bg-gray-50/50 hover:bg-gray-50 transition-colors text-sm font-medium text-gray-700"
            >
              <span className="flex items-center gap-2">
                <Sparkles className="w-4 h-4 text-gray-400" />
                Custom Prompt
              </span>
              {isPromptOpen ? <ChevronDown className="w-4 h-4 text-gray-400" /> : <ChevronRight className="w-4 h-4 text-gray-400" />}
            </button>
            
            {isPromptOpen && (
              <div className="p-3 bg-white border-t border-gray-200 animate-in slide-in-from-top-2 duration-200">
                <textarea
                  value={customPrompt}
                  onChange={(e) => onCustomPromptChange(e.target.value)}
                  placeholder="Describe your vision (e.g., 'White marble counters, gold fixtures...')"
                  className="w-full px-3 py-2 border border-gray-300 rounded-md focus:ring-1 focus:ring-blue-500 focus:border-blue-500 outline-none resize-y text-sm min-h-[80px]"
                  disabled={disabled}
                />
              </div>
            )}
          </div>
        </section>

        {/* Generate Button (Inline now, not floating absolute) */}
        <button
          onClick={onTransform}
          disabled={!uploadedImage || disabled}
          className="w-full group relative px-4 py-4 bg-gradient-to-r from-blue-600 to-indigo-600 text-white rounded-xl font-bold shadow-lg shadow-blue-500/25 hover:shadow-blue-500/40 hover:from-blue-700 hover:to-indigo-700 transition-all transform hover:-translate-y-0.5 disabled:opacity-50 disabled:cursor-not-allowed disabled:shadow-none overflow-hidden"
        >
          <div className="absolute inset-0 bg-white/20 translate-y-full group-hover:translate-y-0 transition-transform duration-300" />
          <div className="flex items-center justify-center gap-2 relative z-10">
            <Sparkles className="w-5 h-5 animate-pulse" />
            <span>Generate Design</span>
          </div>
        </button>

      </div>
    </div>
  );
}
