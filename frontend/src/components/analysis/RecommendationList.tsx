import React from 'react';
import { CheckCircle2, AlertTriangle, Clock, DollarSign, Lightbulb } from 'lucide-react';
import type { AnalysisResult, CostEstimate } from '../../types';

interface RecommendationListProps {
  analysis: AnalysisResult;
  costEstimate?: CostEstimate;
}

export const RecommendationList: React.FC<RecommendationListProps> = ({
  analysis,
  costEstimate,
}) => {
  return (
    <div className="space-y-4">
      {/* Safety Concerns */}
      {analysis.safety_concerns.length > 0 && (
        <div className="bg-danger-50 border border-danger-200 rounded-lg p-4">
          <div className="flex items-start gap-3">
            <AlertTriangle className="w-5 h-5 text-danger-600 flex-shrink-0 mt-0.5" />
            <div>
              <h3 className="font-semibold text-danger-900">Safety Concerns</h3>
              <ul className="mt-2 space-y-1">
                {analysis.safety_concerns.map((concern, idx) => (
                  <li key={idx} className="text-sm text-danger-800">
                    • {concern}
                  </li>
                ))}
              </ul>
            </div>
          </div>
        </div>
      )}

      {/* Immediate Risks */}
      {analysis.immediate_risks.length > 0 && (
        <div className="bg-warning-50 border border-warning-200 rounded-lg p-4">
          <div className="flex items-start gap-3">
            <AlertTriangle className="w-5 h-5 text-warning-600 flex-shrink-0 mt-0.5" />
            <div>
              <h3 className="font-semibold text-warning-900">Immediate Risks</h3>
              <ul className="mt-2 space-y-1">
                {analysis.immediate_risks.map((risk, idx) => (
                  <li key={idx} className="text-sm text-warning-800">
                    • {risk}
                  </li>
                ))}
              </ul>
            </div>
          </div>
        </div>
      )}

      {/* Likely Cause */}
      <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
        <div className="flex items-start gap-3">
          <Lightbulb className="w-5 h-5 text-blue-600 flex-shrink-0 mt-0.5" />
          <div>
            <h3 className="font-semibold text-blue-900">Likely Cause</h3>
            <p className="mt-1 text-sm text-blue-800">{analysis.likely_cause}</p>
          </div>
        </div>
      </div>

      {/* Recommended Actions */}
      <div className="bg-white rounded-lg p-4 shadow-soft border border-gray-200">
        <div className="flex items-center gap-2 mb-3">
          <CheckCircle2 className="w-5 h-5 text-primary-500" />
          <h3 className="font-semibold text-gray-900">Recommended Actions</h3>
        </div>
        <ol className="space-y-2">
          {analysis.recommended_actions.map((action, idx) => (
            <li key={idx} className="flex gap-3">
              <span className="flex-shrink-0 w-6 h-6 bg-primary-100 text-primary-700 rounded-full flex items-center justify-center text-sm font-medium">
                {idx + 1}
              </span>
              <span className="text-sm text-gray-700 pt-0.5">{action}</span>
            </li>
          ))}
        </ol>
      </div>

      {/* Cost Estimate */}
      {costEstimate && (
        <div className="bg-white rounded-lg p-4 shadow-soft border border-gray-200">
          <div className="flex items-center gap-2 mb-3">
            <DollarSign className="w-5 h-5 text-green-600" />
            <h3 className="font-semibold text-gray-900">Cost Estimate</h3>
          </div>
          <div className="space-y-3">
            {/* Main estimate */}
            <div className="bg-primary-50 rounded-lg p-3 text-center">
              <div className="text-sm text-gray-600 mb-1">Most Likely Cost</div>
              <div className="text-3xl font-bold text-primary-600">
                ${costEstimate.most_likely.toLocaleString()} CAD
              </div>
            </div>
            
            {/* Range */}
            <div className="flex justify-between items-center text-sm border-t border-b border-gray-200 py-2">
              <div>
                <div className="text-gray-500">Minimum</div>
                <div className="font-semibold text-gray-900">${costEstimate.total_min.toLocaleString()}</div>
              </div>
              <div className="text-gray-400">→</div>
              <div className="text-right">
                <div className="text-gray-500">Maximum</div>
                <div className="font-semibold text-gray-900">${costEstimate.total_max.toLocaleString()}</div>
              </div>
            </div>

            {/* Detailed Breakdown */}
            <div>
              <div className="text-xs font-semibold text-gray-700 uppercase mb-2">Cost Breakdown</div>
              <div className="space-y-2">
                {/* Labor */}
                <div className="flex justify-between items-center text-sm">
                  <span className="text-gray-600">Labor</span>
                  <span className="font-medium text-gray-900">
                    ${costEstimate.labor_cost_min} - ${costEstimate.labor_cost_max} CAD
                  </span>
                </div>
                
                {/* Materials */}
                <div className="flex justify-between items-center text-sm">
                  <span className="text-gray-600">Materials</span>
                  <span className="font-medium text-gray-900">
                    ${costEstimate.materials_cost_min} - ${costEstimate.materials_cost_max} CAD
                  </span>
                </div>

                {/* Additional breakdown if available */}
                {Object.entries(costEstimate.breakdown).length > 0 && (
                  <div className="mt-3 pt-3 border-t border-gray-200">
                    <div className="text-xs font-semibold text-gray-700 uppercase mb-2">Details</div>
                    {Object.entries(costEstimate.breakdown).map(([key, value]) => (
                      <div key={key} className="flex justify-between text-xs py-1">
                        <span className="text-gray-600 capitalize">{key.replace(/_/g, ' ')}</span>
                        <span className="text-gray-900">{value}</span>
                      </div>
                    ))}
                  </div>
                )}
              </div>
            </div>

            {/* Note */}
            <div className="text-xs text-gray-500 bg-gray-50 p-2 rounded">
              💡 Prices are estimates and may vary based on contractor, materials, and complexity.
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
