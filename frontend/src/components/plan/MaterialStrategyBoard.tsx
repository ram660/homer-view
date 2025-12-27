import React from 'react';
import {
  Recycle,
  Trash2,
  ShoppingCart,
  Leaf,
  DollarSign,
  TrendingDown,
  AlertCircle,
  CheckCircle2,
  Package
} from 'lucide-react';

/**
 * Material Strategy Board Component
 * 
 * Displays REUSE/REMOVE/BUY strategy from Material Intelligence Engine.
 * Shows sustainability score, cost savings, and environmental impact.
 * 
 * Phase 4 - Smart Planner
 */

interface MaterialItem {
  name: string;
  quantity: number;
  unit: string;
  currentCondition?: 'excellent' | 'good' | 'fair' | 'poor';
  estimatedValue?: number;
  location?: string;
  notes?: string;
}

interface BuyItem {
  name: string;
  quantity: number;
  unit: string;
  estimatedCost: number;
  sustainableAlternative?: string;
  ecoScore?: number; // 0-100
  priority: 'high' | 'medium' | 'low';
}

interface MaterialPlan {
  reuse: MaterialItem[];
  remove: MaterialItem[];
  buy: BuyItem[];
  sustainabilityScore: number; // 0-100
  totalSavings: number;
  environmentalImpact: {
    co2Saved: number; // kg
    wasteReduced: number; // kg
    treesEquivalent: number;
  };
  recommendations: string[];
}

interface MaterialStrategyBoardProps {
  plan: MaterialPlan;
  currency?: string;
}

