/**
 * Unified Project Plan Page
 * ==========================
 * 
 * Interactive display of intelligent project plans combining:
 * - Video tutorial analysis
 * - Material optimization
 * - Step sequencing
 * - Risk assessment
 * - Cost prediction
 * 
 * Author: HomeView AI - Unified Intelligence System
 */

import React, { useState } from 'react';
import { 
  Upload, 
  AlertTriangle, 
  CheckCircle, 
  DollarSign, 
  Clock, 
  Hammer,
  Recycle,
  Shield,
  TrendingUp,
  Video,
  Package,
  Calendar,
  AlertCircle,
  Info
} from 'lucide-react';

interface UserPreferences {
  skill_level: 'BEGINNER' | 'INTERMEDIATE' | 'EXPERT';
  budget_cad?: number;
  timeline_preference?: string;
  owned_tools: string[];
}

interface UnifiedPlanRequest {
  room_analysis: any;
  spatial_data: any;
  user_goals: string;
  youtube_video_urls: string[];
  user_preferences: UserPreferences;
}

interface UnifiedPlan {
  plan_id: string;
  generated_at: string;
  selected_tutorial: {
    title: string;
    url: string;
    compatibility_score: number;
    difficulty: string;
    estimated_time: number;
  };
  material_plan: {
    reuse_items: Array<any>;
    remove_items: Array<any>;
    buy_items: Array<any>;
    total_savings: number;
    total_new_cost: number;
    sustainability_score: number;
  };
  optimized_timeline: {
    total_steps: number;
    estimated_hours: number;
    critical_steps: number;
    steps: Array<{
      sequence: number;
      description: string;
      priority: string;
      zone: string;
      estimated_hours: number;
    }>;
  };
  risk_assessment: {
    risk_level: string;
    risk_score: number;
    suitable_for_user: boolean;
    requires_professional: boolean;
    safety_requirements: Array<any>;
    safer_alternatives: Array<string>;
  };
  cost_prediction: {
    total_cost_cad: number;
    confidence: string;
    breakdown: {
      materials: number;
      labor: number;
      hazard_mitigation: number;
      permits: number;
      tool_rental: number;
      contingency: number;
    };
    savings: {
      material_reuse: number;
      diy_labor: number;
      total_savings: number;
    };
  };
  project_summary: {
    project_name: string;
    difficulty: string;
    estimated_duration: string;
    total_cost: string;
    risk_level: string;
    professional_required: boolean;
    sustainability_score: number;
    key_stats: any;
  };
  warnings: string[];
  recommendations: string[];
  processing_time_ms: number;
  confidence: string;
}

