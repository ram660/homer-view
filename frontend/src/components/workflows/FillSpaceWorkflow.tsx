import React, { useState, useRef } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { YouTubeVideoGallery } from '../shared/YouTubeVideoGallery';

interface SpaceSolution {
  solution_id: number;
  title: string;
  description: string;
  primary_function?: string;
  estimated_cost: number;
  actual_cost?: number;
  difficulty: string;
  assembly_time?: string;
  product_types_needed: string[];
  products: Array<{
    name: string;
    price: number;
    retailer: string;
    url: string;
    in_stock?: boolean;
    delivery_time?: string;
  }>;
  total_items: number;
  pros: string[];
  cons?: string[];
  best_for: string;
  visual_preview?: string;
  roi?: string;
  achievability_score?: number;
}

interface FillSpaceResult {
  space_analysis: {
    taxonomy_category?: string;
    subtype?: string;
    user_segment?: string;
    intent?: string;
    dimensions: {
      width?: string;
      depth?: string;
      height?: string;
      usable_area_sqft?: number;
      [key: string]: any;
    };
    space_type?: string; 
    lighting?: string;
    style_detected?: string;
    constraints?: string[];
    opportunities?: string[];
    [key: string]: any;
  };
  solutions: SpaceSolution[];
  shopping_summary: {
    total_solutions: number;
    total_products: number;
    price_range: { low: number; high: number };
    recommended_solution: number;
  };
}

