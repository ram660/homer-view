/**
 * ADK API Service
 * 
 * Client-side service for interacting with ADK workflow endpoints.
 * Handles SSE streaming and HITL confirmations.
 */

const API_BASE = import.meta.env.VITE_API_URL || 'http://localhost:8000';

export interface ADKStreamEvent {
  type: string;
  [key: string]: any;
}

export interface SessionState {
  session_id: string;
  project_id: string;
  current_phase: string;
  project_type: string;
  user_prompt: string;
  created_at: string;
  updated_at: string;
  dimensions?: any;
  compliance_findings?: any[];
  safety_hazards?: any[];
  design_artifacts?: any[];
  bill_of_materials?: any[];
  purchase_orders?: any[];
}

export class ADKService {
  /**
   * Start a new ADK guide workflow with streaming updates
   */
  static startGuide(
    userId: string,
    projectType: string,
    userPrompt: string,
    images: File[],
    options: {
      zipCode?: string;
      budgetCap?: number;
      onEvent: (event: ADKStreamEvent) => void;
      onError?: (error: Error) => void;
      onComplete?: () => void;
    }
  ): () => void {
    let aborted = false;
    
    const formData = new FormData();
    formData.append('user_id', userId);
    formData.append('project_type', projectType);
    formData.append('user_prompt', userPrompt);
    
    if (options.zipCode) {
      formData.append('zip_code', options.zipCode);
    }
    
    if (options.budgetCap) {
      formData.append('budget_cap_cad', options.budgetCap.toString());
    }
    
    images.forEach((image) => {
      formData.append('images', image);
    });

    // Use fetch with streaming for SSE (EventSource doesn't support POST)
    fetch(`${API_BASE}/api/v1/adk/guide/start`, {
      method: 'POST',
      body: formData,
    })
      .then(async (response) => {
        if (!response.ok) {
          throw new Error(`HTTP error! status: ${response.status}`);
        }

        if (!response.body) {
          throw new Error('No response body');
        }

        const reader = response.body.getReader();
        const decoder = new TextDecoder();
        let buffer = '';

        while (!aborted) {
          const { done, value } = await reader.read();
          
          if (done) {
            if (options.onComplete) {
              options.onComplete();
            }
            break;
          }

          buffer += decoder.decode(value, { stream: true });
          const lines = buffer.split('\n');
          
          // Keep the last incomplete line in the buffer
          buffer = lines.pop() || '';

          for (const line of lines) {
            if (line.startsWith('data: ')) {
              const data = line.slice(6); // Remove 'data: ' prefix
              
              if (data === '[DONE]') {
                if (options.onComplete) {
                  options.onComplete();
                }
                return;
              }

              try {
                const event: ADKStreamEvent = JSON.parse(data);
                options.onEvent(event);
                
                // Check for workflow completion
                if (event.type === 'workflow_complete' || event.type === 'error') {
                  if (options.onComplete) {
                    options.onComplete();
                  }
                  return;
                }
              } catch (err) {
                console.error('Failed to parse SSE event:', data, err);
              }
            }
          }
        }
      })
      .catch((error) => {
        if (!aborted) {
          console.error('SSE streaming error:', error);
          if (options.onError) {
            options.onError(error);
          }
        }
      });

    // Return cleanup function
    return () => {
      aborted = true;
    };
  }

  /**
   * Get session state from Firestore
   */
  static async getSessionState(sessionId: string): Promise<SessionState> {
    const response = await fetch(`${API_BASE}/api/v1/adk/sessions/${sessionId}`);
    
    if (!response.ok) {
      throw new Error(`Failed to get session: ${response.statusText}`);
    }
    
    return response.json();
  }

  /**
   * Confirm HITL action (approve/reject)
   */
  static async confirmHITL(
    sessionId: string,
    action: 'approve' | 'reject',
    orderId: string,
    signature?: string
  ): Promise<{ status: string; approved: boolean }> {
    const response = await fetch(`${API_BASE}/api/v1/adk/sessions/${sessionId}/confirm`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        action,
        order_id: orderId,
        user_signature: signature,
      }),
    });

    if (!response.ok) {
      throw new Error(`HITL confirmation failed: ${response.statusText}`);
    }

    return response.json();
  }

  /**
   * Delete a session
   */
  static async deleteSession(sessionId: string): Promise<void> {
    const response = await fetch(`${API_BASE}/api/v1/adk/sessions/${sessionId}`, {
      method: 'DELETE',
    });

    if (!response.ok) {
      throw new Error(`Failed to delete session: ${response.statusText}`);
    }
  }

  /**
   * List user's sessions
   */
  static async listUserSessions(
    userId: string,
    limit: number = 50
  ): Promise<{ sessions: SessionState[]; count: number }> {
    const response = await fetch(
      `${API_BASE}/api/v1/adk/sessions/user/${userId}?limit=${limit}`
    );

    if (!response.ok) {
      throw new Error(`Failed to list sessions: ${response.statusText}`);
    }

    return response.json();
  }
}

export default ADKService;