const MaterialStrategyBoard: React.FC<MaterialStrategyBoardProps> = ({
  plan,
  currency = 'CAD'
}) => {
  // Sustainability score color and grade
  const getSustainabilityGrade = (score: number): string => {
    if (score >= 90) return 'A+';
    if (score >= 80) return 'A';
    if (score >= 70) return 'B';
    if (score >= 60) return 'C';
    if (score >= 50) return 'D';
    return 'F';
  };

  const getSustainabilityColor = (score: number): string => {
    if (score >= 80) return 'text-green-600';
    if (score >= 60) return 'text-yellow-600';
    if (score >= 40) return 'text-orange-600';
    return 'text-red-600';
  };

  const getConditionColor = (condition: string): string => {
    switch (condition) {
      case 'excellent': return 'bg-green-100 text-green-800';
      case 'good': return 'bg-blue-100 text-blue-800';
      case 'fair': return 'bg-yellow-100 text-yellow-800';
      case 'poor': return 'bg-red-100 text-red-800';
      default: return 'bg-gray-100 text-gray-800';
    }
  };

  const getPriorityColor = (priority: string): string => {
    switch (priority) {
      case 'high': return 'bg-red-100 text-red-800';
      case 'medium': return 'bg-yellow-100 text-yellow-800';
      case 'low': return 'bg-green-100 text-green-800';
      default: return 'bg-gray-100 text-gray-800';
    }
  };

  const getEcoScoreColor = (score: number): string => {
    if (score >= 80) return 'text-green-600';
    if (score >= 60) return 'text-yellow-600';
    return 'text-orange-600';
  };

  return (
    <div className="space-y-6">
      {/* Header with Sustainability Score */}
      <div className="bg-gradient-to-r from-green-50 to-blue-50 rounded-lg p-6 border border-green-200">
        <div className="flex items-center justify-between">
          <div>
            <h2 className="text-2xl font-bold text-gray-900 mb-2">
              Material Strategy
            </h2>
            <p className="text-gray-600">
              Smart recommendations to maximize reuse and minimize waste
            </p>
          </div>

          {/* Sustainability Score Meter */}
          <div className="text-center">
            <div className="relative w-32 h-32">
              {/* Circular progress */}
              <svg className="w-32 h-32 transform -rotate-90">
                <circle
                  cx="64"
                  cy="64"
                  r="56"
                  stroke="#e5e7eb"
                  strokeWidth="8"
                  fill="none"
                />
                <circle
                  cx="64"
                  cy="64"
                  r="56"
                  stroke={plan.sustainabilityScore >= 80 ? '#10b981' : plan.sustainabilityScore >= 60 ? '#f59e0b' : '#ef4444'}
                  strokeWidth="8"
                  fill="none"
                  strokeDasharray={`${2 * Math.PI * 56}`}
                  strokeDashoffset={`${2 * Math.PI * 56 * (1 - plan.sustainabilityScore / 100)}`}
                  strokeLinecap="round"
                />
              </svg>
              <div className="absolute inset-0 flex flex-col items-center justify-center">
                <span className={`text-3xl font-bold ${getSustainabilityColor(plan.sustainabilityScore)}`}>
                  {getSustainabilityGrade(plan.sustainabilityScore)}
                </span>
                <span className="text-sm text-gray-600">{plan.sustainabilityScore}%</span>
              </div>
            </div>
            <p className="text-sm font-medium text-gray-700 mt-2">
              Eco Score
            </p>
          </div>
        </div>

        {/* Environmental Impact Stats */}
        <div className="grid grid-cols-3 gap-4 mt-6">
          <div className="bg-white rounded-lg p-4 text-center">
            <Leaf className="w-6 h-6 text-green-600 mx-auto mb-2" />
            <p className="text-2xl font-bold text-gray-900">
              {plan.environmentalImpact.co2Saved.toFixed(1)} kg
            </p>
            <p className="text-sm text-gray-600">CO₂ Saved</p>
          </div>
          <div className="bg-white rounded-lg p-4 text-center">
            <Trash2 className="w-6 h-6 text-blue-600 mx-auto mb-2" />
            <p className="text-2xl font-bold text-gray-900">
              {plan.environmentalImpact.wasteReduced.toFixed(1)} kg
            </p>
            <p className="text-sm text-gray-600">Waste Reduced</p>
          </div>
          <div className="bg-white rounded-lg p-4 text-center">
            <DollarSign className="w-6 h-6 text-green-600 mx-auto mb-2" />
            <p className="text-2xl font-bold text-gray-900">
              ${plan.totalSavings.toLocaleString()}
            </p>
            <p className="text-sm text-gray-600">Cost Savings</p>
          </div>
        </div>
      </div>

      {/* Three-Column Strategy Board */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">

        {/* REUSE Column */}
        <div className="bg-green-50 rounded-lg border border-green-200">
          <div className="bg-green-600 text-white p-4 rounded-t-lg">
            <div className="flex items-center justify-between">
              <div className="flex items-center space-x-2">
                <Recycle className="w-6 h-6" />
                <h3 className="text-lg font-bold">REUSE</h3>
              </div>
              <span className="bg-green-700 px-3 py-1 rounded-full text-sm font-medium">
                {plan.reuse.length} items
              </span>
            </div>
            <p className="text-green-100 text-sm mt-1">
              Save money & environment
            </p>
          </div>

          <div className="p-4 space-y-3 max-h-96 overflow-y-auto">
            {plan.reuse.length === 0 ? (
              <p className="text-gray-500 text-center py-8">
                No reusable materials identified
              </p>
            ) : (
              plan.reuse.map((item, idx) => (
                <div key={idx} className="bg-white rounded-lg p-3 border border-green-200 hover:shadow-md transition-shadow">
                  <div className="flex items-start justify-between">
                    <div className="flex-1">
                      <p className="font-semibold text-gray-900">{item.name}</p>
                      <p className="text-sm text-gray-600 mt-1">
                        {item.quantity} {item.unit}
                      </p>
                      {item.location && (
                        <p className="text-xs text-gray-500 mt-1">
                          📍 {item.location}
                        </p>
                      )}
                    </div>
                    {item.currentCondition && (
                      <span className={`px-2 py-1 rounded text-xs font-medium ${getConditionColor(item.currentCondition)}`}>
                        {item.currentCondition}
                      </span>
                    )}
                  </div>

                  {item.estimatedValue && (
                    <div className="flex items-center space-x-1 mt-2 text-green-700">
                      <TrendingDown className="w-4 h-4" />
                      <span className="text-sm font-medium">
                        Saves ${item.estimatedValue.toLocaleString()} {currency}
                      </span>
                    </div>
                  )}

                  {item.notes && (
                    <p className="text-xs text-gray-600 mt-2 italic">
                      💡 {item.notes}
                    </p>
                  )}
                </div>
              ))
            )}
          </div>
        </div>

        {/* REMOVE Column */}
        <div className="bg-red-50 rounded-lg border border-red-200">
          <div className="bg-red-600 text-white p-4 rounded-t-lg">
            <div className="flex items-center justify-between">
              <div className="flex items-center space-x-2">
                <Trash2 className="w-6 h-6" />
                <h3 className="text-lg font-bold">REMOVE</h3>
              </div>
              <span className="bg-red-700 px-3 py-1 rounded-full text-sm font-medium">
                {plan.remove.length} items
              </span>
            </div>
            <p className="text-red-100 text-sm mt-1">
              Dispose responsibly
            </p>
          </div>

          <div className="p-4 space-y-3 max-h-96 overflow-y-auto">
            {plan.remove.length === 0 ? (
              <p className="text-gray-500 text-center py-8">
                No materials to remove
              </p>
            ) : (
              plan.remove.map((item, idx) => (
                <div key={idx} className="bg-white rounded-lg p-3 border border-red-200 hover:shadow-md transition-shadow">
                  <div className="flex items-start justify-between">
                    <div className="flex-1">
                      <p className="font-semibold text-gray-900">{item.name}</p>
                      <p className="text-sm text-gray-600 mt-1">
                        {item.quantity} {item.unit}
                      </p>
                      {item.location && (
                        <p className="text-xs text-gray-500 mt-1">
                          📍 {item.location}
                        </p>
                      )}
                    </div>
                    {item.currentCondition && (
                      <span className={`px-2 py-1 rounded text-xs font-medium ${getConditionColor(item.currentCondition)}`}>
                        {item.currentCondition}
                      </span>
                    )}
                  </div>

                  {item.notes && (
                    <div className="flex items-start space-x-1 mt-2">
                      <AlertCircle className="w-4 h-4 text-red-600 flex-shrink-0 mt-0.5" />
                      <p className="text-xs text-gray-700">
                        {item.notes}
                      </p>
                    </div>
                  )}
                </div>
              ))
            )}
          </div>
        </div>

        {/* BUY Column */}
        <div className="bg-blue-50 rounded-lg border border-blue-200">
          <div className="bg-blue-600 text-white p-4 rounded-t-lg">
            <div className="flex items-center justify-between">
              <div className="flex items-center space-x-2">
                <ShoppingCart className="w-6 h-6" />
                <h3 className="text-lg font-bold">BUY</h3>
              </div>
              <span className="bg-blue-700 px-3 py-1 rounded-full text-sm font-medium">
                {plan.buy.length} items
              </span>
            </div>
            <p className="text-blue-100 text-sm mt-1">
              New materials needed
            </p>
          </div>

          <div className="p-4 space-y-3 max-h-96 overflow-y-auto">
            {plan.buy.length === 0 ? (
              <p className="text-gray-500 text-center py-8">
                No new materials needed
              </p>
            ) : (
              plan.buy.map((item, idx) => (
                <div key={idx} className="bg-white rounded-lg p-3 border border-blue-200 hover:shadow-md transition-shadow">
                  <div className="flex items-start justify-between mb-2">
                    <div className="flex-1">
                      <p className="font-semibold text-gray-900">{item.name}</p>
                      <p className="text-sm text-gray-600 mt-1">
                        {item.quantity} {item.unit}
                      </p>
                    </div>
                    <span className={`px-2 py-1 rounded text-xs font-medium ${getPriorityColor(item.priority)}`}>
                      {item.priority}
                    </span>
                  </div>

                  <div className="flex items-center justify-between mb-2">
                    <span className="text-lg font-bold text-gray-900">
                      ${item.estimatedCost.toLocaleString()} {currency}
                    </span>
                    {item.ecoScore !== undefined && (
                      <div className="flex items-center space-x-1">
                        <Leaf className={`w-4 h-4 ${getEcoScoreColor(item.ecoScore)}`} />
                        <span className={`text-sm font-medium ${getEcoScoreColor(item.ecoScore)}`}>
                          {item.ecoScore}%
                        </span>
                      </div>
                    )}
                  </div>

                  {item.sustainableAlternative && (
                    <div className="bg-green-50 rounded p-2 mt-2">
                      <div className="flex items-start space-x-1">
                        <CheckCircle2 className="w-4 h-4 text-green-600 flex-shrink-0 mt-0.5" />
                        <div className="flex-1">
                          <p className="text-xs font-medium text-green-800">
                            Eco Alternative
                          </p>
                          <p className="text-xs text-green-700 mt-0.5">
                            {item.sustainableAlternative}
                          </p>
                        </div>
                      </div>
                    </div>
                  )}
                </div>
              ))
            )}
          </div>
        </div>
      </div>

      {/* Recommendations */}
      {plan.recommendations.length > 0 && (
        <div className="bg-blue-50 rounded-lg p-6 border border-blue-200">
          <div className="flex items-start space-x-3">
            <Package className="w-6 h-6 text-blue-600 flex-shrink-0 mt-1" />
            <div className="flex-1">
              <h3 className="text-lg font-bold text-gray-900 mb-3">
                Smart Recommendations
              </h3>
              <ul className="space-y-2">
                {plan.recommendations.map((rec, idx) => (
                  <li key={idx} className="flex items-start space-x-2">
                    <span className="text-blue-600 font-bold">•</span>
                    <span className="text-gray-700">{rec}</span>
                  </li>
                ))}
              </ul>
            </div>
          </div>
        </div>
      )}

      {/* Summary Footer */}
      <div className="bg-gray-50 rounded-lg p-4 border border-gray-200">
        <div className="flex items-center justify-between text-sm">
          <div className="flex items-center space-x-4">
            <span className="text-gray-600">
              <span className="font-semibold text-green-700">{plan.reuse.length}</span> reuse
            </span>
            <span className="text-gray-400">•</span>
            <span className="text-gray-600">
              <span className="font-semibold text-red-700">{plan.remove.length}</span> remove
            </span>
            <span className="text-gray-400">•</span>
            <span className="text-gray-600">
              <span className="font-semibold text-blue-700">{plan.buy.length}</span> buy
            </span>
          </div>
          <div className="text-gray-600">
            Equivalent to <span className="font-semibold text-green-700">
              {plan.environmentalImpact.treesEquivalent}
            </span> trees planted 🌳
          </div>
        </div>
      </div>
    </div>
  );
};

export default MaterialStrategyBoard;
