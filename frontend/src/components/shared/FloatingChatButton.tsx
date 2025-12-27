/**
 * FloatingChatButton - Always-accessible chat button
 * Appears as a floating action button in bottom-right corner
 */

import React from 'react';
import { MessageCircle, Wrench } from 'lucide-react';

interface FloatingChatButtonProps {
  onClick: () => void;
}

export const FloatingChatButton: React.FC<FloatingChatButtonProps> = ({ onClick }) => {
  return (
    <button
      onClick={onClick}
      className="fixed bottom-6 right-6 z-50 group"
      aria-label="Open plumbing chatbot"
    >
      {/* Main Button */}
      <div className="w-16 h-16 bg-gradient-to-br from-blue-500 to-blue-600 rounded-full shadow-2xl flex items-center justify-center hover:shadow-blue-500/50 hover:scale-110 transition-all duration-300 cursor-pointer">
        <Wrench className="w-8 h-8 text-white" />
      </div>

      {/* Pulse Animation */}
      <div className="absolute inset-0 w-16 h-16 bg-blue-400 rounded-full animate-ping opacity-20"></div>

      {/* Tooltip */}
      <div className="absolute right-20 top-1/2 -translate-y-1/2 bg-gray-900 text-white px-4 py-2 rounded-lg opacity-0 group-hover:opacity-100 transition-opacity duration-200 whitespace text-sm font-medium shadow-lg">
        Ask PlumbMate
      </div>
    </button>
  );
};
