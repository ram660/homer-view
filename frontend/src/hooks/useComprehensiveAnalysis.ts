/**
 * Hook for Comprehensive Analysis
 * 
 * Simplifies calling the comprehensive analysis endpoint
 * with loading states, error handling, and type safety.
 * 
 * Features:
 * - Auto-saves to database (storage_summary in response)
 * - Uses context caching for 97% cost reduction
 * - Returns 500+ fields across 4 analysis types
 */

import { useState, useCallback } from 'react';
import { api } from '../services/api';
import type { ComprehensiveAnalysisResponse } from '../types/comprehensive-analysis';

interface AnalysisOptions {
    room_type?: string;
    project_type?: string;
    user_prompt?: string;
}

interface UseComprehensiveAnalysisReturn {
    analyze: (images: File[], options?: AnalysisOptions) => Promise<void>;
    analysis: ComprehensiveAnalysisResponse | null;
    isLoading: boolean;
    error: string | null;
    reset: () => void;
}

export function useComprehensiveAnalysis(): UseComprehensiveAnalysisReturn {
    const [analysis, setAnalysis] = useState<ComprehensiveAnalysisResponse | null>(null);
    const [isLoading, setIsLoading] = useState(false);
    const [error, setError] = useState<string | null>(null);

    const analyze = useCallback(async (images: File[], options?: AnalysisOptions) => {
        if (images.length === 0) {
            setError('No images provided');
            return;
        }

        setIsLoading(true);
        setError(null);

        try {
            const result = await api.comprehensiveAnalysis(images, options);
            setAnalysis(result);
        } catch (err) {
            const errorMessage = err instanceof Error ? err.message : 'Analysis failed';
            setError(errorMessage);
            console.error('Comprehensive analysis error:', err);
        } finally {
            setIsLoading(false);
        }
    }, []);

    const reset = useCallback(() => {
        setAnalysis(null);
        setError(null);
        setIsLoading(false);
    }, []);

    return {
        analyze,
        analysis,
        isLoading,
        error,
        reset
    };
}
