/**
 * useTransformation Hook
 * Handles SSE streaming transformation with real-time progress updates
 */

import { useState } from 'react';
import { Image as ImageIcon, Search, Palette, Sparkles, DollarSign } from 'lucide-react';
import type { ProgressStep } from '../components/design-studio/TransformationProgress';

export interface TransformationResult {
    transformedImage: string;
    spatialAnalysis: any;
    objects: any[];
    materials: any[];
    costAnalysis: any;
    tutorials: any[];
    productLinks: any;
}

export const useTransformation = () => {
    const [isGenerating, setIsGenerating] = useState(false);
    const [progress, setProgress] = useState('');
    const [progressSteps, setProgressSteps] = useState<ProgressStep[]>([]);
    const [currentStepId, setCurrentStepId] = useState('');

    const updateStepStatus = (
        stepId: string,
        status: ProgressStep['status'],
        message?: string
    ) => {
        setProgressSteps(prev =>
            prev.map(step =>
                step.id === stepId ? { ...step, status, message } : step
            )
        );
        if (status === 'in-progress') {
            setCurrentStepId(stepId);
        }
    };

    const transform = async (
        imageFile: File,
        style: string,
        userPrompt: string
    ): Promise<TransformationResult | null> => {
        setIsGenerating(true);
        setProgress('Starting transformation...');

        // Initialize progress steps
        const steps: ProgressStep[] = [
            { id: 'analyzing', label: 'Analyzing Image', status: 'pending', icon: Search },
            { id: 'detecting_objects', label: 'Detecting Objects', status: 'pending', icon: ImageIcon },
            { id: 'detecting_materials', label: 'Detecting Materials', status: 'pending', icon: Palette },
            { id: 'generating', label: 'Generating Transformation', status: 'pending', icon: Sparkles },
            { id: 'cost_analysis', label: 'Cost Analysis', status: 'pending', icon: DollarSign },
        ];
        setProgressSteps(steps);

        let result: TransformationResult | null = null;

        try {
            const formData = new FormData();
            formData.append('image', imageFile);
            formData.append('style', style);
            formData.append('user_prompt', userPrompt);

            const response = await fetch('/api/v1/design/transform', {
                method: 'POST',
                body: formData,
            });

            if (!response.ok) {
                throw new Error('Transformation failed');
            }

            const reader = response.body?.getReader();
            if (!reader) {
                throw new Error('No response body');
            }

            const decoder = new TextDecoder();
            let buffer = '';

            // Read SSE stream
            while (true) {
                const { done, value } = await reader.read();
                if (done) break;

                buffer += decoder.decode(value, { stream: true });
                // Split on SSE message boundaries (handles both \n\n and \r\n\r\n)
                const messages = buffer.split(/\r?\n\r?\n/);
                buffer = messages.pop() || '';

                for (const message of messages) {
                    if (!message.trim()) continue;

                    // Parse SSE message (supports multi-line data)
                    const sseLines = message.split(/\r?\n/);
                    let data = '';

                    for (const sseLine of sseLines) {
                        if (sseLine.startsWith('data:')) {
                            const chunk = sseLine.substring(5).trimStart();
                            data = data ? `${data}\n${chunk}` : chunk;
                        }
                    }

                    if (!data) continue;

                    let eventData: any;
                    try {
                        eventData = JSON.parse(data);
                    } catch (e) {
                        console.error('Error parsing SSE data:', e, data);
                        continue;
                    }

                    console.log('📡 SSE Event:', eventData);

                    switch (eventData.type) {
                        case 'transformation_start':
                            setProgress('Transformation started...');
                            updateStepStatus('analyzing', 'in-progress', 'Analyzing image structure');
                            break;

                        case 'progress':
                            setProgress(eventData.message || 'Processing...');

                            if (eventData.step === 'analyzing') {
                                updateStepStatus('analyzing', 'in-progress', eventData.message);
                            } else if (eventData.step === 'detecting_objects') {
                                updateStepStatus('analyzing', 'complete');
                                updateStepStatus('detecting_objects', 'in-progress', eventData.message);
                            } else if (eventData.step === 'detecting_materials') {
                                updateStepStatus('detecting_objects', 'complete');
                                updateStepStatus('detecting_materials', 'in-progress', eventData.message);
                            } else if (eventData.step === 'generating') {
                                updateStepStatus('detecting_materials', 'complete');
                                updateStepStatus('generating', 'in-progress', eventData.message);
                            }
                            break;

                        case 'analysis_complete':
                            updateStepStatus('detecting_materials', 'complete');
                            updateStepStatus('generating', 'in-progress', 'Creating photorealistic transformation');

                            // Store analysis data (will be returned at the end)
                            if (!result) {
                                result = {
                                    transformedImage: '',
                                    spatialAnalysis: eventData.spatial_analysis || null,
                                    objects: eventData.objects || [],
                                    materials: eventData.materials || [],
                                    costAnalysis: null,
                                    tutorials: [],
                                    productLinks: {},
                                };
                            } else {
                                result.spatialAnalysis = eventData.spatial_analysis || null;
                                result.objects = eventData.objects || [];
                                result.materials = eventData.materials || [];
                            }
                            break;

                        case 'transformation_complete':
                            updateStepStatus('generating', 'complete');
                            updateStepStatus('cost_analysis', 'in-progress', 'Calculating costs');

                            if (!result) {
                                result = {
                                    transformedImage: eventData.transformed_image || '',
                                    spatialAnalysis: null,
                                    objects: [],
                                    materials: [],
                                    costAnalysis: null,
                                    tutorials: [],
                                    productLinks: {},
                                };
                            } else {
                                result.transformedImage = eventData.transformed_image || '';
                            }

                            // Build cost analysis in the shape the Design Studio UI expects
                            // (TransformationCostAnalysis-ish). The backend SSE payload provides a
                            // simpler `cost_estimate`, plus `tutorial_videos` and `product_links`.
                            const tutorialVideos = eventData.tutorial_videos || eventData.tutorial_links || [];
                            const productLinks = eventData.product_links || {};

                            result.tutorials = tutorialVideos;
                            result.productLinks = productLinks;

                            if (eventData.cost_estimate) {
                                const costEst = eventData.cost_estimate;
                                const materialsNeeded = (costEst.materials || []).map((m: any) => ({
                                    material: m.name || m.material || 'Material',
                                    quantity: Number(m.quantity ?? 0),
                                    unit: m.unit || 'unit',
                                    cost_per_unit: Number(m.unit_cost_cad ?? m.unit_cost ?? 0),
                                    total_cost: Number(m.total_cost_cad ?? m.total_cost ?? 0),
                                    category: m.surface || m.category || 'materials',
                                }));

                                const laborHours = Number(costEst.labor_hours ?? costEst.estimated_labor_hours ?? 0);
                                const laborTotal = Number(costEst.total_labor_cost ?? 0);
                                const ratePerHour = laborHours > 0 ? laborTotal / laborHours : 0;

                                const materialsTotal = Number(costEst.total_material_cost ?? 0);
                                const totalProject = Number(costEst.total_project_cost ?? (materialsTotal + laborTotal));

                                result.costAnalysis = {
                                    // Minimal required fields for UI rendering
                                    changes_detected: [],
                                    materials_needed: materialsNeeded,
                                    labor_breakdown: laborHours
                                        ? [{
                                            trade: 'General',
                                            task: 'Installation',
                                            hours: laborHours,
                                            rate_per_hour: Math.round(ratePerHour * 100) / 100,
                                            total_cost: laborTotal,
                                        }]
                                        : [],
                                    timeline: {
                                        total_weeks: 1,
                                        phases: [],
                                    },
                                    cost_summary: {
                                        materials_total: materialsTotal,
                                        labor_total: laborTotal,
                                        permits_fees: 0,
                                        contingency: 0,
                                        total_min: totalProject,
                                        total_max: totalProject,
                                    },
                                    contractor_types_needed: [],
                                    difficulty_level: 'Unknown',
                                    key_considerations: [],

                                    // Recommendations
                                    tutorial_videos: tutorialVideos,
                                    product_links: productLinks,
                                };
                            } else {
                                // Even if cost_estimate is missing, still attach recommendations so
                                // the Products & Videos tab can render.
                                result.costAnalysis = {
                                    changes_detected: [],
                                    materials_needed: [],
                                    labor_breakdown: [],
                                    timeline: { total_weeks: 1, phases: [] },
                                    cost_summary: {
                                        materials_total: 0,
                                        labor_total: 0,
                                        permits_fees: 0,
                                        contingency: 0,
                                        total_min: 0,
                                        total_max: 0,
                                    },
                                    contractor_types_needed: [],
                                    difficulty_level: 'Unknown',
                                    key_considerations: [],
                                    tutorial_videos: tutorialVideos,
                                    product_links: productLinks,
                                };
                            }

                            updateStepStatus('cost_analysis', 'complete');
                            setProgress('Transformation complete!');
                            break;

                        case 'error':
                            setProgress(`Error: ${eventData.error}`);
                            const currentStep = progressSteps.find(s => s.status === 'in-progress');
                            if (currentStep) {
                                updateStepStatus(currentStep.id, 'error', eventData.error);
                            }
                            break;
                    }
                }
            }

            return result;
        } catch (error) {
            console.error('❌ Transformation failed:', error);
            setProgress(`Error: ${error instanceof Error ? error.message : 'Unknown error'}`);

            const currentStep = progressSteps.find(s => s.status === 'in-progress');
            if (currentStep) {
                updateStepStatus(currentStep.id, 'error', error instanceof Error ? error.message : 'Unknown error');
            }

            return null;
        } finally {
            setIsGenerating(false);
        }
    };

    return {
        transform,
        isGenerating,
        progress,
        progressSteps,
        currentStepId,
    };
};
