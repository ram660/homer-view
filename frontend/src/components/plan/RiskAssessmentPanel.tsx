import React, { useState } from 'react';
import {
  AlertTriangle,
  ShieldAlert,
  Info,
  AlertCircle,
  CheckCircle2,
  Wrench,
  HardHat,
  Eye,
  Hand,
  Zap,
  Flame,
  Wind,
  ChevronDown,
  ChevronUp
} from 'lucide-react';

/**
 * Risk Assessment Panel Component
 * 
 * Displays safety warnings, skill gap analysis, tool checklist, and PPE requirements.
 * Color-coded by severity: CRITICAL (red), HIGH (orange), MEDIUM (yellow), LOW (blue).
 * 
 * Phase 4 - Smart Planner
 */

type RiskSeverity = 'CRITICAL' | 'HIGH' | 'MEDIUM' | 'LOW';
type SkillLevel = 'beginner' | 'intermediate' | 'advanced' | 'expert';

interface RiskItem {
  category: string;
  description: string;
  severity: RiskSeverity;
  mitigation: string;
  requiresProfessional: boolean;
  estimatedCost?: number;
}

interface SkillRequirement {
  skill: string;
  requiredLevel: SkillLevel;
  userLevel: SkillLevel;
  gap: boolean;
  trainingRecommendation?: string;
}

interface ToolRequirement {
  name: string;
  category: 'power' | 'hand' | 'safety' | 'measurement';
  owned: boolean;
  estimatedCost?: number;
  rentalAvailable: boolean;
  rentalCostPerDay?: number;
}

interface PPERequirement {
  item: string;
  mandatory: boolean;
  reason: string;
  estimatedCost: number;
}

interface RiskAssessment {
  overallRiskLevel: RiskSeverity;
  risks: RiskItem[];
  skillRequirements: SkillRequirement[];
  toolRequirements: ToolRequirement[];
  ppeRequirements: PPERequirement[];
  professionalRecommended: boolean;
  estimatedDifficulty: number; // 1-10
  safetyScore: number; // 0-100
}

interface RiskAssessmentPanelProps {
  assessment: RiskAssessment;
  currency?: string;
}

