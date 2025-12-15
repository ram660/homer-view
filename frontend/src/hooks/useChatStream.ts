/**
 * Custom hook for SSE chat streaming
 */
import { useState, useCallback } from 'react';
import { api, type ChatEvent } from '../services/api';

export interface ChatMessage {
  id: string;
  type: 'user' | 'assistant';
  content: string;
  timestamp: Date;
  images?: string[];
}

export interface UrgencyAssessment {
  urgency_level: string;
  safety_category?: string;
  reasoning: string;
  immediate_action?: string;
  red_flags?: string[];
}

export interface DamageItem {
  category: string;
  severity: string;
  location: string;
  description: string;
  confidence: number;
}

export function useChatStream(userId: string) {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [isStreaming, setIsStreaming] = useState(false);
  const [urgencyAssessment, setUrgencyAssessment] = useState<UrgencyAssessment | null>(null);
  const [damageItems, setDamageItems] = useState<DamageItem[]>([]);
  const [events, setEvents] = useState<ChatEvent[]>([]);

  const sendMessage = useCallback(async (
    message: string,
    images?: File[],
    projectId?: string
  ) => {
    setIsStreaming(true);
    setUrgencyAssessment(null);
    setDamageItems([]);
    
    // Add user message immediately
    const userMessage: ChatMessage = {
      id: Date.now().toString(),
      type: 'user',
      content: message,
      timestamp: new Date(),
      images: images?.map(img => URL.createObjectURL(img))
    };
    setMessages(prev => [...prev, userMessage]);

    try {
      const eventList: ChatEvent[] = [];
      
      for await (const event of api.streamChatMessage(userId, message, images, projectId)) {
        eventList.push(event);
        setEvents(prev => [...prev, event]);

        // Handle specific event types
        if (event.type === 'urgency_assessment') {
          setUrgencyAssessment({
            urgency_level: event.urgency_level,
            safety_category: event.safety_category,
            reasoning: event.reasoning,
            immediate_action: event.immediate_action,
            red_flags: event.red_flags
          });
        }

        if (event.type === 'damage_assessment' && event.damages) {
          setDamageItems(event.damages);
        }

        if (event.type === 'assistant_response') {
          const assistantMessage: ChatMessage = {
            id: Date.now().toString(),
            type: 'assistant',
            content: event.message,
            timestamp: new Date()
          };
          setMessages(prev => [...prev, assistantMessage]);
        }
      }
    } catch (error) {
      console.error('Chat stream error:', error);
      const errorMessage: ChatMessage = {
        id: Date.now().toString(),
        type: 'assistant',
        content: 'Sorry, I encountered an error processing your request.',
        timestamp: new Date()
      };
      setMessages(prev => [...prev, errorMessage]);
    } finally {
      setIsStreaming(false);
    }
  }, [userId]);

  const clearUrgency = () => setUrgencyAssessment(null);
  const clearDamage = () => setDamageItems([]);

  return {
    messages,
    isStreaming,
    sendMessage,
    urgencyAssessment,
    clearUrgency,
    damageItems,
    clearDamage,
    events
  };
}
