/**
 * React hook for DIY Guide Streaming with SSE
 * Manages EventSource connection and progressive guide updates
 */

import { useState, useEffect, useCallback, useRef } from 'react';

// Types matching backend streaming models
export interface ThinkingStep {
  phase: string;
  reasoning: string;
  timestamp: number;
  progress: number;
  sources_consulted?: string[];
  confidence?: number;
}

export interface GeneratedUIComponent {
  component_type: string;
  title: string;
  html_code: string;
  javascript_code?: string;
  description: string;
  inputs?: Record<string, any>;
  output_format?: string;
}

export interface ProjectDimensions {
  room_length_m?: number;
  room_width_m?: number;
  ceiling_height_m?: number;
  total_area_sqm?: number;
  measurements_confidence: number;
  measurement_method: string;
  reference_objects?: string[];
  notes?: string;
}

export interface ImageContext {
  image_index: number;
  angle_description: string;
  detected_features: string[];
  spatial_reference?: string;
  quality_score: number;
  dimensions_extracted: boolean;
}

export interface DIYGuide {
  title: string;
  summary: string;
  project_type: string;
  total_time_minutes: number;
  difficulty_level: number;
  estimated_cost_diy: number;
  estimated_cost_professional: number;
  source_images?: ImageContext[];
  dimensions?: ProjectDimensions;
  safety_overview: any[];
  required_ppe: string[];
  tools: any[];
  materials: any[];
  steps: any[];
  troubleshooting: any[];
  quality_checks: string[];
  references?: any[];
  building_codes_checked?: string[];
  thinking_process?: ThinkingStep[];
  generated_ui_components?: GeneratedUIComponent[];
  generation_metadata?: Record<string, any>;
  
  // Professional DIY Guide Features
  things_you_need?: {
    materials?: any[];
    tools?: any[];
    safety_equipment?: any[];
    estimated_total_cost?: number;
  };
  skill_level_required?: string;
  permits_required?: boolean;
  permit_details?: string;
  when_to_call_professional?: string[];
  
  // Transformation Features
  transformation_before_image?: string;
  transformation_after_image?: string;
  transformation_prompt?: string;
  
  // Progress Visualization
  progress_images?: Array<{
    stage: string;
    image_url: string;
    description: string;
    completion_percentage: number;
  }>;
}

export interface StreamingUpdate {
  type: string;
  phase?: string;
  message?: string;
  data?: any;
  progress: number;
  timestamp: number;
}

interface UseDIYStreamingOptions {
  images: File[];
  transformationPrompt: string;
  projectType: string;
  materials?: any[];
  context?: Record<string, any>;
}

interface UseDIYStreamingResult {
  guide: DIYGuide | null;
  isStreaming: boolean;
  isComplete: boolean;
  progress: number;
  currentPhase: string;
  currentMessage: string;
  thinkingSteps: ThinkingStep[];
  uiComponents: GeneratedUIComponent[];
  dimensions: ProjectDimensions | null;
  imageContexts: ImageContext[];
  completedSections: Set<string>;  // NEW: Track which sections are complete
  error: string | null;
  startStreaming: () => void;
  cancelStreaming: () => void;
}