const RiskAssessmentPanel: React.FC<RiskAssessmentPanelProps> = ({
  assessment,
  currency = 'CAD'
}) => {
  const [expandedRisks, setExpandedRisks] = useState<number[]>([]);
  const [showAllTools, setShowAllTools] = useState(false);

  const toggleRisk = (index: number) => {
    setExpandedRisks(prev =>
      prev.includes(index)
        ? prev.filter(i => i !== index)
        : [...prev, index]
    );
  };

  // Severity styling
  const getSeverityColor = (severity: RiskSeverity): string => {
    switch (severity) {
      case 'CRITICAL': return 'bg-red-100 border-red-300 text-red-800';
      case 'HIGH': return 'bg-orange-100 border-orange-300 text-orange-800';
      case 'MEDIUM': return 'bg-yellow-100 border-yellow-300 text-yellow-800';
      case 'LOW': return 'bg-blue-100 border-blue-300 text-blue-800';
      default: return 'bg-gray-100 border-gray-300 text-gray-800';
    }
  };

  const getSeverityIcon = (severity: RiskSeverity) => {
    switch (severity) {
      case 'CRITICAL': return <ShieldAlert className="w-5 h-5" />;
      case 'HIGH': return <AlertTriangle className="w-5 h-5" />;
      case 'MEDIUM': return <AlertCircle className="w-5 h-5" />;
      case 'LOW': return <Info className="w-5 h-5" />;
      default: return <Info className="w-5 h-5" />;
    }
  };

  const getSeverityBadgeColor = (severity: RiskSeverity): string => {
    switch (severity) {
      case 'CRITICAL': return 'bg-red-600 text-white';
      case 'HIGH': return 'bg-orange-600 text-white';
      case 'MEDIUM': return 'bg-yellow-600 text-white';
      case 'LOW': return 'bg-blue-600 text-white';
      default: return 'bg-gray-600 text-white';
    }
  };

  const getSkillLevelColor = (level: SkillLevel): string => {
    switch (level) {
      case 'beginner': return 'text-green-600';
      case 'intermediate': return 'text-blue-600';
      case 'advanced': return 'text-orange-600';
      case 'expert': return 'text-red-600';
      default: return 'text-gray-600';
    }
  };

  const getToolCategoryIcon = (category: string) => {
    switch (category) {
      case 'power': return <Zap className="w-4 h-4" />;
      case 'hand': return <Wrench className="w-4 h-4" />;
      case 'safety': return <HardHat className="w-4 h-4" />;
      case 'measurement': return <Eye className="w-4 h-4" />;
      default: return <Wrench className="w-4 h-4" />;
    }
  };

  const getPPEIcon = (item: string) => {
    if (item.toLowerCase().includes('goggles') || item.toLowerCase().includes('glasses')) {
      return <Eye className="w-5 h-5" />;
    }
    if (item.toLowerCase().includes('gloves')) {
      return <Hand className="w-5 h-5" />;
    }
    if (item.toLowerCase().includes('mask') || item.toLowerCase().includes('respirator')) {
      return <Wind className="w-5 h-5" />;
    }
    return <HardHat className="w-5 h-5" />;
  };

  const criticalRisks = assessment.risks.filter(r => r.severity === 'CRITICAL');
  const highRisks = assessment.risks.filter(r => r.severity === 'HIGH');
  const skillGaps = assessment.skillRequirements.filter(s => s.gap);
  const missingTools = assessment.toolRequirements.filter(t => !t.owned);
  const mandatoryPPE = assessment.ppeRequirements.filter(p => p.mandatory);

  return (
    <div className="space-y-6">
      {/* Header with Overall Risk Level */}
      <div className={`rounded-lg p-6 border-2 ${getSeverityColor(assessment.overallRiskLevel)}`}>
        <div className="flex items-center justify-between">
          <div className="flex items-center space-x-3">
            {getSeverityIcon(assessment.overallRiskLevel)}
            <div>
              <h2 className="text-2xl font-bold">
                Risk Assessment
              </h2>
              <p className="text-sm mt-1">
                Overall Risk Level: <span className="font-bold">{assessment.overallRiskLevel}</span>
              </p>
            </div>
          </div>

          {/* Safety Score */}
          <div className="text-center">
            <div className="text-4xl font-bold">
              {assessment.safetyScore}
            </div>
            <p className="text-sm font-medium">Safety Score</p>
            <p className="text-xs opacity-75">out of 100</p>
          </div>
        </div>

        {/* Professional Warning */}
        {assessment.professionalRecommended && (
          <div className="mt-4 p-4 bg-white bg-opacity-50 rounded-lg border border-current">
            <div className="flex items-start space-x-2">
              <ShieldAlert className="w-5 h-5 flex-shrink-0 mt-0.5" />
              <div className="flex-1">
                <p className="font-bold">⚠️ Professional Required</p>
                <p className="text-sm mt-1">
                  This project requires licensed professionals for certain tasks. DIY attempt may void insurance and violate building codes.
                </p>
              </div>
            </div>
          </div>
        )}
      </div>

      {/* Quick Stats */}
      <div className="grid grid-cols-4 gap-4">
        <div className="bg-red-50 rounded-lg p-4 border border-red-200 text-center">
          <div className="text-3xl font-bold text-red-700">
            {criticalRisks.length}
          </div>
          <p className="text-sm text-red-600 mt-1">Critical Risks</p>
        </div>
        <div className="bg-orange-50 rounded-lg p-4 border border-orange-200 text-center">
          <div className="text-3xl font-bold text-orange-700">
            {highRisks.length}
          </div>
          <p className="text-sm text-orange-600 mt-1">High Risks</p>
        </div>
        <div className="bg-yellow-50 rounded-lg p-4 border border-yellow-200 text-center">
          <div className="text-3xl font-bold text-yellow-700">
            {skillGaps.length}
          </div>
          <p className="text-sm text-yellow-600 mt-1">Skill Gaps</p>
        </div>
        <div className="bg-blue-50 rounded-lg p-4 border border-blue-200 text-center">
          <div className="text-3xl font-bold text-blue-700">
            {missingTools.length}
          </div>
          <p className="text-sm text-blue-600 mt-1">Tools Needed</p>
        </div>
      </div>

      {/* Risk List */}
      <div className="bg-white rounded-lg border border-gray-200">
        <div className="p-4 border-b border-gray-200">
          <h3 className="text-lg font-bold text-gray-900">
            Safety Warnings ({assessment.risks.length})
          </h3>
          <p className="text-sm text-gray-600 mt-1">
            Review all risks before starting work
          </p>
        </div>

        <div className="divide-y divide-gray-200">
          {assessment.risks.length === 0 ? (
            <div className="p-8 text-center text-gray-500">
              <CheckCircle2 className="w-12 h-12 mx-auto mb-3 text-green-500" />
              <p>No significant risks identified for this project</p>
            </div>
          ) : (
            assessment.risks.map((risk, idx) => (
              <div key={idx} className="p-4 hover:bg-gray-50 transition-colors">
                <div className="flex items-start justify-between">
                  <div className="flex items-start space-x-3 flex-1">
                    <div className={`p-2 rounded ${getSeverityColor(risk.severity)}`}>
                      {getSeverityIcon(risk.severity)}
                    </div>
                    <div className="flex-1">
                      <div className="flex items-center space-x-2">
                        <h4 className="font-semibold text-gray-900">
                          {risk.category}
                        </h4>
                        <span className={`px-2 py-0.5 rounded text-xs font-medium ${getSeverityBadgeColor(risk.severity)}`}>
                          {risk.severity}
                        </span>
                        {risk.requiresProfessional && (
                          <span className="px-2 py-0.5 rounded text-xs font-medium bg-purple-100 text-purple-800">
                            PRO REQUIRED
                          </span>
                        )}
                      </div>
                      <p className="text-sm text-gray-700 mt-1">
                        {risk.description}
                      </p>

                      {expandedRisks.includes(idx) && (
                        <div className="mt-3 p-3 bg-blue-50 rounded-lg border border-blue-200">
                          <p className="text-sm font-medium text-blue-900 mb-1">
                            🛡️ Mitigation Strategy:
                          </p>
                          <p className="text-sm text-blue-800">
                            {risk.mitigation}
                          </p>
                          {risk.estimatedCost && (
                            <p className="text-sm text-blue-700 mt-2">
                              Estimated cost: <span className="font-semibold">
                                ${risk.estimatedCost.toLocaleString()} {currency}
                              </span>
                            </p>
                          )}
                        </div>
                      )}
                    </div>
                  </div>

                  <button
                    onClick={() => toggleRisk(idx)}
                    className="ml-4 p-1 hover:bg-gray-200 rounded"
                  >
                    {expandedRisks.includes(idx) ? (
                      <ChevronUp className="w-5 h-5 text-gray-600" />
                    ) : (
                      <ChevronDown className="w-5 h-5 text-gray-600" />
                    )}
                  </button>
                </div>
              </div>
            ))
          )}
        </div>
      </div>

      {/* Skill Gap Analysis */}
      {skillGaps.length > 0 && (
        <div className="bg-yellow-50 rounded-lg border border-yellow-200 p-6">
          <h3 className="text-lg font-bold text-gray-900 mb-4 flex items-center space-x-2">
            <AlertCircle className="w-5 h-5 text-yellow-600" />
            <span>Skill Gap Analysis ({skillGaps.length})</span>
          </h3>

          <div className="space-y-3">
            {skillGaps.map((skill, idx) => (
              <div key={idx} className="bg-white rounded-lg p-4 border border-yellow-300">
                <div className="flex items-center justify-between mb-2">
                  <span className="font-semibold text-gray-900">{skill.skill}</span>
                  <div className="flex items-center space-x-3 text-sm">
                    <span className="text-gray-600">
                      Your Level: <span className={`font-bold ${getSkillLevelColor(skill.userLevel)}`}>
                        {skill.userLevel}
                      </span>
                    </span>
                    <span className="text-gray-400">→</span>
                    <span className="text-gray-600">
                      Required: <span className={`font-bold ${getSkillLevelColor(skill.requiredLevel)}`}>
                        {skill.requiredLevel}
                      </span>
                    </span>
                  </div>
                </div>
                {skill.trainingRecommendation && (
                  <p className="text-sm text-gray-700 bg-blue-50 rounded p-2 mt-2">
                    💡 <span className="font-medium">Recommendation:</span> {skill.trainingRecommendation}
                  </p>
                )}
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Tool Checklist */}
      <div className="bg-white rounded-lg border border-gray-200">
        <div className="p-4 border-b border-gray-200">
          <div className="flex items-center justify-between">
            <div>
              <h3 className="text-lg font-bold text-gray-900">
                Tool Requirements
              </h3>
              <p className="text-sm text-gray-600 mt-1">
                {assessment.toolRequirements.filter(t => t.owned).length} of {assessment.toolRequirements.length} tools owned
              </p>
            </div>
            {missingTools.length > 0 && (
              <div className="text-right">
                <p className="text-sm text-gray-600">Est. cost to acquire</p>
                <p className="text-xl font-bold text-blue-700">
                  ${missingTools.reduce((sum, t) => sum + (t.estimatedCost || 0), 0).toLocaleString()} {currency}
                </p>
              </div>
            )}
          </div>
        </div>

        <div className="p-4">
          <div className="space-y-2">
            {(showAllTools ? assessment.toolRequirements : assessment.toolRequirements.slice(0, 5)).map((tool, idx) => (
              <div key={idx} className={`flex items-center justify-between p-3 rounded-lg border ${tool.owned ? 'bg-green-50 border-green-200' : 'bg-gray-50 border-gray-200'
                }`}>
                <div className="flex items-center space-x-3">
                  {tool.owned ? (
                    <CheckCircle2 className="w-5 h-5 text-green-600" />
                  ) : (
                    <div className="w-5 h-5 border-2 border-gray-300 rounded" />
                  )}
                  <div className="flex items-center space-x-2">
                    {getToolCategoryIcon(tool.category)}
                    <span className={`font-medium ${tool.owned ? 'text-green-900' : 'text-gray-900'}`}>
                      {tool.name}
                    </span>
                  </div>
                </div>

                {!tool.owned && (
                  <div className="text-right text-sm">
                    {tool.rentalAvailable && tool.rentalCostPerDay ? (
                      <div>
                        <span className="text-blue-600 font-medium">
                          Rent: ${tool.rentalCostPerDay}/day
                        </span>
                        {tool.estimatedCost && (
                          <span className="text-gray-500 ml-2">
                            or Buy: ${tool.estimatedCost}
                          </span>
                        )}
                      </div>
                    ) : tool.estimatedCost ? (
                      <span className="text-gray-700 font-medium">
                        ${tool.estimatedCost} {currency}
                      </span>
                    ) : null}
                  </div>
                )}
              </div>
            ))}
          </div>

          {assessment.toolRequirements.length > 5 && (
            <button
              onClick={() => setShowAllTools(!showAllTools)}
              className="mt-3 w-full text-center text-sm text-blue-600 hover:text-blue-800 font-medium"
            >
              {showAllTools ? 'Show Less' : `Show All ${assessment.toolRequirements.length} Tools`}
            </button>
          )}
        </div>
      </div>

      {/* PPE Requirements */}
      {mandatoryPPE.length > 0 && (
        <div className="bg-orange-50 rounded-lg border border-orange-200 p-6">
          <h3 className="text-lg font-bold text-gray-900 mb-4 flex items-center space-x-2">
            <HardHat className="w-5 h-5 text-orange-600" />
            <span>Personal Protective Equipment (PPE)</span>
          </h3>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
            {mandatoryPPE.map((ppe, idx) => (
              <div key={idx} className="bg-white rounded-lg p-4 border border-orange-300">
                <div className="flex items-start space-x-3">
                  <div className="p-2 bg-orange-100 rounded">
                    {getPPEIcon(ppe.item)}
                  </div>
                  <div className="flex-1">
                    <div className="flex items-center justify-between">
                      <span className="font-semibold text-gray-900">{ppe.item}</span>
                      <span className="text-sm font-medium text-orange-700">
                        ${ppe.estimatedCost} {currency}
                      </span>
                    </div>
                    <p className="text-sm text-gray-700 mt-1">{ppe.reason}</p>
                    {ppe.mandatory && (
                      <span className="inline-block mt-2 px-2 py-0.5 bg-red-100 text-red-800 text-xs font-medium rounded">
                        MANDATORY
                      </span>
                    )}
                  </div>
                </div>
              </div>
            ))}
          </div>

          <div className="mt-4 p-3 bg-white rounded-lg border border-orange-300">
            <p className="text-sm text-gray-700">
              <span className="font-semibold">Total PPE Cost:</span> ${
                mandatoryPPE.reduce((sum, p) => sum + p.estimatedCost, 0).toLocaleString()
              } {currency}
            </p>
          </div>
        </div>
      )}

      {/* Difficulty Meter */}
      <div className="bg-gradient-to-r from-gray-50 to-slate-50 rounded-lg p-6 border border-gray-200">
        <h3 className="text-lg font-bold text-gray-900 mb-4">
          Project Difficulty
        </h3>

        <div className="space-y-3">
          <div className="flex items-center justify-between text-sm text-gray-600">
            <span>Easy</span>
            <span>Challenging</span>
            <span>Expert</span>
          </div>

          <div className="relative h-4 bg-gray-200 rounded-full overflow-hidden">
            <div
              className={`absolute top-0 left-0 h-full transition-all ${assessment.estimatedDifficulty <= 3 ? 'bg-green-500' :
                  assessment.estimatedDifficulty <= 6 ? 'bg-yellow-500' :
                    assessment.estimatedDifficulty <= 8 ? 'bg-orange-500' :
                      'bg-red-500'
                }`}
              style={{ width: `${(assessment.estimatedDifficulty / 10) * 100}%` }}
            />
          </div>

          <div className="text-center">
            <span className="text-2xl font-bold text-gray-900">
              {assessment.estimatedDifficulty}/10
            </span>
            <p className="text-sm text-gray-600 mt-1">
              {assessment.estimatedDifficulty <= 3 && 'Suitable for beginners'}
              {assessment.estimatedDifficulty > 3 && assessment.estimatedDifficulty <= 6 && 'Intermediate skills required'}
              {assessment.estimatedDifficulty > 6 && assessment.estimatedDifficulty <= 8 && 'Advanced skills needed'}
              {assessment.estimatedDifficulty > 8 && 'Expert-level project'}
            </p>
          </div>
        </div>
      </div>
    </div>
  );
};

export default RiskAssessmentPanel;
