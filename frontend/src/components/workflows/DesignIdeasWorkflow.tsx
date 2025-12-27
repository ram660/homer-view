import React, { useState, useRef } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { exportDesignIdeasPDF } from '../../utils/pdfExport';
import ImageWithDownload from '../common/ImageWithDownload';

interface DesignOption {
  option_id: number;
  name: string;
  tagline: string;
  style_direction: string;
  cost_breakdown: {
    materials: number;
    labor_diy: number;
    labor_professional: number;
    total_diy: number;
    total_professional: number;
  };
  timeline: {
    diy: string;
    professional?: string;
  };
  changes: Array<{
    item: string;
    cost: number;
    impact: string;
  }>;
  scores: {
    visual_impact: number;
    cost_efficiency: number;
    achievability: number;
    roi_estimate: number;
    maintenance: number;
  };
  pros: string[];
  cons: string[];
  best_for: string;
  before_image?: string;
  after_image?: string;
}

interface DesignIdeasResult {
  current_analysis: {
    style: string;
    problems: string[];
    strengths: string[];
    potential_score: number;
    room_type: string;
  };
  design_options: DesignOption[];
  comparison_matrix: {
    headers: string[];
    rows: any[];
  };
  recommendation: {
    top_pick: number;
    reasoning: string;
    decision_factors: string[];
  };
  idea_evaluation?: {
    user_segment: string;
    [key: string]: any;
  };
}

