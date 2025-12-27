import React, { useState, useRef } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { DIYGuideDisplay } from '../diy/DIYGuideDisplay';

interface ValidationResult {
  mode: 'validate';
  status: 'normal' | 'monitor' | 'action_needed' | 'urgent';
  severity_score: number;
  safety: boolean;
  timeline: 'immediate' | 'this_week' | 'this_month' | 'this_year' | 'cosmetic_only';
  explanation: string;
  next_steps: string[];
  professional_needed: boolean;
  watch_for: string[];
  confidence: number;
}

interface FixReport {
  mode?: 'diagnose' | 'validate';
  problem_diagnosis?: {
    likely_cause: string;
    severity: 'minor' | 'moderate' | 'major' | 'emergency';
   urgency_assessment: string;
    safety_level: 'safe_diy' | 'caution_required' | 'professional_only';
    problem_type: string;
    additional_diagnosis?: string;
  };
  safety_considerations?: {
    critical_warnings: string[];
    safety_equipment_required: string[];
    preparation_steps: string[];
    hazard_alerts: string[];
    emergency_procedures?: string[];
  };
  repair_instructions?: {
    difficulty_level: string;
    estimated_time: string;
    steps: Array<{
      step_number: number;
      instruction: string;
      safety_note?: string;
      image_description: string;
    }>;
    common_mistakes: string[];
    pro_tips: string[];
  };
  parts_and_tools?: {
    required_parts: Array<{
      part_name: string;
      quantity: number;
      specifications: string;
      notes?: string;
      product_recommendations?: {
        purchase_options: Array<{
          retailer: string;
          product_name: string;
          price: number;
          url: string;
          in_stock?: boolean;
        }>;
      };
    }>;
    required_tools: Array<{
      tool_name: string;
      owned_commonly: boolean;
      purpose?: string;
    }>;
  };
  cost_analysis?: {
    diy_cost: {
      parts: number;
      tools_if_needed: number;
      total_low: number;
      total_high: number;
    };
    professional_cost: {
      estimated_low: number;
      estimated_high: number;
      typical_service_call: number;
    };
    recommendation: {
      suggestion: 'diy_repair' | 'hire_professional' | 'consider_replacement' | 'get_quotes';
      reasoning: string;
      break_even_analysis?: string;
    };
  };
  when_to_call_pro?: {
    call_professional_if: string[];
    emergency_contacts: Array<{
      service_type: string;
      when_to_call: string;
      typical_number: string;
    }>;
  };
  repair_guide?: any;  // DIYGuide object from backend
  visual_aids?: {
    problem_diagram?: string;
    repair_steps_guide?: string;
    safety_infographic?: string;
    before_after_transformation?: {
      before_image: string;
      after_image: string;
      transformation_description: string;
      repair_type: string;
    };
  };
  problem_description?: string;
  youtube_videos?: Array<{
    id: string;
    title: string;
    url: string;
    thumbnail: string;
    channel: string;
  }>;
}

