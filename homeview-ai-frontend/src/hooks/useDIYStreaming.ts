/**
 * React hook for DIY Guide Streaming with SSE
 * Simplified version for ADK backend integration
 */

import { useState, useCallback, useRef } from 'react';

// Simplified types for our ADK backend
export interface DIYGuideStep {
  step_number: number;
  title: string;
  description: string;
  estimated_time: string;
  difficulty: 'easy' | 'medium' | 'hard';
  tools_needed: string[];
  materials_needed: string[];
  safety_notes: string[];
  image_url?: string;
}

export interface DIYGuide {
  title: string;
  summary: string;
  project_type: string;
  difficulty_level: number;
  estimated_cost_diy: number;
  estimated_cost_professional: number;
  total_time_minutes: number;
  required_ppe: string[];
  tools: Array<{name: string; cost?: number; rental_option?: boolean}>;
  materials: Array<{name: string; quantity?: string; cost?: number; purchase_link?: string}>;
  steps: DIYGuideStep[];
  safety_overview: string[];
  when_to_call_professional: string[];
  transformation_before_image?: string;
  transformation_after_image?: string;
}

interface UseDIYStreamingOptions {
  onComplete?: (guide: DIYGuide) => void;
  onError?: (error: string) => void;
}

interface UseDIYStreamingResult {
  guide: DIYGuide | null;
  isStreaming: boolean;
  isComplete: boolean;
  progress: number;
  currentMessage: string;
  error: string | null;
  startStreaming: (images: File[], description: string, projectType: string) => Promise<void>;
  cancelStreaming: () => void;
}

export function useDIYStreaming({
  onComplete,
  onError
}: UseDIYStreamingOptions = {}): UseDIYStreamingResult {
  const [guide, setGuide] = useState<DIYGuide | null>(null);
  const [isStreaming, setIsStreaming] = useState(false);
  const [isComplete, setIsComplete] = useState(false);
  const [progress, setProgress] = useState(0);
  const [currentMessage, setCurrentMessage] = useState('');
  const [error, setError] = useState<string | null>(null);

  const abortControllerRef = useRef<AbortController | null>(null);

  const startStreaming = useCallback(async (
    images: File[],
    description: string,
    projectType: string
  ) => {
    if (images.length === 0) {
      const err = 'Please provide at least one image';
      setError(err);
      onError?.(err);
      return;
    }

    if (!description) {
      const err = 'Please describe your project';
      setError(err);
      onError?.(err);
      return;
    }

    // Reset state
    setGuide(null);
    setIsStreaming(true);
    setIsComplete(false);
    setProgress(0);
    setCurrentMessage('Preparing your DIY guide...');
    setError(null);

    try {
      // Upload images first
      const formData = new FormData();
      images.forEach(image => formData.append('files', image));

      const uploadResponse = await fetch('http://localhost:8000/api/v1/upload/images', {
        method: 'POST',
        body: formData
      });

      if (!uploadResponse.ok) {
        throw new Error('Failed to upload images');
      }

      const { urls } = await uploadResponse.json();

      // Start DIY guide generation with SSE
      abortControllerRef.current = new AbortController();

      const guideFormData = new FormData();
      guideFormData.append('description', description);
      guideFormData.append('project_type', projectType);
      urls.forEach((url: string) => guideFormData.append('image_urls', url));

      setCurrentMessage('Analyzing images...');
      setProgress(10);

      const response = await fetch('http://localhost:8000/api/v1/adk/guide/start', {
        method: 'POST',
        body: guideFormData,
        signal: abortControllerRef.current.signal
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const { session_id } = await response.json();

      // Connect to SSE stream
      setCurrentMessage('Generating guide...');
      setProgress(30);

      const eventSource = new EventSource(
        `http://localhost:8000/api/v1/adk/sessions/${session_id}/stream`
      );

      eventSource.onmessage = (event) => {
        try {
          const update = JSON.parse(event.data);
          
          setProgress(update.progress || progress + 10);
          setCurrentMessage(update.message || currentMessage);

          if (update.type === 'agent_update') {
            setCurrentMessage(update.data?.message || 'Processing...');
          }

          if (update.type === 'state_update' && update.data) {
            // Update guide progressively
            setGuide(prev => ({
              ...prev,
              ...update.data
            } as DIYGuide));
          }

          if (update.type === 'complete') {
            eventSource.close();
            setIsStreaming(false);
            setIsComplete(true);
            setProgress(100);
            setCurrentMessage('DIY guide complete!');
            
            if (guide) {
              onComplete?.(guide);
            }
          }
        } catch (e) {
          console.error('Error parsing SSE message:', e);
        }
      };

      eventSource.onerror = (err) => {
        console.error('SSE error:', err);
        eventSource.close();
        const errorMsg = 'Connection lost';
        setError(errorMsg);
        setIsStreaming(false);
        onError?.(errorMsg);
      };

    } catch (err: any) {
      if (err.name === 'AbortError') {
        setCurrentMessage('Streaming cancelled');
      } else {
        const errorMsg = err.message || 'Failed to generate guide';
        setError(errorMsg);
        onError?.(errorMsg);
      }
      setIsStreaming(false);
    }
  }, [guide, currentMessage, progress, onComplete, onError]);

  const cancelStreaming = useCallback(() => {
    if (abortControllerRef.current) {
      abortControllerRef.current.abort();
    }
    setIsStreaming(false);
  }, []);

  return {
    guide,
    isStreaming,
    isComplete,
    progress,
    currentMessage,
    error,
    startStreaming,
    cancelStreaming
  };
}