export default function FillSpaceWorkflow() {
  const [spaceDescription, setSpaceDescription] = useState('');
  const [selectedImage, setSelectedImage] = useState<File | null>(null);
  const [imagePreview, setImagePreview] = useState<string | null>(null);
  const [budgetMax, setBudgetMax] = useState<number>(500);
  const [preferences, setPreferences] = useState('');
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<FillSpaceResult | null>(null);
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
    if (!spaceDescription.trim()) {
      setError('Please describe the space');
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
      const response = await fetch(`${API_URL}/api/v1/workflows/fill-space`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          space_description: spaceDescription,
          image_base64: base64Image,
          budget_max: budgetMax,
          preferences: preferences
        }),
      });

      const data = await response.json();

      if (data.success && data.result) {
        setResult(data.result);
      } else {
        setError(data.error || 'Failed to generate solutions');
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
        <h1 className="text-3xl font-bold text-slate-900 mb-2">🏠 Fill in Space</h1>
        <p className="text-slate-600">
          Transform unused spaces with product recommendations and shopping lists
        </p>
      </div>

      {/* Input Form */}
      <div className="bg-white rounded-lg shadow-md p-6 mb-6">
        <div className="space-y-6">
          {/* Space Description */}
          <div>
            <label className="block text-sm font-medium text-slate-700 mb-2">
              Describe the space *
            </label>
            <textarea
              value={spaceDescription}
              onChange={(e) => setSpaceDescription(e.target.value)}
              placeholder="e.g., 3ft x 4ft corner in living room, empty wall in hallway, awkward nook under stairs..."
              className="w-full px-4 py-3 border border-slate-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent resize-none"
              rows={3}
            />
          </div>

          {/* Image Upload */}
          <div>
            <label className="block text-sm font-medium text-slate-700 mb-2">
              Photo of the space (Optional)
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
                  alt="Space preview"
                  className="max-w-md rounded-lg border border-slate-200"
                />
              </div>
            )}
          </div>

          {/* Budget Slider */}
          <div>
            <label className="block text-sm font-medium text-slate-700 mb-2">
              Maximum Budget: ${budgetMax} CAD
            </label>
            <input
              type="range"
              min="100"
              max="2000"
              step="50"
              value={budgetMax}
              onChange={(e) => setBudgetMax(Number(e.target.value))}
              className="w-full h-2 bg-slate-200 rounded-lg appearance-none cursor-pointer slider"
            />
            <div className="flex justify-between text-xs text-slate-500 mt-1">
              <span>$100</span>
              <span>$2000</span>
            </div>
          </div>

          {/* Preferences */}
          <div>
            <label className="block text-sm font-medium text-slate-700 mb-2">
              Preferences (Optional)
            </label>
            <input
              type="text"
              value={preferences}
              onChange={(e) => setPreferences(e.target.value)}
              placeholder="e.g., modern style, functional storage, easy assembly..."
              className="w-full px-4 py-3 border border-slate-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
            />
          </div>

          {/* Analyze Button */}
          <button
            onClick={handleAnalyze}
            disabled={loading || !spaceDescription.trim()}
            className="w-full px-6 py-3 bg-gradient-to-r from-purple-600 to-blue-600 text-white font-medium rounded-lg hover:from-purple-700 hover:to-blue-700 disabled:opacity-50 disabled:cursor-not-allowed transition-all"
          >
            {loading ? (
              <span className="flex items-center justify-center gap-2">
                <svg className="animate-spin h-5 w-5" viewBox="0 0 24 24">
                  <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" fill="none" />
                  <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z" />
                </svg>
                Generating Solutions...
              </span>
            ) : (
              '✨ Get Solutions'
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
            {/* Space Analysis */}
            <div className="bg-white rounded-lg shadow-md p-6">
              <div className="flex flex-wrap justify-between items-start mb-4 gap-4">
                 <div>
                    <h2 className="text-2xl font-bold text-slate-900">📐 {result.space_analysis.subtype || 'Space Analysis'}</h2>
                    {result.space_analysis.taxonomy_category && (
                      <p className="text-slate-500 font-medium">{result.space_analysis.taxonomy_category.replace(/_/g, ' ')}</p>
                    )}
                 </div>
                 {result.space_analysis.user_segment && (
                    <div className="flex flex-col items-end">
                      <span className="text-xs text-slate-500 mb-1">Detected Segment</span>
                      <span className="bg-purple-100 text-purple-800 text-xs font-bold px-3 py-1 rounded-full uppercase border border-purple-200">
                        {result.space_analysis.user_segment.replace('_', ' ')}
                      </span>
                    </div>
                 )}
              </div>

              <div className="grid md:grid-cols-3 gap-4">
                <div className="bg-blue-50 p-4 rounded-lg">
                  <div className="text-sm text-blue-600 mb-1">Dimensions</div>
                  <div className="font-bold text-blue-900">
                    {result.space_analysis.dimensions?.width && result.space_analysis.dimensions?.width !== 'unknown' 
                      ? `${result.space_analysis.dimensions.width} x ${result.space_analysis.dimensions.depth || '?'}`
                      : 'Estimate Pending'}
                  </div>
                </div>
                {result.space_analysis.style_context && (
                    <div className="bg-purple-50 p-4 rounded-lg">
                      <div className="text-sm text-purple-600 mb-1">Style Context</div>
                      <div className="font-bold text-purple-900 capitalize">{result.space_analysis.style_context}</div>
                    </div>
                )}
                {result.space_analysis.lighting && (
                    <div className="bg-orange-50 p-4 rounded-lg">
                      <div className="text-sm text-orange-600 mb-1">Lighting</div>
                      <div className="font-bold text-orange-900 capitalize">{result.space_analysis.lighting}</div>
                    </div>
                )}
              </div>
            </div>

            {/* Solutions */}
            <div className="space-y-6">
              <h2 className="text-2xl font-bold text-slate-900">💡 Solutions ({result.solutions.length})</h2>
              
              {result.solutions.map((solution, idx) => (
                <motion.div
                  key={solution.solution_id}
                  initial={{ opacity: 0, x: -20 }}
                  animate={{ opacity: 1, x: 0 }}
                  transition={{ delay: idx * 0.1 }}
                  className={`bg-white rounded-lg shadow-md p-6 border-2 ${
                    solution.solution_id === result.shopping_summary.recommended_solution
                      ? 'border-green-400'
                      : 'border-transparent'
                  }`}
                >
                  {solution.solution_id === result.shopping_summary.recommended_solution && (
                    <div className="bg-green-100 text-green-800 px-3 py-1 rounded-full text-sm font-medium inline-block mb-3">
                      ⭐ Recommended
                    </div>
                  )}
                  
                  <h3 className="text-xl font-bold text-slate-900 mb-2">{solution.title}</h3>
                  <p className="text-slate-600 mb-4">{solution.description}</p>

                  {/* Visual Preview */}
                  {solution.visual_preview && (
                    <div className="mb-4">
                      <img src={solution.visual_preview} alt={solution.title} className="w-full rounded-lg border border-slate-200 mb-2" />
                      <button
                        onClick={() => downloadImage(solution.visual_preview!, `${solution.title.replace(/\s+/g, '-').toLowerCase()}-preview.png`)}
                        className="w-full px-4 py-2 bg-gradient-to-r from-blue-600 to-purple-600 hover:from-blue-700 hover:to-purple-700 text-white rounded-lg text-sm font-medium transition-colors"
                      >
                        ⬇️ Download Visual Preview
                      </button>
                    </div>
                  )}

                  {/* Cost & Details */}
                  <div className="grid md:grid-cols-4 gap-4 mb-4">
                    <div className="bg-green-50 p-3 rounded">
                      <div className="text-xs text-green-600">Cost</div>
                      <div className="font-bold text-green-900">${solution.actual_cost?.toFixed(0) || solution.estimated_cost}</div>
                    </div>
                    <div className="bg-blue-50 p-3 rounded">
                      <div className="text-xs text-blue-600">Difficulty</div>
                      <div className="font-bold text-blue-900 capitalize">{solution.difficulty}</div>
                    </div>
                    {solution.roi && (
                        <div className="bg-purple-50 p-3 rounded">
                          <div className="text-xs text-purple-600">ROI</div>
                          <div className="font-bold text-purple-900">{solution.roi}</div>
                        </div>
                    )}
                    <div className="bg-orange-50 p-3 rounded">
                      <div className="text-xs text-orange-600">Products</div>
                      {solution.total_items > 0 ? (
                        <div className="font-bold text-orange-900">{solution.total_items} items</div>
                      ) : (
                        <div className="font-bold text-slate-500 italic text-sm">Est. Only</div>
                      )}
                    </div>
                  </div>

                  {/* Products */}
                  {solution.products && solution.products.length > 0 && (
                    <div className="mb-4">
                      <h4 className="font-bold text-slate-900 mb-2">🛒 Shopping List:</h4>
                      <div className="space-y-2">
                        {solution.products.map((product, pidx) => (
                          <a
                            key={pidx}
                            href={product.url}
                            target="_blank"
                            rel="noopener noreferrer"
                            className="flex items-center justify-between p-3 bg-slate-50 hover:bg-slate-100 rounded border border-slate-200 transition-colors"
                          >
                            <div className="flex-1">
                              <div className="font-medium text-slate-900">{product.name}</div>
                              <div className="text-xs text-slate-600">{product.retailer}</div>
                            </div>
                            <div className="text-right">
                              <div className="font-bold text-green-700">${product.price.toFixed(2)}</div>
                              {product.in_stock && <div className="text-xs text-green-600">In Stock</div>}
                            </div>
                          </a>
                        ))}
                      </div>
                    </div>
                  )}

                  {/* Pros/Cons */}
                  <div className="grid md:grid-cols-2 gap-4">
                    <div>
                      <h4 className="font-bold text-green-700 mb-2">✓ Pros:</h4>
                      <ul className="space-y-1">
                        {solution.pros.map((pro, i) => (
                          <li key={i} className="text-sm text-slate-700">• {pro}</li>
                        ))}
                      </ul>
                    </div>
                    {solution.cons && solution.cons.length > 0 && (
                        <div>
                          <h4 className="font-bold text-orange-700 mb-2">⚠ Cons:</h4>
                          <ul className="space-y-1">
                            {solution.cons.map((con, i) => (
                              <li key={i} className="text-sm text-slate-700">• {con}</li>
                            ))}
                          </ul>
                        </div>
                    )}
                  </div>
                </motion.div>
              ))}
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
}
