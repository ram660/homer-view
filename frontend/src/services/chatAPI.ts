/**
 * Chat API Service - SSE Streaming
 */

import { StreamCallbacks, ChatSession } from '../types/chat';
import { parseSSEStream } from '../utils/sseParser';

// Use relative path in development to leverage Vite proxy (avoids CORS)
const API_BASE_URL = import.meta.env.VITE_API_URL?.replace('/api/v1', '') || '';

class ChatAPI {
  /**
   * Stream chat response using Server-Sent Events (SSE)
   */
  async streamChat(
    message: string,
    images: File[],
    sessionId: string | null,
    callbacks: StreamCallbacks
  ): Promise<void> {
    try {
      // Prepare form data
      const formData = new FormData();
      formData.append('message', message);

      if (sessionId) {
        formData.append('session_id', sessionId);
      }

      // Add images
      images.forEach((image, index) => {
        formData.append('images', image);
      });

      // Make request
      const response = await fetch(`${API_BASE_URL}/api/v1/chat/stream`, {
        method: 'POST',
        body: formData,
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      // Parse SSE stream using shared utility
      for await (const sseEvent of parseSSEStream(response)) {
        const event = sseEvent.data;

        switch (event.type) {
          case 'start':
            callbacks.onStart?.(event.session_id);
            break;

          case 'intent_detected':
            // Optional UX: show router decision as a thinking update.
            callbacks.onThinking?.(
              `Routing: ${event.domain || 'general'} • ${event.intent || 'general_qa'} • risk: ${event.safety_risk || 'low'}`
            );
            break;

          case 'thinking':
            callbacks.onThinking?.(event.message);
            break;

          case 'content':
            callbacks.onContent?.(event.content);
            break;

          case 'assistant_response':
            // Back-compat with older backend event names.
            callbacks.onContent?.(event.message);
            break;

          case 'urgency_assessment':
            // Render a human-readable summary into the chat.
            callbacks.onContent?.(
              `**Urgency:** ${String(event.urgency_level || '').replace('_', ' ')}\n\n` +
              (event.immediate_action ? `**Do this now:** ${event.immediate_action}\n\n` : '') +
              (event.reasoning ? `${event.reasoning}\n\n` : '')
            );
            break;

          case 'image':
            callbacks.onImage?.(event.url, event.caption);
            break;

          case 'done':
            callbacks.onDone?.();
            break;

          case 'error':
            callbacks.onError?.(event.error);
            break;
        }
      }

      callbacks.onComplete?.();
    } catch (error) {
      console.error('Stream error:', error);
      callbacks.onError?.(error instanceof Error ? error.message : 'Unknown error');
    }
  }

  /**
   * Get session history
   */
  async getSession(sessionId: string): Promise<ChatSession> {
    const response = await fetch(`${API_BASE_URL}/api/v1/chat/sessions/${sessionId}`);

    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`);
    }

    return response.json();
  }

  /**
   * Delete session
   */
  async deleteSession(sessionId: string): Promise<void> {
    const response = await fetch(`${API_BASE_URL}/api/v1/chat/sessions/${sessionId}`, {
      method: 'DELETE',
    });

    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`);
    }
  }
}

export const chatAPI = new ChatAPI();

