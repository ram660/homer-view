/**
 * Phase 4 Component Usage Examples
 * 
 * This file demonstrates how to use the new Smart Planner components
 * with the useSmartProjectPlan hook.
 */

import React, { useState } from 'react';
import { VideoTutorialPlayer, MaterialStrategyBoard } from '../components/plan';
import { useSmartProjectPlan } from '../hooks/useSmartProjectPlan';

/**
 * Example 1: Basic VideoTutorialPlayer usage
 */
export function VideoTutorialExample() {
  const sampleSteps = [
    {
      step_number: 1,
      timestamp: "00:45",
      title: "Prepare the workspace",
      description: "Clear the area and gather all necessary tools",
      estimated_time_minutes: 15,
      tools_needed: ["Drop cloth", "Painter's tape"],
      materials_needed: ["Cleaning supplies"],
      text: "First, we'll prepare the workspace by clearing everything out..."
    },
    {
      step_number: 2,
      timestamp: "03:20",
      title: "Remove old flooring",
      description: "Carefully remove existing tiles or flooring",
      estimated_time_minutes: 120,
      tools_needed: ["Pry bar", "Hammer", "Safety goggles"],
      materials_needed: [],
      text: "Now we'll start removing the old flooring..."
    },
    {
      step_number: 3,
      timestamp: "15:40",
      title: "Install new tiles",
      description: "Lay tiles following the pattern",
      estimated_time_minutes: 180,
      tools_needed: ["Trowel", "Tile cutter", "Level"],
      materials_needed: ["Tiles", "Mortar", "Spacers"],
      text: "With the surface prepared, we can begin laying the new tiles..."
    }
  ];

  return (
    <div className="max-w-4xl mx-auto p-6">
      <h2 className="text-2xl font-bold mb-4">Video Tutorial Player Example</h2>

      <VideoTutorialPlayer
        videoUrl="https://www.youtube.com/watch?v=dQw4w9WgXcQ"
        title="How to Install Kitchen Tile Flooring"
        duration="18:32"
        compatibilityScore={87}
        steps={sampleSteps}
        difficulty="Intermediate"
        onStepClick={(step) => console.log('Step clicked:', step)}
      />
    </div>
  );
}

/**
 * Example 2: Using useSmartProjectPlan hook
 */
