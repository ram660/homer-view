import React from 'react';
import { Gauge } from 'lucide-react';
import type { AnalysisResult } from '../../types';

interface SeverityGaugeProps {
  analysis: AnalysisResult;
}

const getSeverityConfig = (severity: string) => {
  const configs = {
    LOW: { color: 'text-success-500', bgColor: 'bg-success-500', percentage: 20 },
    MODERATE: { color: 'text-warning-500', bgColor: 'bg-warning-500', percentage: 50 },
    'MODERATE-HIGH': { color: 'text-orange-500', bgColor: 'bg-orange-500', percentage: 70 },
    HIGH: { color: 'text-danger-500', bgColor: 'bg-danger-500', percentage: 85 },
    CRITICAL: { color: 'text-red-700', bgColor: 'bg-red-700', percentage: 100 },
  };
  return configs[severity as keyof typeof configs] || configs.MODERATE;
};

export const SeverityGauge: React.FC<SeverityGaugeProps> = ({ analysis }) => {
  const config = getSeverityConfig(analysis.severity);
  const urgencyPercent = (analysis.urgency_score / 10) * 100;

  return (
    <div className="bg-white rounded-lg p-6 shadow-soft border border-gray-200">
      <div className="flex items-center gap-2 mb-4">
        <Gauge className="w-5 h-5 text-gray-600" />
        <h2 className="text-lg font-semibold text-gray-900">Damage Assessment</h2>
      </div>

      <div className="space-y-4">
        {/* Severity */}
        <div>
          <div className="flex justify-between items-center mb-2">
            <span className="text-sm font-medium text-gray-700">Severity</span>
            <span className={`text-sm font-bold ${config.color}`}>
              {analysis.severity}
            </span>
          </div>
          <div className="w-full h-3 bg-gray-200 rounded-full overflow-hidden">
            <div
              className={`h-full ${config.bgColor} transition-all duration-500`}
              style={{ width: `${config.percentage}%` }}
            />
          </div>
        </div>

        {/* Urgency */}
        <div>
          <div className="flex justify-between items-center mb-2">
            <span className="text-sm font-medium text-gray-700">Urgency Score</span>
            <span className="text-sm font-bold text-gray-900">
              {analysis.urgency_score.toFixed(1)}/10
            </span>
          </div>
          <div className="w-full h-3 bg-gray-200 rounded-full overflow-hidden">
            <div
              className="h-full bg-primary-500 transition-all duration-500"
              style={{ width: `${urgencyPercent}%` }}
            />
          </div>
        </div>

        {/* Timeline */}
        <div className="pt-3 border-t border-gray-200">
          <div className="flex justify-between items-center">
            <span className="text-sm text-gray-600">Estimated Timeline</span>
            <span className="text-sm font-medium text-gray-900">
              {analysis.estimated_timeline}
            </span>
          </div>
        </div>

        {/* Professional Required */}
        {analysis.professional_required && (
          <div className="pt-2 flex items-center gap-2 text-sm">
            <div className="w-2 h-2 bg-danger-500 rounded-full animate-pulse" />
            <span className="text-danger-600 font-medium">
              Professional service required
            </span>
          </div>
        )}

        {/* DIY Feasible */}
        {analysis.diy_feasible && !analysis.professional_required && (
          <div className="pt-2 flex items-center gap-2 text-sm">
            <div className="w-2 h-2 bg-success-500 rounded-full" />
            <span className="text-success-600 font-medium">
              DIY repair may be possible
            </span>
          </div>
        )}
      </div>
    </div>
  );
};
