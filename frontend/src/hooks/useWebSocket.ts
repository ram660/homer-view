/**
 * useWebSocket - Unified React Hook for WebSocket Streaming
 * 
 * This hook provides a consistent interface for all workflow components
 * to connect to WebSocket endpoints and receive real-time progress updates.
 * 
 * Features:
 * - Auto-reconnect with exponential backoff
 * - Progress event buffering and state management
 * - Type-safe message handling
 * - Error recovery
 * - Connection state tracking
 */

import { useState, useEffect, useRef, useCallback } from 'react';

// ============================================================================
// Types
// ============================================================================

export interface ProgressEvent {
  phase: string;
  status: 'in_progress' | 'complete' | 'error' | 'fallback' | 'ok';
  data?: any;
  message?: string;
  progress?: number;
  timestamp?: string;
}

export interface WebSocketConfig {
  url: string;
  startMessage: any;
  onProgress?: (event: ProgressEvent) => void;
  onComplete?: (result: any) => void;
  onError?: (error: string) => void;
  autoReconnect?: boolean;
  maxReconnectAttempts?: number;
}

export interface UseWebSocketReturn {
  connect: () => void;
  disconnect: () => void;
  send: (message: any) => void;
  isConnected: boolean;
  isConnecting: boolean;
  progress: ProgressEvent[];
  latestProgress: ProgressEvent | null;
  result: any;
  error: string | null;
  reconnectAttempts: number;
}

// ============================================================================
// Hook Implementation
// ============================================================================

export const useWebSocket = (config: WebSocketConfig): UseWebSocketReturn => {
  const {
    url,
    startMessage,
    onProgress,
    onComplete,
    onError,
    autoReconnect = true,
    maxReconnectAttempts = 5,
  } = config;

  // State
  const [isConnected, setIsConnected] = useState(false);
  const [isConnecting, setIsConnecting] = useState(false);
  const [progress, setProgress] = useState<ProgressEvent[]>([]);
  const [latestProgress, setLatestProgress] = useState<ProgressEvent | null>(null);
  const [result, setResult] = useState<any>(null);
  const [error, setError] = useState<string | null>(null);
  const [reconnectAttempts, setReconnectAttempts] = useState(0);

  // Refs
  const wsRef = useRef<WebSocket | null>(null);
  const reconnectTimeoutRef = useRef<ReturnType<typeof setTimeout> | null>(null);
  const isMountedRef = useRef(true);

  // ============================================================================
  // Message Handling
  // ============================================================================

  const handleMessage = useCallback((event: MessageEvent) => {
    try {
      const data = JSON.parse(event.data);

      // Handle error messages
      if (data.error || data.status === 'error') {
        const errorMsg = data.error || data.message || 'WebSocket error';
        setError(errorMsg);
        if (onError) {
          onError(errorMsg);
        }
        return;
      }

      // Handle complete/final result
      if (data.phase === 'complete' || data.phase === 'final_report') {
        setResult(data.data);
        if (onComplete && data.data) {
          onComplete(data.data);
        }
        disconnect();
        return;
      }

      // Handle progress events
      const progressEvent: ProgressEvent = {
        phase: data.phase,
        status: data.status,
        data: data.data,
        message: data.message,
        progress: data.progress,
        timestamp: data.timestamp || new Date().toISOString(),
      };

      setProgress((prev) => [...prev, progressEvent]);
      setLatestProgress(progressEvent);

      if (onProgress) {
        onProgress(progressEvent);
      }
    } catch (err) {
      console.error('Failed to parse WebSocket message:', err);
    }
  }, [onProgress, onComplete, onError]);

  // ============================================================================
  // Connection Management
  // ============================================================================

  const connect = useCallback(() => {
    if (wsRef.current?.readyState === WebSocket.OPEN) {
      console.log('WebSocket already connected');
      return;
    }

    if (wsRef.current?.readyState === WebSocket.CONNECTING) {
      console.log('WebSocket connection in progress');
      return;
    }

    setIsConnecting(true);
    setError(null);
    setResult(null);
    setProgress([]);
    setLatestProgress(null);

    try {
      const ws = new WebSocket(url);
      wsRef.current = ws;

      ws.onopen = () => {
        console.log('✅ WebSocket connected:', url);
        setIsConnected(true);
        setIsConnecting(false);
        setReconnectAttempts(0);

        // Send start message
        if (startMessage) {
          ws.send(JSON.stringify(startMessage));
        }
      };

      ws.onmessage = handleMessage;

      ws.onerror = (event) => {
        console.error('❌ WebSocket error:', event);
        setError('Connection error');
        setIsConnecting(false);
      };

      ws.onclose = (event) => {
        console.log('WebSocket closed:', event.code, event.reason);
        setIsConnected(false);
        setIsConnecting(false);

        // Auto-reconnect if enabled and not a normal closure
        if (
          autoReconnect &&
          event.code !== 1000 && // Normal closure
          reconnectAttempts < maxReconnectAttempts &&
          isMountedRef.current
        ) {
          const delay = Math.min(1000 * Math.pow(2, reconnectAttempts), 16000);
          console.log(`Reconnecting in ${delay}ms (attempt ${reconnectAttempts + 1}/${maxReconnectAttempts})`);

          reconnectTimeoutRef.current = setTimeout(() => {
            setReconnectAttempts((prev) => prev + 1);
            connect();
          }, delay);
        }
      };
    } catch (err) {
      console.error('Failed to create WebSocket:', err);
      setError(err instanceof Error ? err.message : 'Connection failed');
      setIsConnecting(false);
    }
  }, [url, startMessage, handleMessage, autoReconnect, maxReconnectAttempts, reconnectAttempts]);

  const disconnect = useCallback(() => {
    if (reconnectTimeoutRef.current) {
      clearTimeout(reconnectTimeoutRef.current);
      reconnectTimeoutRef.current = null;
    }

    if (wsRef.current) {
      wsRef.current.close(1000, 'Client disconnect');
      wsRef.current = null;
    }

    setIsConnected(false);
    setIsConnecting(false);
  }, []);

  const send = useCallback((message: any) => {
    if (wsRef.current?.readyState === WebSocket.OPEN) {
      wsRef.current.send(JSON.stringify(message));
    } else {
      console.warn('Cannot send message - WebSocket not connected');
    }
  }, []);

  // ============================================================================
  // Lifecycle
  // ============================================================================

  useEffect(() => {
    isMountedRef.current = true;

    return () => {
      isMountedRef.current = false;
      disconnect();
    };
  }, [disconnect]);

  // ============================================================================
  // Return
  // ============================================================================

  return {
    connect,
    disconnect,
    send,
    isConnected,
    isConnecting,
    progress,
    latestProgress,
    result,
    error,
    reconnectAttempts,
  };
};
