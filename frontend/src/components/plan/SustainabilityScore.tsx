/**
 * Sustainability Score Component
 * 
 * Displays environmental impact metrics with circular progress meter.
 * Shows CO2 saved, waste reduced, and trees equivalent.
 * 
 * Phase 4 - Smart Planner Enhancement
 */

import React from 'react';
import { Leaf, TreePine, Scale, Zap, TrendingDown } from 'lucide-react';

export interface EnvironmentalImpact {
    co2SavedKg: number;
    wasteReducedKg: number;
    treesEquivalent: number;
    energySavedKwh?: number;
    waterSavedLiters?: number;
}

export interface SustainabilityScoreProps {
    score: number; // 0-100
    impact: EnvironmentalImpact;
    showDetails?: boolean;
    size?: 'sm' | 'md' | 'lg';
}

/**
 * Get sustainability grade based on score
 */
function getGrade(score: number): string {
    if (score >= 90) return 'A+';
    if (score >= 80) return 'A';
    if (score >= 70) return 'B';
    if (score >= 60) return 'C';
    if (score >= 50) return 'D';
    return 'F';
}

/**
 * Get color based on score
 */
function getScoreColor(score: number): string {
    if (score >= 80) return '#10b981'; // green-500
    if (score >= 60) return '#f59e0b'; // yellow-500
    if (score >= 40) return '#f97316'; // orange-500
    return '#ef4444'; // red-500
}

/**
 * Get text color class based on score
 */
function getTextColorClass(score: number): string {
    if (score >= 80) return 'text-green-600';
    if (score >= 60) return 'text-yellow-600';
    if (score >= 40) return 'text-orange-600';
    return 'text-red-600';
}

/**
 * Get background gradient based on score
 */
function getBackgroundGradient(score: number): string {
    if (score >= 80) return 'from-green-50 to-emerald-50';
    if (score >= 60) return 'from-yellow-50 to-amber-50';
    if (score >= 40) return 'from-orange-50 to-red-50';
    return 'from-red-50 to-rose-50';
}

/**
 * Format number with comma separator
 */
function formatNumber(num: number): string {
    return new Intl.NumberFormat('en-US', {
        maximumFractionDigits: 1,
    }).format(num);
}

