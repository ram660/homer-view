/**
 * Custom hook for SSE chat streaming
 */
import { useState, useCallback } from 'react';
import { api, type ChatEvent, type RecommendationButton, type ProductData, type VideoAnalysis } from '../services/api';

export interface GeneratedImage {
  url: string;
  storage: string;
  type: string;
  title?: string;
}

export interface ChatMessage {
  id: string;
  type: 'user' | 'assistant';
  content: string;
  timestamp: Date;
  images?: string[];
  sources?: Array<{
    id: string;
    title: string;
    url?: string;
    section?: string;
    preview?: string;
    type: 'code' | 'document' | 'web';
  }>;
  recommendations?: {
    title?: string;
    buttons: RecommendationButton[];
  };
  products?: ProductData[];
  videos?: VideoAnalysis[];
  generatedImages?: GeneratedImage[];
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
  // Maintain session ID for context persistence across messages
  const [sessionId, setSessionId] = useState<string | null>(null);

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
      let accumulatedSources: Array<{ title: string; uri: string }> = [];

      // Use existing sessionId or projectId for context persistence
      const contextId = sessionId || projectId;
      for await (const event of api.streamChatMessage(userId, message, images, contextId)) {
        eventList.push(event);
        setEvents(prev => [...prev, event]);

        // Capture session_id from start event for context persistence
        if (event.type === 'start' && event.session_id) {
          setSessionId(event.session_id);
        }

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

        // Capture sources from various event types
        if (event.sources && Array.isArray(event.sources)) {
          accumulatedSources = [...accumulatedSources, ...event.sources];
        }

        // Handle streaming content events (real-time updates)
        if (event.type === 'content' && event.content) {
          setMessages(prev => {
            // Check if last message is an assistant message
            if (prev.length > 0 && prev[prev.length - 1].type === 'assistant') {
              // Update existing assistant message with accumulated content
              const updated = [...prev];
              updated[updated.length - 1] = {
                ...updated[updated.length - 1],
                content: event.content
              };
              return updated;
            } else {
              // Create new assistant message
              const assistantMessage: ChatMessage = {
                id: Date.now().toString(),
                type: 'assistant',
                content: event.content,
                timestamp: new Date()
              };
              return [...prev, assistantMessage];
            }
          });
        }

        if (event.type === 'assistant_response') {
          // Convert backend sources to frontend format
          const formattedSources = accumulatedSources.map((source, idx) => ({
            id: `source-${idx}`,
            title: source.title || 'Unknown Source',
            url: source.uri,
            type: 'web' as const,
            preview: undefined,
            section: undefined
          }));

          const assistantMessage: ChatMessage = {
            id: Date.now().toString(),
            type: 'assistant',
            content: event.message,
            timestamp: new Date(),
            sources: formattedSources.length > 0 ? formattedSources : undefined
          };
          setMessages(prev => [...prev, assistantMessage]);

          // Reset sources for next message
          accumulatedSources = [];
        }

        // Handle product analysis
        if (event.type === 'product_analyzed' && event.product) {
          // Attach product to the last assistant message
          setMessages(prev => {
            if (prev.length === 0) return prev;

            const updated = [...prev];
            const lastMessage = updated[updated.length - 1];

            if (lastMessage.type === 'assistant') {
              const existingProducts = lastMessage.products || [];
              updated[updated.length - 1] = {
                ...lastMessage,
                products: [...existingProducts, event.product]
              };
            }

            return updated;
          });
        }

        // Handle video analysis
        if (event.type === 'video_analyzed' && event.video) {
          // Attach video to the last assistant message
          setMessages(prev => {
            if (prev.length === 0) return prev;

            const updated = [...prev];
            const lastMessage = updated[updated.length - 1];

            if (lastMessage.type === 'assistant') {
              const existingVideos = lastMessage.videos || [];
              updated[updated.length - 1] = {
                ...lastMessage,
                videos: [...existingVideos, event.video]
              };
            }

            return updated;
          });
        }

        // Handle recommendation buttons
        if (event.type === 'recommendation_buttons' && event.buttons) {
          // Attach recommendations to the last assistant message
          setMessages(prev => {
            if (prev.length === 0) return prev;

            const updated = [...prev];
            const lastMessage = updated[updated.length - 1];

            if (lastMessage.type === 'assistant') {
              updated[updated.length - 1] = {
                ...lastMessage,
                recommendations: {
                  title: event.title,
                  buttons: event.buttons
                }
              };
            }

            return updated;
          });
        }

        // Handle generated images (both 'image' and 'generated_image' event types)
        if ((event.type === 'image' || event.type === 'generated_image') && (event.image || event.url)) {
          // Attach generated image to the last assistant message
          setMessages(prev => {
            if (prev.length === 0) return prev;

            const updated = [...prev];
            const lastMessage = updated[updated.length - 1];

            if (lastMessage.type === 'assistant') {
              const existingImages = lastMessage.generatedImages || [];
              
              // Handle both event formats
              const imageData = event.image || {
                url: event.url,
                storage: 'unknown',
                type: event.image_type || 'generated',
                title: event.title || event.caption
              };
              
              updated[updated.length - 1] = {
                ...lastMessage,
                generatedImages: [...existingImages, {
                  url: imageData.url || event.url,
                  storage: imageData.storage || 'unknown',
                  type: imageData.type || event.image_type || 'generated',
                  title: imageData.title || event.title || event.caption
                }]
              };
            }

            return updated;
          });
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
  }, [userId]); // sessionId is accessed via closure, no need to include in deps

  const clearUrgency = () => setUrgencyAssessment(null);
  const clearDamage = () => setDamageItems([]);
  const clearSession = () => {
    setSessionId(null);
    setMessages([]);
    setEvents([]);
  };

  return {
    messages,
    isStreaming,
    sendMessage,
    urgencyAssessment,
    clearUrgency,
    damageItems,
    clearDamage,
    clearSession,
    sessionId,
    events
  };
}
