import React, { useState } from 'react';
import {
  DollarSign,
  TrendingUp,
  TrendingDown,
  AlertTriangle,
  CheckCircle2,
  Info,
  ChevronDown,
  ChevronUp,
  Calculator,
  Target,
  AlertCircle,
  ThumbsUp,
  Percent
} from 'lucide-react';

/**
 * Cost Prediction Table Component
 * 
 * Displays intelligent cost prediction with multi-factor adjustments,
 * confidence intervals, and budget status tracking.
 * 
 * Phase 4 - Smart Planner
 */

type BudgetStatus = 'UNDER_BUDGET' | 'ON_TRACK' | 'OVER_BUDGET' | 'SIGNIFICANTLY_OVER';

interface CostFactor {
  name: string;
  category: 'material' | 'labor' | 'location' | 'complexity' | 'timeline' | 'seasonal';
  impact: number; // Percentage adjustment (e.g., +15, -10)
  description: string;
  confidence: number; // 0-100
}

interface CostBreakdown {
  category: string;
  baseEstimate: number;
  adjustedEstimate: number;
  lowEstimate: number;
  highEstimate: number;
  factors: CostFactor[];
}

interface CostPrediction {
  baseCost: number;
  adjustedCost: number;
  confidenceIntervalLow: number;
  confidenceIntervalHigh: number;
  confidenceLevel: number; // 0-100
  breakdown: CostBreakdown[];
  budgetStatus: BudgetStatus;
  userBudget?: number;
  budgetGap?: number;
  warnings: string[];
  recommendations: string[];
  predictionFactors: CostFactor[];
}

interface CostPredictionTableProps {
  prediction: CostPrediction;
  currency?: string;
}