export const SustainabilityScore: React.FC<SustainabilityScoreProps> = ({
    score,
    impact,
    showDetails = true,
    size = 'md',
}) => {
    const grade = getGrade(score);
    const strokeColor = getScoreColor(score);
    const textColorClass = getTextColorClass(score);
    const bgGradient = getBackgroundGradient(score);

    // Circle dimensions based on size
    const dimensions = {
        sm: { width: 80, height: 80, radius: 32, stroke: 6, fontSize: 'text-xl' },
        md: { width: 120, height: 120, radius: 48, stroke: 8, fontSize: 'text-3xl' },
        lg: { width: 160, height: 160, radius: 64, stroke: 10, fontSize: 'text-4xl' },
    };

    const { width, height, radius, stroke, fontSize } = dimensions[size];
    const circumference = 2 * Math.PI * radius;
    const offset = circumference * (1 - score / 100);

    return (
        <div className={`bg-gradient-to-br ${bgGradient} rounded-xl border border-gray-200 p-6`}>
            {/* Header */}
            <div className="flex items-center gap-2 mb-4">
                <Leaf className={`w-6 h-6 ${textColorClass}`} />
                <h3 className="text-lg font-semibold text-gray-900">Sustainability Score</h3>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                {/* Circular Progress Meter */}
                <div className="flex flex-col items-center justify-center">
                    <div className="relative" style={{ width, height }}>
                        {/* Background circle */}
                        <svg className="transform -rotate-90" width={width} height={height}>
                            <circle
                                cx={width / 2}
                                cy={height / 2}
                                r={radius}
                                stroke="#e5e7eb"
                                strokeWidth={stroke}
                                fill="none"
                            />
                            {/* Progress circle */}
                            <circle
                                cx={width / 2}
                                cy={height / 2}
                                r={radius}
                                stroke={strokeColor}
                                strokeWidth={stroke}
                                fill="none"
                                strokeDasharray={circumference}
                                strokeDashoffset={offset}
                                strokeLinecap="round"
                                className="transition-all duration-1000 ease-out"
                            />
                        </svg>

                        {/* Center text */}
                        <div className="absolute inset-0 flex flex-col items-center justify-center">
                            <span className={`${fontSize} font-bold ${textColorClass}`}>
                                {grade}
                            </span>
                            <span className="text-xs text-gray-600 mt-1">{score}/100</span>
                        </div>
                    </div>

                    {/* Score description */}
                    <p className="text-center text-sm text-gray-600 mt-4 max-w-xs">
                        {score >= 80 && 'Excellent sustainability! This plan minimizes environmental impact.'}
                        {score >= 60 && score < 80 && 'Good sustainability with room for improvement.'}
                        {score >= 40 && score < 60 && 'Moderate sustainability. Consider more eco-friendly alternatives.'}
                        {score < 40 && 'Low sustainability. Significant environmental impact expected.'}
                    </p>
                </div>

                {/* Environmental Impact Details */}
                {showDetails && (
                    <div className="space-y-4">
                        {/* CO2 Saved */}
                        <div className="flex items-start gap-3">
                            <div className="p-2 rounded-lg bg-green-100">
                                <TrendingDown className="w-5 h-5 text-green-700" />
                            </div>
                            <div className="flex-1 min-w-0">
                                <div className="text-sm font-medium text-gray-900">CO₂ Emissions Saved</div>
                                <div className="text-2xl font-bold text-green-700">
                                    {formatNumber(impact.co2SavedKg)} kg
                                </div>
                                <p className="text-xs text-gray-600 mt-1">
                                    Equivalent to {(impact.co2SavedKg / 21.77).toFixed(1)} gallons of gas not burned
                                </p>
                            </div>
                        </div>

                        {/* Waste Reduced */}
                        <div className="flex items-start gap-3">
                            <div className="p-2 rounded-lg bg-blue-100">
                                <Scale className="w-5 h-5 text-blue-700" />
                            </div>
                            <div className="flex-1 min-w-0">
                                <div className="text-sm font-medium text-gray-900">Waste Diverted from Landfill</div>
                                <div className="text-2xl font-bold text-blue-700">
                                    {formatNumber(impact.wasteReducedKg)} kg
                                </div>
                                <p className="text-xs text-gray-600 mt-1">
                                    Approximately {(impact.wasteReducedKg * 2.20462).toFixed(0)} lbs of material reused
                                </p>
                            </div>
                        </div>

                        {/* Trees Equivalent */}
                        <div className="flex items-start gap-3">
                            <div className="p-2 rounded-lg bg-emerald-100">
                                <TreePine className="w-5 h-5 text-emerald-700" />
                            </div>
                            <div className="flex-1 min-w-0">
                                <div className="text-sm font-medium text-gray-900">Trees Planted Equivalent</div>
                                <div className="text-2xl font-bold text-emerald-700">
                                    {formatNumber(impact.treesEquivalent)} trees
                                </div>
                                <p className="text-xs text-gray-600 mt-1">
                                    Based on 1 tree absorbing ~21 kg CO₂ per year
                                </p>
                            </div>
                        </div>

                        {/* Optional: Energy Saved */}
                        {impact.energySavedKwh !== undefined && impact.energySavedKwh > 0 && (
                            <div className="flex items-start gap-3">
                                <div className="p-2 rounded-lg bg-yellow-100">
                                    <Zap className="w-5 h-5 text-yellow-700" />
                                </div>
                                <div className="flex-1 min-w-0">
                                    <div className="text-sm font-medium text-gray-900">Energy Saved</div>
                                    <div className="text-2xl font-bold text-yellow-700">
                                        {formatNumber(impact.energySavedKwh)} kWh
                                    </div>
                                    <p className="text-xs text-gray-600 mt-1">
                                        Enough to power a home for {(impact.energySavedKwh / 30).toFixed(1)} days
                                    </p>
                                </div>
                            </div>
                        )}
                    </div>
                )}
            </div>

            {/* Eco Tips */}
            <div className="mt-6 p-4 rounded-lg bg-white/60 border border-gray-200">
                <h4 className="text-sm font-semibold text-gray-900 mb-2">♻️ Eco-Friendly Tips</h4>
                <ul className="space-y-1 text-xs text-gray-700">
                    {score < 80 && <li>• Consider reusing existing materials where possible</li>}
                    {score < 80 && <li>• Look for recycled or reclaimed alternatives</li>}
                    {score < 60 && <li>• Donate removed items instead of disposal</li>}
                    <li>• Choose low-VOC paints and finishes</li>
                    <li>• Properly dispose of hazardous materials at recycling centers</li>
                </ul>
            </div>
        </div>
    );
};

export default SustainabilityScore;
