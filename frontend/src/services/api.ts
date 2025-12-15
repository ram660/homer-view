/**
 * API Service for backend communication
 * Centralized API client with typed methods
 */

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000/api/v1';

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

export interface ChatEvent {
  type: string;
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
    formData.append('user_id', userId);
    formData.append('message', message);
    if (projectId) formData.append('project_id', projectId);
    if (images) {
      images.forEach(img => formData.append('images', img));
    }

    const response = await fetch(`${this.baseURL}/chat/message`, {
      method: 'POST',
      body: formData
    });

    if (!response.ok) throw new Error('Chat request failed');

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
          const data = JSON.parse(line.slice(6));
          yield data;
        }
      }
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
}

export const api = new APIService();
