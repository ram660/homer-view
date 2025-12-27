/**
 * Plumbing Chat API Service
 * Handles communication with PlumbingDiagnosticAgent backend
 */

// Use relative path in development to leverage Vite proxy (avoids CORS)
const API_BASE = import.meta.env.VITE_API_URL?.replace('/api/v1', '') || '';

export interface PlumbingMessage {
  role: 'user' | 'assistant';
  content: string;
  images?: string[];
  timestamp: number;
}

export interface PlumbingSession {
  session_id: string;
  current_state: string;
  has_diagnosis: boolean;
  has_repair_guide: boolean;
}

export const plumbingChatAPI = {
  /**
   * Start a new plumbing chat session
   */
  async startSession(userId: string): Promise<PlumbingSession> {
    const response = await fetch(`${API_BASE}/api/v1/plumbing/session/start`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ user_id: userId })
    });

    if (!response.ok) {
      throw new Error('Failed to start session');
    }

    return response.json();
  },

  /**
   * Send message to plumbing chatbot
   */
  async sendMessage(
    sessionId: string,
    message: string,
    images?: File[]
  ): Promise<{ response: string; has_diagnosis: boolean; has_repair_guide: boolean }> {
    const formData = new FormData();
    formData.append('session_id', sessionId);
    formData.append('message', message);

    if (images) {
      images.forEach((img, idx) => {
        formData.append('images', img);
      });
    }

    const response = await fetch(`${API_BASE}/api/v1/plumbing/message`, {
      method: 'POST',
      body: formData
    });

    if (!response.ok) {
      throw new Error('Failed to send message');
    }

    return response.json();
  },

  /**
   * Get repair guide once diagnosis is complete
   */
  async getRepairGuide(sessionId: string) {
    const response = await fetch(`${API_BASE}/api/v1/plumbing/repair-guide/${sessionId}`, {
      method: 'POST'
    });

    if (!response.ok) {
      throw new Error('Failed to get repair guide');
    }

    return response.json();
  },

  /**
   * Get safety assessment
   */
  async getSafetyAssessment(sessionId: string) {
    const response = await fetch(`${API_BASE}/api/v1/plumbing/safety-assessment/${sessionId}`, {
      method: 'POST'
    });

    if (!response.ok) {
      throw new Error('Failed to get safety assessment');
    }

    return response.json();
  }
};