export function useDIYStreaming({
  images,
  transformationPrompt,
  projectType,
  materials = [],
  context
}: UseDIYStreamingOptions): UseDIYStreamingResult {
  const [guide, setGuide] = useState<DIYGuide | null>(null);
  const [isStreaming, setIsStreaming] = useState(false);
  const [isComplete, setIsComplete] = useState(false);
  const [progress, setProgress] = useState(0);
  const [currentPhase, setCurrentPhase] = useState('');
  const [currentMessage, setCurrentMessage] = useState('');
  const [thinkingSteps, setThinkingSteps] = useState<ThinkingStep[]>([]);
  const [uiComponents, setUIComponents] = useState<GeneratedUIComponent[]>([]);
  const [dimensions, setDimensions] = useState<ProjectDimensions | null>(null);
  const [imageContexts, setImageContexts] = useState<ImageContext[]>([]);
  const [completedSections, setCompletedSections] = useState<Set<string>>(new Set());  // NEW
  const [error, setError] = useState<string | null>(null);

  const eventSourceRef = useRef<EventSource | null>(null);
  const abortControllerRef = useRef<AbortController | null>(null);

  const startStreaming = useCallback(async () => {
    // Allow transformation context without images (coming from Transform Studio)
    const hasTransformationContext = context?.from_transformation === true;

    if (!hasTransformationContext && images.length === 0) {
      setError('Please provide at least one image');
      return;
    }

    if (!transformationPrompt) {
      setError('Please describe your project');
      return;
    }

    // Reset state
    setGuide(null);
    setIsStreaming(true);
    setIsComplete(false);
    setProgress(0);
    setCurrentPhase('preparing');
    setCurrentMessage('Preparing your DIY guide...');
    setThinkingSteps([]);
    setUIComponents([]);
    setDimensions(null);
    setImageContexts([]);
    setCompletedSections(new Set());  // NEW: Reset completed sections
    setError(null);

    try {
      // Create FormData for multipart upload
      const formData = new FormData();
      images.forEach(image => formData.append('files', image));
      formData.append('transformation_prompt', transformationPrompt);
      formData.append('project_type', projectType);

      // Reuse an existing DIY project session if we have one so that
      // conversations, dimensions, and guides stay tied to a stable
      // session_id across requests.
      try {
        const existingSessionId = localStorage.getItem('diy_project_session_id');
        if (existingSessionId) {
          formData.append('session_id', existingSessionId);
        }
      } catch (e) {
        console.warn('Unable to read diy_project_session_id from localStorage', e);
      }

      if (materials.length > 0) {
        formData.append('materials', JSON.stringify(materials));
      }
      
      if (context) {
        formData.append('context', JSON.stringify(context));
      }

      abortControllerRef.current = new AbortController();

      // Get auth token
      const token = localStorage.getItem('token');
      const headers: HeadersInit = token ? { 'Authorization': `Bearer ${token}` } : {};

      // Use working endpoint (Transform Studio handles before/after separately)
      const API_URL = (import.meta as any).env?.VITE_API_URL || 'http://localhost:8000';
      const response = await fetch(`${API_URL}/api/v1/design/guide/generate-stream`, {
        method: 'POST',
        headers,
        body: formData,
        signal: abortControllerRef.current.signal
      });

      if (!response.ok) {
        if (response.status === 402) {
          // Usage limit exceeded
          const errorData = await response.json();
          throw new Error(errorData.detail?.message || 'Usage limit exceeded');
        }
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      // Create EventSource for SSE
      // Note: EventSource doesn't support POST, so we need to handle streaming differently
      // We'll read the response body as a stream
      const reader = response.body?.getReader();
      const decoder = new TextDecoder();
      
      if (!reader) {
        throw new Error('No response body');
      }

      let buffer = '';

      while (true) {
        const { done, value } = await reader.read();
        
        if (done) {
          setIsStreaming(false);
          setIsComplete(true);
          break;
        }

        buffer += decoder.decode(value, { stream: true });
        
        // Process complete SSE messages
        const messages = buffer.split('\n\n');
        buffer = messages.pop() || ''; // Keep incomplete message in buffer
        
        for (const message of messages) {
          if (!message.trim()) continue;
          
          // Parse SSE message
          const lines = message.split('\n');
          let eventType = 'message';
          let data = '';
          
          for (const line of lines) {
            if (line.startsWith('event:')) {
              eventType = line.substring(6).trim();
            } else if (line.startsWith('data:')) {
              data = line.substring(5).trim();
            }
          }
          
          if (!data) continue;
          
          try {
            const update: StreamingUpdate = JSON.parse(data);
            
            // Fix: Use payload type if SSE event is generic
            if (eventType === 'message' && update.type) {
               eventType = update.type;
            }

            handleStreamingUpdate(update, eventType);
          } catch (e) {
            console.error('Error parsing SSE data:', e, data);
          }
        }
      }

    } catch (err: any) {
      if (err.name === 'AbortError') {
        setCurrentMessage('Streaming cancelled');
      } else {
        setError(err.message || 'Failed to generate guide');
      }
      setIsStreaming(false);
    }
  }, [images, transformationPrompt, projectType, materials, context]);

  const handleStreamingUpdate = (update: StreamingUpdate, eventType: string) => {
    console.log(`📡 SSE Received [${eventType}]:`, { phase: update.phase, message: update.message });

    setProgress(update.progress);
    
    if (update.phase) {
      setCurrentPhase(update.phase);
    }
    
    if (update.message) {
      setCurrentMessage(update.message);
    }

    switch (eventType) {
      case 'session_update':
        console.log('📝 Session Update:', update.data);
        // Backend tells us which ProjectSession is being used.
        // Persist it so future guide runs reuse the same session_id.
        if (update.data && (update.data as any).session_id) {
          const sid = (update.data as any).session_id as string;
          try {
            localStorage.setItem('diy_project_session_id', sid);
          } catch (e) {
            console.warn('Unable to persist diy_project_session_id', e);
          }
        }
        break;

      case 'transformation_ready':
        console.log('🎨 Transformation Ready:', update.data);
        // PHASE 1: Transformation arrives first (5-10 seconds)
        if (update.data) {
          // Update guide with transformation images
          setGuide(prev => ({
            ...prev,
            transformation_before_image: update.data.before_image,
            transformation_after_image: update.data.after_image,
            transformation_prompt: update.data.transformation_prompt
          } as DIYGuide));
          
          // Set dimensions and contexts from transformation
          if (update.data.dimensions) {
            setDimensions(update.data.dimensions);
          }
          if (update.data.image_contexts) {
            setImageContexts(update.data.image_contexts);
          }
          
          setCurrentMessage('Transformation ready! Generating DIY guide...');
          setProgress(20); // Show we're 20% done
        }
        break;

      case 'thinking_update':
        console.log('🧠 Thinking Update:', update.data);
        if (update.data) {
          const thinkingStep: ThinkingStep = {
            phase: update.phase || 'unknown',
            reasoning: update.data.reasoning || update.message || '',
            timestamp: update.timestamp,
            progress: update.progress,
            sources_consulted: update.data.sources_consulted,
            confidence: update.data.confidence
          };
          setThinkingSteps(prev => [...prev, thinkingStep]);
        }
        break;

      case 'section_complete':
        console.log('✅ Section Complete:', update.data);
        if (update.data) {
          const section = update.data.section || update.data;

          // PROGRESSIVE LOADING: Guide structure ready at 50%
          if (section === 'guide_structure') {
            console.log('📖 GUIDE STRUCTURE READY - User can read immediately!', update.data);
            setGuide(update.data as DIYGuide);
            setIsComplete(false); // Still generating images
            setCurrentMessage('Guide ready! Images generating in background...');

            // Mark all main sections as complete
            setCompletedSections(new Set(['overview', 'materials', 'tools', 'steps', 'safety']));
            return;
          }

          // Track individual section completion
          if (typeof section === 'string') {
            console.log(`✅ Section complete: ${section}`);
            setCompletedSections(prev => new Set(prev).add(section));
          }

          // Update guide progressively
          setGuide(prev => {
             const newGuide = {
               ...prev,
               ...update.data
             } as DIYGuide;
             console.log('📦 Updating Guide State:', Object.keys(newGuide));
             return newGuide;
          });

          // Handle specific sections
          if (section === 'dimensions' && update.data.dimensions) {
            console.log('📐 DIMENSIONS RECEIVED:', update.data.dimensions);
            console.log('📸 IMAGE CONTEXTS:', update.data.image_contexts);
            setDimensions(update.data.dimensions);
            setImageContexts(update.data.image_contexts || []);
            setCompletedSections(prev => new Set(prev).add('dimensions'));
          }

          // All complete (progress images done)
          if (section === 'all_complete') {
            console.log('✅ ALL COMPLETE - Images finished');
            setIsComplete(true);
            setCurrentMessage('Guide complete with all images!');
            setCompletedSections(prev => new Set(prev).add('complete'));
          }
        }
        break;

      case 'ui_component':
        if (update.data && update.data.component) {
          setUIComponents(prev => [...prev, update.data.component]);
        }
        break;

      case 'image_generated':
        // Handle progress images streaming in
        console.log('🎨 Image generated:', update);
        if (update.data && update.data.image_url) {
          // Update guide with new image
          setGuide(prev => {
            if (!prev) return prev;
            const updated = {...prev};
            
            // Add to progress_images array
            if (!updated.progress_images) {
              updated.progress_images = [];
            }
            updated.progress_images.push({
              stage: update.data.caption || 'Progress',
              image_url: update.data.image_url,
              description: update.message || '',
              completion_percentage: Math.round(update.progress * 100)
            });
            
            return updated;
          });
        }
        break;

      case 'error':
        console.error('❌ Error received:', update.message);
        setError(update.message || 'An error occurred');
        setIsStreaming(false);
        break;

      case 'done':
        console.log('🎉 Done signal received');
        setIsStreaming(false);
        setIsComplete(true);
        setCurrentMessage('DIY guide complete!');
        break;
        
      default:
        console.warn('❓ Unknown event type:', eventType);
    }
  };

  const cancelStreaming = useCallback(() => {
    if (abortControllerRef.current) {
      abortControllerRef.current.abort();
    }
    if (eventSourceRef.current) {
      eventSourceRef.current.close();
      eventSourceRef.current = null;
    }
    setIsStreaming(false);
  }, []);

  // Cleanup on unmount
  useEffect(() => {
    return () => {
      cancelStreaming();
    };
  }, [cancelStreaming]);

  return {
    guide,
    isStreaming,
    isComplete,
    progress,
    currentPhase,
    currentMessage,
    thinkingSteps,
    uiComponents,
    dimensions,
    imageContexts,
    completedSections,  // NEW: Return completed sections
    error,
    startStreaming,
    cancelStreaming
  };
}
