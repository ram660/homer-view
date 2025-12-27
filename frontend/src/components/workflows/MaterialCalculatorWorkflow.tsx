/**
 * Material Calculator Workflow - Single-Step Version
 * Upload images + describe project → Get complete material calculations
 */

import { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { MultiImageUpload } from '../MultiImageUpload';
import { YouTubeVideoGallery } from '../shared/YouTubeVideoGallery';

const API_URL = (import.meta as any).env?.VITE_API_URL || '';

// Material Calculator Response Type
interface MaterialReport {
  room_analysis?: {
    room_dimensions?: {
      length_ft: number;
      width_ft: number;
      height_ft: number;
    };
    areas?: {
      floor_sqft: number;
      wall_total_sqft: number;
      ceiling_sqft: number;
    };
    confidence_score?: number;
    project_type?: string;
  };



  material_calculations?: {
    material_name: string;
    quantity_recommended: number;
    unit: string;
    waste_factor: number;
    coverage_rate?: number;
    notes?: string;
  }[];

  shopping_list?: Array<{
    item: string;
    quantity: number;
    unit: string;
    estimated_cost?: string;
    notes?: string;
    product_recommendations?: any;
    search_suggestions?: string[];
  }>;

  cost_estimate?: {
    total_cost_range?: {
      low: number;
      high: number;
    };
    currency?: string;
    breakdown?: any;
  };

  project_context?: {
    project_type: string;
    detected_from_image: string;
    user_intent: string;
  };

  visual_aids?: {
    measurement_diagram?: string;
    shopping_list_infographic?: string;
    cost_breakdown_chart?: string;
    material_layout?: string;
    before_after_transformation?: {
      before_image: string;
      after_image: string;
      transformation_description: string;
      materials_applied: string;
    } | string;  // Support both new format (dict) and old format (string) for backcompat
  };

  // NEW: Cost Estimator Features
  tiered_pricing?: {
    budget: {
      low: number;
      high: number;
      currency: string;
      description: string;
      material_quality: string;
    };
    mid_range: {
      low: number;
      high: number;
      currency: string;
      description: string;
      material_quality: string;
    };
    premium: {
      low: number;
      high: number;
      currency: string;
      description: string;
      material_quality: string;
    };
    regional_multiplier: number;
    location: string;
  };

  labor_costs?: {
    diy_option: {
      estimated_hours: number;
      skill_level_required: string;
      difficulty_rating: string;
      time_commitment: string;
      learning_curve: string;
      tools_needed?: string[];
      notes?: string;
    };
    professional_option: {
      estimated_cost_low: number;
      estimated_cost_high: number;
      typical_hourly_rate: number;
      estimated_hours: number;
      contractor_type: string;
      notes?: string;
    };
    cost_comparison?: {
      diy_savings: number;
      diy_savings_percentage: number;
      recommendation: string;
    };
  };

  safety_observations?: {
    immediate_hazards: string[];
    potential_issues: string[];
    testing_recommended: string[];
    safety_notes?: string;
  };

  tool_costs?: {
    required_tools: Array<{
      tool_name: string;
      category: string;
      purchase_cost?: number;
      rental_cost_per_day?: number;
      recommendation: string;
      notes?: string;
    }>;
    total_tool_cost: {
      purchase_all: number;
      rental_recommended: number;
      assuming_basic_tools: number;
    };
    basic_tools_assumed: string[];
    specialty_tools_needed: string[];
  };

  timeline_estimate?: {
    diy: string;
    professional: string;
    diy_hours?: number;
    professional_hours?: number;
    notes?: string;
  };
}

export default function MaterialCalculatorWorkflow() {
  // Single-step state
  const [images, setImages] = useState<File[]>([]);
  const [imagePreviews, setImagePreviews] = useState<string[]>([]);
  const [roomName, setRoomName] = useState('');
  const [projectDescription, setProjectDescription] = useState('');
  const [report, setReport] = useState<MaterialReport | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [liveLoading, setLiveLoading] = useState(false);
  const [wsConnected, setWsConnected] = useState(false);

  const examplePrompts = [
    "Paint the walls and ceiling with premium interior paint",
    "Install oak hardwood flooring throughout the room",
    "Tile the floor with 12x12 ceramic tiles",
    "Install crown molding and baseboards",
    "Wallpaper accent wall with modern geometric pattern",
    "Install recessed lighting (6 lights) and update outlets",
  ];

  // Handle image selection with previews
  const handleImagesChange = (newImages: File[]) => {
    setImages(newImages);

    // Generate previews
    const previews = newImages.map(img => URL.createObjectURL(img));

    // Revoke old previews
    imagePreviews.forEach(url => URL.revokeObjectURL(url));

    setImagePreviews(previews);
  };

  // Live WebSocket-based calculation (incremental updates)
  const handleLiveCalculate = async () => {
    if (images.length === 0 || !projectDescription.trim()) {
      setError('Please upload at least one image and describe your project');
      return;
    }

    setLiveLoading(true);
    setError(null);
    setReport(null);

    // Convert images to base64 payload
    const imagesBase64 = await Promise.all(
      images.map(img => new Promise<string>((resolve) => {
        const reader = new FileReader();
        reader.onloadend = () => {
          const base64 = (reader.result as string).split(',')[1];
          resolve(base64);
        };
        reader.readAsDataURL(img);
      }))
    );

    try {
      // Handle API_URL which might be empty string or undefined
      const apiBase = API_URL || 'http://localhost:8000';
      const wsProtocol = apiBase.startsWith('https') ? 'wss' : 'ws';
      const base = apiBase.replace(/^https?:\/\//, '');
      const wsUrl = `${wsProtocol}://${base}/api/v1/workflows/material-calculator/ws`;
      
      console.log('🔌 Connecting to WebSocket:', wsUrl); // Debug log
      const ws = new WebSocket(wsUrl);

      ws.onopen = () => {
        setWsConnected(true);
        ws.send(JSON.stringify({ action: 'start', images: imagesBase64, project_description: projectDescription, room_name: roomName || null }));
      };

      ws.onmessage = (ev) => {
        try {
          const msg = JSON.parse(ev.data);

          // Merge partial updates into report
          if (msg.phase === 'project_context' && msg.data) {
            setReport(prev => ({ ...(prev || {}), project_context: msg.data }));
          } else if (msg.phase === 'material_calculations' && msg.data) {
            setReport(prev => ({ ...(prev || {}), material_calculations: msg.data }));
          } else if (msg.phase === 'shopping_list' && msg.data) {
            setReport(prev => ({ ...(prev || {}), shopping_list: msg.data }));
          } else if (msg.phase === 'cost_estimate' && msg.data) {
            setReport(prev => ({ ...(prev || {}), cost_estimate: msg.data }));
          } else if (msg.phase === 'visual_aids' && msg.data) {
            setReport(prev => ({ ...(prev || {}), visual_aids: msg.data }));
          } else if (msg.phase === 'final_report' && msg.data) {
            setReport(msg.data);
            ws.close();
          } else if (msg.phase === 'complete' && msg.data) {
            // final complete
            setReport(msg.data);
            ws.close();
          } else if (msg.phase === 'error') {
            setError(msg.message || 'Workflow error');
            ws.close();
          } else if (msg.error) {
            setError(msg.error);
            ws.close();
          }
        } catch (e) {
          // ignore parse errors
        }
      };

      ws.onclose = () => {
        setWsConnected(false);
        setLiveLoading(false);
      };

      ws.onerror = () => {
        setError('WebSocket error');
        setLiveLoading(false);
        setWsConnected(false);
      };

    } catch (err) {
      setError(err instanceof Error ? err.message : 'Live calculation failed');
      setLiveLoading(false);
      setWsConnected(false);
    }
  };

  // Download image helper
  const downloadImage = (dataUrl: string, filename: string) => {
    const link = document.createElement('a');
    link.href = dataUrl;
    link.download = filename;
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
  };

  // Single-step: Calculate materials directly
  const handleCalculate = async () => {
    if (images.length === 0 || !projectDescription.trim()) {
      setError('Please upload at least one image and describe your project');
      return;
    }

    setLoading(true);
    setError(null);
    setReport(null);

    try {
      const imagesBase64 = await Promise.all(
        images.map(img => new Promise<string>((resolve) => {
          const reader = new FileReader();
          reader.onloadend = () => {
            const base64 = (reader.result as string).split(',')[1];
            resolve(base64);
          };
          reader.readAsDataURL(img);
        }))
      );

      const response = await fetch(`${API_URL}/api/v1/workflows/material-calculator`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          images: imagesBase64,
          project_description: projectDescription,
          room_name: roomName || null,
        }),
      });

      const data = await response.json();

      if (data.success && data.report) {
        setReport(data.report);
      } else {
        setError(data.error || 'Failed to calculate materials');
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Calculation failed');
    } finally {
      setLoading(false);
    }
  };

  const handleStartOver = () => {
    setReport(null);
    setError(null);
    setImages([]);
    setProjectDescription('');
    setRoomName('');

    // Revoke image preview URLs
    imagePreviews.forEach(url => URL.revokeObjectURL(url));
    setImagePreviews([]);
  };

  return (
    <div className="max-w-6xl mx-auto p-6">
      {/* Header */}
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-slate-900 mb-2">📐 Material Calculator</h1>
        <p className="text-slate-600">
          Upload room images and describe your project to get instant material calculations
        </p>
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

      {/* Input Form (always visible when no results) */}
      {!report && (
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          className="bg-white rounded-lg shadow-lg p-6"
        >
          <div className="space-y-6">
            <MultiImageUpload
              images={images}
              onChange={handleImagesChange}
              maxImages={10}
              maxSizeMB={5}
            />

            <div>
              <label className="block text-sm font-medium text-slate-700 mb-2">
                What do you want to do? <span className="text-red-500">*</span>
              </label>
              <textarea
                value={projectDescription}
                onChange={(e) => setProjectDescription(e.target.value)}
                placeholder="Describe your project..."
                className="w-full px-4 py-3 border border-slate-300 rounded-lg focus:ring-2 focus:ring-blue-500"
                rows={3}
              />

              <div className="mt-3">
                <p className="text-xs text-slate-600 mb-2">💡 Click an example:</p>
                <div className="flex flex-wrap gap-2">
                  {examplePrompts.map((example, idx) => (
                    <button
                      key={idx}
                      onClick={() => setProjectDescription(example)}
                      className="text-xs px-3 py-1.5 bg-slate-100 hover:bg-blue-50 border border-slate-200 rounded-full"
                    >
                      {example}
                    </button>
                  ))}
                </div>
              </div>
            </div>

            <div>
              <label className="block text-sm font-medium text-slate-700 mb-2">
                Room Name (Optional)
              </label>
              <input
                type="text"
                value={roomName}
                onChange={(e) => setRoomName(e.target.value)}
                placeholder="e.g., Living Room"
                className="w-full px-4 py-2 border border-slate-300 rounded-lg focus:ring-2 focus:ring-blue-500"
              />
            </div>

            <button
              onClick={handleCalculate}
              disabled={loading || !projectDescription.trim() || images.length === 0}
              className={`w-full py-4 px-6 rounded-xl font-semibold text-white transition-all ${loading || !projectDescription.trim() || images.length === 0
                  ? 'bg-slate-400 cursor-not-allowed'
                  : 'bg-gradient-to-r from-blue-600 to-purple-600 hover:from-blue-700 hover:to-purple-700'
                }`}
            >
              {loading ? '⏳ Calculating Materials...' : `📐 Calculate Materials (${images.length} image${images.length !== 1 ? 's' : ''})`}
            </button>

            <button
              onClick={handleLiveCalculate}
              disabled={liveLoading || !projectDescription.trim() || images.length === 0}
              className={`w-full mt-3 py-3 px-6 rounded-xl font-semibold text-white transition-all ${liveLoading || !projectDescription.trim() || images.length === 0
                  ? 'bg-slate-400 cursor-not-allowed'
                  : 'bg-gradient-to-r from-green-600 to-teal-600 hover:from-green-700 hover:to-teal-700'
                }`}
            >
              {liveLoading ? '🔴 Live: Running...' : `🔴 Live Calculate (Stream)`}
            </button>
          </div>
        </motion.div>
      )}

      {/* Results Display */}
      {report && (
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          className="space-y-6"
        >
          <div className="bg-white rounded-lg shadow-lg p-6">
            <h2 className="text-2xl font-bold text-slate-900 mb-6 flex items-center gap-3">
              ✅ Material Calculations Complete
            </h2>

            {/* Project Type Badge */}
            {report.project_context && (
              <div className="mb-6 p-4 bg-blue-50 rounded-lg border border-blue-200">
                <div className="text-sm font-medium text-blue-900 mb-1">Project Detected</div>
                <div className="text-lg font-semibold text-blue-700">
                  {report.project_context.project_type.replace(/_/g, ' ').toUpperCase()}
                </div>
                <div className="text-sm text-blue-600 mt-2">
                  {report.project_context.detected_from_image}
                </div>
              </div>
            )}

            {/* Room Analysis - Only show for interior projects with valid dimensions */}
            {report.room_analysis &&
              report.room_analysis.areas &&
              report.room_analysis.areas.floor_sqft > 0 && (
                <div className="mb-6">
                  <h3 className="text-lg font-semibold mb-3 text-slate-800">📐 Room Dimensions</h3>
                  {report.room_analysis.room_dimensions && (
                    <div className="grid grid-cols-3 gap-4 mb-3">
                      <div className="p-3 bg-slate-50 rounded-lg">
                        <div className="text-sm text-slate-600">Length</div>
                        <div className="text-xl font-bold text-slate-900">
                          {report.room_analysis.room_dimensions.length_ft} ft
                        </div>
                      </div>
                      <div className="p-3 bg-slate-50 rounded-lg">
                        <div className="text-sm text-slate-600">Width</div>
                        <div className="text-xl font-bold text-slate-900">
                          {report.room_analysis.room_dimensions.width_ft} ft
                        </div>
                      </div>
                      <div className="p-3 bg-slate-50 rounded-lg">
                        <div className="text-sm text-slate-600">Height</div>
                        <div className="text-xl font-bold text-slate-900">
                          {report.room_analysis.room_dimensions.height_ft} ft
                        </div>
                      </div>
                    </div>
                  )}
                  <div className="grid grid-cols-3 gap-4">
                    <div className="p-3 bg-green-50 rounded-lg">
                      <div className="text-sm text-green-700">Floor Area</div>
                      <div className="text-lg font-bold text-green-900">
                        {report.room_analysis.areas.floor_sqft.toFixed(1)} sqft
                      </div>
                    </div>
                    <div className="p-3 bg-yellow-50 rounded-lg">
                      <div className="text-sm text-yellow-700">Wall Area</div>
                      <div className="text-lg font-bold text-yellow-900">
                        {report.room_analysis.areas.wall_total_sqft ? report.room_analysis.areas.wall_total_sqft.toFixed(1) : 'N/A'} sqft
                      </div>
                    </div>
                    <div className="p-3 bg-purple-50 rounded-lg">
                      <div className="text-sm text-purple-700">Ceiling Area</div>
                      <div className="text-lg font-bold text-purple-900">
                        {report.room_analysis.areas.ceiling_sqft ? report.room_analysis.areas.ceiling_sqft.toFixed(1) : 'N/A'} sqft
                      </div>
                    </div>
                  </div>
                </div>
              )}

            {/* Material Calculations */}
            {report.material_calculations && report.material_calculations.length > 0 && (
              <div className="mb-6 p-6 bg-gradient-to-br from-blue-50 to-purple-50 rounded-lg border border-blue-200">
                <h3 className="text-lg font-semibold mb-4 text-slate-800">🛠️ Materials Needed</h3>
                {report.material_calculations.map((material, idx) => (
                  <div key={idx} className={idx > 0 ? 'mt-4 pt-4 border-t border-blue-200' : ''}>
                    <div className="flex items-baseline gap-3 mb-3">
                      <div className="text-4xl font-bold text-blue-600">
                        {material.quantity_recommended}
                      </div>
                      <div className="text-2xl text-blue-700">
                        {material.unit}
                      </div>
                      <div className="text-sm text-slate-600 ml-auto">
                        ({material.waste_factor ? (material.waste_factor * 100).toFixed(0) : '10'}% waste factor included)
                      </div>
                    </div>
                    <div className="text-lg font-medium text-slate-700 mb-2">
                      {material.material_name}
                    </div>
                    {material.notes && (
                      <div className="text-sm text-slate-600 bg-white/50 p-3 rounded">
                        💡 {material.notes}
                      </div>
                    )}
                  </div>
                ))}
              </div>
            )}

            {/* Shopping List */}
            {report.shopping_list && report.shopping_list.length > 0 && (
              <div className="mb-6">
                <h3 className="text-lg font-semibold mb-3 text-slate-800">🛒 Shopping List</h3>
                <div className="space-y-3">
                  {report.shopping_list.map((item, idx) => (
                    <div key={idx} className="p-4 bg-slate-50 rounded-lg border border-slate-200 hover:border-blue-300 transition-all">
                      <div className="flex justify-between items-start mb-2">
                        <div className="flex-1">
                          <div className="font-medium text-slate-900">{item.item}</div>
                          {item.notes && (
                            <div className="text-sm text-slate-600 mt-1">
                              💡 {item.notes}
                            </div>
                          )}
                        </div>
                        <div className="text-right ml-4">
                          <div className="text-xl font-bold text-blue-600">
                            {item.quantity} {item.unit}
                          </div>
                        </div>
                      </div>

                      {/* Product Recommendations */}
                      {item.product_recommendations && item.product_recommendations.length > 0 && (
                        <div className="mt-3 pt-3 border-t border-slate-200">
                          <div className="text-xs font-medium text-slate-700 mb-2">🇨🇦 Canadian Products:</div>
                          <div className="space-y-2">
                            {item.product_recommendations.map((product: any, pidx: number) => (
                              <div key={pidx} className="flex items-start gap-3 p-2 bg-white rounded border border-slate-200 hover:border-green-400 hover:shadow-sm transition-all">
                                {/* Product Image */}
                                {product.image_url && (
                                  <div className="flex-shrink-0 w-16 h-16 bg-slate-100 rounded overflow-hidden">
                                    <img 
                                      src={product.image_url} 
                                      alt={product.product_name || 'Product'} 
                                      className="w-full h-full object-cover"
                                      onError={(e) => {
                                        // Hide image if it fails to load
                                        (e.target as HTMLImageElement).style.display = 'none';
                                      }}
                                    />
                                  </div>
                                )}
                                
                                {/* Product Info */}
                                <div className="flex-1 min-w-0">
                                  <a
                                    href={product.purchase_url || product.url}
                                    target="_blank"
                                    rel="noopener noreferrer"
                                    className="text-sm font-medium text-blue-600 hover:text-blue-700 hover:underline line-clamp-2 block"
                                  >
                                    {product.product_name || product.title}
                                  </a>
                                  <div className="text-xs text-slate-600 mt-1">
                                    {product.retailer && <span className="font-medium">{product.retailer}</span>}
                                    {product.brand && <span className="ml-2">• {product.brand}</span>}
                                    {product.sku && <span className="ml-2">• SKU: {product.sku}</span>}
                                    {product.package_size && <span className="ml-2">• {product.package_size}</span>}
                                  </div>
                                  {product.availability && (
                                    <div className="text-xs text-green-700 mt-1">
                                      ✓ {product.availability}
                                    </div>
                                  )}
                                  {product.rating && (
                                    <div className="text-xs text-amber-600 mt-1">
                                      ⭐ {product.rating} {product.review_count ? `(${product.review_count} reviews)` : ''}
                                    </div>
                                  )}
                                </div>
                                
                                {/* Price */}
                                <div className="text-right flex-shrink-0">
                                  {product.price && (
                                    <div className="text-base font-bold text-green-600 whitespace-nowrap">
                                      ${typeof product.price === 'number' ? product.price.toFixed(2) : product.price}
                                    </div>
                                  )}
                                  {product.price_cad && !product.price && (
                                    <div className="text-base font-bold text-green-600 whitespace-nowrap">
                                      ${typeof product.price_cad === 'number' ? product.price_cad.toFixed(2) : product.price_cad}
                                    </div>
                                  )}
                                  {product.currency && (
                                    <div className="text-xs text-slate-500">{product.currency}</div>
                                  )}
                                  {!product.currency && (product.price || product.price_cad) && (
                                    <div className="text-xs text-slate-500">CAD</div>
                                  )}
                                </div>
                              </div>
                            ))}
                          </div>
                        </div>
                      )}

                      {/* Search Suggestions (fallback) */}
                      {item.search_suggestions && item.search_suggestions.length > 0 && (
                        <div className="mt-3 pt-3 border-t border-slate-200">
                          <div className="text-xs font-medium text-slate-700 mb-2">🔍 Search Manually:</div>
                          <div className="flex flex-wrap gap-2">
                            {item.search_suggestions.map((suggestion: any, sidx: number) => (
                              <a
                                key={sidx}
                                href={suggestion.search_url}
                                target="_blank"
                                rel="noopener noreferrer"
                                className="inline-flex items-center gap-1 px-3 py-1.5 text-xs font-medium bg-blue-50 hover:bg-blue-100 text-blue-700 rounded-full border border-blue-200 transition-colors"
                              >
                                <span>{suggestion.icon || '🔗'}</span>
                                {suggestion.retailer}
                              </a>
                            ))}
                          </div>
                        </div>
                      )}

                      {item.estimated_cost && (
                        <div className="text-sm text-green-600 mt-2 font-medium">
                          Est. ${item.estimated_cost}
                        </div>
                      )}
                    </div>
                  ))}
                </div>
              </div>
            )}

            {/* Cost Estimate */}
            {report.cost_estimate && report.cost_estimate.total_cost_range && report.cost_estimate.total_cost_range.low && report.cost_estimate.total_cost_range.high && (
              <div className="mb-6 p-6 bg-gradient-to-br from-green-50 to-emerald-50 rounded-lg border border-green-200">
                <h3 className="text-lg font-semibold mb-3 text-slate-800">💰 Total Cost Estimate</h3>
                <div className="flex items-baseline gap-2 mb-2">
                  <div className="text-3xl font-bold text-green-600">
                    ${report.cost_estimate.total_cost_range.low.toFixed(2)}
                  </div>
                  <div className="text-2xl text-slate-600">-</div>
                  <div className="text-3xl font-bold text-green-600">
                    ${report.cost_estimate.total_cost_range.high.toFixed(2)}
                  </div>
                  <div className="text-sm text-slate-600 ml-2">
                    {report.cost_estimate.currency || 'USD'}
                  </div>
                </div>
                <div className="text-sm text-slate-600">
                  💡 Range includes materials only. Labor and tools sold separately.
                </div>
              </div>
            )}

            {/* Tiered Pricing (NEW) */}
            {report.tiered_pricing && (
              <div className="mb-6">
                <h3 className="text-lg font-semibold mb-4 text-slate-800">💰 Material Cost Options</h3>
                <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                  {/* Budget Tier */}
                  <div className="bg-gradient-to-br from-green-50 to-emerald-50 rounded-lg border-2 border-green-200 p-5">
                    <div className="text-sm font-medium text-green-700 mb-2">💵 BUDGET</div>
                    <div className="text-3xl font-bold text-green-600 mb-3">
                      ${report.tiered_pricing.budget.low.toFixed(0)} - ${report.tiered_pricing.budget.high.toFixed(0)}
                    </div>
                    <div className="text-sm text-slate-700 mb-2">{report.tiered_pricing.budget.description}</div>
                    <div className="text-xs text-slate-600">{report.tiered_pricing.budget.material_quality}</div>
                  </div>

                  {/* Mid-Range Tier */}
                  <div className="bg-gradient-to-br from-blue-50 to-indigo-50 rounded-lg border-2 border-blue-300 p-5 ring-2 ring-blue-400">
                    <div className="flex items-center gap-2 mb-2">
                      <div className="text-sm font-medium text-blue-700">⭐ RECOMMENDED</div>
                    </div>
                    <div className="text-3xl font-bold text-blue-600 mb-3">
                      ${report.tiered_pricing.mid_range.low.toFixed(0)} - ${report.tiered_pricing.mid_range.high.toFixed(0)}
                    </div>
                    <div className="text-sm text-slate-700 mb-2">{report.tiered_pricing.mid_range.description}</div>
                    <div className="text-xs text-slate-600">{report.tiered_pricing.mid_range.material_quality}</div>
                  </div>

                  {/* Premium Tier */}
                  <div className="bg-gradient-to-br from-purple-50 to-pink-50 rounded-lg border-2 border-purple-200 p-5">
                    <div className="text-sm font-medium text-purple-700 mb-2">💎 PREMIUM</div>
                    <div className="text-3xl font-bold text-purple-600 mb-3">
                      ${report.tiered_pricing.premium.low.toFixed(0)} - ${report.tiered_pricing.premium.high.toFixed(0)}
                    </div>
                    <div className="text-sm text-slate-700 mb-2">{report.tiered_pricing.premium.description}</div>
                    <div className="text-xs text-slate-600">{report.tiered_pricing.premium.material_quality}</div>
                  </div>
                </div>
                <div className="text-xs text-slate-500 mt-3">
                  💡 Prices calculated for {report.tiered_pricing.location} (regional multiplier: {(report.tiered_pricing.regional_multiplier * 100 - 100).toFixed(0)}%)
                </div>
              </div>
            )}

            {/* DIY vs Professional (NEW) */}
            {report.labor_costs && (
              <div className="mb-6">
                <h3 className="text-lg font-semibold mb-4 text-slate-800">👷 DIY vs Professional Labor</h3>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  {/* DIY Option */}
                  <div className="bg-gradient-to-br from-amber-50 to-orange-50 rounded-lg border border-amber-200 p-5">
                    <div className="text-lg font-bold text-amber-700 mb-3">🔨 DIY Option</div>
                    <div className="space-y-2 mb-4">
                      <div className="flex justify-between">
                        <span className="text-sm text-slate-600">Time Required:</span>
                        <span className="text-sm font-semibold text-slate-800">{report.labor_costs.diy_option.estimated_hours} hours ({report.labor_costs.diy_option.time_commitment})</span>
                      </div>
                      <div className="flex justify-between">
                        <span className="text-sm text-slate-600">Skill Level:</span>
                        <span className="text-sm font-semibold text-slate-800">{report.labor_costs.diy_option.skill_level_required}</span>
                      </div>
                      <div className="flex justify-between">
                        <span className="text-sm text-slate-600">Difficulty:</span>
                        <span className="text-sm font-semibold text-slate-800">{report.labor_costs.diy_option.difficulty_rating}</span>
                      </div>
                      <div className="flex justify-between">
                        <span className="text-sm text-slate-600">Learning Curve:</span>
                        <span className="text-sm font-semibold text-slate-800">{report.labor_costs.diy_option.learning_curve}</span>
                      </div>
                    </div>
                    {report.labor_costs.diy_option.notes && (
                      <div className="text-xs text-slate-600 bg-white/50 p-3 rounded">
                        💡 {report.labor_costs.diy_option.notes}
                      </div>
                    )}
                  </div>

                  {/* Professional Option */}
                  <div className="bg-gradient-to-br from-blue-50 to-cyan-50 rounded-lg border border-blue-200 p-5">
                    <div className="text-lg font-bold text-blue-700 mb-3">🏗️ Professional Option</div>
                    <div className="space-y-2 mb-4">
                      <div className="flex justify-between">
                        <span className="text-sm text-slate-600">Labor Cost:</span>
                        <span className="text-sm font-semibold text-slate-800">${report.labor_costs.professional_option.estimated_cost_low.toFixed(0)} - ${report.labor_costs.professional_option.estimated_cost_high.toFixed(0)}</span>
                      </div>
                      <div className="flex justify-between">
                        <span className="text-sm text-slate-600">Hourly Rate:</span>
                        <span className="text-sm font-semibold text-slate-800">${report.labor_costs.professional_option.typical_hourly_rate}/hr</span>
                      </div>
                      <div className="flex justify-between">
                        <span className="text-sm text-slate-600">Time Required:</span>
                        <span className="text-sm font-semibold text-slate-800">{report.labor_costs.professional_option.estimated_hours} hours</span>
                      </div>
                      <div className="flex justify-between">
                        <span className="text-sm text-slate-600">Contractor Type:</span>
                        <span className="text-sm font-semibold text-slate-800">{report.labor_costs.professional_option.contractor_type}</span>
                      </div>
                    </div>
                    {report.labor_costs.professional_option.notes && (
                      <div className="text-xs text-slate-600 bg-white/50 p-3 rounded">
                        💡 {report.labor_costs.professional_option.notes}
                      </div>
                    )}
                  </div>
                </div>

                {/* Cost Comparison */}
                {report.labor_costs.cost_comparison && (
                  <div className="mt-4 p-4 bg-green-50 rounded-lg border border-green-200">
                    <div className="flex items-center justify-between mb-2">
                      <span className="text-sm font-semibold text-green-800">💰 Potential DIY Savings:</span>
                      <div className="text-right">
                        <div className="text-2xl font-bold text-green-600">${report.labor_costs.cost_comparison.diy_savings.toFixed(0)}</div>
                        <div className="text-sm text-green-700">({report.labor_costs.cost_comparison.diy_savings_percentage.toFixed(0)}% savings)</div>
                      </div>
                    </div>
                    <div className="text-sm text-slate-700 mt-2">
                      💡 {report.labor_costs.cost_comparison.recommendation}
                    </div>
                  </div>
                )}
              </div>
            )}

            {/* Safety Warnings (NEW) */}
            {report.safety_observations && (report.safety_observations.immediate_hazards.length > 0 || report.safety_observations.potential_issues.length > 0) && (
              <div className="mb-6">
                <h3 className="text-lg font-semibold mb-4 text-slate-800">⚠️ Safety Observations</h3>
                
                {/* Immediate Hazards */}
                {report.safety_observations.immediate_hazards.length > 0 && (
                  <div className="mb-4 p-4 bg-red-50 border-l-4 border-red-500 rounded">
                    <div className="flex items-center gap-2 mb-3">
                      <span className="text-red-700 font-bold">🚨 IMMEDIATE HAZARDS</span>
                    </div>
                    <ul className="space-y-2">
                      {report.safety_observations.immediate_hazards.map((hazard, idx) => (
                        <li key={idx} className="text-sm text-red-800 flex items-start gap-2">
                          <span className="text-red-600 mt-0.5">•</span>
                          <span>{hazard}</span>
                        </li>
                      ))}
                    </ul>
                  </div>
                )}

                {/* Potential Issues */}
                {report.safety_observations.potential_issues.length > 0 && (
                  <div className="mb-4 p-4 bg-yellow-50 border-l-4 border-yellow-500 rounded">
                    <div className="flex items-center gap-2 mb-3">
                      <span className="text-yellow-700 font-bold">⚠️ POTENTIAL ISSUES</span>
                    </div>
                    <ul className="space-y-2">
                      {report.safety_observations.potential_issues.map((issue, idx) => (
                        <li key={idx} className="text-sm text-yellow-800 flex items-start gap-2">
                          <span className="text-yellow-600 mt-0.5">•</span>
                          <span>{issue}</span>
                        </li>
                      ))}
                    </ul>
                  </div>
                )}

                {/* Testing Recommended */}
                {report.safety_observations.testing_recommended.length > 0 && (
                  <div className="p-4 bg-blue-50 border-l-4 border-blue-500 rounded">
                    <div className="flex items-center gap-2 mb-3">
                      <span className="text-blue-700 font-bold">🔬 TESTING RECOMMENDED</span>
                    </div>
                    <ul className="space-y-2">
                      {report.safety_observations.testing_recommended.map((test, idx) => (
                        <li key={idx} className="text-sm text-blue-800 flex items-start gap-2">
                          <span className="text-blue-600 mt-0.5">•</span>
                          <span>{test}</span>
                        </li>
                      ))}
                    </ul>
                  </div>
                )}

                {report.safety_observations.safety_notes && (
                  <div className="mt-3 text-sm text-slate-600">
                    💡 {report.safety_observations.safety_notes}
                  </div>
                )}
              </div>
            )}

            {/* Tool Requirements (NEW) */}
            {report.tool_costs && report.tool_costs.required_tools.length > 0 && (
              <div className="mb-6">
                <h3 className="text-lg font-semibold mb-4 text-slate-800">🔧 Required Tools</h3>
                
                <div className="space-y-3 mb-4">
                  {report.tool_costs.required_tools.map((tool, idx) => (
                    <div key={idx} className="p-4 bg-slate-50 rounded-lg border border-slate-200">
                      <div className="flex justify-between items-start mb-2">
                        <div className="flex-1">
                          <div className="font-semibold text-slate-900">{tool.tool_name}</div>
                          {tool.notes && <div className="text-sm text-slate-600 mt-1">{tool.notes}</div>}
                        </div>
                        <div className="text-right ml-4">
                          <div className="text-sm font-semibold text-blue-600">{tool.recommendation}</div>
                          {tool.purchase_cost && (
                            <div className="text-xs text-slate-600">Buy: ${tool.purchase_cost.toFixed(0)}</div>
                          )}
                          {tool.rental_cost_per_day && (
                            <div className="text-xs text-slate-600">Rent: ${tool.rental_cost_per_day.toFixed(0)}/day</div>
                          )}
                        </div>
                      </div>
                    </div>
                  ))}
                </div>

                {/* Tool Cost Summary */}
                <div className="p-4 bg-blue-50 rounded-lg border border-blue-200">
                  <div className="grid grid-cols-3 gap-4 text-center">
                    <div>
                      <div className="text-xs text-slate-600 mb-1">Purchase All</div>
                      <div className="text-lg font-bold text-blue-600">${report.tool_costs.total_tool_cost.purchase_all.toFixed(0)}</div>
                    </div>
                    <div>
                      <div className="text-xs text-slate-600 mb-1">Rental (Recommended)</div>
                      <div className="text-lg font-bold text-green-600">${report.tool_costs.total_tool_cost.rental_recommended.toFixed(0)}</div>
                    </div>
                    <div>
                      <div className="text-xs text-slate-600 mb-1">Assuming Basic Tools</div>
                      <div className="text-lg font-bold text-slate-600">${report.tool_costs.total_tool_cost.assuming_basic_tools.toFixed(0)}</div>
                    </div>
                  </div>
                </div>

                {report.tool_costs.basic_tools_assumed.length > 0 && (
                  <div className="mt-3 text-xs text-slate-600">
                    ✓ Assumes you have: {report.tool_costs.basic_tools_assumed.join(', ')}
                  </div>
                )}
              </div>
            )}

            {/* Timeline Estimates (NEW) */}
            {report.timeline_estimate && (
              <div className="mb-6">
                <h3 className="text-lg font-semibold mb-4 text-slate-800">⏱️ Project Timeline</h3>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  <div className="p-5 bg-gradient-to-br from-amber-50 to-orange-50 rounded-lg border border-amber-200">
                    <div className="text-sm font-medium text-amber-700 mb-2">🔨 DIY Timeline</div>
                    <div className="text-3xl font-bold text-amber-600">{report.timeline_estimate.diy}</div>
                    {report.timeline_estimate.diy_hours && (
                      <div className="text-sm text-slate-600 mt-2">≈ {report.timeline_estimate.diy_hours} hours total</div>
                    )}
                  </div>
                  <div className="p-5 bg-gradient-to-br from-blue-50 to-cyan-50 rounded-lg border border-blue-200">
                    <div className="text-sm font-medium text-blue-700 mb-2">🏗️ Professional Timeline</div>
                    <div className="text-3xl font-bold text-blue-600">{report.timeline_estimate.professional}</div>
                    {report.timeline_estimate.professional_hours && (
                      <div className="text-sm text-slate-600 mt-2">≈ {report.timeline_estimate.professional_hours} hours total</div>
                    )}
                  </div>
                </div>
                {report.timeline_estimate.notes && (
                  <div className="mt-3 text-sm text-slate-600">
                    💡 {report.timeline_estimate.notes}
                  </div>
                )}
              </div>
            )}

            {/* Visual Aids */}
            {report.visual_aids && Object.keys(report.visual_aids).length > 0 && (
              <div className="mb-6">
                <h3 className="text-lg font-semibold mb-4 text-slate-800">🎨 Visual Aids & Diagrams</h3>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  {report.visual_aids.measurement_diagram && (
                    <div className="bg-white rounded-lg overflow-hidden shadow-md">
                      <div className="p-3 bg-blue-50 border-b border-blue-200 flex justify-between items-center">
                        <div className="font-medium text-blue-900">📐 Measurement Diagram</div>
                        <button
                          onClick={() => downloadImage(report.visual_aids?.measurement_diagram!, 'measurement-diagram.png')}
                          className="px-3 py-1 text-xs font-medium bg-blue-600 hover:bg-blue-700 text-white rounded transition-colors"
                        >
                          ⬇ Download
                        </button>
                      </div>
                      <img
                        src={report.visual_aids.measurement_diagram}
                        alt="Measurement Diagram"
                        className="w-full h-auto"
                      />
                    </div>
                  )}

                  {report.visual_aids.material_layout && (
                    <div className="bg-white rounded-lg overflow-hidden shadow-md">
                      <div className="p-3 bg-purple-50 border-b border-purple-200 flex justify-between items-center">
                        <div className="font-medium text-purple-900">📦 Material Layout</div>
                        <button
                          onClick={() => downloadImage(report.visual_aids?.material_layout!, 'material-layout.png')}
                          className="px-3 py-1 text-xs font-medium bg-purple-600 hover:bg-purple-700 text-white rounded transition-colors"
                        >
                          ⬇ Download
                        </button>
                      </div>
                      <img
                        src={report.visual_aids.material_layout}
                        alt="Material Layout"
                        className="w-full h-auto"
                      />
                    </div>
                  )}

                  {report.visual_aids.shopping_list_infographic && (
                    <div className="bg-white rounded-lg overflow-hidden shadow-md">
                      <div className="p-3 bg-green-50 border-b border-green-200 flex justify-between items-center">
                        <div className="font-medium text-green-900">🛒 Shopping List</div>
                        <button
                          onClick={() => downloadImage(report.visual_aids?.shopping_list_infographic!, 'shopping-list.png')}
                          className="px-3 py-1 text-xs font-medium bg-green-600 hover:bg-green-700 text-white rounded transition-colors"
                        >
                          ⬇ Download
                        </button>
                      </div>
                      <img
                        src={report.visual_aids.shopping_list_infographic}
                        alt="Shopping List Infographic"
                        className="w-full h-auto"
                      />
                    </div>
                  )}

                  {report.visual_aids.cost_breakdown_chart && (
                    <div className="bg-white rounded-lg overflow-hidden shadow-md">
                      <div className="p-3 bg-yellow-50 border-b border-yellow-200 flex justify-between items-center">
                        <div className="font-medium text-yellow-900">💰 Cost Breakdown</div>
                        <button
                          onClick={() => downloadImage(report.visual_aids?.cost_breakdown_chart!, 'cost-breakdown.png')}
                          className="px-3 py-1 text-xs font-medium bg-yellow-600 hover:bg-yellow-700 text-white rounded transition-colors"
                        >
                          ⬇ Download
                        </button>
                      </div>
                      <img
                        src={report.visual_aids.cost_breakdown_chart}
                        alt="Cost Breakdown Chart"
                        className="w-full h-auto"
                      />
                    </div>
                  )}

                  {/* Before/After Transformation */}
                  {report.visual_aids?.before_after_transformation && (() => {
                    const transformation = report.visual_aids.before_after_transformation;
                    const isNewFormat = typeof transformation === 'object' && transformation.before_image && transformation.after_image;
                    
                    return (
                      <div className="bg-white rounded-lg overflow-hidden shadow-md md:col-span-2">
                        <div className="p-3 bg-gradient-to-r from-orange-50 to-pink-50 border-b border-orange-200 flex justify-between items-center">
                          <div className="font-medium text-orange-900">✨ Before/After Transformation</div>
                          {!isNewFormat && (
                            <button
                              onClick={() => downloadImage(transformation as string, 'before-after-transformation.png')}
                              className="px-3 py-1 text-xs font-medium bg-orange-600 hover:bg-orange-700 text-white rounded transition-colors"
                            >
                              ⬇ Download
                            </button>
                          )}
                        </div>
                        
                        {isNewFormat ? (
                          // New format: Separate before/after images
                          <div className="p-4">
                            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                              {/* Before Image */}
                              <div className="relative">
                                <div className="absolute top-2 left-2 bg-gray-800 bg-opacity-75 text-white px-3 py-1 rounded font-semibold text-sm">
                                  BEFORE
                                </div>
                                <img
                                  src={transformation.before_image}
                                  alt="Before Transformation"
                                  className="w-full h-auto rounded-lg"
                                />
                                <button
                                  onClick={() => downloadImage(transformation.before_image, 'before.jpg')}
                                  className="mt-2 w-full px-3 py-2 text-sm font-medium bg-gray-600 hover:bg-gray-700 text-white rounded transition-colors"
                                >
                                  ⬇ Download Before
                                </button>
                              </div>
                              
                              {/* After Image */}
                              <div className="relative">
                                <div className="absolute top-2 left-2 bg-green-600 bg-opacity-90 text-white px-3 py-1 rounded font-semibold text-sm">
                                  AFTER
                                </div>
                                <img
                                  src={transformation.after_image}
                                  alt="After Transformation"
                                  className="w-full h-auto rounded-lg"
                                />
                                <button
                                  onClick={() => downloadImage(transformation.after_image, 'after.png')}
                                  className="mt-2 w-full px-3 py-2 text-sm font-medium bg-green-600 hover:bg-green-700 text-white rounded transition-colors"
                                >
                                  ⬇ Download After
                                </button>
                              </div>
                            </div>
                            
                            {/* Transformation Details */}
                            <div className="mt-4 p-3 bg-blue-50 rounded-lg">
                              <div className="text-sm text-slate-700">
                                <strong>Transformation:</strong> {transformation.transformation_description}
                              </div>
                              <div className="text-sm text-slate-700 mt-1">
                                <strong>Materials Applied:</strong> {transformation.materials_applied}
                              </div>
                            </div>
                          </div>
                        ) : (
                          // Old format: Composite image
                          <img
                            src={transformation as string}
                            alt="Before/After Transformation"
                            className="w-full h-auto"
                          />
                        )}
                      </div>
                    );
                  })()}
                </div>
              </div>
            )}

            {/* Uploaded Images Reference */}
            {imagePreviews.length > 0 && (
              <div className="mb-6">
                <h3 className="text-lg font-semibold mb-4 text-slate-800">📸 Analyzed Images</h3>
                <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-4">
                  {imagePreviews.map((preview, idx) => (
                    <div key={idx} className="bg-white rounded-lg overflow-hidden shadow-md">
                      <img
                        src={preview}
                        alt={`Uploaded image ${idx + 1}`}
                        className="w-full h-40 object-cover"
                      />
                      <div className="p-2 text-xs text-center text-slate-600">
                        Image {idx + 1}
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>

          {/* YouTube Tutorials Section */}
          {(report as any).youtube_videos && (report as any).youtube_videos.length > 0 && (
            <div className="mt-8">
              <YouTubeVideoGallery 
                videos={(report as any).youtube_videos}
                title="📺 Material Calculator Tutorials"
                maxDisplay={3}
              />
            </div>
          )}
        </motion.div>
      )}

      {/* Start Over */}
      {report && (
        <button
          onClick={handleStartOver}
          className="mt-8 px-6 py-3 bg-slate-600 text-white rounded-lg hover:bg-slate-700 transition-colors"
        >
          ← Start New Calculation
        </button>
      )}
    </div>
  );
}