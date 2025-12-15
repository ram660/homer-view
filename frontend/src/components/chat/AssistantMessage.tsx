/**
 * AssistantMessage - Display AI assistant messages with streaming support
 */

import React from 'react';
import { Message } from '../../types/chat';
import { Sparkles, Loader2 } from 'lucide-react';

interface AssistantMessageProps {
  message: Message;
}

const AssistantMessage: React.FC<AssistantMessageProps> = ({ message }) => {
  return (
    <div className="flex gap-3">
      {/* Avatar */}
      <div className="w-8 h-8 bg-gradient-to-br from-purple-500 to-pink-500 rounded-full flex items-center justify-center flex-shrink-0">
        <Sparkles className="w-5 h-5 text-white" />
      </div>
      
      <div className="max-w-[70%]">
        {/* Thinking indicator */}
        {message.thinkingMessage && (
          <div className="mb-2 flex items-center gap-2 text-sm text-gray-500">
            <Loader2 className="w-4 h-4 animate-spin" />
            <span>{message.thinkingMessage}</span>
          </div>
        )}
        
        {/* Content */}
        <div className="bg-white rounded-2xl rounded-tl-sm px-4 py-3 shadow-md border border-gray-100">
          {/* Generated Images */}
          {message.images && message.images.length > 0 && (
            <div className="mb-3 grid grid-cols-1 gap-2">
              {message.images.map((img, idx) => (
                <img
                  key={idx}
                  src={img}
                  alt={`Generated ${idx + 1}`}
                  className="rounded-lg w-full object-cover max-h-96"
                />
              ))}
            </div>
          )}

          {message.content ? (
            <div className="prose prose-sm max-w-none">
              <p className="whitespace-pre-wrap text-gray-800">{message.content}</p>
            </div>
          ) : !message.images || message.images.length === 0 ? (
            <div className="flex items-center gap-2 text-gray-400">
              <Loader2 className="w-4 h-4 animate-spin" />
              <span>Thinking...</span>
            </div>
          ) : null}

          {/* Streaming cursor */}
          {message.isStreaming && message.content && (
            <span className="inline-block w-2 h-4 bg-purple-500 ml-1 animate-pulse" />
          )}
        </div>
      </div>
    </div>
  );
};

export default AssistantMessage;

