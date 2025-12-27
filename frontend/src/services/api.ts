/**
 * API Service for backend communication
 * Centralized API client with typed methods
 */

import { parseSSEStream } from '../utils/sseParser';

// Use relative path in development to leverage Vite proxy (avoids CORS)
// Use absolute URL in production from env var
const API_BASE_URL = import.meta.env.VITE_API_URL || '/api/v1';

export interface Project {
  project_id: string;
  project_type: string;
  current_phase: string;
  budget_cap_cad: number | null;
  estimated_cost_diy_cad: number | null;
  committed_spend_cad: number;
  timeline_days: number | null;
  created_at: string;
  updated_at: string;
  is_archived: boolean;
}

export interface BudgetSummary {
  budget_cap_cad: number;
  estimated_cost_diy_cad: number;
  committed_spend_cad: number;
  remaining_budget_cad: number;
}

export interface RecommendationButton {
  id: string;
  label: string;
  icon: string;
  action: string;
  description?: string;
  metadata?: Record<string, any>;
}

export interface ProductPrice {
  amount: number;
  currency: string;
}

export interface ProductDimensions {
  width_in?: number;
  depth_in?: number;
  height_in?: number;
}

export interface ProductData {
  url: string;
  name: string;
  brand?: string;
  price?: ProductPrice;
  dimensions?: ProductDimensions;
  material?: string;
  color_options?: string[];
  rating?: number;
  review_count?: number;
  in_stock?: boolean;
  shipping_cost?: number;
  estimated_delivery_days?: number;
  warranty?: string;
  return_policy?: string;
  product_images?: string[];
}

export interface VideoTimelineStep {
  sequence_number: number;
  start: string;
  end?: string;
  title: string;
  description: string;
  tools_needed?: string[];
  materials_needed?: string[];
}

export interface VideoTool {
  name: string;
  purpose?: string;
  required?: boolean;
}

export interface VideoMaterial {
  name: string;
  quantity?: string;
  unit?: string;
  estimated_cost_cad?: number;
}

export interface VideoAnalysis {
  url: string;
  title: string;
  duration_seconds?: number;
  difficulty?: string;
  timeline: VideoTimelineStep[];
  tools: VideoTool[];
  materials: VideoMaterial[];
  time_estimate?: string;
  cost_estimate?: string;
  safety_warnings?: string[];
  room_dimensions?: {
    floor_area_m2?: number;
    ceiling_height_m?: number;
    notes?: string;
  };
}

export interface ChatEvent {
  type: string;
  title?: string;
  buttons?: RecommendationButton[];
  product?: ProductData;
  video?: VideoAnalysis;
  [key: string]: any;
}

export interface Contractor {
  contractor_id: string;
  name: string;
  subtitle: string;
  location: string;
  rating: number;
  review_count: number;
  specialties: string[];
  price_tier: string;
  verified: boolean;
  emergency_available: boolean;
}

export interface CommunityPost {
  post_id: string;
  user_id: string;
  title: string;
  description: string;
  before_image_url: string | null;
  after_image_url: string | null;
  budget_cad: number | null;
  timeline_days: number | null;
  diy_percentage: number | null;
  likes_count: number;
  created_at: string;
}

export interface Design {
  design_id: string;
  title: string;
  description: string;
  style: string;
  room_type: string;
  image_url: string;
  estimated_cost: number;
  likes_count: number;
}

class APIService {
  private baseURL: string;

  constructor(baseURL: string = API_BASE_URL) {
    this.baseURL = baseURL;
  }

  // ============================================================================
  // Projects
  // ============================================================================

  async listProjects(userId: string, activeOnly: boolean = true): Promise<Project[]> {
    const response = await fetch(
      `${this.baseURL}/projects/user/${userId}?active_only=${activeOnly}`
    );
    if (!response.ok) throw new Error('Failed to fetch projects');
    const data = await response.json();
    return data.projects;
  }

  async getProject(projectId: string): Promise<any> {
    const response = await fetch(`${this.baseURL}/projects/${projectId}`);
    if (!response.ok) throw new Error('Failed to fetch project');
    return response.json();
  }

  async getBudget(projectId: string): Promise<BudgetSummary> {
    const response = await fetch(`${this.baseURL}/projects/${projectId}/budget`);
    if (!response.ok) throw new Error('Failed to fetch budget');
    return response.json();
  }

