/**
 * Server-Sent Events (SSE) Parser Utility
 * 
 * Provides shared SSE parsing logic for all streaming hooks.
 * Eliminates duplicate parsing code across useDIYStreaming, useTransformation, and useChatStream.
 */

/**
 * SSE Event structure
 */
export interface SSEEvent<T = any> {
  type: string;
  data: T;
  event?: string;
}

/**
 * SSE Parser options
 */
export interface SSEParserOptions {
  /**
   * Called for each parsed event
   */
  onEvent: (event: SSEEvent) => void;
  
  /**
   * Called when stream completes
   */
  onComplete?: () => void;
  
  /**
   * Called on error
   */
  onError?: (error: Error) => void;
  
  /**
   * AbortController signal for cancellation
   */
  signal?: AbortSignal;
}

/**
 * Parse a single SSE message into an event
 * 
 * Handles both single-line and multi-line data fields.
 * 
 * @param message - Raw SSE message string
 * @returns Parsed SSE event or null if invalid
 */
export function parseSSEMessage(message: string): SSEEvent | null {
  if (!message.trim()) return null;

  const lines = message.split(/\r?\n/);
  let eventType = 'message';
  let data = '';

  for (const line of lines) {
    if (line.startsWith('event:')) {
      eventType = line.substring(6).trim();
    } else if (line.startsWith('data:')) {
      const chunk = line.substring(5).trimStart();
      data = data ? `${data}\n${chunk}` : chunk;
    }
  }

  if (!data) return null;

  try {
    const parsedData = JSON.parse(data);
    
    // If the data has a 'type' field, use it as the event type
    // This handles cases where the SSE event is generic but payload has specific type
    const finalEventType = parsedData.type || eventType;
    
    return {
      type: finalEventType,
      data: parsedData,
      event: eventType
    };
  } catch (e) {
    console.error('Error parsing SSE data:', e, data);
    return null;
  }
}

/**
 * Parse an SSE stream from a Response body
 * 
 * Async generator that yields parsed events as they arrive.
 * 
 * @param response - Fetch Response object with SSE stream
 * @param signal - Optional AbortSignal for cancellation
 * @yields Parsed SSE events
 */
export async function* parseSSEStream(
  response: Response,
  signal?: AbortSignal
): AsyncGenerator<SSEEvent, void, unknown> {
  const reader = response.body?.getReader();
  if (!reader) {
    throw new Error('No response body');
  }

  const decoder = new TextDecoder();
  let buffer = '';

  try {
    while (true) {
      // Check for cancellation
      if (signal?.aborted) {
        reader.cancel();
        break;
      }

      const { done, value } = await reader.read();

      if (done) {
        break;
      }

      buffer += decoder.decode(value, { stream: true });

      // Process complete SSE messages (separated by \n\n)
      const messages = buffer.split('\n\n');
      buffer = messages.pop() || ''; // Keep incomplete message in buffer

      for (const message of messages) {
        const event = parseSSEMessage(message);
        if (event) {
          yield event;
        }
      }
    }
  } finally {
    reader.releaseLock();
  }
}

/**
 * Consume an SSE stream with callbacks
 * 
 * Higher-level API that handles the stream and calls callbacks for each event.
 * 
 * @param response - Fetch Response object with SSE stream
 * @param options - Parser options with callbacks
 */
export async function consumeSSEStream(
  response: Response,
  options: SSEParserOptions
): Promise<void> {
  try {
    for await (const event of parseSSEStream(response, options.signal)) {
      options.onEvent(event);
    }
    options.onComplete?.();
  } catch (error) {
    if (error instanceof Error) {
      options.onError?.(error);
    } else {
      options.onError?.(new Error('Unknown error in SSE stream'));
    }
  }
}

