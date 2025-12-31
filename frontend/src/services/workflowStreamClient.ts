const API_BASE_URL = import.meta.env.VITE_API_URL || '';

export interface WorkflowEvent {
  type: 'start' | 'connect' | 'step_start' | 'step_complete' | 'progress' | 'complete' | 'error' | 'done';
  step?: string;
  message?: string;
  data?: any;
  percent?: number;
  error?: string;
  report?: any;
  mode?: string;
  total_steps?: number;
}

/**
 * Stream a workflow execution using Server-Sent Events (SSE).
 * Yields events as they arrive from the backend.
 * 
 * @param endpoint API endpoint (e.g., '/api/v1/workflows/fix-repair/stream')
 * @param payload Request payload (will be sent as JSON body)
 */
export async function* streamWorkflow(
  endpoint: string,
  payload: any
): AsyncGenerator<WorkflowEvent> {
  // Ensure endpoint starts with slash if not full URL
  const url = endpoint.startsWith('http') ? endpoint : `${API_BASE_URL}${endpoint}`;

  try {
    const response = await fetch(url, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(payload)
    });

    if (!response.ok) {
      const errorText = await response.text();
      let errorMessage = `HTTP Error ${response.status}`;
      try {
        const errorJson = JSON.parse(errorText);
        errorMessage = errorJson.detail || errorJson.error || errorMessage;
      } catch (e) {
        // ignore JSON parse error
      }
      throw new Error(errorMessage);
    }

    if (!response.body) {
      throw new Error('ReadableStream not supported in this browser.');
    }

    const reader = response.body.getReader();
    const decoder = new TextDecoder();
    
    let buffer = '';
    
    while (true) {
      const { done, value } = await reader.read();
      
      if (done) {
        break;
      }
      
      buffer += decoder.decode(value, { stream: true });
      
      // SSE messages are separated by double newline
      const parts = buffer.split('\n\n');
      buffer = parts.pop() || ''; // Keep incomplete part in buffer
      
      for (const part of parts) {
        if (part.trim() === '') continue;
        
        // SSE lines start with "data: "
        const lines = part.split('\n');
        for (const line of lines) {
          if (line.startsWith('data: ')) {
            const jsonStr = line.substring(6);
            try {
              const event = JSON.parse(jsonStr) as WorkflowEvent;
              yield event;
              
              if (event.type === 'done' || event.type === 'complete') {
                return;
              }
              if (event.type === 'error') {
                throw new Error(event.error || 'Unknown stream error');
              }
            } catch (e) {
              console.warn('Failed to parse SSE event:', jsonStr, e);
            }
          }
        }
      }
    }
  } catch (err: any) {
    yield {
      type: 'error',
      error: err.message || 'Network connection failed'
    };
    throw err;
  }
}