  async createProject(data: {
    user_id: string;
    project_type: string;
    user_prompt: string;
    budget_cap_cad?: number;
    timeline_days?: number;
  }): Promise<any> {
    const response = await fetch(`${this.baseURL}/projects`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(data)
    });
    if (!response.ok) throw new Error('Failed to create project');
    return response.json();
  }

  // ============================================================================
  // Chat (SSE Streaming)
  // ============================================================================

  async *streamChatMessage(
    userId: string,
    message: string,
    images?: File[],
    projectId?: string
  ): AsyncGenerator<ChatEvent> {
    const formData = new FormData();
    formData.append('message', message);
    // Use projectId as session_id for context persistence
    if (projectId) formData.append('session_id', projectId);
    if (images) {
      images.forEach(img => formData.append('images', img));
    }

    // Use the new /chat/stream endpoint with enhanced context-aware streaming
    const response = await fetch(`${this.baseURL}/chat/stream`, {
      method: 'POST',
      body: formData
    });

    if (!response.ok) throw new Error('Chat request failed');

    // Parse SSE stream using shared utility
    for await (const event of parseSSEStream(response)) {
      yield event.data;
    }
  }

  // ============================================================================
  // Contractors
  // ============================================================================

  async searchContractors(params: {
    location: string;
    specialty?: string;
    urgency?: string;
  }): Promise<Contractor[]> {
    const query = new URLSearchParams(params as any).toString();
    const response = await fetch(`${this.baseURL}/contractors/search?${query}`);
    if (!response.ok) throw new Error('Contractor search failed');
    const data = await response.json();
    return data.contractors;
  }

  async validateQuote(quote_amount: number, project_type: string, scope: string): Promise<any> {
    const formData = new FormData();
    formData.append('quote_amount', quote_amount.toString());
    formData.append('project_type', project_type);
    formData.append('scope', scope);

    const response = await fetch(`${this.baseURL}/contractors/validate-quote`, {
      method: 'POST',
      body: formData
    });
    if (!response.ok) throw new Error('Quote validation failed');
    return response.json();
  }

  // ============================================================================
  // Community
  // ============================================================================

  async getCommunityFeed(filter: string = 'latest', limit: number = 20): Promise<CommunityPost[]> {
    const response = await fetch(
      `${this.baseURL}/community/feed?filter_by=${filter}&limit=${limit}`
    );
    if (!response.ok) throw new Error('Failed to fetch community feed');
    const data = await response.json();
    return data.posts;
  }

  // ============================================================================
  // Designs (Explore)
  // ============================================================================

  async searchDesigns(params: {
    query?: string;
    style?: string;
    room_type?: string;
    budget_max?: number;
  }): Promise<Design[]> {
    const query = new URLSearchParams(
      Object.entries(params).filter(([_, v]) => v !== undefined) as any
    ).toString();
    const response = await fetch(`${this.baseURL}/designs/search?${query}`);
    if (!response.ok) throw new Error('Design search failed');
    const data = await response.json();
    return data.designs;
  }

  async getCategories(): Promise<any[]> {
    const response = await fetch(`${this.baseURL}/designs/categories`);
    if (!response.ok) throw new Error('Failed to fetch categories');
    const data = await response.json();
    return data.categories;
  }

  // ============================================================================
  // Design Studio
  // ============================================================================

  async *transformRoom(
    image: File,
    style: string,
    userPrompt: string
  ): AsyncGenerator<any> {
    const formData = new FormData();
    formData.append('image', image);
    formData.append('style', style);
    formData.append('user_prompt', userPrompt);

    const response = await fetch(`${this.baseURL}/design/transform`, {
      method: 'POST',
      body: formData
    });

    if (!response.ok) throw new Error('Transformation failed');

    const reader = response.body?.getReader();
    if (!reader) throw new Error('No response body');

    const decoder = new TextDecoder();
    let buffer = '';

    while (true) {
      const { done, value } = await reader.read();
      if (done) break;

      buffer += decoder.decode(value, { stream: true });
      const lines = buffer.split('\n\n');
      buffer = lines.pop() || '';

      for (const line of lines) {
        if (line.startsWith('data: ')) {
          yield JSON.parse(line.slice(6));
        }
      }
    }
  }

  // ============================================================================
  // Comprehensive Analysis (Enhanced Prompts - 500+ fields)
  // ============================================================================

  /**
   * Perform comprehensive room analysis with enhanced prompts
   * 
   * Returns 500+ fields including:
   * - Dimension Analysis (50+ fields)
   * - Hazard Detection (100+ potential hazards)
   * - Condition Assessment (200+ fields)
   * - Image Analysis (500+ fields): objects, materials, colors, opportunities
   * 
   * Uses context caching for 97% cost reduction on repeated analyses.
   */
  async comprehensiveAnalysis(
    images: File[],
    options?: {
      room_type?: string;
      project_type?: string;
      user_prompt?: string;
    }
  ): Promise<any> {
    const formData = new FormData();

    // Add images
    images.forEach((image, index) => {
      formData.append('images', image);
    });

    // Add optional parameters
    if (options?.room_type) {
      formData.append('room_type', options.room_type);
    }
    if (options?.project_type) {
      formData.append('project_type', options.project_type);
    }
    if (options?.user_prompt) {
      formData.append('user_prompt', options.user_prompt);
    }

    const response = await fetch(`${this.baseURL}/design/analyze/comprehensive`, {
      method: 'POST',
      body: formData
    });

    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || 'Comprehensive analysis failed');
    }

    return response.json();
  }

  // ============================================================================
  // Studio Workflows (Phase 3)
  // ============================================================================

  /**
   * Virtual Staging - Add furniture to empty rooms
   */
  async virtualStaging(
    image: File,
    options: {
      style?: string;
      room_type?: string;
      prompt?: string;
    }
  ): Promise<any> {
    const formData = new FormData();
    formData.append('image', image);
    if (options.style) formData.append('style', options.style);
    if (options.room_type) formData.append('room_type', options.room_type);
    if (options.prompt) formData.append('prompt', options.prompt);

    const response = await fetch(`${this.baseURL}/studio/virtual-staging`, {
      method: 'POST',
      body: formData
    });

    if (!response.ok) throw new Error('Virtual staging failed');
    return response.json();
  }

  /**
   * Unstaging - Remove furniture from rooms
   */
  async unstaging(image: File, prompt?: string): Promise<any> {
    const formData = new FormData();
    formData.append('image', image);
    if (prompt) formData.append('prompt', prompt);

    const response = await fetch(`${this.baseURL}/studio/unstaging`, {
      method: 'POST',
      body: formData
    });

    if (!response.ok) throw new Error('Unstaging failed');
    return response.json();
  }

  /**
   * Material Swap - Change floors, walls, countertops
   */
  async materialSwap(
    image: File,
    options: {
      surface: string;
      new_material: string;
      prompt?: string;
    }
  ): Promise<any> {
    const formData = new FormData();
    formData.append('image', image);
    formData.append('surface', options.surface);
    formData.append('new_material', options.new_material);
    if (options.prompt) formData.append('prompt', options.prompt);

    const response = await fetch(`${this.baseURL}/studio/material-swap`, {
      method: 'POST',
      body: formData
    });

    if (!response.ok) throw new Error('Material swap failed');
    return response.json();
  }

  /**
   * Fill Spaces - Complete unfinished areas
   */
  async fillSpaces(image: File, prompt?: string): Promise<any> {
    const formData = new FormData();
    formData.append('image', image);
    if (prompt) formData.append('prompt', prompt);

    const response = await fetch(`${this.baseURL}/studio/fill-spaces`, {
      method: 'POST',
      body: formData
    });

    if (!response.ok) throw new Error('Fill spaces failed');
    return response.json();
  }

  /**
   * Sketch to Render - Transform sketches to realistic images
   */
  async sketchToRender(image: File, prompt?: string): Promise<any> {
    const formData = new FormData();
    formData.append('image', image);
    if (prompt) formData.append('prompt', prompt);

    const response = await fetch(`${this.baseURL}/studio/sketch-to-render`, {
      method: 'POST',
      body: formData
    });

    if (!response.ok) throw new Error('Sketch to render failed');
    return response.json();
  }

  /**
   * Sky Colors - Change sky mood and lighting
   */
  async skyColors(image: File, skyMood: string): Promise<any> {
    const formData = new FormData();
    formData.append('image', image);
    formData.append('sky_mood', skyMood);

    const response = await fetch(`${this.baseURL}/studio/sky-colors`, {
      method: 'POST',
      body: formData
    });

    if (!response.ok) throw new Error('Sky colors failed');
    return response.json();
  }

  /**
   * Precision Edit - Mask-based targeted changes
   */
  async precisionEdit(
    image: File,
    mask: File,
    prompt: string
  ): Promise<any> {
    const formData = new FormData();
    formData.append('image', image);
    formData.append('mask', mask);
    formData.append('prompt', prompt);

    const response = await fetch(`${this.baseURL}/studio/precision-edit`, {
      method: 'POST',
      body: formData
    });

    if (!response.ok) throw new Error('Precision edit failed');
    return response.json();
  }

  // ============================================================================
  // Smart Sourcing (Phase 2)
  // ============================================================================

  /**
   * Furniture Finder - Find purchasable furniture matching specs
   */
  async furnitureFinder(specs: {
    item: string;
    dimensions_m?: { width: number; depth: number; height: number };
    style?: string;
    color?: string;
    material?: string;
    budget_cad?: number;
    max_results?: number;
  }): Promise<any> {
    const response = await fetch(`${this.baseURL}/sourcing/furniture-finder`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(specs)
    });

    if (!response.ok) throw new Error('Furniture finder failed');
    return response.json();
  }

  /**
   * Multi-URL Product Comparison
   */
  async compareProducts(
    productUrls: string[],
    criteria?: string[]
  ): Promise<any> {
    const response = await fetch(`${this.baseURL}/sourcing/multi-url-compare`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        product_urls: productUrls,
        comparison_criteria: criteria || ['price', 'reviews', 'shipping']
      })
    });

    if (!response.ok) throw new Error('Product comparison failed');
    return response.json();
  }

  /**
   * Product URL Analysis
   */
  async analyzeProductUrl(
    url: string,
    extractFields?: string[]
  ): Promise<any> {
    const response = await fetch(`${this.baseURL}/sourcing/product-analyze`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        url,
        extract_fields: extractFields || ['name', 'price', 'dimensions', 'reviews']
      })
    });

    if (!response.ok) throw new Error('Product analysis failed');
    return response.json();
  }
}

export const api = new APIService();
