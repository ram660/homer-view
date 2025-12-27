import React, { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';

interface InstallationAssessment {
  product_description?: string;
  user_skill_level?: string;
  product_analysis?: {
    product_type: string;
    product_category: string;
    installation_type: string;
    mounting_requirements: string;
    connections_required: string[];
    structural_modifications: string;
    product_weight: string;
    dimensions: string;
    special_considerations: string[];
  };
  difficulty_assessment?: {
    overall_difficulty: string;
    difficulty_score: number;
    skill_level_required: string;
    complexity_factors: string[];
    simplicity_factors: string[];
    professional_recommended: boolean;
    professional_required: boolean;
    reasoning: string;
    suitable_for_diy: boolean;
    diy_conditions: string;
  };
  required_tools?: {
    basic_tools: Array<{
      tool_name: string;
      purpose: string;
      commonly_owned: boolean;
    }>;
    specialty_tools: Array<{
      tool_name: string;
      purpose: string;
      rental_option: boolean;
      alternatives: string;
    }>;
    safety_equipment: Array<{
      equipment_name: string;
      purpose: string;
      required: boolean;
    }>;
    optional_tools: string[];
  };
  required_skills?: {
    technical_skills: string[];
    knowledge_areas: string[];
    experience_recommended: string;
    learning_resources: string[];
    prerequisite_projects: string[];
  };
  safety_considerations?: {
    critical_warnings: string[];
    electrical_safety: string[];
    plumbing_safety: string[];
    structural_safety: string[];
    chemical_hazards: string[];
    physical_hazards: string[];
    code_compliance: string[];
    when_to_call_professional: string[];
  };
  installation_steps?: {
    preparation_steps: Array<{
      step_number: number;
      title: string;
      description: string;
      estimated_time: string;
      tips?: string[];
    }>;
    installation_steps: Array<{
      step_number: number;
      title: string;
      description: string;
      estimated_time: string;
      warnings?: string[];
      tips?: string[];
    }>;
    finishing_steps: Array<{
      step_number: number;
      title: string;
      description: string;
      estimated_time: string;
    }>;
    testing_verification: string[];
  };
  time_estimate?: {
    beginner_time_hours: number;
    intermediate_time_hours: number;
    advanced_time_hours: number;
    professional_time_hours: number;
    time_breakdown: {
      preparation: string;
      installation: string;
      finishing: string;
      cleanup: string;
    };
    factors_affecting_time: string[];
    time_saving_tips: string[];
  };
  common_mistakes?: Array<{
    mistake: string;
    consequence: string;
    how_to_avoid: string;
  }>;
  tips_and_tricks?: Array<{
    tip: string;
    benefit: string;
    when_to_use: string;
  }>;
  visual_aids?: {
    installation_diagram?: string;
    tool_checklist?: string;
    safety_infographic?: string;
    step_by_step_guide?: string;
  };
}

export default function InstallationAssessmentWorkflow() {
  const [productDescription, setProductDescription] = useState('');
  const [selectedImage, setSelectedImage] = useState<File | null>(null);
  const [skillLevel, setSkillLevel] = useState<string>('intermediate');
  const [loading, setLoading] = useState(false);
  const [assessment, setAssessment] = useState<InstallationAssessment | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [imagePreview, setImagePreview] = useState<string | null>(null);

  const handleImageChange = (e: React.ChangeEvent<HTMLInputElement>) => {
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

  const handleAssess = async () => {
    if (!productDescription.trim()) {
      setError('Please enter a product description');
      return;
    }

    setLoading(true);
    setError(null);

    try {
      // Convert image to base64 if present
      let base64Image = null;
      if (selectedImage) {
        base64Image = await new Promise<string>((resolve) => {
          const reader = new FileReader();
          reader.onloadend = () => resolve(reader.result as string);
          reader.readAsDataURL(selectedImage);
        });
      }

      const API_URL = (import.meta as any).env?.VITE_API_URL || 'http://localhost:8000';

      console.log('📤 Sending request to:', `${API_URL}/api/v1/workflows/installation-assessment`);
      console.log('📤 Request body:', {
        product_description: productDescription,
        user_skill_level: skillLevel,
        include_visuals: true,
      });

      const response = await fetch(`${API_URL}/api/v1/workflows/installation-assessment`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          product_description: productDescription,
          image_base64: base64Image,
          user_skill_level: skillLevel,
          include_visuals: true,
        }),
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const data = await response.json();
      console.log('📥 Response:', data);

      if (data.success && data.report) {
        setAssessment(data.report);
      } else {
        setError(data.error || 'Failed to assess installation');
      }
    } catch (err: any) {
      console.error('❌ Error:', err);
      setError(err.message || 'An error occurred while assessing installation');
    } finally {
      setLoading(false);
    }
  };

  const handleExportPDF = async () => {
    if (!assessment) return;

    try {
      const API_URL = (import.meta as any).env?.VITE_API_URL || 'http://localhost:8000';

      const response = await fetch(`${API_URL}/api/v1/workflows/installation-assessment/export-pdf`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          report_data: assessment,
        }),
      });

      if (!response.ok) {
        throw new Error('Failed to generate PDF');
      }

      const blob = await response.blob();
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = 'installation_assessment.pdf';
      document.body.appendChild(a);
      a.click();
      window.URL.revokeObjectURL(url);
      document.body.removeChild(a);
    } catch (err: any) {
      console.error('❌ PDF export error:', err);
      setError('Failed to export PDF');
    }
  };

  const getDifficultyColor = (difficulty: string) => {
    const lower = difficulty.toLowerCase();
    if (lower.includes('easy')) return 'text-green-600 bg-green-50';
    if (lower.includes('moderate')) return 'text-yellow-600 bg-yellow-50';
    if (lower.includes('hard')) return 'text-orange-600 bg-orange-50';
    if (lower.includes('professional')) return 'text-red-600 bg-red-50';
    return 'text-gray-600 bg-gray-50';
  };

  const getDifficultyBadgeColor = (score: number) => {
    if (score <= 3) return 'bg-green-500';
    if (score <= 6) return 'bg-yellow-500';
    return 'bg-red-500';
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 via-white to-purple-50 p-8">
      <div className="max-w-7xl mx-auto">
        {/* Header */}
        <motion.div
          initial={{ opacity: 0, y: -20 }}
          animate={{ opacity: 1, y: 0 }}
          className="text-center mb-12"
        >
          <h1 className="text-5xl font-bold text-gray-900 mb-4">
            🔧 Installation Assessment
          </h1>
          <p className="text-xl text-gray-600">
            Get expert guidance on installation difficulty, tools needed, and step-by-step instructions
          </p>
        </motion.div>

        {/* Input Form */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.1 }}
          className="bg-white rounded-2xl shadow-xl p-8 mb-8"
        >
          <h2 className="text-2xl font-bold text-gray-900 mb-6">Product Information</h2>

          {/* Product Description */}
          <div className="mb-6">
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Product Description *
            </label>
            <textarea
              value={productDescription}
              onChange={(e) => setProductDescription(e.target.value)}
              placeholder="e.g., Glacier Bay Constructor 4-in Centerset Double Handle Bathroom Faucet in Polished Chrome"
              className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent resize-none"
              rows={3}
            />
          </div>

          {/* Skill Level */}
          <div className="mb-6">
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Your Skill Level
            </label>
            <select
              value={skillLevel}
              onChange={(e) => setSkillLevel(e.target.value)}
              className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
            >
              <option value="beginner">Beginner - Limited DIY experience</option>
              <option value="intermediate">Intermediate - Some DIY experience</option>
              <option value="advanced">Advanced - Extensive DIY experience</option>
            </select>
          </div>

          {/* Image Upload */}
          <div className="mb-6">
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Product Image (Optional)
            </label>
            <input
              type="file"
              accept="image/*"
              onChange={handleImageChange}
              className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
            />
            {imagePreview && (
              <div className="mt-4">
                <img
                  src={imagePreview}
                  alt="Preview"
                  className="max-w-xs rounded-lg shadow-md"
                />
              </div>
            )}
          </div>

          {/* Assess Button */}
          <button
            onClick={handleAssess}
            disabled={loading || !productDescription.trim()}
            className="w-full bg-gradient-to-r from-blue-600 to-purple-600 text-white font-semibold py-4 px-8 rounded-lg hover:from-blue-700 hover:to-purple-700 disabled:opacity-50 disabled:cursor-not-allowed transition-all duration-200 shadow-lg hover:shadow-xl"
          >
            {loading ? (
              <span className="flex items-center justify-center">
                <svg className="animate-spin -ml-1 mr-3 h-5 w-5 text-white" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
                  <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle>
                  <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
                </svg>
                Assessing Installation...
              </span>
            ) : (
              '🔧 Assess Installation'
            )}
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
              <p className="font-medium">❌ {error}</p>
            </motion.div>
          )}
        </AnimatePresence>

        {/* Results Display */}
        <AnimatePresence>
          {assessment && (
            <motion.div
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: 20 }}
              className="space-y-8"
            >
              {/* Export PDF Button */}
              <div className="flex justify-end">
                <button
                  onClick={handleExportPDF}
                  className="bg-gradient-to-r from-green-600 to-teal-600 text-white font-semibold py-3 px-6 rounded-lg hover:from-green-700 hover:to-teal-700 transition-all duration-200 shadow-lg hover:shadow-xl flex items-center gap-2"
                >
                  <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 10v6m0 0l-3-3m3 3l3-3m2 8H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
                  </svg>
                  Export PDF
                </button>
              </div>

              {/* Difficulty Assessment */}
              {assessment.difficulty_assessment && (
                <div className="bg-white rounded-2xl shadow-xl p-8">
                  <h2 className="text-3xl font-bold text-gray-900 mb-6">📊 Difficulty Assessment</h2>

                  <div className="grid grid-cols-1 md:grid-cols-2 gap-6 mb-6">
                    <div className={`p-6 rounded-lg ${getDifficultyColor(assessment.difficulty_assessment.overall_difficulty)}`}>
                      <div className="text-sm font-medium mb-2">Overall Difficulty</div>
                      <div className="text-2xl font-bold">{assessment.difficulty_assessment.overall_difficulty}</div>
                    </div>

                    <div className="p-6 rounded-lg bg-gray-50">
                      <div className="text-sm font-medium text-gray-600 mb-2">Difficulty Score</div>
                      <div className="flex items-center gap-3">
                        <div className="text-2xl font-bold text-gray-900">{assessment.difficulty_assessment.difficulty_score}/10</div>
                        <div className={`h-3 flex-1 bg-gray-200 rounded-full overflow-hidden`}>
                          <div
                            className={`h-full ${getDifficultyBadgeColor(assessment.difficulty_assessment.difficulty_score)}`}
                            style={{ width: `${(assessment.difficulty_assessment.difficulty_score / 10) * 100}%` }}
                          />
                        </div>
                      </div>
                    </div>

                    <div className="p-6 rounded-lg bg-blue-50">
                      <div className="text-sm font-medium text-blue-600 mb-2">Skill Level Required</div>
                      <div className="text-xl font-bold text-blue-900">{assessment.difficulty_assessment.skill_level_required}</div>
                    </div>

                    <div className="p-6 rounded-lg bg-purple-50">
                      <div className="text-sm font-medium text-purple-600 mb-2">Suitable for DIY?</div>
                      <div className="text-xl font-bold text-purple-900">
                        {assessment.difficulty_assessment.suitable_for_diy ? '✅ Yes' : '❌ No'}
                      </div>
                    </div>
                  </div>

                  <div className="mb-6">
                    <h3 className="text-lg font-semibold text-gray-900 mb-3">Assessment</h3>
                    <p className="text-gray-700">{assessment.difficulty_assessment.reasoning}</p>
                  </div>

                  {assessment.difficulty_assessment.complexity_factors && assessment.difficulty_assessment.complexity_factors.length > 0 && (
                    <div className="mb-4">
                      <h3 className="text-lg font-semibold text-gray-900 mb-3">Complexity Factors</h3>
                      <ul className="space-y-2">
                        {assessment.difficulty_assessment.complexity_factors.map((factor, idx) => (
                          <li key={idx} className="flex items-start gap-2">
                            <span className="text-orange-500 mt-1">⚠️</span>
                            <span className="text-gray-700">{factor}</span>
                          </li>
                        ))}
                      </ul>
                    </div>
                  )}

                  {assessment.difficulty_assessment.simplicity_factors && assessment.difficulty_assessment.simplicity_factors.length > 0 && (
                    <div>
                      <h3 className="text-lg font-semibold text-gray-900 mb-3">What Makes It Easier</h3>
                      <ul className="space-y-2">
                        {assessment.difficulty_assessment.simplicity_factors.map((factor, idx) => (
                          <li key={idx} className="flex items-start gap-2">
                            <span className="text-green-500 mt-1">✅</span>
                            <span className="text-gray-700">{factor}</span>
                          </li>
                        ))}
                      </ul>
                    </div>
                  )}
                </div>
              )}

              {/* Time Estimate */}
              {assessment.time_estimate && (
                <div className="bg-white rounded-2xl shadow-xl p-8">
                  <h2 className="text-3xl font-bold text-gray-900 mb-6">⏱️ Time Estimate</h2>

                  <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-6">
                    <div className="p-4 rounded-lg bg-green-50 border border-green-200">
                      <div className="text-xs font-medium text-green-600 mb-1">Beginner</div>
                      <div className="text-2xl font-bold text-green-900">{assessment.time_estimate.beginner_time_hours}h</div>
                    </div>
                    <div className="p-4 rounded-lg bg-blue-50 border border-blue-200">
                      <div className="text-xs font-medium text-blue-600 mb-1">Intermediate</div>
                      <div className="text-2xl font-bold text-blue-900">{assessment.time_estimate.intermediate_time_hours}h</div>
                    </div>
                    <div className="p-4 rounded-lg bg-purple-50 border border-purple-200">
                      <div className="text-xs font-medium text-purple-600 mb-1">Advanced</div>
                      <div className="text-2xl font-bold text-purple-900">{assessment.time_estimate.advanced_time_hours}h</div>
                    </div>
                    <div className="p-4 rounded-lg bg-gray-50 border border-gray-200">
                      <div className="text-xs font-medium text-gray-600 mb-1">Professional</div>
                      <div className="text-2xl font-bold text-gray-900">{assessment.time_estimate.professional_time_hours}h</div>
                    </div>
                  </div>

                  {assessment.time_estimate.time_breakdown && (
                    <div className="mb-4">
                      <h3 className="text-lg font-semibold text-gray-900 mb-3">Time Breakdown</h3>
                      <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
                        <div className="p-3 bg-gray-50 rounded-lg">
                          <div className="text-xs text-gray-600">Preparation</div>
                          <div className="font-semibold text-gray-900">{assessment.time_estimate.time_breakdown.preparation}</div>
                        </div>
                        <div className="p-3 bg-gray-50 rounded-lg">
                          <div className="text-xs text-gray-600">Installation</div>
                          <div className="font-semibold text-gray-900">{assessment.time_estimate.time_breakdown.installation}</div>
                        </div>
                        <div className="p-3 bg-gray-50 rounded-lg">
                          <div className="text-xs text-gray-600">Finishing</div>
                          <div className="font-semibold text-gray-900">{assessment.time_estimate.time_breakdown.finishing}</div>
                        </div>
                        <div className="p-3 bg-gray-50 rounded-lg">
                          <div className="text-xs text-gray-600">Cleanup</div>
                          <div className="font-semibold text-gray-900">{assessment.time_estimate.time_breakdown.cleanup}</div>
                        </div>
                      </div>
                    </div>
                  )}
                </div>
              )}


              {/* Required Tools */}
              {assessment.required_tools && (
                <div className="bg-white rounded-2xl shadow-xl p-8">
                  <h2 className="text-3xl font-bold text-gray-900 mb-6">🔧 Required Tools</h2>

                  {assessment.required_tools.basic_tools && assessment.required_tools.basic_tools.length > 0 && (
                    <div className="mb-6">
                      <h3 className="text-xl font-semibold text-gray-900 mb-4">Basic Tools</h3>
                      <div className="overflow-x-auto">
                        <table className="w-full">
                          <thead className="bg-gray-50">
                            <tr>
                              <th className="px-4 py-3 text-left text-sm font-semibold text-gray-700">Tool</th>
                              <th className="px-4 py-3 text-left text-sm font-semibold text-gray-700">Purpose</th>
                              <th className="px-4 py-3 text-left text-sm font-semibold text-gray-700">Commonly Owned</th>
                            </tr>
                          </thead>
                          <tbody className="divide-y divide-gray-200">
                            {assessment.required_tools.basic_tools.map((tool, idx) => (
                              <tr key={idx} className="hover:bg-gray-50">
                                <td className="px-4 py-3 font-medium text-gray-900">{tool.tool_name}</td>
                                <td className="px-4 py-3 text-gray-700">{tool.purpose}</td>
                                <td className="px-4 py-3">
                                  {tool.commonly_owned ? (
                                    <span className="text-green-600">✅ Yes</span>
                                  ) : (
                                    <span className="text-orange-600">⚠️ May need to purchase</span>
                                  )}
                                </td>
                              </tr>
                            ))}
                          </tbody>
                        </table>
                      </div>
                    </div>
                  )}

                  {assessment.required_tools.specialty_tools && assessment.required_tools.specialty_tools.length > 0 && (
                    <div className="mb-6">
                      <h3 className="text-xl font-semibold text-gray-900 mb-4">Specialty Tools</h3>
                      <div className="space-y-3">
                        {assessment.required_tools.specialty_tools.map((tool, idx) => (
                          <div key={idx} className="p-4 bg-yellow-50 border border-yellow-200 rounded-lg">
                            <div className="font-semibold text-gray-900 mb-1">{tool.tool_name}</div>
                            <div className="text-sm text-gray-700 mb-2">{tool.purpose}</div>
                            {tool.rental_option && (
                              <div className="text-sm text-blue-600">💡 Rental available</div>
                            )}
                            {tool.alternatives && (
                              <div className="text-sm text-gray-600 mt-1">Alternative: {tool.alternatives}</div>
                            )}
                          </div>
                        ))}
                      </div>
                    </div>
                  )}

                  {assessment.required_tools.safety_equipment && assessment.required_tools.safety_equipment.length > 0 && (
                    <div>
                      <h3 className="text-xl font-semibold text-gray-900 mb-4">Safety Equipment</h3>
                      <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
                        {assessment.required_tools.safety_equipment.map((equipment, idx) => (
                          <div key={idx} className={`p-4 rounded-lg ${equipment.required ? 'bg-red-50 border border-red-200' : 'bg-gray-50'}`}>
                            <div className="flex items-start gap-2">
                              <span className="text-xl">{equipment.required ? '⚠️' : '🛡️'}</span>
                              <div>
                                <div className="font-semibold text-gray-900">{equipment.equipment_name}</div>
                                <div className="text-sm text-gray-700">{equipment.purpose}</div>
                                {equipment.required && (
                                  <div className="text-xs text-red-600 font-medium mt-1">REQUIRED</div>
                                )}
                              </div>
                            </div>
                          </div>
                        ))}
                      </div>
                    </div>
                  )}
                </div>
              )}

              {/* Safety Considerations */}
              {assessment.safety_considerations && (
                <div className="bg-white rounded-2xl shadow-xl p-8 border-2 border-red-200">
                  <h2 className="text-3xl font-bold text-red-600 mb-6">⚠️ Safety Considerations</h2>

                  {assessment.safety_considerations.critical_warnings && assessment.safety_considerations.critical_warnings.length > 0 && (
                    <div className="mb-6 p-6 bg-red-50 border-2 border-red-300 rounded-lg">
                      <h3 className="text-xl font-bold text-red-700 mb-4">🚨 CRITICAL WARNINGS</h3>
                      <ul className="space-y-3">
                        {assessment.safety_considerations.critical_warnings.map((warning, idx) => (
                          <li key={idx} className="flex items-start gap-3">
                            <span className="text-red-600 text-xl mt-0.5">⚠️</span>
                            <span className="text-red-900 font-medium">{warning}</span>
                          </li>
                        ))}
                      </ul>
                    </div>
                  )}

                  <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                    {assessment.safety_considerations.electrical_safety && assessment.safety_considerations.electrical_safety.length > 0 && (
                      <div className="p-4 bg-yellow-50 rounded-lg">
                        <h4 className="font-semibold text-gray-900 mb-2">⚡ Electrical Safety</h4>
                        <ul className="space-y-1 text-sm">
                          {assessment.safety_considerations.electrical_safety.map((item, idx) => (
                            <li key={idx} className="text-gray-700">• {item}</li>
                          ))}
                        </ul>
                      </div>
                    )}

                    {assessment.safety_considerations.plumbing_safety && assessment.safety_considerations.plumbing_safety.length > 0 && (
                      <div className="p-4 bg-blue-50 rounded-lg">
                        <h4 className="font-semibold text-gray-900 mb-2">💧 Plumbing Safety</h4>
                        <ul className="space-y-1 text-sm">
                          {assessment.safety_considerations.plumbing_safety.map((item, idx) => (
                            <li key={idx} className="text-gray-700">• {item}</li>
                          ))}
                        </ul>
                      </div>
                    )}

                    {assessment.safety_considerations.structural_safety && assessment.safety_considerations.structural_safety.length > 0 && (
                      <div className="p-4 bg-orange-50 rounded-lg">
                        <h4 className="font-semibold text-gray-900 mb-2">🏗️ Structural Safety</h4>
                        <ul className="space-y-1 text-sm">
                          {assessment.safety_considerations.structural_safety.map((item, idx) => (
                            <li key={idx} className="text-gray-700">• {item}</li>
                          ))}
                        </ul>
                      </div>
                    )}

                    {assessment.safety_considerations.physical_hazards && assessment.safety_considerations.physical_hazards.length > 0 && (
                      <div className="p-4 bg-red-50 rounded-lg">
                        <h4 className="font-semibold text-gray-900 mb-2">🤕 Physical Hazards</h4>
                        <ul className="space-y-1 text-sm">
                          {assessment.safety_considerations.physical_hazards.map((item, idx) => (
                            <li key={idx} className="text-gray-700">• {item}</li>
                          ))}
                        </ul>
                      </div>
                    )}
                  </div>
                </div>
              )}

              {/* Installation Steps */}
              {assessment.installation_steps && (
                <div className="bg-white rounded-2xl shadow-xl p-8">
                  <h2 className="text-3xl font-bold text-gray-900 mb-6">📝 Installation Steps</h2>

                  {assessment.installation_steps.preparation_steps && assessment.installation_steps.preparation_steps.length > 0 && (
                    <div className="mb-8">
                      <h3 className="text-xl font-semibold text-blue-600 mb-4">Preparation</h3>
                      <div className="space-y-4">
                        {assessment.installation_steps.preparation_steps.map((step, idx) => (
                          <div key={idx} className="flex gap-4">
                            <div className="flex-shrink-0 w-8 h-8 bg-blue-500 text-white rounded-full flex items-center justify-center font-bold">
                              {step.step_number}
                            </div>
                            <div className="flex-1">
                              <h4 className="font-semibold text-gray-900 mb-1">{step.title}</h4>
                              <p className="text-gray-700 text-sm mb-2">{step.description}</p>
                              {step.estimated_time && (
                                <div className="text-xs text-gray-500">⏱️ {step.estimated_time}</div>
                              )}
                            </div>
                          </div>
                        ))}
                      </div>
                    </div>
                  )}

                  {assessment.installation_steps.installation_steps && assessment.installation_steps.installation_steps.length > 0 && (
                    <div className="mb-8">
                      <h3 className="text-xl font-semibold text-green-600 mb-4">Main Installation</h3>
                      <div className="space-y-4">
                        {assessment.installation_steps.installation_steps.map((step, idx) => (
                          <div key={idx} className="flex gap-4">
                            <div className="flex-shrink-0 w-8 h-8 bg-green-500 text-white rounded-full flex items-center justify-center font-bold">
                              {step.step_number}
                            </div>
                            <div className="flex-1">
                              <h4 className="font-semibold text-gray-900 mb-1">{step.title}</h4>
                              <p className="text-gray-700 text-sm mb-2">{step.description}</p>
                              {step.warnings && step.warnings.length > 0 && (
                                <div className="bg-yellow-50 border border-yellow-200 rounded p-2 mb-2">
                                  {step.warnings.map((warning, wIdx) => (
                                    <div key={wIdx} className="text-xs text-yellow-800">⚠️ {warning}</div>
                                  ))}
                                </div>
                              )}
                              {step.estimated_time && (
                                <div className="text-xs text-gray-500">⏱️ {step.estimated_time}</div>
                              )}
                            </div>
                          </div>
                        ))}
                      </div>
                    </div>
                  )}
                </div>
              )}

              {/* Common Mistakes */}
              {assessment.common_mistakes && assessment.common_mistakes.length > 0 && (
                <div className="bg-white rounded-2xl shadow-xl p-8">
                  <h2 className="text-3xl font-bold text-gray-900 mb-6">❌ Common Mistakes to Avoid</h2>
                  <div className="space-y-4">
                    {assessment.common_mistakes.map((mistake, idx) => (
                      <div key={idx} className="p-4 bg-red-50 border border-red-200 rounded-lg">
                        <h3 className="font-semibold text-red-900 mb-2">❌ {mistake.mistake}</h3>
                        <p className="text-sm text-gray-700 mb-2"><span className="font-medium">Consequence:</span> {mistake.consequence}</p>
                        <p className="text-sm text-green-700"><span className="font-medium">How to avoid:</span> {mistake.how_to_avoid}</p>
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {/* Tips and Tricks */}
              {assessment.tips_and_tricks && assessment.tips_and_tricks.length > 0 && (
                <div className="bg-white rounded-2xl shadow-xl p-8">
                  <h2 className="text-3xl font-bold text-gray-900 mb-6">💡 Pro Tips & Tricks</h2>
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                    {assessment.tips_and_tricks.map((tip, idx) => (
                      <div key={idx} className="p-4 bg-blue-50 border border-blue-200 rounded-lg">
                        <h3 className="font-semibold text-blue-900 mb-2">💡 {tip.tip}</h3>
                        <p className="text-sm text-gray-700 mb-2">{tip.benefit}</p>
                        {tip.when_to_use && (
                          <p className="text-xs text-blue-600"><span className="font-medium">When to use:</span> {tip.when_to_use}</p>
                        )}
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {/* Visual Aids */}
              {assessment.visual_aids && (
                <div className="bg-white rounded-2xl shadow-xl p-8">
                  <h2 className="text-3xl font-bold text-gray-900 mb-6">🎨 Visual Guides</h2>
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                    {assessment.visual_aids.installation_diagram && (
                      <div>
                        <h3 className="text-lg font-semibold text-gray-900 mb-3">Installation Diagram</h3>
                        <img
                          src={assessment.visual_aids.installation_diagram}
                          alt="Installation Diagram"
                          className="w-full rounded-lg shadow-md"
                        />
                      </div>
                    )}

                    {assessment.visual_aids.tool_checklist && (
                      <div>
                        <h3 className="text-lg font-semibold text-gray-900 mb-3">Tool Checklist</h3>
                        <img
                          src={assessment.visual_aids.tool_checklist}
                          alt="Tool Checklist"
                          className="w-full rounded-lg shadow-md"
                        />
                      </div>
                    )}

                    {assessment.visual_aids.safety_infographic && (
                      <div>
                        <h3 className="text-lg font-semibold text-gray-900 mb-3">Safety Guide</h3>
                        <img
                          src={assessment.visual_aids.safety_infographic}
                          alt="Safety Guide"
                          className="w-full rounded-lg shadow-md"
                        />
                      </div>
                    )}

                    {assessment.visual_aids.step_by_step_guide && (
                      <div>
                        <h3 className="text-lg font-semibold text-gray-900 mb-3">Step-by-Step Guide</h3>
                        <img
                          src={assessment.visual_aids.step_by_step_guide}
                          alt="Step-by-Step Guide"
                          className="w-full rounded-lg shadow-md"
                        />
                      </div>
                    )}
                  </div>
                </div>
              )}
            </motion.div>
          )}
        </AnimatePresence>
      </div>
    </div>
  );
}

