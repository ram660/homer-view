import React, { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { YouTubeVideoGallery } from '../shared/YouTubeVideoGallery';
import { CustomPromptInput, COST_ESTIMATOR_EXAMPLES } from '../CustomPromptInput';
import CostEstimatorResults from './CostEstimatorResults';

interface CostEstimate {
  project_description?: string;

  // V2 Structure - Research-Based
  project_summary?: {
    project_type: string;
    room_type?: string;
    complexity_level: string;
    confidence_level?: string;
    image_limitations?: string;
  };

  spatial_analysis?: {
    reference_anchor_used: string;
    anchor_pixel_measurement?: string;
    scale_factor: string;
    dimensions: {
      length: string;
      width: string;
      total_area: string;
      calculation_notes?: string;
    };
  };

  material_takeoff?: Array<{
    item_category: string;
    item_name: string;
    specifications?: string;
    quantity_base: string;
    waste_factor_applied: string;
    quantity_with_waste: string;
    purpose?: string;
    budget_unit_cost: number;
    mid_range_unit_cost: number;
    premium_unit_cost: number;
  }>;

  cost_estimates?: {
    budget?: {
      material_total: string;
      price_per_unit?: string;
      regional_multiplier_applied?: string;
    };
    mid_range?: {
      material_total: string;
      price_per_unit?: string;
    };
    premium?: {
      material_total: string;
      price_per_unit?: string;
    };
    cost_breakdown_notes?: string;
  };

  labor_costs?: {
    diy_option: {
      estimated_hours: number;
      skill_level_required: string;
      time_commitment: string;
      difficulty_rating: string;
      learning_curve: string;
    };
    professional_option: {
      estimated_cost_low: number;
      estimated_cost_high: number;
      typical_hourly_rate: number;
      estimated_hours: number;
      contractor_type: string;
    };
    cost_comparison?: {
      diy_savings: number;
      diy_savings_percentage: number;
      recommendation: string;
    };
  };

  total_project_cost?: {
    budget_diy?: { low: number; high: number; currency: string };
    budget_professional?: { low: number; high: number; currency: string };
    mid_range_diy?: { low: number; high: number; currency: string };
    mid_range_professional?: { low: number; high: number; currency: string };
    premium_professional?: { low: number; high: number; currency: string };
    notes?: string;
  };

  timeline_estimate?: {
    diy: string;
    professional: string;
    factors_affecting_timeline?: string[];
    notes?: string;
  };

  product_sourcing?: {
    search_queries: string[];
    suggested_retailers: string;
    online_options?: string[];
  };

  safety_observations?: {
    immediate_hazards: string[] | null;
    potential_issues: string[];
    testing_recommended?: string[];
  };

  // Legacy fields for backward compatibility
  project_analysis?: {
    project_type: string;
    complexity_level: string;
    estimated_square_footage: string;
    key_tasks: string[];
    skill_level_required: string;
    difficulty_factors: string[];
    project_category: string;
    scope_assessment: string;
  };
}

export default function CostEstimatorWorkflow() {
  const [projectDescription, setProjectDescription] = useState('');
  const [selectedImage, setSelectedImage] = useState<File | null>(null);
  const [imagePreview, setImagePreview] = useState<string | null>(null);
  const [projectScope, setProjectScope] = useState('');
  const [userLocation, setUserLocation] = useState('');
  const [customPrompt, setCustomPrompt] = useState('');
  const [loading, setLoading] = useState(false);
  const [estimate, setEstimate] = useState<CostEstimate | null>(null);
  const [error, setError] = useState<string | null>(null);

  const handleImageSelect = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (file) {
      setSelectedImage(file);
      const reader = new FileReader();
      reader.onloadend = () => {
        setImagePreview(reader.result as string);
      };
      reader.readAsDataURL(file);
    }
  };

  const handleEstimate = async () => {
    if (!projectDescription.trim()) {
      setError('Please enter a project description');
      return;
    }

    setLoading(true);
    setError(null);
    setEstimate(null);

    try {
      let base64Image = null;
      if (selectedImage) {
        const reader = new FileReader();
        base64Image = await new Promise<string>((resolve) => {
          reader.onloadend = () => {
            const result = reader.result as string;
            resolve(result.split(',')[1]);
          };
          reader.readAsDataURL(selectedImage);
        });
      }

      const API_URL = (import.meta as any).env?.VITE_API_URL || 'http://localhost:8000';
      console.log('📤 Sending request to:', `${API_URL}/api/v1/workflows/cost-estimator`);

      const response = await fetch(`${API_URL}/api/v1/workflows/cost-estimator`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          project_description: projectDescription,
          image_base64: base64Image,
          project_scope: projectScope || null,
          user_location: userLocation || null,
          include_visuals: true,
          custom_prompt: customPrompt || undefined,
        }),
      });

      const data = await response.json();
      console.log('📥 Response:', data);

      if (data.success && data.report) {
        setEstimate(data.report);
      } else {
        setError(data.error || 'Failed to estimate costs');
      }
    } catch (err) {
      console.error('❌ Error:', err);
      setError(`Error: ${err instanceof Error ? err.message : 'Unknown error'}`);
    } finally {
      setLoading(false);
    }
  };

  const handleExportPDF = async () => {
    if (!estimate) return;

    try {
      const API_URL = (import.meta as any).env?.VITE_API_URL || 'http://localhost:8000';
      const response = await fetch(`${API_URL}/api/v1/workflows/cost-estimator/export-pdf`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          report_data: estimate,
        }),
      });

      if (response.ok) {
        const blob = await response.blob();
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = 'cost_estimate.pdf';
        document.body.appendChild(a);
        a.click();
        window.URL.revokeObjectURL(url);
        document.body.removeChild(a);
      } else {
        setError('Failed to export PDF');
      }
    } catch (err) {
      setError(`PDF export failed: ${err instanceof Error ? err.message : 'Unknown error'}`);
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 via-white to-green-50 p-8">
      <div className="max-w-6xl mx-auto">
        {/* Header */}
        <motion.div
          initial={{ opacity: 0, y: -20 }}
          animate={{ opacity: 1, y: 0 }}
          className="text-center mb-12"
        >
          <h1 className="text-5xl font-bold mb-4 bg-gradient-to-r from-blue-600 to-green-600 bg-clip-text text-transparent">
            💰 Cost Estimator
          </h1>
          <p className="text-xl text-gray-600">
            Get comprehensive cost estimates for your DIY projects
          </p>
        </motion.div>

        {/* Input Form */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          className="bg-white rounded-2xl shadow-xl p-8 mb-8"
        >
          <h2 className="text-2xl font-bold mb-6 text-gray-800">Project Details</h2>

          {/* Project Description */}
          <div className="mb-6">
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Project Description *
            </label>
            <textarea
              value={projectDescription}
              onChange={(e) => setProjectDescription(e.target.value)}
              placeholder="Describe your project (e.g., 'Install hardwood flooring in 12x15 living room')"
              className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent resize-none"
              rows={4}
            />
          </div>

          {/* Optional Image Upload */}
          <div className="mb-6">
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Project Photo (Optional)
            </label>
            <input
              type="file"
              accept="image/*"
              onChange={handleImageSelect}
              className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
            />
            {imagePreview && (
              <img
                src={imagePreview}
                alt="Preview"
                className="mt-4 max-w-xs rounded-lg shadow-md"
              />
            )}
          </div>

          {/* Location Input */}
          <div className="mb-6">
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Location
              <span className="text-gray-500 text-xs ml-2">(Defaults to Vancouver, BC for Canada-focused pricing)</span>
            </label>
            <input
              type="text"
              value={userLocation}
              onChange={(e) => setUserLocation(e.target.value)}
              placeholder="Vancouver, BC (default)"
              className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
              maxLength={100}
            />
            <p className="mt-2 text-sm text-gray-500">
              💡 <strong>Regional Pricing:</strong> Vancouver BC (15-18% premium), West Coast US (8-10%), Default (1.0x)
            </p>
          </div>

          {/* Custom Instructions */}
          <CustomPromptInput
            value={customPrompt}
            onChange={setCustomPrompt}
            examples={COST_ESTIMATOR_EXAMPLES}
          />

          {/* Estimate Button */}
          <button
            onClick={handleEstimate}
            disabled={loading || !projectDescription.trim()}
            className="w-full bg-gradient-to-r from-blue-600 to-green-600 text-white py-4 px-8 rounded-lg font-semibold text-lg hover:shadow-lg transition-all disabled:opacity-50 disabled:cursor-not-allowed"
          >
            {loading ? '⏳ Estimating Costs...' : '💰 Estimate Project Cost'}
          </button>
        </motion.div>

        {/* Error Display */}
        <AnimatePresence>
          {error && (
            <motion.div
              initial={{ opacity: 0, y: -10 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -10 }}
              className="bg-red-50 border border-red-200 text-red-700 px-6 py-4 rounded-lg mb-8"
            >
              ❌ {error}
            </motion.div>
          )}
        </AnimatePresence>

        {/* Results Display */}
        <AnimatePresence>
          {estimate && (
            <CostEstimatorResults estimate={estimate} onExportPDF={handleExportPDF} />
          )}
        </AnimatePresence>
      </div>
    </div>
  );
}