const DesignIdeasWorkflow: React.FC = () => {
  // Helper function to format prices with $15k cap
  const formatPrice = (amount: number): string => {
    if (amount > 15000) {
      return '>$15,000';
    }
    return `$${amount.toLocaleString()}`;
  };

  const [mode, setMode] = useState<'generate' | 'compare'>('generate');  // NEW: Mode selector
  const [comparisonType, setComparisonType] = useState<string>('design');  // NEW: Comparison type
  const [spaceDescription, setSpaceDescription] = useState('');
  const [selectedImage, setSelectedImage] = useState<File | null>(null);
  const [imagePreview, setImagePreview] = useState<string | null>(null);
  const [budgetMin, setBudgetMin] = useState<number>(1000);
  const [budgetMax, setBudgetMax] = useState<number>(5000);
  const [priorities, setPriorities] = useState<string[]>([]);
  const [diyCapability, setDiyCapability] = useState<string>('intermediate');
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<DesignIdeasResult | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [selectedOption, setSelectedOption] = useState<number | null>(null);
  const [exportingPDF, setExportingPDF] = useState(false);
  const fileInputRef = useRef<HTMLInputElement>(null);

  const handleExportPDF = async () => {
    if (!result) return;
    
    setExportingPDF(true);
    try {
      await exportDesignIdeasPDF(result);
    } catch (error) {
      console.error('PDF export failed:', error);
      setError('PDF export failed. Please try again.');
    } finally {
      setExportingPDF(false);
    }
  };

  const priorityOptions = [
    { id: 'visual_impact', label: 'Visual Impact' },
    { id: 'budget_friendly', label: 'Budget Friendly' },
    { id: 'diy_friendly', label: 'DIY Friendly' },
    { id: 'quick_completion', label: 'Quick Completion' }
  ];

  const togglePriority = (priority: string) => {
    setPriorities(prev =>
      prev.includes(priority)
        ? prev.filter(p => p !== priority)
        : [...prev, priority]
    );
  };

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

  const handleGenerate = async () => {
    if (!spaceDescription.trim()) {
      setError('Please describe what you want to change');
      return;
    }

    setLoading(true);
    setError(null);
    setResult(null);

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
      const response = await fetch(`${API_URL}/api/v1/workflows/design-ideas`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          mode: mode,  // NEW
          comparison_type: comparisonType,  // NEW
          space_description: spaceDescription,
          image_base64: base64Image,
          budget_range: { min: budgetMin, max: budgetMax },
          priorities: priorities,
          diy_capability: diyCapability
        }),
      });

      const data = await response.json();

      if (data.success && data.result) {
        setResult(data.result);
        setSelectedOption(data.result.recommendation?.top_pick || 1);
      } else {
        setError(data.error || 'Failed to generate design ideas');
      }
    } catch (err) {
      setError(`Error: ${err instanceof Error ? err.message : 'Unknown error'}`);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="max-w-7xl mx-auto p-6">
      {/* Header */}
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-slate-900 mb-2">🎨 Design Ideas Comparison</h1>
        <p className="text-slate-600">
          Get multiple design options with objective comparison to make confident decisions
        </p>
      </div>

      {/* Mode Selector */}
      <div className="bg-white rounded-lg shadow-md p-4 mb-6">
        <div className="flex items-center justify-center gap-2 mb-4">
          <button
            onClick={() => setMode('generate')}
            className={`flex-1 px-6 py-3 rounded-lg font-medium transition-all ${
              mode === 'generate'
                ? 'bg-gradient-to-r from-purple-600 to-pink-600 text-white shadow-lg scale-105'
                : 'bg-slate-100 text-slate-600 hover:bg-slate-200'
            }`}
          >
            ✨ Generate Ideas
          </button>
          <button
            onClick={() => setMode('compare')}
            className={`flex-1 px-6 py-3 rounded-lg font-medium transition-all ${
              mode === 'compare'
                ? 'bg-gradient-to-r from-blue-600 to-cyan-600 text-white shadow-lg scale-105'
                : 'bg-slate-100 text-slate-600 hover:bg-slate-200'
            }`}
          >
            ⚖️ Compare Options
          </button>
        </div>

        {/* Comparison Type Selector (shown only in compare mode) */}
        {mode === 'compare' && (
          <div className="mt-4 p-4 bg-blue-50 rounded-lg">
            <label className="block text-sm font-medium text-slate-700 mb-2">
              What are you comparing?
            </label>
            <select
              value={comparisonType}
              onChange={(e) => setComparisonType(e.target.value)}
              className="w-full px-4 py-2 border border-slate-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
            >
              <option value="design">🎨 Design Styles</option>
              <option value="material">🏗️ Materials (flooring, countertops, etc.)</option>
              <option value="method">🔧 Methods (installation techniques)</option>
              <option value="tool">🛠️ Tools (which tool to buy)</option>
              <option value="product">📦 Products (brands, models)</option>
            </select>
            <p className="text-xs text-slate-600 mt-2">
              {comparisonType === 'design' && 'Compare design aesthetics, styles, and overall looks'}
              {comparisonType === 'material' && 'Compare durability, cost per unit, water resistance, maintenance'}
              {comparisonType === 'method' && 'Compare difficulty, time needed, quality of results, tools required'}
              {comparisonType === 'tool' && 'Compare price, versatility, durability, ease of use'}
              {comparisonType === 'product' && 'Compare features, reviews, warranties, availability'}
            </p>
          </div>
        )}
      </div>

      {/* Input Form */}
      <div className="bg-white rounded-lg shadow-md p-6 mb-6">
        <div className="space-y-6">
          {/* Space Description */}
          <div>
            <label className="block text-sm font-medium text-slate-700 mb-2">
              What would you like to change? *
            </label>
            <textarea
              value={spaceDescription}
              onChange={(e) => setSpaceDescription(e.target.value)}
              placeholder="e.g., Outdated living room needs modern refresh, kitchen backsplash update, bathroom renovation..."
              className="w-full px-4 py-3 border border-slate-300 rounded-lg focus:ring-2 focus:ring-purple-500 focus:border-transparent resize-none"
              rows={3}
            />
          </div>

          {/* Image Upload */}
          <div>
            <label className="block text-sm font-medium text-slate-700 mb-2">
              Photo of current space (Recommended)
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
                className="px-4 py-2 bg-purple-600 text-white rounded-lg hover:bg-purple-700 transition-colors"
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
                  alt="Current space"
                  className="max-w-md rounded-lg border border-slate-200"
                />
              </div>
            )}
          </div>

          {/* Budget Range */}
          <div>
            <label className="block text-sm font-medium text-slate-700 mb-2">
              Budget Range: ${budgetMin} - ${budgetMax} CAD
            </label>
            <div className="space-y-2">
              <div>
                <label className="text-xs text-slate-600">Minimum</label>
                <input
                  type="range"
                  min="500"
                  max="10000"
                  step="500"
                  value={budgetMin}
                  onChange={(e) => setBudgetMin(Math.min(Number(e.target.value), budgetMax - 500))}
                  className="w-full h-2 bg-slate-200 rounded-lg appearance-none cursor-pointer"
                />
              </div>
              <div>
                <label className="text-xs text-slate-600">Maximum</label>
                <input
                  type="range"
                  min="500"
                  max="10000"
                  step="500"
                  value={budgetMax}
                  onChange={(e) => setBudgetMax(Math.max(Number(e.target.value), budgetMin + 500))}
                  className="w-full h-2 bg-slate-200 rounded-lg appearance-none cursor-pointer"
                />
              </div>
            </div>
          </div>

          {/* Priorities */}
          <div>
            <label className="block text-sm font-medium text-slate-700 mb-2">
              Priorities (Select any)
            </label>
            <div className="flex flex-wrap gap-2">
              {priorityOptions.map((option) => (
                <button
                  key={option.id}
                  onClick={() => togglePriority(option.id)}
                  className={`px-4 py-2 rounded-full text-sm font-medium transition-colors ${
                    priorities.includes(option.id)
                      ? 'bg-purple-600 text-white'
                      : 'bg-slate-100 text-slate-700 hover:bg-slate-200'
                  }`}
                >
                  {option.label}
                </button>
              ))}
            </div>
          </div>

          {/* DIY Capability */}
          <div>
            <label className="block text-sm font-medium text-slate-700 mb-2">
              Your DIY Capability
            </label>
            <select
              value={diyCapability}
              onChange={(e) => setDiyCapability(e.target.value)}
              className="w-full px-4 py-3 border border-slate-300 rounded-lg focus:ring-2 focus:ring-purple-500 focus:border-transparent"
            >
              <option value="beginner">Beginner</option>
              <option value="intermediate">Intermediate</option>
              <option value="advanced">Advanced</option>
            </select>
          </div>

          {/* Generate Button */}
          <button
            onClick={handleGenerate}
            disabled={loading || !spaceDescription.trim()}
            className="w-full px-6 py-3 bg-gradient-to-r from-purple-600 to-pink-600 text-white font-medium rounded-lg hover:from-purple-700 hover:to-pink-700 disabled:opacity-50 disabled:cursor-not-allowed transition-all"
          >
            {loading ? (
              <span className="flex items-center justify-center gap-2">
                <svg className="animate-spin h-5 w-5" viewBox="0 0 24 24">
                  <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" fill="none" />
                  <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z" />
                </svg>
                Generating Ideas...
              </span>
            ) : (
              '✨ Generate Design Options'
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
        {result && (
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: 20 }}
            className="space-y-6"
          >
            {/* Export PDF Button */}
            <div className="flex justify-end mb-4">
              <button
                onClick={handleExportPDF}
                disabled={exportingPDF}
                className="bg-purple-600 hover:bg-purple-700 text-white px-6 py-2 rounded-lg font-medium flex items-center gap-2 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
              >
                <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M7 21h10a2 2 0 002-2V9.414a1 1 0 00-.293-.707l-5.414-5.414A1 1 0 0012.586 3H7a2 2 0 00-2 2v14a2 2 0 002 2z" />
                </svg>
                {exportingPDF ? 'Generating PDF...' : '📄 Export as PDF'}
              </button>
            </div>

            {/* Current Analysis */}
            <div className="bg-white rounded-lg shadow-md p-6">
              <div className="flex flex-wrap justify-between items-center gap-4 mb-4">
                <h2 className="text-2xl font-bold text-slate-900">📊 Current Space Analysis</h2>
                {result.idea_evaluation && (
                  <div className="flex items-center gap-2">
                     <span className="text-sm text-slate-500">Analysis Mode:</span>
                     <span className="bg-indigo-100 text-indigo-800 text-sm font-bold px-3 py-1 rounded-full border border-indigo-200">
                       {result.idea_evaluation.user_segment.replace(/_/g, ' ')}
                     </span>
                  </div>
                )}
              </div>
              <div className="grid md:grid-cols-2 gap-6">
                <div>
                  <h3 className="font-bold text-red-700 mb-2">Issues Found:</h3>
                  <ul className="space-y-1">
                    {(result.current_analysis?.problems || []).map((problem, i) => (
                      <li key={i} className="text-sm text-slate-700">❌ {problem}</li>
                    ))}
                  </ul>
                </div>
                <div>
                  <h3 className="font-bold text-green-700 mb-2">Strengths:</h3>
                  <ul className="space-y-1">
                    {(result.current_analysis?.strengths || []).map((strength, i) => (
                      <li key={i} className="text-sm text-slate-700">✓ {strength}</li>
                    ))}
                  </ul>
                </div>
              </div>
              <div className="mt-4 p-4 bg-blue-50 rounded-lg">
                <div className="text-sm text-blue-600">Transformation Potential</div>
                <div className="text-3xl font-bold text-blue-900">{result.current_analysis.potential_score}/10</div>
              </div>
            </div>

            {/* AI Recommendation */}
            {result.recommendation && (
              <div className="bg-gradient-to-r from-purple-50 to-pink-50 border-2 border-purple-200 rounded-lg p-6">
                <h2 className="text-2xl font-bold text-purple-900 mb-3">⭐ AI Recommendation</h2>
                <p className="text-slate-800 mb-4">{result.recommendation.reasoning}</p>
                <div className="space-y-2">
                  {result.recommendation.decision_factors.map((factor, i) => (
                    <div key={i} className="flex items-start gap-2">
                      <span className="text-purple-600">✓</span>
                      <span className="text-sm text-slate-700">{factor}</span>
                    </div>
                  ))}
                </div>
              </div>
            )}

            {/* Design Options */}
            <div className="space-y-6">
              <h2 className="text-2xl font-bold text-slate-900">🎨 Design Options ({result.design_options.length})</h2>
              
              {result.design_options.map((option, idx) => (
                <motion.div
                  key={option.option_id}
                  initial={{ opacity: 0, x: -20 }}
                  animate={{ opacity: 1, x: 0 }}
                  transition={{ delay: idx * 0.1 }}
                  className={`bg-white rounded-lg shadow-md p-6 border-2 cursor-pointer transition-all ${
                    selectedOption === option.option_id
                      ? 'border-purple-400 shadow-lg'
                      : 'border-transparent hover:border-purple-200'
                  }`}
                  onClick={() => setSelectedOption(option.option_id)}
                >
                  {option.option_id === result.recommendation.top_pick && (
                    <div className="bg-purple-100 text-purple-800 px-3 py-1 rounded-full text-sm font-medium inline-block mb-3">
                      ⭐ Recommended
                    </div>
                  )}
                  
                  <h3 className="text-2xl font-bold text-slate-900 mb-1">{option.name}</h3>
                  <p className="text-blue-600 mb-4">{option.tagline}</p>

                  {/* Before/After Images */}
                  {(option.before_image || option.after_image) && (
                    <div className="grid md:grid-cols-2 gap-4 mb-4">
                      {option.before_image && (
                        <div>
                          <div className="text-sm font-medium text-slate-600 mb-1">Before</div>
                          <ImageWithDownload
                            src={option.before_image}
                            alt={`${option.name} - Before`}
                            filename={`${option.name.replace(/\s+/g, '-').toLowerCase()}-before.png`}
                            className="w-full rounded-lg border-2 border-slate-200"
                          />
                        </div>
                      )}
                      {option.after_image && (
                        <div>
                          <div className="text-sm font-medium text-slate-600 mb-1">After</div>
                          <ImageWithDownload
                            src={option.after_image}
                            alt={`${option.name} - After`}
                            filename={`${option.name.replace(/\s+/g, '-').toLowerCase()}-after.png`}
                            className="w-full rounded-lg border-2 border-purple-200"
                          />
                        </div>
                      )}
                    </div>
                  )}

                  {/* Scores */}
                  <div className="grid grid-cols-5 gap-2 mb-4">
                    {Object.entries(option.scores).map(([key, value]) => (
                      <div key={key} className="text-center">
                        <div className="text-2xl font-bold text-purple-600">{value}</div>
                        <div className="text-xs text-slate-600 capitalize">{key.replace('_', ' ')}</div>
                      </div>
                    ))}
                  </div>

                  {/* Cost & Timeline */}
                  <div className="grid md:grid-cols-2 gap-4 mb-4">
                    <div className="bg-green-50 p-4 rounded-lg">
                      <h4 className="font-bold text-green-800 mb-2">💰 DIY Cost</h4>
                      <div className="text-2xl font-bold text-green-700">{formatPrice(option.cost_breakdown.total_diy)}</div>
                      <div className="text-sm text-green-600 mt-1">{option.timeline.diy}</div>
                    </div>
                    {option.cost_breakdown.total_professional && (
                      <div className="bg-blue-50 p-4 rounded-lg">
                        <h4 className="font-bold text-blue-800 mb-2">👷 Professional Cost</h4>
                        <div className="text-2xl font-bold text-blue-700">{formatPrice(option.cost_breakdown.total_professional)}</div>
                        {option.timeline.professional && <div className="text-sm text-blue-600 mt-1">{option.timeline.professional}</div>}
                      </div>
                    )}
                  </div>

                  {/* Changes */}
                  <div className="mb-4">
                    <h4 className="font-bold text-slate-900 mb-2">Changes Included:</h4>
                    <div className="space-y-2">
                      {option.changes.map((change, cidx) => (
                        <div key={cidx} className="flex justify-between items-center p-2 bg-slate-50 rounded">
                          <span className="text-sm text-slate-700">{change.item}</span>
                          <div className="flex items-center gap-3">
                            <span className="text-sm font-medium text-slate-900">${change.cost}</span>
                            <span className={`text-xs px-2 py-1 rounded ${
                              change.impact === 'high' ? 'bg-green-100 text-green-800' :
                              change.impact === 'medium' ? 'bg-yellow-100 text-yellow-800' :
                              'bg-slate-100 text-slate-600'
                            }`}>
                              {change.impact} impact
                            </span>
                          </div>
                        </div>
                      ))}
                    </div>
                  </div>

                  {/* Pros/Cons */}
                  <div className="grid md:grid-cols-2 gap-4">
                    <div>
                      <h4 className="font-bold text-green-700 mb-2">✓ Pros:</h4>
                      <ul className="space-y-1">
                        {option.pros.map((pro, i) => (
                          <li key={i} className="text-sm text-slate-700">• {pro}</li>
                        ))}
                      </ul>
                    </div>
                    <div>
                      <h4 className="font-bold text-orange-700 mb-2">⚠ Cons:</h4>
                      <ul className="space-y-1">
                        {option.cons.map((con, i) => (
                          <li key={i} className="text-sm text-slate-700">• {con}</li>
                        ))}
                      </ul>
                    </div>
                  </div>

                  <div className="mt-4 p-3 bg-blue-50 rounded text-sm text-blue-900">
                    <strong>Best for:</strong> {option.best_for}
                  </div>
                </motion.div>
              ))}
            </div>

            {/* Comparison Matrix */}
            {result.comparison_matrix && (
              <div className="bg-white rounded-lg shadow-md p-6 overflow-x-auto">
                <h2 className="text-2xl font-bold text-slate-900 mb-4">📊 Quick Comparison</h2>
                <table className="w-full text-sm">
                  <thead>
                    <tr className="border-b-2 border-slate-300">
                      {result.comparison_matrix.headers.map((header, i) => (
                        <th key={i} className="text-left p-2 font-bold text-slate-700">{header}</th>
                      ))}
                    </tr>
                  </thead>
                  <tbody>
                    {result.comparison_matrix.rows.map((row, i) => (
                      <tr key={i} className="border-b border-slate-200 hover:bg-slate-50">
                        <td className="p-2 font-medium">{row.option}</td>
                        <td className="p-2 text-green-700">${row.cost_diy?.toLocaleString()}</td>
                        <td className="p-2 text-blue-700">${row.cost_professional?.toLocaleString()}</td>
                        <td className="p-2"><span className="font-bold text-purple-600">{row.impact}</span>/10</td>
                        <td className="p-2"><span className="font-bold text-green-600">{row.achievability}</span>/10</td>
                        <td className="p-2">{row.timeline}</td>
                        <td className="p-2"><span className="font-bold text-orange-600">{row.roi}</span>/10</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
};

export default DesignIdeasWorkflow;