const CostPredictionTable: React.FC<CostPredictionTableProps> = ({
  prediction,
  currency = 'CAD'
}) => {
  const [expandedCategories, setExpandedCategories] = useState<number[]>([]);
  const [showAllFactors, setShowAllFactors] = useState(false);

  const toggleCategory = (index: number) => {
    setExpandedCategories(prev =>
      prev.includes(index)
        ? prev.filter(i => i !== index)
        : [...prev, index]
    );
  };

  const getBudgetStatusColor = (status: BudgetStatus): string => {
    switch (status) {
      case 'UNDER_BUDGET': return 'bg-green-100 border-green-300 text-green-800';
      case 'ON_TRACK': return 'bg-blue-100 border-blue-300 text-blue-800';
      case 'OVER_BUDGET': return 'bg-yellow-100 border-yellow-300 text-yellow-800';
      case 'SIGNIFICANTLY_OVER': return 'bg-red-100 border-red-300 text-red-800';
      default: return 'bg-gray-100 border-gray-300 text-gray-800';
    }
  };

  const getBudgetStatusIcon = (status: BudgetStatus) => {
    switch (status) {
      case 'UNDER_BUDGET': return <CheckCircle2 className="w-6 h-6" />;
      case 'ON_TRACK': return <ThumbsUp className="w-6 h-6" />;
      case 'OVER_BUDGET': return <AlertTriangle className="w-6 h-6" />;
      case 'SIGNIFICANTLY_OVER': return <AlertCircle className="w-6 h-6" />;
      default: return <Info className="w-6 h-6" />;
    }
  };

  const getBudgetStatusText = (status: BudgetStatus): string => {
    switch (status) {
      case 'UNDER_BUDGET': return 'Under Budget';
      case 'ON_TRACK': return 'On Track';
      case 'OVER_BUDGET': return 'Over Budget';
      case 'SIGNIFICANTLY_OVER': return 'Significantly Over';
      default: return 'Unknown';
    }
  };

  const getFactorCategoryColor = (category: string): string => {
    switch (category) {
      case 'material': return 'bg-blue-100 text-blue-800';
      case 'labor': return 'bg-purple-100 text-purple-800';
      case 'location': return 'bg-green-100 text-green-800';
      case 'complexity': return 'bg-orange-100 text-orange-800';
      case 'timeline': return 'bg-yellow-100 text-yellow-800';
      case 'seasonal': return 'bg-pink-100 text-pink-800';
      default: return 'bg-gray-100 text-gray-800';
    }
  };

  const getConfidenceColor = (confidence: number): string => {
    if (confidence >= 80) return 'text-green-600';
    if (confidence >= 60) return 'text-yellow-600';
    return 'text-orange-600';
  };

  const formatCurrency = (amount: number): string => {
    return `$${amount.toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`;
  };

  const totalLowEstimate = prediction.breakdown.reduce((sum, b) => sum + b.lowEstimate, 0);
  const totalHighEstimate = prediction.breakdown.reduce((sum, b) => sum + b.highEstimate, 0);

  return (
    <div className="space-y-6">
      {/* Header with Budget Status */}
      <div className={`rounded-lg p-6 border-2 ${getBudgetStatusColor(prediction.budgetStatus)}`}>
        <div className="flex items-center justify-between">
          <div className="flex items-center space-x-3">
            {getBudgetStatusIcon(prediction.budgetStatus)}
            <div>
              <h2 className="text-2xl font-bold">
                Cost Prediction
              </h2>
              <p className="text-sm mt-1">
                Status: <span className="font-bold">{getBudgetStatusText(prediction.budgetStatus)}</span>
              </p>
            </div>
          </div>

          {/* Confidence Level */}
          <div className="text-center">
            <div className="relative w-24 h-24">
              <svg className="w-24 h-24 transform -rotate-90">
                <circle
                  cx="48"
                  cy="48"
                  r="40"
                  stroke="#e5e7eb"
                  strokeWidth="6"
                  fill="none"
                />
                <circle
                  cx="48"
                  cy="48"
                  r="40"
                  stroke={prediction.confidenceLevel >= 80 ? '#10b981' : prediction.confidenceLevel >= 60 ? '#f59e0b' : '#ef4444'}
                  strokeWidth="6"
                  fill="none"
                  strokeDasharray={`${2 * Math.PI * 40}`}
                  strokeDashoffset={`${2 * Math.PI * 40 * (1 - prediction.confidenceLevel / 100)}`}
                  strokeLinecap="round"
                />
              </svg>
              <div className="absolute inset-0 flex flex-col items-center justify-center">
                <span className={`text-2xl font-bold ${getConfidenceColor(prediction.confidenceLevel)}`}>
                  {prediction.confidenceLevel}%
                </span>
              </div>
            </div>
            <p className="text-xs font-medium mt-1">Confidence</p>
          </div>
        </div>

        {/* Cost Summary */}
        <div className="grid grid-cols-3 gap-4 mt-6">
          <div className="bg-white bg-opacity-50 rounded-lg p-4 text-center">
            <Calculator className="w-5 h-5 mx-auto mb-2 opacity-75" />
            <p className="text-sm font-medium mb-1">Base Cost</p>
            <p className="text-xl font-bold">
              {formatCurrency(prediction.baseCost)} {currency}
            </p>
          </div>
          <div className="bg-white bg-opacity-50 rounded-lg p-4 text-center">
            <Target className="w-5 h-5 mx-auto mb-2 opacity-75" />
            <p className="text-sm font-medium mb-1">Adjusted Estimate</p>
            <p className="text-xl font-bold">
              {formatCurrency(prediction.adjustedCost)} {currency}
            </p>
          </div>
          {prediction.userBudget && (
            <div className="bg-white bg-opacity-50 rounded-lg p-4 text-center">
              <DollarSign className="w-5 h-5 mx-auto mb-2 opacity-75" />
              <p className="text-sm font-medium mb-1">Your Budget</p>
              <p className="text-xl font-bold">
                {formatCurrency(prediction.userBudget)} {currency}
              </p>
            </div>
          )}
        </div>

        {/* Budget Gap */}
        {prediction.budgetGap !== undefined && prediction.budgetGap !== 0 && (
          <div className="mt-4 p-4 bg-white bg-opacity-50 rounded-lg border border-current">
            <div className="flex items-center justify-between">
              <span className="font-medium">
                {prediction.budgetGap > 0 ? 'Over Budget' : 'Under Budget'}
              </span>
              <span className="text-xl font-bold flex items-center space-x-1">
                {prediction.budgetGap > 0 ? (
                  <TrendingUp className="w-5 h-5" />
                ) : (
                  <TrendingDown className="w-5 h-5" />
                )}
                <span>{formatCurrency(Math.abs(prediction.budgetGap))} {currency}</span>
              </span>
            </div>
          </div>
        )}
      </div>

      {/* Confidence Interval */}
      <div className="bg-gradient-to-r from-blue-50 to-indigo-50 rounded-lg p-6 border border-blue-200">
        <h3 className="text-lg font-bold text-gray-900 mb-4">
          Cost Range (95% Confidence Interval)
        </h3>

        <div className="space-y-4">
          <div className="flex items-center justify-between text-sm text-gray-700">
            <span>Low Estimate</span>
            <span className="font-bold text-lg">{formatCurrency(prediction.confidenceIntervalLow)} {currency}</span>
          </div>

          <div className="relative">
            <div className="h-3 bg-gray-200 rounded-full overflow-hidden">
              <div
                className="absolute h-full bg-gradient-to-r from-green-400 via-yellow-400 to-red-400 rounded-full"
                style={{
                  left: '0%',
                  width: '100%'
                }}
              />
            </div>
            <div
              className="absolute top-0 h-3 w-1 bg-blue-700"
              style={{
                left: `${((prediction.adjustedCost - prediction.confidenceIntervalLow) / (prediction.confidenceIntervalHigh - prediction.confidenceIntervalLow)) * 100}%`
              }}
            >
              <div className="absolute -top-6 left-1/2 transform -translate-x-1/2 whitespace-nowrap">
                <div className="bg-blue-700 text-white text-xs px-2 py-1 rounded font-bold">
                  {formatCurrency(prediction.adjustedCost)}
                </div>
              </div>
            </div>
          </div>

          <div className="flex items-center justify-between text-sm text-gray-700">
            <span>High Estimate</span>
            <span className="font-bold text-lg">{formatCurrency(prediction.confidenceIntervalHigh)} {currency}</span>
          </div>
        </div>

        <p className="text-sm text-gray-600 mt-4 text-center">
          Actual cost will fall within this range with <span className="font-bold">{prediction.confidenceLevel}% confidence</span>
        </p>
      </div>

      {/* Cost Breakdown Table */}
      <div className="bg-white rounded-lg border border-gray-200 overflow-hidden">
        <div className="p-4 bg-gray-50 border-b border-gray-200">
          <h3 className="text-lg font-bold text-gray-900">
            Detailed Cost Breakdown
          </h3>
          <p className="text-sm text-gray-600 mt-1">
            Click categories to see adjustment factors
          </p>
        </div>

        <div className="overflow-x-auto">
          <table className="w-full">
            <thead className="bg-gray-50 border-b border-gray-200">
              <tr>
                <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Category
                </th>
                <th className="px-4 py-3 text-right text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Base
                </th>
                <th className="px-4 py-3 text-right text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Adjusted
                </th>
                <th className="px-4 py-3 text-right text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Range
                </th>
                <th className="px-4 py-3 text-center text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Change
                </th>
                <th className="px-4 py-3"></th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-200">
              {prediction.breakdown.map((item, idx) => {
                const changePercent = ((item.adjustedEstimate - item.baseEstimate) / item.baseEstimate) * 100;
                const isExpanded = expandedCategories.includes(idx);

                return (
                  <React.Fragment key={idx}>
                    <tr className="hover:bg-gray-50 transition-colors">
                      <td className="px-4 py-3 font-medium text-gray-900">
                        {item.category}
                      </td>
                      <td className="px-4 py-3 text-right text-gray-600">
                        {formatCurrency(item.baseEstimate)}
                      </td>
                      <td className="px-4 py-3 text-right font-semibold text-gray-900">
                        {formatCurrency(item.adjustedEstimate)}
                      </td>
                      <td className="px-4 py-3 text-right text-sm text-gray-600">
                        {formatCurrency(item.lowEstimate)} - {formatCurrency(item.highEstimate)}
                      </td>
                      <td className="px-4 py-3 text-center">
                        <span className={`inline-flex items-center space-x-1 px-2 py-1 rounded text-xs font-medium ${changePercent > 0 ? 'bg-red-100 text-red-800' : changePercent < 0 ? 'bg-green-100 text-green-800' : 'bg-gray-100 text-gray-800'
                          }`}>
                          {changePercent > 0 ? (
                            <TrendingUp className="w-3 h-3" />
                          ) : changePercent < 0 ? (
                            <TrendingDown className="w-3 h-3" />
                          ) : (
                            <Percent className="w-3 h-3" />
                          )}
                          <span>{Math.abs(changePercent).toFixed(1)}%</span>
                        </span>
                      </td>
                      <td className="px-4 py-3 text-right">
                        {item.factors.length > 0 && (
                          <button
                            onClick={() => toggleCategory(idx)}
                            className="p-1 hover:bg-gray-200 rounded"
                          >
                            {isExpanded ? (
                              <ChevronUp className="w-4 h-4 text-gray-600" />
                            ) : (
                              <ChevronDown className="w-4 h-4 text-gray-600" />
                            )}
                          </button>
                        )}
                      </td>
                    </tr>

                    {isExpanded && item.factors.length > 0 && (
                      <tr>
                        <td colSpan={6} className="px-4 py-4 bg-blue-50">
                          <div className="space-y-2">
                            <p className="text-sm font-medium text-gray-900 mb-3">
                              Cost Adjustment Factors:
                            </p>
                            {item.factors.map((factor, fidx) => (
                              <div key={fidx} className="flex items-start justify-between bg-white rounded p-3 border border-blue-200">
                                <div className="flex-1">
                                  <div className="flex items-center space-x-2 mb-1">
                                    <span className="font-medium text-gray-900">{factor.name}</span>
                                    <span className={`px-2 py-0.5 rounded text-xs font-medium ${getFactorCategoryColor(factor.category)}`}>
                                      {factor.category}
                                    </span>
                                  </div>
                                  <p className="text-sm text-gray-600">{factor.description}</p>
                                </div>
                                <div className="text-right ml-4">
                                  <div className={`text-lg font-bold ${factor.impact > 0 ? 'text-red-600' : 'text-green-600'}`}>
                                    {factor.impact > 0 ? '+' : ''}{factor.impact}%
                                  </div>
                                  <p className={`text-xs ${getConfidenceColor(factor.confidence)}`}>
                                    {factor.confidence}% confidence
                                  </p>
                                </div>
                              </div>
                            ))}
                          </div>
                        </td>
                      </tr>
                    )}
                  </React.Fragment>
                );
              })}
            </tbody>
            <tfoot className="bg-gray-50 border-t-2 border-gray-300">
              <tr>
                <td className="px-4 py-3 font-bold text-gray-900">
                  TOTAL
                </td>
                <td className="px-4 py-3 text-right font-bold text-gray-900">
                  {formatCurrency(prediction.baseCost)}
                </td>
                <td className="px-4 py-3 text-right font-bold text-blue-700 text-lg">
                  {formatCurrency(prediction.adjustedCost)}
                </td>
                <td className="px-4 py-3 text-right text-sm text-gray-600">
                  {formatCurrency(totalLowEstimate)} - {formatCurrency(totalHighEstimate)}
                </td>
                <td className="px-4 py-3 text-center">
                  <span className={`inline-flex items-center space-x-1 px-2 py-1 rounded text-xs font-medium ${prediction.adjustedCost > prediction.baseCost ? 'bg-red-100 text-red-800' : 'bg-green-100 text-green-800'
                    }`}>
                    {prediction.adjustedCost > prediction.baseCost ? (
                      <TrendingUp className="w-3 h-3" />
                    ) : (
                      <TrendingDown className="w-3 h-3" />
                    )}
                    <span>
                      {(((prediction.adjustedCost - prediction.baseCost) / prediction.baseCost) * 100).toFixed(1)}%
                    </span>
                  </span>
                </td>
                <td></td>
              </tr>
            </tfoot>
          </table>
        </div>
      </div>

      {/* All Prediction Factors */}
      {prediction.predictionFactors.length > 0 && (
        <div className="bg-white rounded-lg border border-gray-200 p-6">
          <div className="flex items-center justify-between mb-4">
            <h3 className="text-lg font-bold text-gray-900">
              All Prediction Factors ({prediction.predictionFactors.length})
            </h3>
            {prediction.predictionFactors.length > 5 && (
              <button
                onClick={() => setShowAllFactors(!showAllFactors)}
                className="text-sm text-blue-600 hover:text-blue-800 font-medium"
              >
                {showAllFactors ? 'Show Less' : 'Show All'}
              </button>
            )}
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
            {(showAllFactors ? prediction.predictionFactors : prediction.predictionFactors.slice(0, 6)).map((factor, idx) => (
              <div key={idx} className="bg-gray-50 rounded-lg p-3 border border-gray-200">
                <div className="flex items-start justify-between">
                  <div className="flex-1">
                    <div className="flex items-center space-x-2 mb-1">
                      <span className="font-medium text-gray-900 text-sm">{factor.name}</span>
                      <span className={`px-2 py-0.5 rounded text-xs font-medium ${getFactorCategoryColor(factor.category)}`}>
                        {factor.category}
                      </span>
                    </div>
                    <p className="text-xs text-gray-600">{factor.description}</p>
                  </div>
                  <div className="text-right ml-3">
                    <div className={`text-base font-bold ${factor.impact > 0 ? 'text-red-600' : factor.impact < 0 ? 'text-green-600' : 'text-gray-600'}`}>
                      {factor.impact > 0 ? '+' : ''}{factor.impact}%
                    </div>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Warnings */}
      {prediction.warnings.length > 0 && (
        <div className="bg-yellow-50 rounded-lg border border-yellow-200 p-6">
          <div className="flex items-start space-x-3">
            <AlertTriangle className="w-6 h-6 text-yellow-600 flex-shrink-0 mt-1" />
            <div className="flex-1">
              <h3 className="text-lg font-bold text-gray-900 mb-3">
                Cost Warnings
              </h3>
              <ul className="space-y-2">
                {prediction.warnings.map((warning, idx) => (
                  <li key={idx} className="flex items-start space-x-2">
                    <span className="text-yellow-600 font-bold">⚠</span>
                    <span className="text-gray-700">{warning}</span>
                  </li>
                ))}
              </ul>
            </div>
          </div>
        </div>
      )}

      {/* Recommendations */}
      {prediction.recommendations.length > 0 && (
        <div className="bg-green-50 rounded-lg border border-green-200 p-6">
          <div className="flex items-start space-x-3">
            <CheckCircle2 className="w-6 h-6 text-green-600 flex-shrink-0 mt-1" />
            <div className="flex-1">
              <h3 className="text-lg font-bold text-gray-900 mb-3">
                Budget Recommendations
              </h3>
              <ul className="space-y-2">
                {prediction.recommendations.map((rec, idx) => (
                  <li key={idx} className="flex items-start space-x-2">
                    <span className="text-green-600 font-bold">💡</span>
                    <span className="text-gray-700">{rec}</span>
                  </li>
                ))}
              </ul>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default CostPredictionTable;
