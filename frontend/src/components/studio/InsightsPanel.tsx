/**
 * Insights Panel Component
 * Tabbed panel showing analysis, cost, tutorials, and products
 */

import { useState } from 'react';
import { TrendingUp, DollarSign, Youtube, ShoppingBag, ArrowUpRight, Clock, ExternalLink } from 'lucide-react';

interface InsightsPanelProps {
  analysis?: any;
  cost?: any;
  tutorials?: any[];
  products?: any[];
}

export function InsightsPanel({
  analysis,
  cost,
  tutorials = [],
  products = []
}: InsightsPanelProps) {
  const [activeTab, setActiveTab] = useState('analysis');

  const tabs = [
    { id: 'analysis', label: 'Analysis', icon: TrendingUp },
    { id: 'cost', label: 'Cost', icon: DollarSign },
    { id: 'tutorials', label: 'Tutorials', icon: Youtube },
    { id: 'shop', label: 'Shop', icon: ShoppingBag },
  ];

  return (
    <div className="bg-white rounded-xl border border-gray-200 flex flex-col overflow-hidden shadow-sm h-full">
      {/* Header */}
      <div className="p-5 border-b border-gray-100 bg-gray-50/50">
        <h3 className="text-lg font-semibold text-gray-800">Insights</h3>
      </div>

      {/* Tab Navigation */}
      <div className="px-5 pt-4">
        <div className="flex p-1 bg-gray-100 rounded-lg">
          {tabs.map((tab) => {
            const Icon = tab.icon;
            return (
              <button
                key={tab.id}
                onClick={() => setActiveTab(tab.id)}
                className={`flex-1 flex items-center justify-center gap-2 py-2 text-sm font-medium rounded-md transition-all duration-200 ${
                  activeTab === tab.id
                    ? 'bg-white text-blue-600 shadow-sm ring-1 ring-black/5'
                    : 'text-gray-500 hover:text-gray-900 hover:bg-gray-200/50'
                }`}
              >
                <Icon className="w-4 h-4" />
                <span className="hidden xl:inline">{tab.label}</span>
              </button>
            );
          })}
        </div>
      </div>

      {/* Tab Content - Removed internal overflow to allow page scroll */}
      <div className="p-5">
        
        {/* Analysis Tab */}
        {activeTab === 'analysis' && (
          <div className="space-y-4 animate-in fade-in slide-in-from-bottom-2 duration-300">
            {analysis ? (
              <div className="space-y-4">
                <div className="bg-blue-50/50 rounded-xl p-5 border border-blue-100">
                  <h4 className="text-sm font-bold text-blue-900 mb-4 flex items-center gap-2">
                    <TrendingUp className="w-4 h-4" />
                    Room Analysis
                  </h4>
                  <div className="space-y-3">
                    <div className="flex justify-between items-center py-2 border-b border-blue-100/50 last:border-0">
                      <span className="text-sm text-gray-600">Room Type</span>
                      <span className="text-sm font-semibold text-gray-900">{analysis.room_type || 'Living Room'}</span>
                    </div>
                    <div className="flex justify-between items-center py-2 border-b border-blue-100/50 last:border-0">
                      <span className="text-sm text-gray-600">Estimated Size</span>
                      <span className="text-sm font-semibold text-gray-900">{analysis.size || '300 sq ft'}</span>
                    </div>
                    <div className="flex justify-between items-center py-2 border-b border-blue-100/50 last:border-0">
                      <span className="text-sm text-gray-600">Current Style</span>
                      <span className="text-sm font-semibold text-gray-900">{analysis.style || 'Modern'}</span>
                    </div>
                  </div>
                </div>
                
                <div className="bg-amber-50/50 rounded-xl p-5 border border-amber-100">
                  <h4 className="text-sm font-bold text-amber-900 mb-2">Design Notes</h4>
                  <p className="text-sm text-gray-600 leading-relaxed">
                    Based on the analysis, this room has great potential for a modern refresh. 
                    Consider updating the lighting fixtures and using a neutral color palette to maximize the sense of space.
                  </p>
                </div>
              </div>
            ) : (
              <div className="text-center py-12 px-4">
                <div className="w-12 h-12 bg-gray-100 rounded-full flex items-center justify-center mx-auto mb-3">
                  <TrendingUp className="w-6 h-6 text-gray-400" />
                </div>
                <h4 className="text-gray-900 font-medium mb-1">No Analysis Yet</h4>
                <p className="text-sm text-gray-500">
                  Upload an image and generate a design to see detailed room analysis.
                </p>
              </div>
            )}
          </div>
        )}

        {/* Cost Tab */}
        {activeTab === 'cost' && (
          <div className="space-y-4 animate-in fade-in slide-in-from-bottom-2 duration-300">
            {cost ? (
              <>
                <div className="bg-gradient-to-br from-gray-900 to-gray-800 rounded-xl p-5 text-white shadow-lg">
                  <h4 className="text-sm font-medium text-gray-300 mb-1">Total Project Estimate</h4>
                  <div className="text-3xl font-bold mb-4">
                    ${cost.pro_total?.toLocaleString() || '0'}
                  </div>
                  
                  <div className="grid grid-cols-2 gap-4 pt-4 border-t border-gray-700">
                    <div>
                      <div className="text-xs text-gray-400 mb-1">Materials</div>
                      <div className="text-lg font-semibold">${cost.materials?.toLocaleString() || '0'}</div>
                    </div>
                    <div>
                      <div className="text-xs text-gray-400 mb-1">Labor est.</div>
                      <div className="text-lg font-semibold">${cost.labor?.toLocaleString() || '0'}</div>
                    </div>
                  </div>
                </div>

                <div className="bg-green-50 rounded-xl p-4 border border-green-100">
                  <div className="flex items-start gap-3">
                    <div className="p-2 bg-green-100 rounded-lg text-green-600">
                      <DollarSign className="w-5 h-5" />
                    </div>
                    <div>
                      <h4 className="font-semibold text-green-900">DIY Savings Potential</h4>
                      <p className="text-sm text-green-700 mt-1">
                        Save <span className="font-bold">${cost.savings?.toLocaleString() || '0'}</span> ({cost.savings_percent || '0'}%) by doing the work yourself.
                      </p>
                    </div>
                  </div>
                </div>
              </>
            ) : (
              <div className="text-center py-12 px-4">
                <div className="w-12 h-12 bg-gray-100 rounded-full flex items-center justify-center mx-auto mb-3">
                   <DollarSign className="w-6 h-6 text-gray-400" />
                </div>
                <h4 className="text-gray-900 font-medium mb-1">No Cost Data</h4>
                <p className="text-sm text-gray-500">
                  Generate a design to get AI-powered cost estimates.
                </p>
              </div>
            )}
          </div>
        )}

        {/* Tutorials Tab */}
        {activeTab === 'tutorials' && (
          <div className="space-y-3 animate-in fade-in slide-in-from-bottom-2 duration-300">
            {tutorials.length > 0 ? (
              tutorials.map((tutorial, index) => (
                <a
                  key={index}
                  href={tutorial.url}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="group block bg-white border border-gray-200 rounded-xl p-3 hover:border-blue-300 hover:shadow-md transition-all duration-200"
                >
                  <div className="flex gap-3">
                    <div className="relative w-24 h-16 flex-shrink-0">
                      {tutorial.thumbnail ? (
                        <img
                          src={tutorial.thumbnail}
                          alt={tutorial.title}
                          className="w-full h-full object-cover rounded-lg"
                        />
                      ) : (
                        <div className="w-full h-full bg-gray-100 rounded-lg flex items-center justify-center">
                          <Youtube className="w-6 h-6 text-gray-400" />
                        </div>
                      )}
                      <div className="absolute inset-0 bg-black/10 rounded-lg group-hover:bg-transparent transition-colors" />
                    </div>
                    <div className="flex-1 min-w-0">
                      <h5 className="text-sm font-semibold text-gray-900 line-clamp-2 leading-tight group-hover:text-blue-600 transition-colors">
                        {tutorial.title}
                      </h5>
                      <div className="flex items-center gap-3 mt-2 text-xs text-gray-500">
                        <span className="flex items-center gap-1">
                          <Clock className="w-3 h-3" />
                          {tutorial.duration}
                        </span>
                        <span>•</span>
                        <span className="truncate">{tutorial.channel}</span>
                      </div>
                    </div>
                  </div>
                </a>
              ))
            ) : (
              <div className="text-center py-12 px-4">
                <div className="w-12 h-12 bg-gray-100 rounded-full flex items-center justify-center mx-auto mb-3">
                  <Youtube className="w-6 h-6 text-gray-400" />
                </div>
                <h4 className="text-gray-900 font-medium mb-1">No Tutorials</h4>
                <p className="text-sm text-gray-500">
                  Tutorials relevant to your renovation will appear here.
                </p>
              </div>
            )}
          </div>
        )}

        {/* Shop Tab */}
        {activeTab === 'shop' && (
          <div className="space-y-3 animate-in fade-in slide-in-from-bottom-2 duration-300">
            {products.length > 0 ? (
              products.map((product, index) => (
                <div key={index} className="group bg-white border border-gray-200 rounded-xl p-3 hover:border-blue-300 hover:shadow-md transition-all duration-200">
                  <div className="flex gap-3">
                     <div className="relative w-20 h-20 flex-shrink-0 bg-gray-50 rounded-lg overflow-hidden">
                      {product.image ? (
                        <img
                          src={product.image}
                          alt={product.name}
                          className="w-full h-full object-cover mix-blend-multiply"
                        />
                      ) : (
                        <div className="w-full h-full flex items-center justify-center">
                          <ShoppingBag className="w-6 h-6 text-gray-300" />
                        </div>
                      )}
                    </div>
                    
                    <div className="flex-1 flex flex-col justify-between min-w-0">
                      <div>
                        <h5 className="text-sm font-semibold text-gray-900 line-clamp-2 leading-tight">
                          {product.name}
                        </h5>
                        <p className="text-xs text-gray-500 mt-1">{product.store}</p>
                      </div>
                      
                      <div className="flex items-center justify-between mt-2">
                        <span className="text-base font-bold text-gray-900">
                          ${product.price}
                        </span>
                        <a
                          href={product.url}
                          target="_blank"
                          rel="noopener noreferrer"
                          className="flex items-center gap-1 text-xs font-medium text-blue-600 hover:text-blue-700 bg-blue-50 px-2 py-1 rounded-md transition-colors"
                        >
                          Buy Now
                          <ExternalLink className="w-3 h-3" />
                        </a>
                      </div>
                    </div>
                  </div>
                </div>
              ))
            ) : (
              <div className="text-center py-12 px-4">
                <div className="w-12 h-12 bg-gray-100 rounded-full flex items-center justify-center mx-auto mb-3">
                  <ShoppingBag className="w-6 h-6 text-gray-400" />
                </div>
                <h4 className="text-gray-900 font-medium mb-1">No Products</h4>
                <p className="text-sm text-gray-500">
                  Product recommendations will be listed here.
                </p>
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  );
}
