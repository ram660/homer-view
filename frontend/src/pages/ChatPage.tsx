/**
 * ChatPage - Modern Multimodal Chat Interface for HomeView AI
 *
 * Features:
 * - Streaming responses with SSE
 * - Image upload and analysis
 * - Image generation from text prompts
 * - Multi-turn conversations with context
 * - Session management and persistence
 * - Thinking indicators
 * - Mobile responsive
 */

import React, { useState, useRef, useEffect } from 'react';
import { Sparkles } from 'lucide-react';
import MessageList from '../components/chat/MessageList';
import InputArea from '../components/chat/InputArea';
import { Message, ChatSession } from '../types/chat';
import { chatAPI } from '../services/chatAPI';

const ChatPage: React.FC = () => {
  const [messages, setMessages] = useState<Message[]>([]);
  const [inputText, setInputText] = useState('');
  const [uploadedImages, setUploadedImages] = useState<File[]>([]);
  const [isStreaming, setIsStreaming] = useState(false);
  const [sessionId, setSessionId] = useState<string | null>(null);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  // Auto-scroll to bottom
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  // Initial greeting
  useEffect(() => {
    const greeting: Message = {
      id: 'greeting',
      role: 'assistant',
      content: `👋 Hi! I'm HomeView AI, your home improvement assistant.

I can help you with:
- 🔍 Damage assessment and inspection
- 📝 DIY guides and instructions
- 🎨 Room design transformations
- 👷 Professional contractor advice

What can I help you with today?`,
      timestamp: Date.now(),
    };
    setMessages([greeting]);
  }, []);

  const handleSendMessage = async () => {
    if (!inputText.trim() && uploadedImages.length === 0) return;

    // Add user message
    const userMessage: Message = {
      id: `user-${Date.now()}`,
      role: 'user',
      content: inputText,
      images: uploadedImages.map(file => URL.createObjectURL(file)),
      timestamp: Date.now(),
    };

    setMessages(prev => [...prev, userMessage]);
    setInputText('');
    const imagesToSend = [...uploadedImages];
    setUploadedImages([]);
    setIsStreaming(true);

    try {
      // Create assistant message placeholder
      const assistantMessageId = `assistant-${Date.now()}`;
      const assistantMessage: Message = {
        id: assistantMessageId,
        role: 'assistant',
        content: '',
        timestamp: Date.now(),
        isStreaming: true,
      };
      setMessages(prev => [...prev, assistantMessage]);

      // Stream response
      await chatAPI.streamChat(
        inputText,
        imagesToSend,
        sessionId,
        {
          onStart: (newSessionId) => {
            setSessionId(newSessionId);
          },
          onThinking: (message) => {
            setMessages(prev =>
              prev.map(msg =>
                msg.id === assistantMessageId
                  ? { ...msg, thinkingMessage: message }
                  : msg
              )
            );
          },
          onContent: (content) => {
            setMessages(prev =>
              prev.map(msg =>
                msg.id === assistantMessageId
                  ? {
                      ...msg,
                      content:
                        // If backend sends multiple content events, append unless the new
                        // content is clearly a full replacement.
                        msg.content && !content.startsWith(msg.content)
                          ? `${msg.content}\n\n${content}`
                          : content,
                      thinkingMessage: undefined,
                    }
                  : msg
              )
            );
          },
          onImage: (imageUrl, caption) => {
            // Add generated image to assistant message
            setMessages(prev =>
              prev.map(msg =>
                msg.id === assistantMessageId
                  ? {
                      ...msg,
                      images: [...(msg.images || []), imageUrl],
                      thinkingMessage: undefined,
                    }
                  : msg
              )
            );
          },
          onDone: () => {
            setMessages(prev =>
              prev.map(msg =>
                msg.id === assistantMessageId
                  ? { ...msg, isStreaming: false }
                  : msg
              )
            );
            setIsStreaming(false);
          },
          onError: (error) => {
            console.error('Stream error:', error);
            setMessages(prev =>
              prev.map(msg =>
                msg.id === assistantMessageId
                  ? { ...msg, content: `❌ Error: ${error}`, isStreaming: false }
                  : msg
              )
            );
            setIsStreaming(false);
          },
        }
      );
    } catch (error) {
      console.error('Send message error:', error);
      setIsStreaming(false);
    }
  };

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSendMessage();
    }
  };

  return (
    <div className="flex flex-col h-screen bg-gradient-to-br from-gray-50 to-gray-100">
      {/* Header */}
      <div className="bg-white border-b border-gray-200 px-6 py-4 shadow-sm">
        <div className="max-w-4xl mx-auto flex items-center gap-3">
          <div className="w-10 h-10 bg-gradient-to-br from-purple-500 to-pink-500 rounded-xl flex items-center justify-center">
            <Sparkles className="w-6 h-6 text-white" />
          </div>
          <div>
            <h1 className="text-xl font-bold text-gray-900">HomeView AI</h1>
            <p className="text-sm text-gray-500">Your AI Home Improvement Assistant</p>
          </div>
        </div>
      </div>

      {/* Messages */}
      <div className="flex-1 overflow-y-auto">
        <div className="max-w-4xl mx-auto px-6 py-8">
          <MessageList messages={messages} />
          <div ref={messagesEndRef} />
        </div>
      </div>

      {/* Input Area */}
      <div className="bg-white border-t border-gray-200 px-6 py-4">
        <div className="max-w-4xl mx-auto">
          <InputArea
            inputText={inputText}
            setInputText={setInputText}
            uploadedImages={uploadedImages}
            setUploadedImages={setUploadedImages}
            isStreaming={isStreaming}
            onSend={handleSendMessage}
            onKeyPress={handleKeyPress}
          />
        </div>
      </div>
    </div>
  );
};

export default ChatPage;