export default function FixRepairWorkflow() {
  const [mode, setMode] = useState<'diagnose' | 'validate'>('diagnose');  // NEW: Mode selector
  const [problemDescription, setProblemDescription] = useState('');
  const [selectedImage, setSelectedImage] = useState<File | null>(null);
  const [imagePreview, setImagePreview] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);
  const [report, setReport] = useState<FixReport | ValidationResult | null>(null);  // UPDATED: Can be validation result
  const [error, setError] = useState<string | null>(null);
  const fileInputRef = useRef<HTMLInputElement>(null);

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

  const handleAnalyze = async () => {
    if (!problemDescription.trim()) {
      setError('Please describe the problem');
      return;
    }

    setLoading(true);
    setError(null);
    setReport(null);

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

      const API_URL = (import.meta as any).env?.VITE_API_URL || '';
      const response = await fetch(`${API_URL}/api/v1/workflows/fix-repair`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          problem_description: problemDescription,
          images: base64Image ? [base64Image] : undefined,
          mode: mode,  // NEW: Pass mode parameter
        }),
      });

      const data = await response.json();

      if (data.success && data.report) {
        setReport(data.report);
      } else {
        setError(data.error || 'Failed to generate fix report');
      }
    } catch (err) {
      setError(`Error: ${err instanceof Error ? err.message : 'Unknown error'}`);
    } finally {
      setLoading(false);
    }
  };

  const getSeverityColor = (severity?: string) => {
    switch (severity) {
      case 'emergency': return 'bg-red-100 text-red-800 border-red-300';
      case 'major': return 'bg-orange-100 text-orange-800 border-orange-300';
      case 'moderate': return 'bg-yellow-100 text-yellow-800 border-yellow-300';
      case 'minor': return 'bg-green-100 text-green-800 border-green-300';
      default: return 'bg-gray-100 text-gray-800 border-gray-300';
    }
  };

  const getSafetyLevelColor = (level?: string) => {
    switch (level) {
      case 'professional_only': return 'bg-red-600 text-white';
      case 'caution_required': return 'bg-yellow-500 text-white';
      case 'safe_diy': return 'bg-green-600 text-white';
      default: return 'bg-gray-600 text-white';
    }
  };

  return (
    <div className="max-w-6xl mx-auto p-6">
      {/* Header */}
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-slate-900 mb-2">🔧 Fix & Repair Helper</h1>
        <p className="text-slate-600">
          Diagnose problems, get step-by-step repair instructions, and know when to call a pro
        </p>
      </div>

      {/* Mode Selector */}
      <div className="bg-white rounded-lg shadow-md p-4 mb-6">
        <div className="flex items-center justify-center gap-2">
          <button
            onClick={() => setMode('diagnose')}
            className={`flex-1 px-6 py-3 rounded-lg font-medium transition-all ${
              mode === 'diagnose'
                ? 'bg-gradient-to-r from-blue-600 to-green-600 text-white shadow-lg scale-105'
                : 'bg-slate-100 text-slate-600 hover:bg-slate-200'
            }`}
          >
            🔨 Diagnose & Repair
          </button>
          <button
            onClick={() => setMode('validate')}
            className={`flex-1 px-6 py-3 rounded-lg font-medium transition-all ${
              mode === 'validate'
                ? 'bg-gradient-to-r from-purple-600 to-pink-600 text-white shadow-lg scale-105'
                : 'bg-slate-100 text-slate-600 hover:bg-slate-200'
            }`}
          >
            🔍 Is This Normal?
          </button>
        </div>
        <p className="text-center text-sm text-slate-500 mt-3">
          {mode === 'diagnose' 
            ? 'Get full repair instructions, parts, costs, and step-by-step guidance' 
            : 'Quick assessment: Should you worry? Is it urgent? What to watch for?'}
        </p>
      </div>

      {/* Input Form */}
      <div className="bg-white rounded-lg shadow-md p-6 mb-6">
        <div className="space-y-6">
          {/* Problem Description */}
          <div>
            <label className="block text-sm font-medium text-slate-700 mb-2">
              What's the problem? *
            </label>
            <textarea
              value={problemDescription}
              onChange={(e) => setProblemDescription(e.target.value)}
              placeholder="e.g., Kitchen faucet dripping constantly, outlet not working, toilet running..."
              className="w-full px-4 py-3 border border-slate-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent resize-none"
              rows={3}
            />
          </div>

          {/* Image Upload */}
          <div>
            <label className="block text-sm font-medium text-slate-700 mb-2">
              Photo of the problem (Optional)
            </label>
            <div className="flex items-center gap-4">
              <input
                ref={fileInputRef}
                type="file"
                accept="image/*"
                onChange={handleImageSelect}
                className="hidden"
              />
              <button
                onClick={() => fileInputRef.current?.click()}
                className="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors"
              >
                📷 Upload Photo
              </button>
              {selectedImage && (
                <span className="text-sm text-slate-600">{selectedImage.name}</span>
              )}
            </div>
            {imagePreview && (
              <div className="mt-4">
                <img
                  src={imagePreview}
                  alt="Problem preview"
                  className="max-w-md rounded-lg border border-slate-200"
                />
              </div>
            )}
          </div>

          {/* Analyze Button */}
          <button
            onClick={handleAnalyze}
            disabled={loading || !problemDescription.trim()}
            className="w-full px-6 py-3 bg-gradient-to-r from-blue-600 to-green-600 text-white font-medium rounded-lg hover:from-blue-700 hover:to-green-700 disabled:opacity-50 disabled:cursor-not-allowed transition-all"
          >
            {loading ? (
              <span className="flex items-center justify-center gap-2">
                <svg className="animate-spin h-5 w-5" viewBox="0 0 24 24">
                  <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" fill="none" />
                  <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z" />
                </svg>
                Analyzing...
              </span>
            ) : (
              '🔍 Analyze & Fix'
            )}
          </button>
        </div>
      </div>

      {/* Error Message */}
      <AnimatePresence>
        {error && (
          <motion.div
            initial={{ opacity: 0, y: -10 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -10 }}
            className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded-lg mb-6"
          >
            ❌ {error}
          </motion.div>
        )}
      </AnimatePresence>

      {/* Results */}
      <AnimatePresence>
        {report && (
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: 20 }}
            className="space-y-6"
          >
            {/* VALIDATION RESULTS (NEW) */}
            {report.mode === 'validate' && 'status' in report && (
              <div className="space-y-6">
                {/* Status Header */}
                <div className={`rounded-lg shadow-lg p-8 ${
                  report.status === 'normal' ? 'bg-gradient-to-br from-green-50 to-emerald-100 border-2 border-green-300' :
                  report.status === 'monitor' ? 'bg-gradient-to-br from-yellow-50 to-amber-100 border-2 border-yellow-300' :
                  report.status === 'action_needed' ? 'bg-gradient-to-br from-orange-50 to-orange-100 border-2 border-orange-300' :
                  'bg-gradient-to-br from-red-50 to-red-100 border-2 border-red-300'
                }`}>
                  <div className="flex items-center justify-between mb-4">
                    <h2 className="text-3xl font-bold text-slate-900">
                      {report.status === 'normal' && '✅ Looks Normal'}
                      {report.status === 'monitor' && '👀 Keep an Eye On It'}
                      {report.status === 'action_needed' && '⚠️ Action Needed'}
                      {report.status === 'urgent' && '🚨 Urgent Issue'}
                    </h2>
                    <div className="text-sm text-slate-600">
                      Confidence: {Math.round(report.confidence * 100)}%
                    </div>
                  </div>

                  {/* Severity Meter */}
                  <div className="mb-6">
                    <div className="flex justify-between items-center mb-2">
                      <span className="text-sm font-medium text-slate-700">Severity</span>
                      <span className="text-2xl font-bold text-slate-900">{report.severity_score}/10</span>
                    </div>
                    <div className="w-full h-4 bg-slate-200 rounded-full overflow-hidden">
                      <div 
                        className={`h-full transition-all duration-500 ${
                          report.severity_score <= 3 ? 'bg-green-500' :
                          report.severity_score <= 6 ? 'bg-yellow-500' :
                          report.severity_score <= 8 ? 'bg-orange-500' :
                          'bg-red-500'
                        }`}
                        style={{ width: `${report.severity_score * 10}%`}}
                      />
                    </div>
                  </div>

                  <p className="text-lg text-slate-800 leading-relaxed">{report.explanation}</p>
                </div>

                {/* Timeline & Safety */}
                <div className="grid md:grid-cols-2 gap-4">
                  {/* Timeline */}
                  <div className="bg-white rounded-lg shadow-md p-6">
                    <h3 className="text-xl font-bold text-slate-900 mb-4">⏰ Timeline</h3>
                    <div className="flex items-center gap-3">
                      <div className={`px-4 py-2 rounded-lg font-bold text-lg ${
                        report.timeline === 'immediate' ? 'bg-red-100 text-red-800' :
                        report.timeline === 'this_week' ? 'bg-orange-100 text-orange-800' :
                        report.timeline === 'this_month' ? 'bg-yellow-100 text-yellow-800' :
                        report.timeline === 'this_year' ? 'bg-blue-100 text-blue-800' :
                        'bg-slate-100 text-slate-800'
                      }`}>
                        {report.timeline === 'immediate' && '🚨 Right Now'}
                        {report.timeline === 'this_week' && '📅 This Week'}
                        {report.timeline === 'this_month' && '📆 This Month'}
                        {report.timeline === 'this_year' && '🗓️ This Year'}
                        {report.timeline === 'cosmetic_only' && '🎨 Cosmetic Only'}
                      </div>
                    </div>
                  </div>

                  {/* Safety */}
                  <div className="bg-white rounded-lg shadow-md p-6">
                    <h3 className="text-xl font-bold text-slate-900 mb-4">🛡️ Safety</h3>
                    <div className="flex items-center gap-3">
                      {report.safety ? (
                        <div className="flex items-center gap-2 text-green-700">
                          <div className="w-8 h-8 bg-green-500 rounded-full flex items-center justify-center text-white font-bold text-xl">✓</div>
                          <span className="text-lg font-medium">No immediate safety concerns</span>
                        </div>
                      ) : (
                        <div className="flex items-center gap-2 text-red-700">
                          <div className="w-8 h-8 bg-red-500 rounded-full flex items-center justify-center text-white font-bold text-xl">!</div>
                          <span className="text-lg font-medium">Safety concern present</span>
                        </div>
                      )}
                    </div>
                  </div>
                </div>

                {/* Next Steps */}
                <div className="bg-white rounded-lg shadow-md p-6">
                  <h3 className="text-2xl font-bold text-slate-900 mb-4">✅ What To Do Next</h3>
                  <ul className="space-y-3">
                    {report.next_steps.map((step, idx) => (
                      <li key={idx} className="flex items-start gap-3 p-3 bg-blue-50 rounded-lg">
                        <div className="flex-shrink-0 w-6 h-6 bg-blue-600 text-white rounded-full flex items-center justify-center font-bold text-sm">
                          {idx + 1}
                        </div>
                        <span className="text-slate-800">{step}</span>
                      </li>
                    ))}
                  </ul>
                </div>

                {/* Professional Needed */}
                {report.professional_needed && (
                  <div className="bg-orange-50 border-2 border-orange-300 rounded-lg p-6">
                    <div className="flex items-center gap-3 mb-3">
                      <div className="text-3xl">👷</div>
                      <h3 className="text-xl font-bold text-orange-900">Professional Recommended</h3>
                    </div>
                    <p className="text-orange-800">
                      This issue would benefit from professional assessment or repair. Consider getting quotes from licensed contractors.
                    </p>
                  </div>
                )}

                {/* Watch For */}
                {report.watch_for && report.watch_for.length > 0 && (
                  <div className="bg-white rounded-lg shadow-md p-6">
                    <h3 className="text-2xl font-bold text-slate-900 mb-4">👁️ Watch For These Signs</h3>
                    <div className="grid md:grid-cols-2 gap-3">
                      {report.watch_for.map((sign, idx) => (
                        <div key={idx} className="flex items-start gap-2 p-3 bg-yellow-50 border border-yellow-200 rounded-lg">
                          <span className="text-yellow-600">⚠️</span>
                          <span className="text-sm text-slate-700">{sign}</span>
                        </div>
                      ))}
                    </div>
                  </div>
                )}
              </div>
            )}

            {/* Problem Diagnosis */}
            {(!report.mode || report.mode === 'diagnose') && report.problem_diagnosis && (
              <div className="bg-white rounded-lg shadow-md p-6">
                <h2 className="text-2xl font-bold text-slate-900 mb-4">🔍 Diagnosis</h2>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mb-4">
                  <div className={`p-4 rounded-lg border-2 ${getSeverityColor(report.problem_diagnosis.severity)}`}>
                    <div className="text-sm font-semibold">Severity</div>
                    <div className="text-xl font-bold capitalize">{report.problem_diagnosis.severity}</div>
                  </div>
                  <div className={`p-4 rounded-lg ${getSafetyLevelColor(report.problem_diagnosis.safety_level)}`}>
                    <div className="text-sm font-semibold">Safety Level</div>
                    <div className="text-lg font-bold capitalize">{report.problem_diagnosis.safety_level.replace('_', ' ')}</div>
                  </div>
                </div>
                <div className="bg-slate-50 p-4 rounded-lg">
                  <div className="text-sm text-slate-600 mb-1">Likely Cause</div>
                  <div className="text-lg font-semibold text-slate-900">{report.problem_diagnosis.likely_cause}</div>
                </div>
                {report.problem_diagnosis.urgency_assessment && (
                  <div className="mt-4 text-slate-700">
                    <strong>Urgency:</strong> {report.problem_diagnosis.urgency_assessment}
                  </div>
                )}
              </div>
            )}

            {/* Safety Considerations */}
            {report.safety_considerations && (
              <div className="bg-red-50 border-2 border-red-300 rounded-lg p-6">
                <h2 className="text-2xl font-bold text-red-900 mb-4">⚠️ Safety First!</h2>
                
                {/* Critical Warnings */}
                {report.safety_considerations.critical_warnings && report.safety_considerations.critical_warnings.length > 0 && (
                  <div className="mb-4 bg-red-100 border-2 border-red-500 rounded-lg p-4">
                    <div className="text-lg font-bold text-red-900 mb-2">🛑 STOP - DO NOT PROCEED IF:</div>
                    <ul className="space-y-2">
                      {report.safety_considerations.critical_warnings.map((warning, idx) => (
                        <li key={idx} className="flex items-start gap-2">
                          <span className="text-red-600 font-bold">🛑</span>
                          <span className="text-red-900 font-medium">{warning}</span>
                        </li>
                      ))}
                    </ul>
                  </div>
                )}

                {/* Safety Equipment */}
                {report.safety_considerations.safety_equipment_required && report.safety_considerations.safety_equipment_required.length > 0 && (
                  <div className="mb-4">
                    <div className="font-bold text-red-900 mb-2">Required Safety Equipment:</div>
                    <div className="flex flex-wrap gap-2">
                      {report.safety_considerations.safety_equipment_required.map((item, idx) => (
                        <span key={idx} className="px-3 py-1 bg-yellow-100 text-yellow-900 rounded-full text-sm font-medium">
                          {item}
                        </span>
                      ))}
                    </div>
                  </div>
                )}

                {/* Preparation Steps */}
                {report.safety_considerations.preparation_steps && report.safety_considerations.preparation_steps.length > 0 && (
                  <div>
                    <div className="font-bold text-red-900 mb-2">Preparation Steps:</div>
                    <ul className="space-y-1">
                      {report.safety_considerations.preparation_steps.map((step, idx) => (
                        <li key={idx} className="flex items-start gap-2 text-red-900">
                          <span>✓</span>
                          <span>{step}</span>
                        </li>
                      ))}
                    </ul>
                  </div>
                )}
              </div>
            )}

            {/* Repair Instructions */}
            {report.repair_instructions && (
              <div className="bg-white rounded-lg shadow-md p-6">
                <h2 className="text-2xl font-bold text-slate-900 mb-4">📝 Repair Instructions</h2>
                <div className="grid grid-cols-2 gap-4 mb-6">
                  <div className="bg-blue-50 p-3 rounded-lg">
                    <div className="text-sm text-blue-600">Difficulty</div>
                    <div className="text-lg font-bold text-blue-900 capitalize">{report.repair_instructions.difficulty_level}</div>
                  </div>
                  <div className="bg-green-50 p-3 rounded-lg">
                    <div className="text-sm text-green-600">Estimated Time</div>
                    <div className="text-lg font-bold text-green-900">{report.repair_instructions.estimated_time}</div>
                  </div>
                </div>

                {/* Steps */}
                {report.repair_instructions.steps && report.repair_instructions.steps.length > 0 && (
                  <div className="space-y-4 mb-6">
                    {report.repair_instructions.steps.map((step, idx) => (
                      <div key={idx} className="border-l-4 border-blue-500 pl-4 py-2">
                        <div className="font-bold text-slate-900">Step {step.step_number}: {step.instruction}</div>
                        {step.safety_note && (
                          <div className="mt-2 text-sm text-orange-700 bg-orange-50 p-2 rounded border-l-4 border-orange-400">
                            ⚠️ <strong>Safety:</strong> {step.safety_note}
                          </div>
                        )}
                        {step.image_description && (
                          <div className="mt-1 text-sm text-slate-600 italic">{step.image_description}</div>
                        )}
                      </div>
                    ))}
                  </div>
                )}

                {/* Common Mistakes */}
                {report.repair_instructions.common_mistakes && report.repair_instructions.common_mistakes.length > 0 && (
                  <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-4 mb-4">
                    <div className="font-bold text-yellow-900 mb-2">⚠️ Common Mistakes to Avoid:</div>
                    <ul className="space-y-1">
                      {report.repair_instructions.common_mistakes.map((mistake, idx) => (
                        <li key={idx} className="text-yellow-900">• {mistake}</li>
                      ))}
                    </ul>
                  </div>
                )}

                {/* Pro Tips */}
                {report.repair_instructions.pro_tips && report.repair_instructions.pro_tips.length > 0 && (
                  <div className="bg-green-50 border border-green-200 rounded-lg p-4">
                    <div className="font-bold text-green-900 mb-2">💡 Pro Tips:</div>
                    <ul className="space-y-1">
                      {report.repair_instructions.pro_tips.map((tip, idx) => (
                        <li key={idx} className="text-green-900">• {tip}</li>
                      ))}
                    </ul>
                  </div>
                )}
              </div>
            )}

            {/* Parts & Tools */}
            {report.parts_and_tools && (
              <div className="bg-white rounded-lg shadow-md p-6">
                <h2 className="text-2xl font-bold text-slate-900 mb-4">🛠️ Parts & Tools Needed</h2>
                
                {/* Required Parts */}
                {report.parts_and_tools.required_parts && report.parts_and_tools.required_parts.length > 0 && (
                  <div className="mb-6">
                    <h3 className="text-lg font-bold mb-3">Required Parts:</h3>
                    <div className="space-y-4">
                      {report.parts_and_tools.required_parts.map((part, idx) => (
                        <div key={idx} className="border border-slate-200 rounded-lg p-4">
                          <div className="font-bold text-slate-900">{part.part_name}</div>
                          <div className="text-sm text-slate-600 mt-1">
                            Quantity: {part.quantity} | {part.specifications}
                          </div>
                          {part.notes && <div className="text-sm text-slate-500 mt-1">{part.notes}</div>}
                          
                          {/* Product Recommendations */}
                          {part.product_recommendations?.purchase_options && part.product_recommendations.purchase_options.length > 0 && (
                            <div className="mt-3 space-y-2">
                              <div className="text-sm font-medium text-slate-700">Shop at:</div>
                              {part.product_recommendations.purchase_options.map((product, pidx) => (
                                <a
                                  key={pidx}
                                  href={product.url}
                                  target="_blank"
                                  rel="noopener noreferrer"
                                  className="flex items-center justify-between p-2 bg-slate-50 hover:bg-slate-100 rounded border border-slate-200 transition-colors"
                                >
                                  <div className="flex-1">
                                    <div className="text-sm font-medium text-slate-900">{product.retailer}</div>
                                    <div className="text-xs text-slate-600 truncate">{product.product_name}</div>
                                  </div>
                                  <div className="text-sm font-bold text-green-700">${(Number(product.price) || 0).toFixed(2)}</div>
                                </a>
                              ))}
                            </div>
                          )}
                        </div>
                      ))}
                    </div>
                  </div>
                )}

                {/* Required Tools */}
                {report.parts_and_tools.required_tools && report.parts_and_tools.required_tools.length > 0 && (
                  <div>
                    <h3 className="text-lg font-bold mb-3">Required Tools:</h3>
                    <div className="grid grid-cols-2 md:grid-cols-3 gap-3">
                      {report.parts_and_tools.required_tools.map((tool, idx) => (
                        <div key={idx} className={`p-3 rounded-lg border ${tool.owned_commonly ? 'bg-green-50 border-green-200' : 'bg-blue-50 border-blue-200'}`}>
                          <div className="font-medium">{tool.tool_name}</div>
                          <div className="text-xs text-slate-600 mt-1">{tool.owned_commonly ? 'Commonly owned' : 'May need to buy/rent'}</div>
                        </div>
                      ))}
                    </div>
                  </div>
                )}
              </div>
            )}

            {/* Cost Analysis */}
            {report.cost_analysis && (
              <div className="bg-white rounded-lg shadow-md p-6">
                <h2 className="text-2xl font-bold text-slate-900 mb-4">💰 Cost Analysis</h2>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-6 mb-6">
                  {/* DIY Cost */}
                  <div className="bg-green-50 rounded-lg p-4 border-2 border-green-200">
                    <h3 className="text-lg font-bold text-green-900 mb-3">🔨 DIY Cost</h3>
                    <div className="space-y-2">
                      <div className="flex justify-between">
                        <span>Parts:</span>
                        <span className="font-bold">${report.cost_analysis.diy_cost.parts.toFixed(2)}</span>
                      </div>
                      <div className="flex justify-between">
                        <span>Tools (if needed):</span>
                        <span className="font-bold">${report.cost_analysis.diy_cost.tools_if_needed.toFixed(2)}</span>
                      </div>
                      <div className="border-t border-green-300 pt-2 flex justify-between">
                        <span className="font-bold">Total:</span>
                        <span className="font-bold text-green-700">
                          ${report.cost_analysis.diy_cost.total_low.toFixed(0)} - ${report.cost_analysis.diy_cost.total_high.toFixed(0)}
                        </span>
                      </div>
                    </div>
                  </div>

                  {/* Professional Cost */}
                  <div className="bg-blue-50 rounded-lg p-4 border-2 border-blue-200">
                    <h3 className="text-lg font-bold text-blue-900 mb-3">👷 Professional Cost</h3>
                    <div className="space-y-2">
                      <div className="flex justify-between">
                        <span>Service Call:</span>
                        <span className="font-bold">${report.cost_analysis.professional_cost.typical_service_call.toFixed(0)}</span>
                      </div>
                      <div className="border-t border-blue-300 pt-2 flex justify-between">
                        <span className="font-bold">Total Estimate:</span>
                        <span className="font-bold text-blue-700">
                          ${report.cost_analysis.professional_cost.estimated_low.toFixed(0)} - ${report.cost_analysis.professional_cost.estimated_high.toFixed(0)}
                        </span>
                      </div>
                    </div>
                  </div>
                </div>

                {/* Recommendation */}
                <div className="bg-gradient-to-r from-yellow-50 to-orange-50 border-2 border-yellow-300 rounded-lg p-4">
                  <div className="font-bold text-lg text-slate-900 mb-2">💡 Recommendation</div>
                  <div className="text-slate-800 mb-2">{report.cost_analysis.recommendation.reasoning}</div>
                  {report.cost_analysis.recommendation.break_even_analysis && (
                    <div className="text-sm text-slate-600 italic">{report.cost_analysis.recommendation.break_even_analysis}</div>
                  )}
                </div>
              </div>
            )}

            {/* When to Call Professional */}
            {report.when_to_call_pro && (
              <div className="bg-orange-50 border-2 border-orange-300 rounded-lg p-6">
                <h2 className="text-2xl font-bold text-orange-900 mb-4">📞 When to Call a Professional</h2>
                
                {report.when_to_call_pro.call_professional_if && report.when_to_call_pro.call_professional_if.length > 0 && (
                  <div className="mb-4">
                    <div className="font-bold text-orange-900 mb-2">Call a professional if:</div>
                    <ul className="space-y-2">
                      {report.when_to_call_pro.call_professional_if.map((condition, idx) => (
                        <li key={idx} className="flex items-start gap-2">
                          <span className="text-orange-600">⚠️</span>
                          <span className="text-orange-900">{condition}</span>
                        </li>
                      ))}
                    </ul>
                  </div>
                )}

                {report.when_to_call_pro.emergency_contacts && report.when_to_call_pro.emergency_contacts.length > 0 && (
                  <div>
                    <div className="font-bold text-orange-900 mb-2">Emergency Contacts:</div>
                    <div className="space-y-2">
                      {report.when_to_call_pro.emergency_contacts.map((contact, idx) => (
                        <div key={idx} className="bg-white rounded p-3 border border-orange-200">
                          <div className="font-bold text-slate-900">{contact.service_type}: {contact.typical_number}</div>
                          <div className="text-sm text-slate-600">{contact.when_to_call}</div>
                        </div>
                      ))}
                    </div>
                  </div>
                )}
              </div>
            )}

            {/* Recommended Videos */}
            {report.youtube_videos && report.youtube_videos.length > 0 && (
              <div className="bg-white rounded-lg shadow-md p-6">
                <h2 className="text-2xl font-bold text-slate-900 mb-4">📺 Recommended Videos</h2>
                <div className="grid md:grid-cols-3 gap-4">
                  {report.youtube_videos.map((video) => (
                    <a 
                      key={video.id} 
                      href={video.url} 
                      target="_blank" 
                      rel="noopener noreferrer"
                      className="group block"
                    >
                      <div className="relative aspect-video bg-slate-100 rounded-lg overflow-hidden mb-2">
                        <img 
                          src={video.thumbnail} 
                          alt={video.title} 
                          className="w-full h-full object-cover group-hover:scale-105 transition-transform duration-300"
                        />
                        <div className="absolute inset-0 flex items-center justify-center bg-black bg-opacity-0 group-hover:bg-opacity-20 transition-opacity">
                          <div className="w-12 h-12 bg-red-600 rounded-full flex items-center justify-center text-white opacity-0 group-hover:opacity-100 transition-opacity shadow-lg">
                            ▶
                          </div>
                        </div>
                      </div>
                      <h3 className="font-bold text-slate-900 group-hover:text-blue-600 leading-tight mb-1 line-clamp-2">
                        {video.title}
                      </h3>
                      <div className="text-sm text-slate-600">
                        {video.channel}
                      </div>
                    </a>
                  ))}
                </div>
              </div>
            )}

            {/* Visual Aids */}
            {report.visual_aids && Object.keys(report.visual_aids).length > 0 && (
              <div className="bg-white rounded-lg shadow-md p-6">
                <h2 className="text-2xl font-bold text-slate-900 mb-4">🎨 Visual Aids</h2>
                
                {/* Before/After Transformation */}
                {report.visual_aids.before_after_transformation && typeof report.visual_aids.before_after_transformation === 'object' && (
                  <div className="mb-6">
                    <h3 className="text-xl font-semibold mb-3">📸 Before/After Repair</h3>
                    <p className="text-sm text-slate-600 mb-4">{report.visual_aids.before_after_transformation.transformation_description}</p>
                    <div className="grid md:grid-cols-2 gap-4">
                      <div className="space-y-2">
                        <h4 className="font-medium text-slate-700">Before (Broken)</h4>
                        <img src={report.visual_aids.before_after_transformation.before_image} alt="Before" className="w-full rounded-lg border-2 border-red-200" />
                        <button onClick={() => { const link = document.createElement('a'); link.href = report.visual_aids!.before_after_transformation!.before_image; link.download = 'before-broken.jpg'; link.click(); }} className="w-full px-4 py-2 bg-slate-100 hover:bg-slate-200 text-slate-700 rounded-lg text-sm font-medium transition-colors">⬇️ Download Before</button>
                      </div>
                      <div className="space-y-2">
                        <h4 className="font-medium text-slate-700">After (Fixed)</h4>
                        <img src={report.visual_aids.before_after_transformation.after_image} alt="After" className="w-full rounded-lg border-2 border-green-200" />
                        <button onClick={() => { const link = document.createElement('a'); link.href = report.visual_aids!.before_after_transformation!.after_image; link.download = 'after-fixed.png'; link.click(); }} className="w-full px-4 py-2 bg-gradient-to-r from-green-600 to-blue-600 hover:from-green-700 hover:to-blue-700 text-white rounded-lg text-sm font-medium transition-colors">⬇️ Download After</button>
                      </div>
                    </div>
                  </div>
                )}
                
                {/* Other Visual Aids */}
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  {report.visual_aids.safety_infographic && (
                    <div>
                      <img src={report.visual_aids.safety_infographic} alt="Safety Guide" className="w-full rounded-lg" />
                      <p className="text-sm text-slate-600 mt-2">Safety Infographic</p>
                    </div>
                  )}
                </div>
              </div>
            )}
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
}
