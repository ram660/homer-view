import axios from 'axios';
import type { AnalysisResponse, TransformationResponse, VariationResponse, TransformationCostAnalysis } from './types';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

const api = axios.create({
  baseURL: API_BASE_URL,
});

/**
 * Analyze an image for damage detection
 */
export async function analyzeImage(
  imageFile: File,
  location?: string
): Promise<AnalysisResponse> {
  const formData = new FormData();
  formData.append('files', imageFile);
  if (location) {
    formData.append('location', location);
  }

  const response = await api.post<AnalysisResponse>('/api/v1/analyze', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  });

  return response.data;
}

/**
 * Transform a room design
 */
export async function transformRoom(
  imageFile: File,
  prompt: string,
  style?: string
): Promise<TransformationResponse> {
  const formData = new FormData();
  formData.append('file', imageFile);
  formData.append('transformation_prompt', prompt);
  if (style) {
    formData.append('style', style);
  }

  const response = await api.post<TransformationResponse>(
    '/api/v1/design/transform',
    formData,
    {
      headers: { 'Content-Type': 'multipart/form-data' },
    }
  );

  return response.data;
}

/**
 * Generate design variations
 */
export async function generateVariations(
  imageFile: File,
  prompt: string,
  count: number = 3
): Promise<VariationResponse> {
  const formData = new FormData();
  formData.append('file', imageFile);
  formData.append('variation_prompt', prompt);
  formData.append('count', count.toString());

  const response = await api.post<VariationResponse>(
    '/api/v1/design/variations',
    formData,
    {
      headers: { 'Content-Type': 'multipart/form-data' },
    }
  );

  return response.data;
}

/**
 * Analyze transformation costs
 */
export async function analyzeTransformationCosts(
  beforeImage: File,
  afterImageBase64: string,
  transformationPrompt: string,
  style: string
): Promise<TransformationCostAnalysis> {
  const formData = new FormData();
  formData.append('before_image', beforeImage);
  
  // Convert base64 to blob
  const afterBlob = await fetch(`data:image/jpeg;base64,${afterImageBase64}`).then(r => r.blob());
  formData.append('after_image', afterBlob, 'after.jpg');
  
  formData.append('transformation_prompt', transformationPrompt);
  formData.append('style', style);

  const response = await api.post<TransformationCostAnalysis>(
    '/api/v1/design/analyze-transformation',
    formData,
    {
      headers: { 'Content-Type': 'multipart/form-data' },
    }
  );

  return response.data;
}

export default api;