export function SmartProjectPlanExample() {
  const [videoUrls, setVideoUrls] = useState<string[]>([
    "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
  ]);

  const [userGoals, setUserGoals] = useState(
    "Install white subway tile backsplash behind the stove"
  );

  // Sample room analysis (normally comes from comprehensive analysis endpoint)
  const sampleRoomAnalysis = {
    room_type: "kitchen",
    dimensions: {
      room_length_m: 4.2,
      room_width_m: 3.5,
      ceiling_height_m: 2.7,
    },
    objects: [
      { name: "stove", location: "back wall" },
      { name: "cabinets", location: "upper wall" }
    ],
    materials: [
      { surface: "walls", material: "drywall", color: "white" }
    ],
    hazards: []
  };

  const sampleSpatialData = {
    room_length_m: 4.2,
    room_width_m: 3.5,
    ceiling_height_m: 2.7,
    total_area_sqm: 14.7
  };

  const {
    plan,
    isLoading,
    isComplete,
    error,
    progress,
    currentPhase,
    generatePlan,
    reset
  } = useSmartProjectPlan({
    roomAnalysis: sampleRoomAnalysis,
    spatialData: sampleSpatialData,
    userGoals,
    videoUrls,
    userPreferences: {
      skill_level: 'BEGINNER',
      budget_cad: 1000,
      owned_tools: ['hammer', 'screwdriver']
    }
  });

  return (
    <div className="max-w-4xl mx-auto p-6">
      <h2 className="text-2xl font-bold mb-4">Smart Project Plan Example</h2>

      {/* Input Section */}
      <div className="bg-white border border-slate-200 rounded-xl p-6 mb-6">
        <h3 className="font-semibold mb-4">Project Details</h3>

        <div className="space-y-4">
          <div>
            <label className="block text-sm font-medium text-slate-700 mb-2">
              YouTube Tutorial URL
            </label>
            <input
              type="text"
              value={videoUrls[0] || ''}
              onChange={(e) => setVideoUrls([e.target.value])}
              className="w-full px-3 py-2 border border-slate-300 rounded-lg"
              placeholder="https://www.youtube.com/watch?v=..."
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-slate-700 mb-2">
              Your Goals
            </label>
            <textarea
              value={userGoals}
              onChange={(e) => setUserGoals(e.target.value)}
              className="w-full px-3 py-2 border border-slate-300 rounded-lg"
              rows={3}
              placeholder="Describe what you want to achieve..."
            />
          </div>

          <button
            onClick={generatePlan}
            disabled={isLoading}
            className="w-full px-4 py-3 bg-primary-600 text-white rounded-lg font-semibold hover:bg-primary-700 disabled:opacity-50"
          >
            {isLoading ? 'Generating Plan...' : 'Generate Smart Project Plan'}
          </button>
        </div>
      </div>

      {/* Progress */}
      {isLoading && (
        <div className="bg-white border border-slate-200 rounded-xl p-6 mb-6">
          <div className="flex items-center justify-between mb-2">
            <span className="text-sm font-medium text-slate-700">{currentPhase}</span>
            <span className="text-sm text-slate-600">{progress}%</span>
          </div>
          <div className="w-full bg-slate-200 rounded-full h-2">
            <div
              className="bg-primary-600 h-2 rounded-full transition-all duration-300"
              style={{ width: `${progress}%` }}
            />
          </div>
        </div>
      )}

      {/* Error */}
      {error && (
        <div className="bg-red-50 border border-red-200 rounded-xl p-6 mb-6">
          <div className="font-semibold text-red-700 mb-2">Error</div>
          <div className="text-sm text-red-600">{error}</div>
          <button
            onClick={reset}
            className="mt-4 px-4 py-2 bg-white border border-red-300 text-red-700 rounded-lg text-sm font-medium hover:bg-red-50"
          >
            Try Again
          </button>
        </div>
      )}

      {/* Results */}
      {isComplete && plan && (
        <div className="space-y-6">
          {/* Video Tutorial Player */}
          <VideoTutorialPlayer
            videoUrl={plan.selected_tutorial.url}
            title={plan.selected_tutorial.title}
            compatibilityScore={plan.tutorial_compatibility_score}
            steps={plan.selected_tutorial.steps}
          />

          {/* Project Summary */}
          <div className="bg-white border border-slate-200 rounded-xl p-6">
            <h3 className="font-semibold text-lg mb-4">Project Summary</h3>
            <dl className="grid grid-cols-2 gap-4">
              <div>
                <dt className="text-sm text-slate-600">Difficulty</dt>
                <dd className="text-base font-medium text-slate-900">
                  {plan.project_summary.difficulty}
                </dd>
              </div>
              <div>
                <dt className="text-sm text-slate-600">Duration</dt>
                <dd className="text-base font-medium text-slate-900">
                  {plan.project_summary.estimated_duration}
                </dd>
              </div>
              <div>
                <dt className="text-sm text-slate-600">Cost Range</dt>
                <dd className="text-base font-medium text-slate-900">
                  {plan.project_summary.estimated_cost_range}
                </dd>
              </div>
              <div>
                <dt className="text-sm text-slate-600">Risk Level</dt>
                <dd className="text-base font-medium text-slate-900">
                  {plan.risk_assessment.overall_risk_level}
                </dd>
              </div>
            </dl>
          </div>

          {/* Warnings & Recommendations */}
          {plan.warnings.length > 0 && (
            <div className="bg-yellow-50 border border-yellow-200 rounded-xl p-6">
              <h3 className="font-semibold text-yellow-900 mb-3">⚠️ Warnings</h3>
              <ul className="space-y-2">
                {plan.warnings.map((warning, i) => (
                  <li key={i} className="text-sm text-yellow-800">{warning}</li>
                ))}
              </ul>
            </div>
          )}

          {plan.recommendations.length > 0 && (
            <div className="bg-blue-50 border border-blue-200 rounded-xl p-6">
              <h3 className="font-semibold text-blue-900 mb-3">💡 Recommendations</h3>
              <ul className="space-y-2">
                {plan.recommendations.map((rec, i) => (
                  <li key={i} className="text-sm text-blue-800">{rec}</li>
                ))}
              </ul>
            </div>
          )}

          {/* Material Plan Preview */}
          <div className="bg-white border border-slate-200 rounded-xl p-6">
            <h3 className="font-semibold text-lg mb-4">Material Strategy</h3>
            <div className="grid grid-cols-3 gap-4 text-center">
              <div>
                <div className="text-2xl font-bold text-green-600">
                  {plan.material_plan.reuse_items.length}
                </div>
                <div className="text-sm text-slate-600">Items to Reuse</div>
                <div className="text-xs text-green-600 font-medium mt-1">
                  Save ${plan.material_plan.total_reuse_savings.toFixed(2)}
                </div>
              </div>
              <div>
                <div className="text-2xl font-bold text-red-600">
                  {plan.material_plan.remove_items.length}
                </div>
                <div className="text-sm text-slate-600">Items to Remove</div>
              </div>
              <div>
                <div className="text-2xl font-bold text-blue-600">
                  {plan.material_plan.buy_items.length}
                </div>
                <div className="text-sm text-slate-600">Items to Buy</div>
              </div>
            </div>
            <div className="mt-4 pt-4 border-t border-slate-200">
              <div className="text-sm text-slate-600">Sustainability Score</div>
              <div className="text-2xl font-bold text-green-600">
                {plan.material_plan.sustainability_score}/100
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

/**
 * Example 3: MaterialStrategyBoard usage
 */
export function MaterialStrategyExample() {
  const sampleMaterialPlan = {
    reuse: [
      {
        name: "Kitchen Cabinets (Upper)",
        quantity: 8,
        unit: "units",
        currentCondition: "good" as const,
        estimatedValue: 1200,
        location: "Current kitchen",
        notes: "Solid wood construction, just needs refinishing"
      },
      {
        name: "Kitchen Sink",
        quantity: 1,
        unit: "unit",
        currentCondition: "excellent" as const,
        estimatedValue: 350,
        location: "Current kitchen",
        notes: "Stainless steel, barely used"
      },
      {
        name: "Light Fixtures",
        quantity: 3,
        unit: "units",
        currentCondition: "good" as const,
        estimatedValue: 180,
        location: "Current kitchen"
      }
    ],
    remove: [
      {
        name: "Old Laminate Flooring",
        quantity: 150,
        unit: "sq ft",
        currentCondition: "poor" as const,
        location: "Kitchen floor",
        notes: "Contains asbestos - requires professional removal. Contact certified abatement contractor."
      },
      {
        name: "Cracked Tile Backsplash",
        quantity: 30,
        unit: "sq ft",
        currentCondition: "poor" as const,
        location: "Behind stove",
        notes: "Grout is moldy, tiles are cracked"
      }
    ],
    buy: [
      {
        name: "Hardwood Flooring (Oak)",
        quantity: 160,
        unit: "sq ft",
        estimatedCost: 2400,
        priority: "high" as const,
        ecoScore: 85,
        sustainableAlternative: "FSC-certified reclaimed oak saves 40% on carbon footprint"
      },
      {
        name: "Subway Tile (White)",
        quantity: 35,
        unit: "sq ft",
        estimatedCost: 280,
        priority: "medium" as const,
        ecoScore: 72,
        sustainableAlternative: "Recycled glass tiles available at similar cost"
      },
      {
        name: "Quartz Countertop",
        quantity: 25,
        unit: "sq ft",
        estimatedCost: 1875,
        priority: "high" as const,
        ecoScore: 68
      },
      {
        name: "Energy Star Refrigerator",
        quantity: 1,
        unit: "unit",
        estimatedCost: 1200,
        priority: "low" as const,
        ecoScore: 92,
        sustainableAlternative: "Energy Star model saves $200/year on electricity"
      }
    ],
    sustainabilityScore: 78,
    totalSavings: 1730,
    environmentalImpact: {
      co2Saved: 245.5,
      wasteReduced: 520.0,
      treesEquivalent: 12
    },
    recommendations: [
      "Refinish existing cabinets instead of replacing - saves $3,000 and reduces waste by 200kg",
      "Choose FSC-certified hardwood to support sustainable forestry practices",
      "Consider installing the Energy Star refrigerator - 30% more efficient than standard models",
      "Donate removed fixtures in good condition to Habitat for Humanity ReStore"
    ]
  };

  return (
    <div className="max-w-7xl mx-auto p-6">
      <h1 className="text-3xl font-bold text-slate-900 mb-2">
        Material Strategy Board Example
      </h1>
      <p className="text-slate-600 mb-8">
        Smart REUSE/REMOVE/BUY strategy with sustainability scoring
      </p>

      <MaterialStrategyBoard plan={sampleMaterialPlan} currency="CAD" />
    </div>
  );
}
