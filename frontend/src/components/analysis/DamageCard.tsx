import React from 'react';
import { AlertTriangle, Droplets, Bug, Zap, Home, Shield } from 'lucide-react';
import type { DamageDetection } from '../../types';

interface DamageCardProps {
  damage: DamageDetection;
}

const getDamageIcon = (damageType: string) => {
  if (damageType.includes('water')) return Droplets;
  if (damageType.includes('mold')) return Bug;
  if (damageType.includes('crack')) return AlertTriangle;
  return Shield;
};

const getSeverityColor = (score: number) => {
  if (score >= 8) return 'text-danger-500 bg-danger-50';
  if (score >= 6) return 'text-warning-500 bg-warning-50';
  return 'text-success-500 bg-success-50';
};

export const DamageCard: React.FC<DamageCardProps> = ({ damage }) => {
  const Icon = getDamageIcon(damage.damage_type);
  const confidencePercent = Math.round(damage.confidence * 100);

  return (
    <div className="bg-white rounded-lg p-4 shadow-soft border border-gray-200 hover:shadow-medium transition-shadow">
      <div className="flex items-start gap-3">
        <div className={`p-2 rounded-lg ${getSeverityColor(damage.severity_score)}`}>
          <Icon className="w-5 h-5" />
        </div>
        <div className="flex-1">
          <h3 className="font-semibold text-gray-900 capitalize">
            {damage.damage_type.replace(/_/g, ' ')}
          </h3>
          <div className="mt-2 flex items-center gap-4 text-sm">
            <div>
              <span className="text-gray-500">Confidence:</span>
              <span className="ml-1 font-medium text-gray-900">{confidencePercent}%</span>
            </div>
            <div>
              <span className="text-gray-500">Severity:</span>
              <span className={`ml-1 font-medium ${getSeverityColor(damage.severity_score)}`}>
                {damage.severity_score}/10
              </span>
            </div>
          </div>
          {damage.affected_area_sqm > 0 && (
            <p className="mt-2 text-sm text-gray-600">
              Affected area: ~{damage.affected_area_sqm.toFixed(1)} m²
            </p>
          )}
        </div>
      </div>
    </div>
  );
};