const UnifiedProjectPlanPage: React.FC = () => {
  const [loading, setLoading] = useState(false);
  const [plan, setPlan] = useState<UnifiedPlan | null>(null);
  const [error, setError] = useState<string | null>(null);
  
  // Form state
  const [userGoals, setUserGoals] = useState('');
  const [videoUrls, setVideoUrls] = useState<string[]>(['']);
  const [skillLevel, setSkillLevel] = useState<'BEGINNER' | 'INTERMEDIATE' | 'EXPERT'>('INTERMEDIATE');
  const [budget, setBudget] = useState<string>('');
  const [ownedTools, setOwnedTools] = useState<string>('');

  const handleGeneratePlan = async () => {
    if (!userGoals.trim()) {
      setError('Please describe your project goals');
      return;
    }

    setLoading(true);
    setError(null);

    try {
      // Mock room analysis data (in real app, would come from previous analysis)
      const mockRoomAnalysis = {
        room_type: 'kitchen',
        dimensions: { floor_area_m2: 15.0, ceiling_height_m: 2.7 },
        hazards: [],
        materials: [
          { surface: 'cabinets', material: 'wood', condition: 'fair', color: 'oak' }
        ],
        objects: [],
        condition_assessment: { overall_condition: 'good' }
      };

      const mockSpatialData = {
        dimensions: {
          width_m: 4.0,
          length_m: 3.75,
          ceiling_height_m: 2.7,
          floor_area_m2: 15.0
        }
      };

      const request: UnifiedPlanRequest = {
        room_analysis: mockRoomAnalysis,
        spatial_data: mockSpatialData,
        user_goals: userGoals,
        youtube_video_urls: videoUrls.filter(url => url.trim()),
        user_preferences: {
          skill_level: skillLevel,
          budget_cad: budget ? parseFloat(budget) : undefined,
          timeline_preference: 'normal',
          owned_tools: ownedTools.split(',').map(t => t.trim()).filter(Boolean)
        }
      };

      const response = await fetch('/api/v1/unified/smart-project-plan', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(request)
      });

      if (!response.ok) {
        throw new Error(`API error: ${response.status}`);
      }

      const data = await response.json();
      setPlan(data);
    } catch (err: any) {
      setError(err.message || 'Failed to generate plan');
    } finally {
      setLoading(false);
    }
  };

  const addVideoUrl = () => {
    setVideoUrls([...videoUrls, '']);
  };

  const updateVideoUrl = (index: number, value: string) => {
    const newUrls = [...videoUrls];
    newUrls[index] = value;
    setVideoUrls(newUrls);
  };

  const removeVideoUrl = (index: number) => {
    setVideoUrls(videoUrls.filter((_, i) => i !== index));
  };

  const getRiskColor = (level: string) => {
    switch (level.toUpperCase()) {
      case 'SAFE': return 'text-green-600 bg-green-50';
      case 'MODERATE': return 'text-yellow-600 bg-yellow-50';
      case 'HIGH': return 'text-orange-600 bg-orange-50';
      case 'DANGEROUS': return 'text-red-600 bg-red-50';
      default: return 'text-gray-600 bg-gray-50';
    }
  };

  const getPriorityColor = (priority: string) => {
    switch (priority.toUpperCase()) {
      case 'CRITICAL': return 'bg-red-100 text-red-800';
      case 'FOUNDATION': return 'bg-orange-100 text-orange-800';
      case 'PRIMARY': return 'bg-blue-100 text-blue-800';
      case 'FINISHING': return 'bg-green-100 text-green-800';
      case 'CLEANUP': return 'bg-gray-100 text-gray-800';
      default: return 'bg-gray-100 text-gray-600';
    }
  };

  return (
    <div className="min-h-screen bg-gray-50 py-8 px-4">
      <div className="max-w-7xl mx-auto">
        {/* Header */}
        <div className="bg-white rounded-lg shadow-sm p-6 mb-6">
          <h1 className="text-3xl font-bold text-gray-900 mb-2">
            🧠 Intelligent Project Planner
          </h1>
          <p className="text-gray-600">
            Get personalized DIY renovation plans powered by AI — combining real room data, tutorial analysis, and smart optimization
          </p>
        </div>

        {/* Input Form */}
        {!plan && (
          <div className="bg-white rounded-lg shadow-sm p-6 mb-6">
            <h2 className="text-xl font-semibold text-gray-900 mb-4">Project Details</h2>
            
            {/* User Goals */}
            <div className="mb-6">
              <label className="block text-sm font-medium text-gray-700 mb-2">
                What do you want to achieve?
              </label>
              <textarea
                value={userGoals}
                onChange={(e) => setUserGoals(e.target.value)}
                placeholder="E.g., Update kitchen with modern white cabinets and quartz countertops"
                className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                rows={3}
              />
            </div>

            {/* YouTube URLs */}
            <div className="mb-6">
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Tutorial Videos (optional, up to 5)
              </label>
              {videoUrls.map((url, index) => (
                <div key={index} className="flex gap-2 mb-2">
                  <input
                    type="url"
                    value={url}
                    onChange={(e) => updateVideoUrl(index, e.target.value)}
                    placeholder="https://youtube.com/watch?v=..."
                    className="flex-1 px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
                  />
                  {videoUrls.length > 1 && (
                    <button
                      onClick={() => removeVideoUrl(index)}
                      className="px-3 py-2 text-red-600 hover:bg-red-50 rounded-lg"
                    >
                      Remove
                    </button>
                  )}
                </div>
              ))}
              {videoUrls.length < 5 && (
                <button
                  onClick={addVideoUrl}
                  className="text-sm text-blue-600 hover:text-blue-700 mt-2"
                >
                  + Add another video
                </button>
              )}
            </div>

            {/* Skill Level & Budget */}
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-6">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Your Skill Level
                </label>
                <select
                  value={skillLevel}
                  onChange={(e) => setSkillLevel(e.target.value as any)}
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
                >
                  <option value="BEGINNER">Beginner</option>
                  <option value="INTERMEDIATE">Intermediate</option>
                  <option value="EXPERT">Expert</option>
                </select>
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Budget (CAD, optional)
                </label>
                <input
                  type="number"
                  value={budget}
                  onChange={(e) => setBudget(e.target.value)}
                  placeholder="8000"
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Tools You Own
                </label>
                <input
                  type="text"
                  value={ownedTools}
                  onChange={(e) => setOwnedTools(e.target.value)}
                  placeholder="drill, saw, level"
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
                />
              </div>
            </div>

            {/* Error Message */}
            {error && (
              <div className="mb-4 p-4 bg-red-50 border border-red-200 rounded-lg text-red-700">
                {error}
              </div>
            )}

            {/* Generate Button */}
            <button
              onClick={handleGeneratePlan}
              disabled={loading}
              className="w-full bg-blue-600 hover:bg-blue-700 text-white font-semibold py-3 px-6 rounded-lg disabled:bg-gray-400 disabled:cursor-not-allowed transition-colors"
            >
              {loading ? 'Generating Plan...' : '🚀 Generate Intelligent Plan'}
            </button>
          </div>
        )}

        {/* Results */}
        {plan && (
          <div className="space-y-6">
            {/* Project Summary */}
            <div className="bg-gradient-to-r from-blue-600 to-purple-600 rounded-lg shadow-lg p-6 text-white">
              <div className="flex items-center justify-between mb-4">
                <h2 className="text-2xl font-bold">{plan.project_summary.project_name}</h2>
                <span className={`px-4 py-2 rounded-full text-sm font-semibold ${
                  plan.confidence === 'HIGH' ? 'bg-green-500' :
                  plan.confidence === 'MEDIUM' ? 'bg-yellow-500' :
                  'bg-red-500'
                }`}>
                  {plan.confidence} Confidence
                </span>
              </div>
              
              <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                <div>
                  <div className="text-blue-100 text-sm">Total Cost</div>
                  <div className="text-2xl font-bold">{plan.project_summary.total_cost}</div>
                </div>
                <div>
                  <div className="text-blue-100 text-sm">Duration</div>
                  <div className="text-2xl font-bold">{plan.project_summary.estimated_duration}</div>
                </div>
                <div>
                  <div className="text-blue-100 text-sm">Difficulty</div>
                  <div className="text-2xl font-bold">{plan.project_summary.difficulty}</div>
                </div>
                <div>
                  <div className="text-blue-100 text-sm">Sustainability</div>
                  <div className="text-2xl font-bold">{plan.project_summary.sustainability_score}/100</div>
                </div>
              </div>

              {plan.project_summary.professional_required && (
                <div className="mt-4 bg-red-500 bg-opacity-20 border border-red-300 rounded-lg p-3">
                  <div className="flex items-center gap-2">
                    <AlertTriangle size={20} />
                    <span className="font-semibold">Professional Required</span>
                  </div>
                </div>
              )}
            </div>

            {/* Warnings */}
            {plan.warnings.length > 0 && (
              <div className="bg-yellow-50 border-l-4 border-yellow-400 p-4 rounded-lg">
                <div className="flex items-center gap-2 mb-2">
                  <AlertCircle className="text-yellow-600" size={20} />
                  <h3 className="font-semibold text-yellow-900">Warnings</h3>
                </div>
                <ul className="space-y-1">
                  {plan.warnings.map((warning, idx) => (
                    <li key={idx} className="text-yellow-800 text-sm">{warning}</li>
                  ))}
                </ul>
              </div>
            )}

            {/* Selected Tutorial */}
            <div className="bg-white rounded-lg shadow-sm p-6">
              <div className="flex items-center gap-2 mb-4">
                <Video className="text-blue-600" size={24} />
                <h3 className="text-xl font-semibold">Selected Tutorial</h3>
              </div>
              
              <div className="border border-gray-200 rounded-lg p-4">
                <div className="flex items-center justify-between mb-2">
                  <h4 className="font-semibold text-lg">{plan.selected_tutorial.title}</h4>
                  <span className="text-sm px-3 py-1 bg-blue-100 text-blue-800 rounded-full">
                    {plan.selected_tutorial.compatibility_score}% Match
                  </span>
                </div>
                <div className="flex gap-4 text-sm text-gray-600">
                  <span>⏱️ {plan.selected_tutorial.estimated_time} hours</span>
                  <span>📊 {plan.selected_tutorial.difficulty}</span>
                </div>
                {plan.selected_tutorial.url && (
                  <a
                    href={plan.selected_tutorial.url}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="text-blue-600 hover:underline text-sm mt-2 inline-block"
                  >
                    Watch Tutorial →
                  </a>
                )}
              </div>
            </div>

            {/* Material Plan */}
            <div className="bg-white rounded-lg shadow-sm p-6">
              <div className="flex items-center gap-2 mb-4">
                <Recycle className="text-green-600" size={24} />
                <h3 className="text-xl font-semibold">Material Strategy</h3>
                <span className="ml-auto text-sm text-gray-600">
                  Sustainability: {plan.material_plan.sustainability_score}/100
                </span>
              </div>

              <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                {/* Reuse */}
                <div className="border border-green-200 bg-green-50 rounded-lg p-4">
                  <div className="flex items-center gap-2 mb-2">
                    <CheckCircle className="text-green-600" size={20} />
                    <h4 className="font-semibold text-green-900">Reuse ({plan.material_plan.reuse_items.length})</h4>
                  </div>
                  <div className="text-sm text-green-800 mb-2">
                    Save ${plan.material_plan.total_savings.toFixed(0)}
                  </div>
                  <ul className="space-y-1">
                    {plan.material_plan.reuse_items.slice(0, 3).map((item: any, idx) => (
                      <li key={idx} className="text-sm text-green-700">
                        • {item.surface || item.name}
                      </li>
                    ))}
                  </ul>
                </div>

                {/* Remove */}
                <div className="border border-red-200 bg-red-50 rounded-lg p-4">
                  <div className="flex items-center gap-2 mb-2">
                    <AlertTriangle className="text-red-600" size={20} />
                    <h4 className="font-semibold text-red-900">Remove ({plan.material_plan.remove_items.length})</h4>
                  </div>
                  <ul className="space-y-1">
                    {plan.material_plan.remove_items.slice(0, 3).map((item: any, idx) => (
                      <li key={idx} className="text-sm text-red-700">
                        • {item.surface || item.name}
                      </li>
                    ))}
                  </ul>
                </div>

                {/* Buy */}
                <div className="border border-blue-200 bg-blue-50 rounded-lg p-4">
                  <div className="flex items-center gap-2 mb-2">
                    <Package className="text-blue-600" size={20} />
                    <h4 className="font-semibold text-blue-900">Buy ({plan.material_plan.buy_items.length})</h4>
                  </div>
                  <div className="text-sm text-blue-800 mb-2">
                    ${plan.material_plan.total_new_cost.toFixed(0)}
                  </div>
                  <ul className="space-y-1">
                    {plan.material_plan.buy_items.slice(0, 3).map((item: any, idx) => (
                      <li key={idx} className="text-sm text-blue-700">
                        • {item.name}
                      </li>
                    ))}
                  </ul>
                </div>
              </div>
            </div>

            {/* Optimized Timeline */}
            <div className="bg-white rounded-lg shadow-sm p-6">
              <div className="flex items-center gap-2 mb-4">
                <Calendar className="text-purple-600" size={24} />
                <h3 className="text-xl font-semibold">Optimized Timeline</h3>
                <span className="ml-auto text-sm text-gray-600">
                  {plan.optimized_timeline.total_steps} steps • {plan.optimized_timeline.estimated_hours.toFixed(1)}h total
                </span>
              </div>

              <div className="space-y-2">
                {plan.optimized_timeline.steps.slice(0, 10).map((step, idx) => (
                  <div key={idx} className="flex items-center gap-4 p-3 border border-gray-200 rounded-lg hover:bg-gray-50">
                    <div className="text-sm font-semibold text-gray-500 w-8">
                      #{step.sequence}
                    </div>
                    <div className="flex-1">
                      <div className="font-medium">{step.description}</div>
                      <div className="flex gap-2 mt-1">
                        <span className={`text-xs px-2 py-1 rounded ${getPriorityColor(step.priority)}`}>
                          {step.priority}
                        </span>
                        <span className="text-xs px-2 py-1 rounded bg-gray-100 text-gray-700">
                          {step.zone}
                        </span>
                      </div>
                    </div>
                    <div className="text-sm text-gray-600">
                      ⏱️ {step.estimated_hours.toFixed(1)}h
                    </div>
                  </div>
                ))}
              </div>
            </div>

            {/* Risk Assessment */}
            <div className="bg-white rounded-lg shadow-sm p-6">
              <div className="flex items-center gap-2 mb-4">
                <Shield className="text-orange-600" size={24} />
                <h3 className="text-xl font-semibold">Risk Assessment</h3>
              </div>

              <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mb-4">
                <div className={`p-4 rounded-lg ${getRiskColor(plan.risk_assessment.risk_level)}`}>
                  <div className="font-semibold mb-1">Risk Level</div>
                  <div className="text-2xl font-bold">{plan.risk_assessment.risk_level}</div>
                  <div className="text-sm mt-1">Score: {plan.risk_assessment.risk_score}/100</div>
                </div>

                <div className={`p-4 rounded-lg ${
                  plan.risk_assessment.suitable_for_user 
                    ? 'bg-green-50 text-green-900'
                    : 'bg-red-50 text-red-900'
                }`}>
                  <div className="font-semibold mb-1">Suitable for {skillLevel}</div>
                  <div className="text-2xl font-bold">
                    {plan.risk_assessment.suitable_for_user ? 'Yes ✓' : 'No ✗'}
                  </div>
                </div>
              </div>

              {plan.risk_assessment.safety_requirements.length > 0 && (
                <div className="border border-orange-200 bg-orange-50 rounded-lg p-4 mb-4">
                  <h4 className="font-semibold text-orange-900 mb-2">Safety Requirements</h4>
                  <ul className="space-y-1">
                    {plan.risk_assessment.safety_requirements.slice(0, 5).map((req: any, idx) => (
                      <li key={idx} className="text-sm text-orange-800">
                        {req.critical && '🔴 '}{req.requirement || req}
                      </li>
                    ))}
                  </ul>
                </div>
              )}

              {plan.risk_assessment.safer_alternatives.length > 0 && (
                <div className="border border-blue-200 bg-blue-50 rounded-lg p-4">
                  <h4 className="font-semibold text-blue-900 mb-2">Safer Alternatives</h4>
                  <ul className="space-y-1">
                    {plan.risk_assessment.safer_alternatives.map((alt, idx) => (
                      <li key={idx} className="text-sm text-blue-800">• {alt}</li>
                    ))}
                  </ul>
                </div>
              )}
            </div>

            {/* Cost Prediction */}
            <div className="bg-white rounded-lg shadow-sm p-6">
              <div className="flex items-center gap-2 mb-4">
                <DollarSign className="text-green-600" size={24} />
                <h3 className="text-xl font-semibold">Cost Breakdown</h3>
                <span className={`ml-auto text-sm px-3 py-1 rounded-full ${
                  plan.cost_prediction.confidence === 'high' ? 'bg-green-100 text-green-800' :
                  plan.cost_prediction.confidence === 'medium' ? 'bg-yellow-100 text-yellow-800' :
                  'bg-red-100 text-red-800'
                }`}>
                  {plan.cost_prediction.confidence.toUpperCase()} Confidence
                </span>
              </div>

              <div className="mb-6">
                <div className="text-3xl font-bold text-gray-900 mb-2">
                  ${plan.cost_prediction.total_cost_cad.toLocaleString()} CAD
                </div>
                <div className="text-sm text-green-600">
                  You're saving ${plan.cost_prediction.savings.total_savings.toLocaleString()} with DIY + reuse
                </div>
              </div>

              <div className="grid grid-cols-2 md:grid-cols-3 gap-4">
                <div className="border border-gray-200 rounded-lg p-3">
                  <div className="text-sm text-gray-600">Materials</div>
                  <div className="text-lg font-semibold">${plan.cost_prediction.breakdown.materials.toLocaleString()}</div>
                </div>
                <div className="border border-gray-200 rounded-lg p-3">
                  <div className="text-sm text-gray-600">Labor</div>
                  <div className="text-lg font-semibold">${plan.cost_prediction.breakdown.labor.toLocaleString()}</div>
                </div>
                <div className="border border-gray-200 rounded-lg p-3">
                  <div className="text-sm text-gray-600">Hazard Mitigation</div>
                  <div className="text-lg font-semibold">${plan.cost_prediction.breakdown.hazard_mitigation.toLocaleString()}</div>
                </div>
                <div className="border border-gray-200 rounded-lg p-3">
                  <div className="text-sm text-gray-600">Permits</div>
                  <div className="text-lg font-semibold">${plan.cost_prediction.breakdown.permits.toLocaleString()}</div>
                </div>
                <div className="border border-gray-200 rounded-lg p-3">
                  <div className="text-sm text-gray-600">Tool Rental</div>
                  <div className="text-lg font-semibold">${plan.cost_prediction.breakdown.tool_rental.toLocaleString()}</div>
                </div>
                <div className="border border-gray-200 rounded-lg p-3">
                  <div className="text-sm text-gray-600">Contingency</div>
                  <div className="text-lg font-semibold">${plan.cost_prediction.breakdown.contingency.toLocaleString()}</div>
                </div>
              </div>
            </div>

            {/* Recommendations */}
            {plan.recommendations.length > 0 && (
              <div className="bg-blue-50 border-l-4 border-blue-400 p-4 rounded-lg">
                <div className="flex items-center gap-2 mb-2">
                  <Info className="text-blue-600" size={20} />
                  <h3 className="font-semibold text-blue-900">Recommendations</h3>
                </div>
                <ul className="space-y-1">
                  {plan.recommendations.map((rec, idx) => (
                    <li key={idx} className="text-blue-800 text-sm">{rec}</li>
                  ))}
                </ul>
              </div>
            )}

            {/* Footer */}
            <div className="flex items-center justify-between text-sm text-gray-500 border-t pt-4">
              <div>Plan ID: {plan.plan_id}</div>
              <div>Generated in {plan.processing_time_ms}ms</div>
              <button
                onClick={() => setPlan(null)}
                className="text-blue-600 hover:text-blue-700 font-medium"
              >
                ← Start New Plan
              </button>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

export default UnifiedProjectPlanPage;
