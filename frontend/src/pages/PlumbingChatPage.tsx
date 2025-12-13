/**
 * PlumbingChatPage - Dedicated plumbing diagnostic chatbot
 * Multi-modal conversation with image upload and contextual memory
 */

import React, { useState, useRef, useEffect } from 'react';
import { Send, ImageIcon, X, Loader2, Wrench, AlertTriangle, CheckCircle } from 'lucide-react';
import { plumbingChatAPI, PlumbingMessage } from '../services/plumbingChatAPI';

interface PlumbingChatPageProps {
  onClose: () => void;
}

export const PlumbingChatPage: React.FC\u003cPlumbingChatPageProps\u003e = ({ onClose }) =\u003e {
  const [messages, setMessages] = useState\u003cPlumbingMessage[]\u003e([]);
  const [inputText, setInputText] = useState('');
  const [uploadedImages, setUploadedImages] = useState\u003cFile[]\u003e([]);
  const [isLoading, setIsLoading] = useState(false);
  const [sessionId, setSessionId] = useState\u003cstring | null\u003e(null);
  const [hasDiagnosis, setHasDiagnosis] = useState(false);
  const [hasRepairGuide, setHasRepairGuide] = useState(false);
  const messagesEndRef = useRef\u003cHTMLDivElement\u003e(null);
  const fileInputRef = useRef\u003cHTMLInputElement\u003e(null);

  // Auto-scroll to bottom
  useEffect(() =\u003e {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  // Start session on mount
  useEffect(() =\u003e {
    const initSession = async () =\u003e {
      try {
        const session = await plumbingChatAPI.startSession('user-' + Date.now());
        setSessionId(session.session_id);
        
        // Welcome message
        setMessages([{
          role: 'assistant',
          content: `👋 Hi! I'm PlumbMate, your plumbing diagnostic assistant.

I can help you diagnose and fix plumbing issues! Just:
1. Describe the problem
2. Upload photos (very helpful!)
3. I'll ask questions to diagnose
4. Get step-by-step repair guidance OR know when to call a pro

What plumbing issue are you facing?`,
          timestamp: Date.now()
        }]);
      } catch (error) {
        console.error('Failed to start session:', error);
      }
    };

    initSession();
  }, []);

  const handleImageUpload = (e: React.ChangeEvent\u003cHTMLInputElement\u003e) =\u003e {
    const files = Array.from(e.target.files || []);
    setUploadedImages(prev =\u003e [...prev, ...files]);
  };

  const removeImage = (index: number) =\u003e {
    setUploadedImages(prev =\u003e prev.filter((_, i) =\u003e i !== index));
  };

  const handleSendMessage = async () =\u003e {
    if (!inputText.trim() && uploadedImages.length === 0) return;
    if (!sessionId) return;

    // Add user message
    const userMessage: PlumbingMessage = {
      role: 'user',
      content: inputText,
      images: uploadedImages.map(file =\u003e URL.createObjectURL(file)),
      timestamp: Date.now()
    };

    setMessages(prev =\u003e [...prev, userMessage]);
    setInputText('');
    const imagesToSend = [...uploadedImages];
    setUploadedImages([]);
    setIsLoading(true);

    try {
      const response = await plumbingChatAPI.sendMessage(
        sessionId,
        inputText,
        imagesToSend
      );

      // Add assistant response
      setMessages(prev =\u003e [...prev, {
        role: 'assistant',
        content: response.response,
        timestamp: Date.now()
      }]);

      setHasDiagnosis(response.has_diagnosis);
      setHasRepairGuide(response.has_repair_guide);

    } catch (error) {
      console.error('Send message error:', error);
      setMessages(prev =\u003e [...prev, {
        role: 'assistant',
        content: `❌ Sorry, I encountered an error. Please try again.`,
        timestamp: Date.now()
      }]);
    } finally {
      setIsLoading(false);
    }
  };

  const handleKeyPress = (e: React.KeyboardEvent) =\u003e {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSendMessage();
    }
  };

  return (
    \u003cdiv className="fixed inset-0 z-50 bg-black/50 flex items-center justify-center p-4"\u003e
      \u003cdiv className="bg-white rounded-2xl shadow-2xl w-full max-w-4xl h-[90vh] flex flex-col overflow-hidden"\u003e
        {/* Header */}
        \u003cdiv className="bg-gradient-to-r from-blue-500 to-blue-600 px-6 py-4 flex items-center justify-between"\u003e
          \u003cdiv className="flex items-center gap-3"\u003e
            \u003cdiv className="w-12 h-12 bg-white/20 rounded-xl flex items-center justify-center"\u003e
              \u003cWrench className="w-7 h-7 text-white" /\u003e
            \u003c/div\u003e
            \u003cdiv\u003e
              \u003ch2 className="text-xl font-bold text-white"\u003ePlumbMate AI\u003c/h2\u003e
              \u003cp className="text-sm text-blue-100"\u003ePlumbing Diagnostic Assistant\u003c/p\u003e
            \u003c/div\u003e
          \u003c/div\u003e

          {/* Status Indicators */}
          \u003cdiv className="flex items-center gap-3"\u003e
            {hasDiagnosis && (
              \u003cdiv className="flex items-center gap-2 bg-white/20 px-3 py-1 rounded-full"\u003e
                \u003cCheckCircle className="w-4 h-4 text-green-300" /\u003e
                \u003cspan className="text-sm text-white"\u003eDiagnosed\u003c/span\u003e
              \u003c/div\u003e
            )}
            {hasRepairGuide && (
              \u003cdiv className="flex items-center gap-2 bg-white/20 px-3 py-1 rounded-full"\u003e
                \u003cCheckCircle className="w-4 h-4 text-green-300" /\u003e
                \u003cspan className="text-sm text-white"\u003eGuide Ready\u003c/span\u003e
              \u003c/div\u003e
            )}
            \u003cbutton 
              onClick={onClose}
              className="text-white hover:bg-white/20 p-2 rounded-lg transition"\u003e
              \u003cX className="w-6 h-6" /\u003e
            \u003c/button\u003e
          \u003c/div\u003e
        \u003c/div\u003e

        {/* Messages */}
        \u003cdiv className="flex-1 overflow-y-auto p-6 space-y-4 bg-gray-50"\u003e
          {messages.map((msg, idx) =\u003e (
            \u003cdiv
              key={idx}
              className={`flex ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}
            \u003e
              \u003cdiv
                className={`max-w-[80%] rounded-2xl px-4 py-3 ${
                  msg.role === 'user'
                    ? 'bg-blue-500 text-white'
                    : 'bg-white shadow-sm border border-gray-200'
                }`}
              \u003e
                {msg.images && msg.images.length \u003e 0 && (
                  \u003cdiv className="grid grid-cols-2 gap-2 mb-2"\u003e
                    {msg.images.map((img, imgIdx) =\u003e (
                      \u003cimg
                        key={imgIdx}
                        src={img}
                        alt="Uploaded"
                        className="rounded-lg w-full object-cover"
                      /\u003e
                    ))}
                  \u003c/div\u003e
                )}
                \u003cp className="whitespace-pre-wrap"\u003e{msg.content}\u003c/p\u003e
              \u003c/div\u003e
            \u003c/div\u003e
          ))}
          
          {isLoading && (
            \u003cdiv className="flex justify-start"\u003e
              \u003cdiv className="bg-white shadow-sm border border-gray-200 rounded-2xl px-4 py-3 flex items-center gap-2"\u003e
                \u003cLoader2 className="w-4 h-4 animate-spin text-blue-500" /\u003e
                \u003cspan className="text-gray-600"\u003eAnalyzing...\u003c/span\u003e
              \u003c/div\u003e
            \u003c/div\u003e
          )}
          
          \u003cdiv ref={messagesEndRef} /\u003e
        \u003c/div\u003e

        {/* Input Area */}
        \u003cdiv className="bg-white border-t border-gray-200 p-4"\u003e
          {/* Image Preview */}
          {uploadedImages.length \u003e 0 && (
            \u003cdiv className="mb-3 flex gap-2 flex-wrap"\u003e
              {uploadedImages.map((file, idx) =\u003e (
                \u003cdiv key={idx} className="relative"\u003e
                  \u003cimg
                    src={URL.createObjectURL(file)}
                    alt="Preview"
                    className="w-20 h-20 object-cover rounded-lg"
                  /\u003e
                  \u003cbutton
                    onClick={() =\u003e removeImage(idx)}
                    className="absolute -top-2 -right-2 bg-red-500 text-white rounded-full p-1 shadow-lg"
                  \u003e
                    \u003cX className="w-3 h-3" /\u003e
                  \u003c/button\u003e
                \u003c/div\u003e
              ))}
            \u003c/div\u003e
          )}

          {/* Input */}
          \u003cdiv className="flex gap-2"\u003e
            \u003cinput
              ref={fileInputRef}
              type="file"
              accept="image/*"
              multiple
              onChange={handleImageUpload}
              className="hidden"
            /\u003e
            
            \u003cbutton
              onClick={() =\u003e fileInputRef.current?.click()}
              className="p-3 bg-gray-100 hover:bg-gray-200 rounded-xl transition"
            \u003e
              \u003cImageIcon className="w-5 h-5 text-gray-600" /\u003e
            \u003c/button\u003e

            \u003ctextarea
              value={inputText}
              onChange={(e) =\u003e setInputText(e.target.value)}
              onKeyPress={handleKeyPress}
              placeholder="Describe your plumbing issue..."
              className="flex-1 resize-none border border-gray-300 rounded-xl px-4 py-3 focus:outline-none focus:ring-2 focus:ring-blue-500"
              rows={2}
              disabled={isLoading}
            /\u003e

            \u003cbutton
              onClick={handleSendMessage}
              disabled={isLoading || (!inputText.trim() && uploadedImages.length === 0)}
              className="p-3 bg-blue-500 hover:bg-blue-600 disabled:bg-gray-300 text-white rounded-xl transition"
            \u003e
              \u003cSend className="w-5 h-5" /\u003e
            \u003c/button\u003e
          \u003c/div\u003e
        \u003c/div\u003e
      \u003c/div\u003e
    \u003c/div\u003e
  );
};
