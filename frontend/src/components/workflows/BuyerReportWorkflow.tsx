/**
 * Buyer Report Workflow Component
 * 
 * Standalone mini-app for generating comprehensive product buyer reports
 */

import React, { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';

interface BuyerReport {
  product_overview?: {
    name: string;
    brand: string;
    model: string;
    category: string;
    price_range: string;
  };
  design_aesthetics?: string;
  installation_compatibility?: string;
  performance_efficiency?: string;
  durability_materials?: string;
  certifications_compliance?: string;
  warranty?: string;
  user_feedback?: string;
  comparison_alternatives?: string;
  final_recommendation?: string;
  visual_aids?: {
    comparison_chart?: string;
    installation_diagram?: string;
    feature_highlights?: string;
  };
  sources?: Array<{ title: string; uri: string; text: string }>;
}

export default function BuyerReportWorkflow() {
  const [productUrl, setProductUrl] = useState('');
  const [preferences, setPreferences] = useState('');
  const [loading, setLoading] = useState(false);
  const [report, setReport] = useState<BuyerReport | null>(null);
  const [error, setError] = useState<string | null>(null);

  const handleGenerate = async () => {
    if (!productUrl.trim()) {
      setError('Please enter a product URL');
      return;
    }

    setLoading(true);
    setError(null);
    setReport(null);

    try {
      const API_URL = (import.meta as any).env?.VITE_API_URL || '';
      const response = await fetch(`${API_URL}/api/v1/workflows/buyer-report`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          product_url: productUrl,
          user_preferences: preferences || null,
        }),
      });

      const data = await response.json();

      console.log('📊 Buyer Report API Response:', data);
      console.log('📊 Report Data:', data.report);
      console.log('📊 Report Keys:', data.report ? Object.keys(data.report) : 'No report');

      if (data.success && data.report) {
        setReport(data.report);
      } else {
        setError(data.error || 'Failed to generate buyer report');
      }
    } catch (err) {
      setError(`Error: ${err instanceof Error ? err.message : 'Unknown error'}`);
    } finally {
      setLoading(false);
    }
  };

  const handleExportPDF = async () => {
    if (!report) return;

    try {
      const API_URL = (import.meta as any).env?.VITE_API_URL || '';
      const response = await fetch(`${API_URL}/api/v1/workflows/buyer-report/export-pdf`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          report_data: report,
          logo_base64: null, // Optional: add logo if available
        }),
      });

      if (!response.ok) throw new Error('PDF export failed');

      // Download PDF
      const blob = await response.blob();
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `${report.product_overview?.name || 'Product'}_Buyer_Report.pdf`;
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
    <div className="space-y-6">
      {/* Header */}
      <div>
        <h2 className="text-2xl font-bold text-slate-900 mb-2">
          📊 Buyer Report Generator
        </h2>
        <p className="text-slate-600">
          Get a comprehensive analysis of any home improvement product with reviews, comparisons, and expert recommendations.
        </p>
      </div>

      {/* Input Form */}
      <div className="space-y-4">
        <div>
          <label htmlFor="product-url" className="block text-sm font-medium text-slate-700 mb-2">
            Product URL *
          </label>
          <input
            id="product-url"
            type="url"
            value={productUrl}
            onChange={(e) => setProductUrl(e.target.value)}
            placeholder="https://www.homedepot.com/p/..."
            className="w-full px-4 py-3 border border-slate-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
            disabled={loading}
          />
          <p className="mt-1 text-xs text-slate-500">
            Paste a product URL from Home Depot, Lowe's, or other retailers
          </p>
        </div>

        <div>
          <label htmlFor="preferences" className="block text-sm font-medium text-slate-700 mb-2">
            Your Preferences (Optional)
          </label>
          <input
            id="preferences"
            type="text"
            value={preferences}
            onChange={(e) => setPreferences(e.target.value)}
            placeholder="e.g., budget-friendly, easy installation, eco-friendly"
            className="w-full px-4 py-3 border border-slate-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
            disabled={loading}
          />
        </div>

        <button
          onClick={handleGenerate}
          disabled={loading || !productUrl.trim()}
          className="w-full px-6 py-3 bg-blue-600 text-white font-medium rounded-lg hover:bg-blue-700 disabled:bg-slate-300 disabled:cursor-not-allowed transition-colors"
        >
          {loading ? (
            <span className="flex items-center justify-center">
              <svg className="animate-spin -ml-1 mr-3 h-5 w-5 text-white" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
                <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle>
                <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
              </svg>
              Generating Report...
            </span>
          ) : (
            'Generate Buyer Report'
          )}
        </button>
      </div>

      {/* Error Message */}
      <AnimatePresence>
        {error && (
          <motion.div
            initial={{ opacity: 0, y: -10 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -10 }}
            className="p-4 bg-red-50 border border-red-200 rounded-lg"
          >
            <p className="text-sm text-red-800">{error}</p>
          </motion.div>
        )}
      </AnimatePresence>

      {/* Report Display */}
      <AnimatePresence>
        {report && (
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: 20 }}
            className="mt-8 space-y-6"
          >
            {/* Export PDF Button */}
            <div className="flex justify-end">
              <button
                onClick={handleExportPDF}
                className="px-6 py-3 bg-green-600 text-white font-medium rounded-lg hover:bg-green-700 transition-colors flex items-center gap-2"
              >
                <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 10v6m0 0l-3-3m3 3l3-3m2 8H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
                </svg>
                Export as PDF
              </button>
            </div>

            {/* Product Overview */}
            {report.product_overview && (
              <div className="bg-white border border-slate-200 rounded-lg p-6">
                <h3 className="text-xl font-bold text-slate-900 mb-4">
                  📦 Product Overview
                </h3>
                <div className="grid grid-cols-2 gap-4">
                  <div>
                    <p className="text-sm text-slate-600">Product Name</p>
                    <p className="font-medium text-slate-900">{report.product_overview.name}</p>
                  </div>
                  <div>
                    <p className="text-sm text-slate-600">Brand</p>
                    <p className="font-medium text-slate-900">{report.product_overview.brand}</p>
                  </div>
                  <div>
                    <p className="text-sm text-slate-600">Model</p>
                    <p className="font-medium text-slate-900">{report.product_overview.model}</p>
                  </div>
                  <div>
                    <p className="text-sm text-slate-600">Price Range</p>
                    <p className="font-medium text-slate-900">{report.product_overview.price_range}</p>
                  </div>
                </div>
              </div>
            )}

            {/* AI-Generated Visual Aids */}
            {report.visual_aids && (
              <div className="bg-gradient-to-br from-purple-50 to-pink-50 border border-purple-200 rounded-lg p-6">
                <h3 className="text-xl font-bold text-purple-900 mb-4 flex items-center gap-2">
                  <span>🎨</span>
                  <span>AI-Generated Visual Aids</span>
                </h3>
                <p className="text-sm text-purple-700 mb-6">
                  Visual infographics to help you understand the product better
                </p>

                <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
                  {/* Feature Highlights */}
                  {report.visual_aids.feature_highlights && (
                    <div className="bg-white rounded-lg overflow-hidden shadow-sm">
                      <img
                        src={report.visual_aids.feature_highlights}
                        alt="Feature Highlights"
                        className="w-full h-auto"
                      />
                      <div className="p-3 bg-slate-50">
                        <p className="text-xs font-medium text-slate-700">✨ Feature Highlights</p>
                      </div>
                    </div>
                  )}

                  {/* Installation Diagram */}
                  {report.visual_aids.installation_diagram && (
                    <div className="bg-white rounded-lg overflow-hidden shadow-sm">
                      <img
                        src={report.visual_aids.installation_diagram}
                        alt="Installation Difficulty"
                        className="w-full h-auto"
                      />
                      <div className="p-3 bg-slate-50">
                        <p className="text-xs font-medium text-slate-700">🔧 Installation Guide</p>
                      </div>
                    </div>
                  )}

                  {/* Comparison Chart */}
                  {report.visual_aids.comparison_chart && (
                    <div className="bg-white rounded-lg overflow-hidden shadow-sm">
                      <img
                        src={report.visual_aids.comparison_chart}
                        alt="Product Comparison"
                        className="w-full h-auto"
                      />
                      <div className="p-3 bg-slate-50">
                        <p className="text-xs font-medium text-slate-700">📊 Comparison Chart</p>
                      </div>
                    </div>
                  )}
                </div>
              </div>
            )}

            {/* Report Sections */}
            {[
              { key: 'design_aesthetics', title: '🎨 Design & Aesthetics', icon: '🎨' },
              { key: 'installation_compatibility', title: '🔧 Installation & Compatibility', icon: '🔧' },
              { key: 'performance_efficiency', title: '⚡ Performance & Efficiency', icon: '⚡' },
              { key: 'durability_materials', title: '🛡️ Durability & Materials', icon: '🛡️' },
              { key: 'certifications_compliance', title: '✅ Certifications & Compliance', icon: '✅' },
              { key: 'warranty', title: '📜 Warranty', icon: '📜' },
              { key: 'user_feedback', title: '💬 User Feedback', icon: '💬' },
            ].map(({ key, title }) => {
              const content = report[key as keyof BuyerReport];
              if (!content || typeof content !== 'string') return null;

              return (
                <div key={key} className="bg-white border border-slate-200 rounded-lg p-6">
                  <h3 className="text-lg font-bold text-slate-900 mb-3">{title}</h3>
                  <div className="prose prose-sm max-w-none text-slate-700">
                    {content}
                  </div>
                </div>
              );
            })}

            {/* Comparison & Alternatives */}
            {report.comparison_alternatives && (
              <div className="bg-white border border-slate-200 rounded-lg p-6">
                <h3 className="text-lg font-bold text-slate-900 mb-3">
                  🔄 Comparison & Alternatives
                </h3>
                <div className="prose prose-sm max-w-none text-slate-700">
                  {typeof report.comparison_alternatives === 'string'
                    ? report.comparison_alternatives
                    : JSON.stringify(report.comparison_alternatives, null, 2)}
                </div>
              </div>
            )}

            {/* Final Recommendation */}
            {report.final_recommendation && (
              <div className="bg-gradient-to-br from-blue-50 to-indigo-50 border border-blue-200 rounded-lg p-6">
                <h3 className="text-lg font-bold text-blue-900 mb-3">
                  ⭐ Final Recommendation
                </h3>
                <div className="prose prose-sm max-w-none text-blue-800">
                  {typeof report.final_recommendation === 'string'
                    ? report.final_recommendation
                    : JSON.stringify(report.final_recommendation, null, 2)}
                </div>
              </div>
            )}

            {/* Sources */}
            {report.sources && report.sources.length > 0 && (
              <div className="bg-slate-50 border border-slate-200 rounded-lg p-6">
                <h3 className="text-sm font-bold text-slate-700 mb-3">
                  📚 Sources ({report.sources.length})
                </h3>
                <div className="space-y-2">
                  {report.sources.slice(0, 5).map((source, idx) => (
                    <a
                      key={idx}
                      href={source.uri}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="block text-xs text-blue-600 hover:text-blue-800 hover:underline"
                    >
                      {source.title || source.uri}
                    </a>
                  ))}
                </div>
              </div>
            )}
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
}

