/**
 * InputArea - Chat input with image upload support
 */

import React, { useRef } from 'react';
import { Send, Image as ImageIcon, X } from 'lucide-react';

interface InputAreaProps {
  inputText: string;
  setInputText: (text: string) => void;
  uploadedImages: File[];
  setUploadedImages: (images: File[]) => void;
  isStreaming: boolean;
  onSend: () => void;
  onKeyPress: (e: React.KeyboardEvent) => void;
}

const InputArea: React.FC<InputAreaProps> = ({
  inputText,
  setInputText,
  uploadedImages,
  setUploadedImages,
  isStreaming,
  onSend,
  onKeyPress,
}) => {
  const fileInputRef = useRef<HTMLInputElement>(null);

  const handleImageSelect = (e: React.ChangeEvent<HTMLInputElement>) => {
    const files = Array.from(e.target.files || []);
    setUploadedImages([...uploadedImages, ...files]);
  };

  const removeImage = (index: number) => {
    setUploadedImages(uploadedImages.filter((_, i) => i !== index));
  };

  return (
    <div className="space-y-3">
      {/* Image Previews */}
      {uploadedImages.length > 0 && (
        <div className="flex flex-wrap gap-2">
          {uploadedImages.map((file, idx) => (
            <div key={idx} className="relative group">
              <img
                src={URL.createObjectURL(file)}
                alt={`Upload ${idx + 1}`}
                className="w-20 h-20 object-cover rounded-lg border-2 border-gray-200"
              />
              <button
                onClick={() => removeImage(idx)}
                className="absolute -top-2 -right-2 w-6 h-6 bg-red-500 text-white rounded-full flex items-center justify-center opacity-0 group-hover:opacity-100 transition-opacity"
              >
                <X className="w-4 h-4" />
              </button>
            </div>
          ))}
        </div>
      )}

      {/* Input Row */}
      <div className="flex items-end gap-2">
        {/* Hidden file input */}
        <input
          ref={fileInputRef}
          type="file"
          accept="image/*"
          multiple
          onChange={handleImageSelect}
          className="hidden"
        />

        {/* Image upload button */}
        <button
          onClick={() => fileInputRef.current?.click()}
          disabled={isStreaming}
          className="p-3 bg-gray-100 hover:bg-gray-200 disabled:bg-gray-50 disabled:cursor-not-allowed rounded-lg transition-colors flex-shrink-0"
          title="Upload images"
        >
          <ImageIcon className="w-5 h-5 text-gray-600" />
        </button>

        {/* Text input */}
        <textarea
          value={inputText}
          onChange={(e) => setInputText(e.target.value)}
          onKeyPress={onKeyPress}
          placeholder="Ask about home repairs, design ideas, or upload images for analysis..."
          disabled={isStreaming}
          rows={1}
          className="flex-1 px-4 py-3 bg-white border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-purple-500 focus:border-transparent resize-none disabled:bg-gray-50 disabled:cursor-not-allowed"
          style={{
            minHeight: '48px',
            maxHeight: '120px',
          }}
        />

        {/* Send button */}
        <button
          onClick={onSend}
          disabled={isStreaming || (!inputText.trim() && uploadedImages.length === 0)}
          className="p-3 bg-gradient-to-br from-purple-500 to-pink-500 hover:from-purple-600 hover:to-pink-600 disabled:from-gray-300 disabled:to-gray-400 text-white rounded-lg transition-all flex-shrink-0 disabled:cursor-not-allowed"
          title="Send message"
        >
          {isStreaming ? (
            <div className="w-5 h-5 border-2 border-white border-t-transparent rounded-full animate-spin" />
          ) : (
            <Send className="w-5 h-5" />
          )}
        </button>
      </div>
    </div>
  );
};

export default InputArea;

