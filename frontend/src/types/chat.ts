/**
 * Type definitions for chat system
 */

export interface Message {
  id: string;
  role: 'user' | 'assistant' | 'system';
  content: string;
  images?: string[];  // URLs or base64
  timestamp: number;
  isStreaming?: boolean;
  thinkingMessage?: string;
}

export interface ChatSession {
  session_id: string;
  messages: Message[];
  created_at: number;
  updated_at: number;
}

export interface StreamCallbacks {
  onStart?: (sessionId: string) => void;
  onThinking?: (message: string) => void;
  onContent?: (content: string) => void;
  onImage?: (url: string, caption?: string) => void;
  onDone?: () => void;
  onError?: (error: string) => void;
}

