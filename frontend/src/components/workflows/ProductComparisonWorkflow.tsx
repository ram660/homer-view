import React, { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { MultiImageUpload } from '../MultiImageUpload';
import { YouTubeVideoGallery } from '../shared/YouTubeVideoGallery';
import { CustomPromptInput, PRODUCT_COMPARISON_EXAMPLES } from '../CustomPromptInput';

// TypeScript interfaces
interface ProductInput {
  name: string;
  url?: string;
  image_url?: string;
}

interface ProductPricing {
  price: number | null;
  url: string;
  in_stock: boolean | null;
}

interface ProductRatings {
  average_rating: number | null;
  total_reviews: number;
  rating_breakdown: Record<string, number>;
  review_summary: string;
}

interface ProductSpecifications {
  key_features: string[];
  dimensions: string;
  weight: string;
  material: string;
  color_options: string[];
  warranty: string;
}

interface ProductDetail {
  basic_info: {
    name: string;
    brand: string;
    model: string;
    category: string;
    image_url?: string;
  };
  pricing: Record<string, ProductPricing>;
  ratings: ProductRatings;
  specifications: ProductSpecifications;
  availability: {
    overall_stock_status: string;
    estimated_delivery: string;
  };
  feasibility?: FeasibilityAnalysis;
}

interface PriceComparison {
  lowest_price_product: string;
  highest_price_product: string;
  best_value_product: string;
  price_difference_percentage: number;
  retailer_recommendations: Record<string, string>;
}

interface FeatureComparison {
  common_features: string[];
  unique_features: Record<string, string[]>;
  feature_matrix: Array<Record<string, any>>;
}

interface RatingsComparison {
  highest_rated: string;
  most_reviewed: string;
  rating_summary: string;
}

interface ProsCons {
  product_name: string;
  pros: string[];
  cons: string[];
}

interface AIRecommendation {
  recommended_product: string;
  reasoning: string;
  best_for: string;
  runner_up: string;
  avoid_if: string;
}

interface ComparisonReport {
  product_details: ProductDetail[];
  price_comparison: PriceComparison;
  feature_comparison: FeatureComparison;
  ratings_comparison: RatingsComparison;
  pros_cons: ProsCons[];
  ai_recommendation: AIRecommendation;
  comparison_criteria: string;
  battle_card?: {
    headers: string[];
    rows: { feature: string; values: string[] }[];
  };
  key_differentiators?: string[];
  decision_support?: {
    next_steps: string[];
    regret_minimization: string;
  };
  visual_aids?: {
    side_by_side_chart?: string;
    price_comparison_graph?: string;
    feature_matrix?: string;
    ratings_chart?: string;
    ar_overlays?: Record<string, string>;
  };
}

interface FeasibilityAnalysis {
  feasibility_score: number;
  feasibility_breakdown: {
    spatial: number;
    technical: number;
    financial: number;
    temporal: number;
  };
  analysis: {
    spatial_notes: string;
    technical_notes: string;
    financial_notes: string;
    temporal_notes: string;
  };
  exit_strategy: string;
}

const ProductComparisonWorkflow: React.FC = () => {
  const [products, setProducts] = useState<ProductInput[]>([
    {
      name: 'Glacier Bay Constructor 4-in Centerset Double Handle Bathroom Faucet',
      url: 'https://www.homedepot.com/p/Glacier-Bay-Constructor-4-in-Centerset-Double-Handle-Low-Arc-Bathroom-Faucet-in-Polished-Chrome-HD67499W-6401/322116131'
    },
    {
      name: 'Glacier Bay Constructor Double Handle Kitchen Faucet',
      url: 'https://www.homedepot.com/p/Glacier-Bay-Constructor-Double-Handle-Standard-Kitchen-Faucet-in-Chrome-HD67099-0B01/309237990'
    },
    {
      name: 'Glacier Bay Constructor 4-in Centerset Single Handle Bathroom Faucet',
      url: 'https://www.homedepot.com/p/Glacier-Bay-Constructor-4-in-Centerset-Single-Handle-Low-Arch-Bathroom-Faucet-in-Chrome-HD65480W-6001/323777044'
    }
  ]);
  const [comparisonCriteria, setComparisonCriteria] = useState('best value for quality and durability');
  const [includeVisuals, setIncludeVisuals] = useState(true);
  const [images, setImages] = useState<string[]>([]); // Base64 images
  const [customPrompt, setCustomPrompt] = useState('');
  const [loading, setLoading] = useState(false);
  const [comparison, setComparison] = useState<ComparisonReport | null>(null);
  const [error, setError] = useState<string | null>(null);

  const handleAddProduct = () => {
    if (products.length < 3) {
      setProducts([...products, { name: '', url: '' }]);
    }
  };

  const handleRemoveProduct = (index: number) => {
    if (products.length > 2) {
      setProducts(products.filter((_, i) => i !== index));
    }
  };

  const handleProductChange = (index: number, field: keyof ProductInput, value: string) => {
    const newProducts = [...products];
    newProducts[index] = { ...newProducts[index], [field]: value };
    setProducts(newProducts);
  };

  const handleCompare = async () => {
    // Validate inputs - require either name OR url for each product
    const validProducts = products.filter(p => (p.name?.trim() || p.url?.trim()));

    console.log('🔍 Valid products:', validProducts);

    if (validProducts.length < 2) {
      setError('Please enter at least 2 products to compare (provide either name or URL for each)');
      return;
    }

    setLoading(true);
    setError(null);
    setComparison(null);

    try {
      const API_URL = (import.meta as any).env?.VITE_API_URL || 'http://localhost:8000';
      const requestBody = {
        products: validProducts,
        comparison_criteria: comparisonCriteria || null,
        include_visuals: includeVisuals,
        custom_prompt: customPrompt || undefined,
        images: images,
      };

      console.log('📤 Sending request to:', `${API_URL}/api/v1/workflows/product-comparison`);
      console.log('📤 Request body:', requestBody);

      const response = await fetch(`${API_URL}/api/v1/workflows/product-comparison`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(requestBody),
      });

      console.log('📥 Response status:', response.status);

      if (!response.ok) {
        const errorText = await response.text();
        console.error('❌ Response error:', errorText);
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const data = await response.json();
      console.log('📥 Response data:', data);

      if (data.success && data.comparison) {
        setComparison(data.comparison);
      } else {
        setError(data.error || 'Failed to generate comparison');
      }
    } catch (err) {
      console.error('❌ Comparison error:', err);
      setError(err instanceof Error ? err.message : 'An error occurred');
    } finally {
      setLoading(false);
    }
  };

  const handleExportPDF = async () => {
    if (!comparison) return;

    try {
      const API_URL = (import.meta as any).env?.VITE_API_URL || 'http://localhost:8000';
      const response = await fetch(`${API_URL}/api/v1/workflows/product-comparison/export-pdf`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          comparison_data: comparison,
          logo_base64: null
        }),
      });

      if (!response.ok) {
        throw new Error('PDF export failed');
      }

      const blob = await response.blob();
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = 'product_comparison.pdf';
      document.body.appendChild(a);
      a.click();
      window.URL.revokeObjectURL(url);
      document.body.removeChild(a);
    } catch (err) {
      console.error('PDF export error:', err);
      setError('Failed to export PDF');
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 via-white to-purple-50 p-6">
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        className="max-w-7xl mx-auto"
      >
        {/* Header */}
        <div className="text-center mb-8">
          <h1 className="text-4xl font-bold text-slate-900 mb-2">
            ⚖️ Product Comparison
          </h1>
          <p className="text-slate-600">
            Compare 2-3 products side-by-side with AI-powered insights
          </p>
        </div>

        {/* Input Section */}
        <div className="bg-white rounded-2xl shadow-lg p-6 mb-6">
          <h2 className="text-2xl font-bold text-slate-900 mb-4">Products to Compare</h2>

          <p className="text-sm text-slate-600 mb-4">
            💡 <strong>Tip:</strong> Provide either a product name or URL for each product (or both for best results)
          </p>

          <div className="space-y-4">
            {products.map((product, index) => (
              <div key={index} className="flex gap-4 items-start">
                <div className="flex-1 space-y-2">
                  <div>
                    <label className="block text-sm font-medium text-slate-700 mb-1">
                      Product {index + 1} Name
                    </label>
                    <input
                      type="text"
                      value={product.name}
                      onChange={(e) => handleProductChange(index, 'name', e.target.value)}
                      placeholder="e.g., Moen Arbor Kitchen Faucet"
                      className="w-full px-4 py-2 border border-slate-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-slate-700 mb-1">
                      Product URL
                    </label>
                    <input
                      type="url"
                      value={product.url || ''}
                      onChange={(e) => handleProductChange(index, 'url', e.target.value)}
                      placeholder="https://www.homedepot.com/p/..."
                      className="w-full px-4 py-2 border border-slate-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                    />
                  </div>
                </div>

                {products.length > 2 && (
                  <button
                    onClick={() => handleRemoveProduct(index)}
                    className="mt-8 px-4 py-2 bg-red-100 text-red-700 rounded-lg hover:bg-red-200 transition-colors"
                  >
                    Remove
                  </button>
                )}
              </div>
            ))}
          </div>



          {products.length < 3 && (
            <button
              onClick={handleAddProduct}
              className="mt-4 px-6 py-2 bg-blue-100 text-blue-700 rounded-lg hover:bg-blue-200 transition-colors"
            >
              + Add Product (up to 3)
            </button>
          )}

          {/* Image Upload for Feasibility */}
          <div className="mt-6 p-4 bg-slate-50 rounded-lg border border-slate-200">
            <h3 className="font-semibold text-slate-900 mb-2">📸 Upload Room Photo (for Feasibility Analysis)</h3>
            <p className="text-sm text-slate-600 mb-4">
              Upload a photo of your space to get AI-powered Feasibility Scores (Spatial, Technical, Financial, Temporal).
            </p>
            <input
              type="file"
              accept="image/*"
              onChange={(e) => {
                const file = e.target.files?.[0];
                if (file) {
                  const reader = new FileReader();
                  reader.onloadend = () => {
                    setImages([reader.result as string].map(s => s.split(',')[1])); // Store base64 content
                  };
                  reader.readAsDataURL(file);
                }
              }}
              className="block w-full text-sm text-slate-500
                file:mr-4 file:py-2 file:px-4
                file:rounded-full file:border-0
                file:text-sm file:font-semibold
                file:bg-blue-50 file:text-blue-700
                hover:file:bg-blue-100"
            />
            {images.length > 0 && <p className="text-sm text-green-600 mt-2">✓ Image selected</p>}
          </div>

          <div className="mt-6 space-y-4">
            <div>
              <label className="block text-sm font-medium text-slate-700 mb-1">
                Comparison Criteria (optional)
              </label>
              <input
                type="text"
                value={comparisonCriteria}
                onChange={(e) => setComparisonCriteria(e.target.value)}
                placeholder="e.g., best value for quality, most durable, easiest installation"
                className="w-full px-4 py-2 border border-slate-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
              />
            </div>

            <div className="flex items-center gap-2">
              <input
                type="checkbox"
                id="includeVisuals"
                checked={includeVisuals}
                onChange={(e) => setIncludeVisuals(e.target.checked)}
                className="w-4 h-4 text-blue-600 rounded focus:ring-2 focus:ring-blue-500"
              />
              <label htmlFor="includeVisuals" className="text-sm text-slate-700">
                Include AI-generated comparison visuals (charts, graphs, matrices)
              </label>
            </div>
          </div>

          {/* Custom Instructions */}
          <CustomPromptInput
            value={customPrompt}
            onChange={setCustomPrompt}
            examples={PRODUCT_COMPARISON_EXAMPLES}
          />

          <button
            onClick={handleCompare}
            disabled={loading}
            className="mt-6 w-full px-6 py-3 bg-gradient-to-r from-blue-600 to-purple-600 text-white rounded-lg font-semibold hover:from-blue-700 hover:to-purple-700 transition-all disabled:opacity-50 disabled:cursor-not-allowed"
          >
            {loading ? '🔍 Comparing Products...' : '⚖️ Compare Products'}
          </button>
        </div>

        {/* Error Display */}
        {error && (
          <motion.div
            initial={{ opacity: 0, scale: 0.95 }}
            animate={{ opacity: 1, scale: 1 }}
            className="bg-red-50 border border-red-200 rounded-lg p-4 mb-6"
          >
            <p className="text-red-800">❌ {error}</p>
          </motion.div>
        )}

        {/* Loading State */}
        {loading && (
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            className="bg-white rounded-2xl shadow-lg p-8 text-center"
          >
            <div className="animate-spin rounded-full h-16 w-16 border-b-2 border-blue-600 mx-auto mb-4"></div>
            <p className="text-slate-600">Researching products and generating comparison...</p>
            <p className="text-sm text-slate-500 mt-2">This may take 30-60 seconds</p>
          </motion.div>
        )}

        {/* Results Display */}
        {comparison && !loading && (
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            className="space-y-6"
          >
            {/* Export Button */}
            <div className="flex justify-end">
              <button
                onClick={handleExportPDF}
                className="px-6 py-3 bg-green-600 text-white rounded-lg font-semibold hover:bg-green-700 transition-colors flex items-center gap-2"
              >
                📄 Export as PDF
              </button>
            </div>

            {/* Battle Card Comparison */}
            {comparison.battle_card && (
              <div className="bg-white rounded-2xl shadow-lg p-6 overflow-hidden">
                <h2 className="text-2xl font-bold text-slate-900 mb-4">⚔️ Product Battle Card</h2>
                <div className="overflow-x-auto">
                  <table className="w-full text-left border-collapse">
                    <thead>
                      <tr>
                        {comparison.battle_card.headers.map((header, i) => (
                          <th key={i} className={`p-4 border-b-2 border-slate-200 bg-slate-50 font-bold ${i === 0 ? 'text-slate-900' : 'text-blue-800'}`}>
                            {header}
                          </th>
                        ))}
                      </tr>
                    </thead>
                    <tbody>
                      {comparison.battle_card.rows.map((row, i) => (
                        <tr key={i} className="hover:bg-slate-50 transition-colors">
                          <td className="p-4 border-b border-slate-100 font-semibold text-slate-700">{row.feature}</td>
                          {row.values.map((val, j) => (
                            <td key={j} className="p-4 border-b border-slate-100 text-slate-600">{val}</td>
                          ))}
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>
            )}
            
            {/* Feasibility Scores */}
            {comparison.product_details.some(p => p.feasibility) && (
              <div className="bg-white rounded-2xl shadow-lg p-6">
                <h2 className="text-2xl font-bold text-slate-900 mb-4">🏗️ Feasibility Analysis</h2>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                {comparison.product_details.map((product, idx) => {
                  const f = product.feasibility;
                  if (!f) return null;
                  return (
                    <div key={idx} className="border border-slate-200 rounded-xl p-5 bg-slate-50">
                      <h3 className="font-bold text-lg mb-3">{product.basic_info.name}</h3>
                      <div className="flex items-center gap-3 mb-4">
                         <div className="text-3xl font-bold text-blue-600">{f.feasibility_score}/100</div>
                         <div className="text-sm text-slate-500">Overall Feasibility</div>
                      </div>
                      
                      <div className="space-y-3">
                        {f.feasibility_breakdown && Object.entries(f.feasibility_breakdown).map(([key, score]) => (
                          <div key={key}>
                            <div className="flex justify-between text-xs font-semibold uppercase text-slate-500 mb-1">
                              <span>{key}</span>
                              <span>{score}%</span>
                            </div>
                            <div className="h-2 bg-slate-200 rounded-full overflow-hidden">
                              <div 
                                className={`h-full rounded-full ${score > 80 ? 'bg-green-500' : score > 50 ? 'bg-yellow-500' : 'bg-red-500'}`} 
                                style={{ width: `${score}%` }}
                              />
                            </div>
                          </div>
                        ))}
                        {!f.feasibility_breakdown && (
                          <div className="text-sm text-slate-500 italic">
                            Detailed breakdown not available
                          </div>
                        )}
                      </div>
                      <div className="mt-4 text-sm text-slate-600 italic">
                        "Exit Strategy: {f.exit_strategy}"
                      </div>
                    </div>
                  );
                })}
                </div>
              </div>
            )}

            {/* Decision Support */}
            {comparison.decision_support && (
              <div className="bg-indigo-50 border border-indigo-200 rounded-2xl p-6">
                 <h3 className="text-xl font-bold text-indigo-900 mb-2">🛡️ Regret Minimization</h3>
                 <p className="text-indigo-800 mb-4">{comparison.decision_support.regret_minimization}</p>
                 <div className="flex gap-3">
                   {comparison.decision_support.next_steps.map((step, i) => (
                     <span key={i} className="px-3 py-1 bg-white border border-indigo-200 text-indigo-700 rounded-full text-sm font-medium">
                       👉 {step}
                     </span>
                   ))}
                 </div>
              </div>
            )}

            {/* AI Recommendation */}
            {comparison.ai_recommendation && (
              <div className="bg-gradient-to-r from-green-50 to-emerald-50 border-2 border-green-300 rounded-2xl shadow-lg p-6">
                <h2 className="text-2xl font-bold text-green-900 mb-4">
                  🏆 AI Recommendation
                </h2>

                <div className="space-y-3">
                  <div className="bg-white rounded-lg p-4">
                    <p className="text-sm text-slate-600 mb-1">Recommended Product</p>
                    <p className="text-xl font-bold text-green-700">
                      {comparison.ai_recommendation.recommended_product}
                    </p>
                  </div>

                  <div className="bg-white rounded-lg p-4">
                    <p className="text-sm text-slate-600 mb-1">Best For</p>
                    <p className="text-slate-800">{comparison.ai_recommendation.best_for}</p>
                  </div>

                  <div className="bg-white rounded-lg p-4">
                    <p className="text-sm text-slate-600 mb-1">Reasoning</p>
                    <p className="text-slate-800">{comparison.ai_recommendation.reasoning}</p>
                  </div>

                  {comparison.ai_recommendation.runner_up && (
                    <div className="bg-white rounded-lg p-4">
                      <p className="text-sm text-slate-600 mb-1">Runner Up</p>
                      <p className="text-slate-800">{comparison.ai_recommendation.runner_up}</p>
                    </div>
                  )}

                  {comparison.ai_recommendation.avoid_if && (
                    <div className="bg-white rounded-lg p-4">
                      <p className="text-sm text-slate-600 mb-1">Avoid If</p>
                      <p className="text-slate-800">{comparison.ai_recommendation.avoid_if}</p>
                    </div>
                  )}
                </div>
              </div>
            )}

            {/* Price Comparison */}
            {comparison.price_comparison && (
              <div className="bg-white rounded-2xl shadow-lg p-6">
                <h2 className="text-2xl font-bold text-slate-900 mb-4">💰 Price Comparison</h2>

                <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
                  <div className="bg-blue-50 rounded-lg p-4">
                    <p className="text-sm text-slate-600 mb-1">Lowest Price</p>
                    <p className="text-lg font-bold text-blue-700">
                      {comparison.price_comparison.lowest_price_product}
                    </p>
                  </div>

                  <div className="bg-red-50 rounded-lg p-4">
                    <p className="text-sm text-slate-600 mb-1">Highest Price</p>
                    <p className="text-lg font-bold text-red-700">
                      {comparison.price_comparison.highest_price_product}
                    </p>
                  </div>

                  <div className="bg-green-50 rounded-lg p-4">
                    <p className="text-sm text-slate-600 mb-1">Best Value</p>
                    <p className="text-lg font-bold text-green-700">
                      {comparison.price_comparison.best_value_product}
                    </p>
                  </div>

                  <div className="bg-purple-50 rounded-lg p-4">
                    <p className="text-sm text-slate-600 mb-1">Price Difference</p>
                    <p className="text-lg font-bold text-purple-700">
                      {comparison.price_comparison.price_difference_percentage?.toFixed(1) ?? 0}%
                    </p>
                  </div>
                </div>

                {/* Retailer Recommendations */}
                {comparison.price_comparison.retailer_recommendations && (
                  <div className="mt-4">
                    <h3 className="font-semibold text-slate-900 mb-2">Best Retailers by Product</h3>
                    <div className="space-y-2">
                      {Object.entries(comparison.price_comparison.retailer_recommendations).map(([product, retailer]) => (
                        <div key={product} className="flex justify-between items-center bg-slate-50 rounded-lg p-3">
                          <span className="text-slate-700">{product}</span>
                          <span className="font-semibold text-blue-600">{retailer}</span>
                        </div>
                      ))}
                    </div>
                  </div>
                )}
              </div>
            )}



            {/* Product Details */}
            <div className="bg-white rounded-2xl shadow-lg p-6">
              <h2 className="text-2xl font-bold text-slate-900 mb-4">📦 Product Details</h2>

              <div className="grid grid-cols-1 lg:grid-cols-2 xl:grid-cols-3 gap-6">
                {comparison.product_details?.map((product, index) => (
                  <div key={index} className="border border-slate-200 rounded-lg p-4 bg-slate-50">
                    {/* Fetched Product Image */}
                    {product.basic_info?.image_url && product.basic_info.image_url !== 'Unknown' && (
                       <div className="mb-4 h-48 bg-white rounded-lg flex items-center justify-center overflow-hidden border border-slate-200">
                         <img 
                           src={product.basic_info.image_url} 
                           alt={product.basic_info.name}
                           className="max-h-full max-w-full object-contain"
                           onError={(e) => {
                             (e.target as HTMLImageElement).style.display = 'none';
                           }}
                         />
                       </div>
                    )}
                    
                    <h3 className="text-lg font-bold text-slate-900 mb-3">
                      {product.basic_info?.name ?? `Product ${index + 1}`}
                    </h3>

                    <div className="space-y-2 text-sm">
                      <div>
                        <span className="font-semibold text-slate-700">Brand:</span>{' '}
                        <span className="text-slate-600">{product.basic_info?.brand ?? 'Unknown'}</span>
                      </div>
                      <div>
                        <span className="font-semibold text-slate-700">Model:</span>{' '}
                        <span className="text-slate-600">{product.basic_info?.model ?? 'Unknown'}</span>
                      </div>
                      <div>
                        <span className="font-semibold text-slate-700">Category:</span>{' '}
                        <span className="text-slate-600">{product.basic_info?.category ?? 'Unknown'}</span>
                      </div>
                      <div>
                        <span className="font-semibold text-slate-700">Rating:</span>{' '}
                        <span className="text-slate-600">
                          {product.ratings?.average_rating ?? 'N/A'}★ ({product.ratings?.total_reviews ?? 0} reviews)
                        </span>
                      </div>
                    </div>

                    {/* Pricing by Retailer */}
                    <div className="mt-4">
                      <p className="font-semibold text-slate-700 mb-2">Pricing:</p>
                      <div className="space-y-1">
                        {product.pricing && Object.entries(product.pricing).map(([retailer, data]) => {
                          const pricingData = data as ProductPricing;
                          if (pricingData.price) {
                            return (
                              <div key={retailer} className="flex justify-between items-center text-sm">
                                <span className="text-slate-600">{retailer.replace('_', ' ').replace(/\b\w/g, l => l.toUpperCase())}</span>
                                <div className="flex items-center gap-2">
                                  <span className="font-semibold text-slate-900">${pricingData.price.toFixed(2)}</span>
                                  {pricingData.in_stock ? (
                                    <span className="text-green-600 text-xs">✓</span>
                                  ) : (
                                    <span className="text-red-600 text-xs">✗</span>
                                  )}
                                </div>
                              </div>
                            );
                          }
                          return null;
                        })}
                      </div>
                    </div>

                    {/* Key Features */}
                    {product.specifications?.key_features && product.specifications.key_features.length > 0 && (
                      <div className="mt-4">
                        <p className="font-semibold text-slate-700 mb-2">Key Features:</p>
                        <ul className="list-disc list-inside space-y-1 text-sm text-slate-600">
                          {product.specifications.key_features.slice(0, 5).map((feature, idx) => (
                            <li key={idx}>{feature}</li>
                          ))}
                        </ul>
                      </div>
                    )}
                  </div>
                ))}
              </div>
            </div>

            {/* Pros & Cons */}
            {comparison.pros_cons && comparison.pros_cons.length > 0 && (
              <div className="bg-white rounded-2xl shadow-lg p-6">
                <h2 className="text-2xl font-bold text-slate-900 mb-4">⚖️ Pros & Cons</h2>

                <div className="grid grid-cols-1 lg:grid-cols-2 xl:grid-cols-3 gap-6">
                  {comparison.pros_cons.map((pc, index) => (
                    <div key={index} className="border border-slate-200 rounded-lg p-4">
                      <h3 className="text-lg font-bold text-slate-900 mb-3">
                        {pc.product_name}
                      </h3>

                      {pc.pros && pc.pros.length > 0 && (
                        <div className="mb-3">
                          <p className="font-semibold text-green-700 mb-2">✓ Pros:</p>
                          <ul className="space-y-1">
                            {pc.pros.map((pro, idx) => (
                              <li key={idx} className="text-sm text-slate-600 flex items-start gap-2">
                                <span className="text-green-600 mt-0.5">•</span>
                                <span>{pro}</span>
                              </li>
                            ))}
                          </ul>
                        </div>
                      )}

                      {pc.cons && pc.cons.length > 0 && (
                        <div>
                          <p className="font-semibold text-red-700 mb-2">✗ Cons:</p>
                          <ul className="space-y-1">
                            {pc.cons.map((con, idx) => (
                              <li key={idx} className="text-sm text-slate-600 flex items-start gap-2">
                                <span className="text-red-600 mt-0.5">•</span>
                                <span>{con}</span>
                              </li>
                            ))}
                          </ul>
                        </div>
                      )}
                    </div>
                  ))}
                </div>
              </div>
            )}

            {/* Feature Comparison */}
            {comparison.feature_comparison && (
              <div className="bg-white rounded-2xl shadow-lg p-6">
                <h2 className="text-2xl font-bold text-slate-900 mb-4">🔍 Feature Comparison</h2>

                {/* Common Features */}
                {comparison.feature_comparison.common_features && comparison.feature_comparison.common_features.length > 0 && (
                  <div className="mb-4">
                    <h3 className="font-semibold text-slate-900 mb-2">Common Features:</h3>
                    <div className="flex flex-wrap gap-2">
                      {comparison.feature_comparison.common_features.map((feature, idx) => (
                        <span key={idx} className="px-3 py-1 bg-blue-100 text-blue-700 rounded-full text-sm">
                          {feature}
                        </span>
                      ))}
                    </div>
                  </div>
                )}

                {/* Unique Features */}
                {comparison.feature_comparison.unique_features && (
                  <div>
                    <h3 className="font-semibold text-slate-900 mb-2">Unique Features:</h3>
                    <div className="space-y-3">
                      {Object.entries(comparison.feature_comparison.unique_features).map(([product, features]) => (
                        <div key={product} className="bg-slate-50 rounded-lg p-3">
                          <p className="font-semibold text-slate-700 mb-2">{product}:</p>
                          <div className="flex flex-wrap gap-2">
                            {(features as string[]).map((feature, idx) => (
                              <span key={idx} className="px-3 py-1 bg-purple-100 text-purple-700 rounded-full text-sm">
                                {feature}
                              </span>
                            ))}
                          </div>
                        </div>
                      ))}
                    </div>
                  </div>
                )}
              </div>
            )}

            {/* Visual Aids */}
            {comparison.visual_aids && (
              <div className="bg-white rounded-2xl shadow-lg p-6">
                <h2 className="text-2xl font-bold text-slate-900 mb-4">📊 Comparison Visuals</h2>

                <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
                  {comparison.visual_aids.side_by_side_chart && (
                    <div>
                      <h3 className="font-semibold text-slate-700 mb-2">Side-by-Side Comparison</h3>
                      <img
                        src={comparison.visual_aids.side_by_side_chart}
                        alt="Side-by-side comparison"
                        className="w-full rounded-lg shadow-md"
                      />
                    </div>
                  )}

                  {comparison.visual_aids.price_comparison_graph && (
                    <div>
                      <h3 className="font-semibold text-slate-700 mb-2">Price Comparison</h3>
                      <img
                        src={comparison.visual_aids.price_comparison_graph}
                        alt="Price comparison graph"
                        className="w-full rounded-lg shadow-md"
                      />
                    </div>
                  )}

                  {comparison.visual_aids.feature_matrix && (
                    <div>
                      <h3 className="font-semibold text-slate-700 mb-2">Feature Matrix</h3>
                      <img
                        src={comparison.visual_aids.feature_matrix}
                        alt="Feature matrix"
                        className="w-full rounded-lg shadow-md"
                      />
                    </div>
                  )}

                  {comparison.visual_aids.ratings_chart && (
                    <div>
                      <h3 className="font-semibold text-slate-700 mb-2">Ratings Comparison</h3>
                      <img
                        src={comparison.visual_aids.ratings_chart}
                        alt="Ratings comparison"
                        className="w-full rounded-lg shadow-md"
                      />
                    </div>
                  )}

                  {/* AR Overlay - Takes full width if available */}
                  {comparison.visual_aids.ar_overlays && (
                    <div className="lg:col-span-2 mt-6">
                      <div className="bg-gradient-to-r from-purple-100 to-blue-100 rounded-xl p-1">
                        <div className="bg-white rounded-lg p-4">
                          <h3 className="text-xl font-bold text-slate-900 mb-2 flex items-center gap-2">
                            ✨ AR Transformation Preview
                            <span className="text-xs bg-purple-100 text-purple-700 px-2 py-0.5 rounded-full uppercase font-bold">New</span>
                          </h3>
                          <p className="text-sm text-slate-600 mb-4">
                            AI-generated preview of the recommended product in your space.
                          </p>
                          <div className="relative aspect-video bg-slate-100 rounded-lg overflow-hidden border border-slate-200">
                             {/* Display the recommended product AR overlay */}
                             {Object.entries(comparison.visual_aids.ar_overlays).map(([key, url]) => (
                               <img 
                                 key={key}
                                 src={url} 
                                 alt={`AR visualization of ${key}`}
                                 className="w-full h-full object-cover" 
                               />
                             ))}
                             <div className="absolute bottom-4 right-4 bg-black/70 text-white text-xs px-3 py-1 rounded-full backdrop-blur-sm">
                               AI Generated Preview
                             </div>
                          </div>
                          <p className="text-xs text-slate-500 mt-2 italic">
                            * This is a simulated visualization using Deep Research image fusion. Actual results may vary.
                          </p>
                        </div>
                      </div>
                    </div>
                  )}
                </div>
              </div>
            )}
            
            {/* YouTube Product Review Videos */}
            {(comparison as any).youtube_videos && (comparison as any).youtube_videos.length > 0 && (
              <div className="mt-6">
                <YouTubeVideoGallery 
                  videos={(comparison as any).youtube_videos}
                  title="📺 Product Review & Comparison Videos"
                  maxDisplay={3}
                />
              </div>
            )}
          </motion.div>
        )}
      </motion.div>
    </div>
  );
};

export default ProductComparisonWorkflow;
