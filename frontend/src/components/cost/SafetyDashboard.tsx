import React from 'react';
import { motion } from 'framer-motion';
import { AlertTriangle, AlertCircle, Info, CheckCircle2 } from 'lucide-react';

interface SafetyObservation {
    immediate_hazards: string[] | null;
    potential_issues: string[];
    testing_recommended?: string[];
}

interface Props {
    safety: SafetyObservation;
}

type HazardLevel = 'critical' | 'high' | 'medium' | 'low';

interface HazardItem {
    text: string;
    level: HazardLevel;
}

export default function SafetyDashboard({ safety }: Props) {
    const allHazards: HazardItem[] = [];

    // Map immediate hazards as critical
    if (safety.immediate_hazards && safety.immediate_hazards.length > 0) {
        safety.immediate_hazards.forEach(h => {
            allHazards.push({ text: h, level: 'critical' });
        });
    }

    // Map potential issues as high/medium based on keywords
    if (safety.potential_issues && safety.potential_issues.length > 0) {
        safety.potential_issues.forEach(issue => {
            const lowerIssue = issue.toLowerCase();
            const level: HazardLevel = 
                lowerIssue.includes('electrical') || lowerIssue.includes('structural') || lowerIssue.includes('asbestos') ? 'high' :
                lowerIssue.includes('dust') || lowerIssue.includes('ventilation') ? 'medium' : 'low';
            allHazards.push({ text: issue, level });
        });
    }

    // Map testing recommended as medium
    if (safety.testing_recommended && safety.testing_recommended.length > 0) {
        safety.testing_recommended.forEach(test => {
            allHazards.push({ text: `Testing recommended: ${test}`, level: 'medium' });
        });
    }

    const getLevelConfig = (level: HazardLevel) => {
        const configs = {
            critical: {
                icon: AlertTriangle,
                color: 'red',
                bg: 'bg-red-50',
                border: 'border-red-500',
                text: 'text-red-800',
                iconColor: 'text-red-600',
                badge: 'bg-red-600 text-white'
            },
            high: {
                icon: AlertCircle,
                color: 'orange',
                bg: 'bg-orange-50',
                border: 'border-orange-400',
                text: 'text-orange-800',
                iconColor: 'text-orange-600',
                badge: 'bg-orange-500 text-white'
            },
            medium: {
                icon: Info,
                color: 'yellow',
                bg: 'bg-yellow-50',
                border: 'border-yellow-400',
                text: 'text-yellow-800',
                iconColor: 'text-yellow-600',
                badge: 'bg-yellow-500 text-white'
            },
            low: {
                icon: CheckCircle2,
                color: 'blue',
                bg: 'bg-blue-50',
                border: 'border-blue-300',
                text: 'text-blue-800',
                iconColor: 'text-blue-600',
                badge: 'bg-blue-500 text-white'
            }
        };
        return configs[level];
    };

    // Group hazards by level
    const criticalHazards = allHazards.filter(h => h.level === 'critical');
    const highHazards = allHazards.filter(h => h.level === 'high');
    const mediumHazards = allHazards.filter(h => h.level === 'medium');
    const lowHazards = allHazards.filter(h => h.level === 'low');

    if (allHazards.length === 0) {
        return (
            <div className="bg-green-50 border-2 border-green-200 rounded-xl p-8 text-center">
                <CheckCircle2 className="w-16 h-16 text-green-600 mx-auto mb-4" />
                <h3 className="text-xl font-bold text-green-800 mb-2">No Safety Concerns Detected</h3>
                <p className="text-green-700">
                    No immediate safety hazards were identified in this project. Always follow standard safety practices.
                </p>
            </div>
        );
    }

    return (
        <div className="space-y-4">
            <div className="flex items-center justify-between mb-4">
                <h3 className="text-2xl font-bold text-gray-800">⚠️ Safety Observations</h3>
                <div className="text-sm text-gray-600">
                    {allHazards.length} total concern{allHazards.length !== 1 ? 's' : ''}
                </div>
            </div>

            {/* Critical Hazards */}
            {criticalHazards.length > 0 && (
                <div className="space-y-3">
                    <div className="flex items-center gap-2">
                        <span className="inline-block px-3 py-1 bg-red-600 text-white rounded-full text-sm font-bold">
                            🚨 CRITICAL HAZARDS
                        </span>
                        <span className="text-sm text-gray-600">({criticalHazards.length})</span>
                    </div>
                    {criticalHazards.map((hazard, idx) => {
                        const config = getLevelConfig(hazard.level);
                        const Icon = config.icon;
                        return (
                            <motion.div
                                key={`critical-${idx}`}
                                initial={{ opacity: 0, x: -20 }}
                                animate={{ opacity: 1, x: 0 }}
                                transition={{ delay: idx * 0.1 }}
                                className={`${config.bg} border-2 ${config.border} rounded-lg p-4`}
                            >
                                <div className="flex items-start gap-3">
                                    <Icon className={`w-6 h-6 ${config.iconColor} flex-shrink-0 mt-0.5`} />
                                    <div className="flex-1">
                                        <p className={`${config.text} font-semibold`}>{hazard.text}</p>
                                    </div>
                                </div>
                            </motion.div>
                        );
                    })}
                </div>
            )}

            {/* High Priority Hazards */}
            {highHazards.length > 0 && (
                <div className="space-y-3">
                    <div className="flex items-center gap-2">
                        <span className="inline-block px-3 py-1 bg-orange-500 text-white rounded-full text-sm font-bold">
                            ⚡ HIGH PRIORITY
                        </span>
                        <span className="text-sm text-gray-600">({highHazards.length})</span>
                    </div>
                    {highHazards.map((hazard, idx) => {
                        const config = getLevelConfig(hazard.level);
                        const Icon = config.icon;
                        return (
                            <motion.div
                                key={`high-${idx}`}
                                initial={{ opacity: 0, x: -20 }}
                                animate={{ opacity: 1, x: 0 }}
                                transition={{ delay: idx * 0.1 }}
                                className={`${config.bg} border ${config.border} rounded-lg p-3`}
                            >
                                <div className="flex items-start gap-3">
                                    <Icon className={`w-5 h-5 ${config.iconColor} flex-shrink-0 mt-0.5`} />
                                    <p className={`${config.text} text-sm`}>{hazard.text}</p>
                                </div>
                            </motion.div>
                        );
                    })}
                </div>
            )}

            {/* Medium Priority Hazards */}
            {mediumHazards.length > 0 && (
                <div className="space-y-3">
                    <div className="flex items-center gap-2">
                        <span className="inline-block px-3 py-1 bg-yellow-500 text-white rounded-full text-sm font-bold">
                            ⚠️ MEDIUM PRIORITY
                        </span>
                        <span className="text-sm text-gray-600">({mediumHazards.length})</span>
                    </div>
                    {mediumHazards.map((hazard, idx) => {
                        const config = getLevelConfig(hazard.level);
                        const Icon = config.icon;
                        return (
                            <motion.div
                                key={`medium-${idx}`}
                                initial={{ opacity: 0, x: -20 }}
                                animate={{ opacity: 1, x: 0 }}
                                transition={{ delay: idx * 0.1 }}
                                className={`${config.bg} border ${config.border} rounded-lg p-3`}
                            >
                                <div className="flex items-start gap-2">
                                    <Icon className={`w-5 h-5 ${config.iconColor} flex-shrink-0 mt-0.5`} />
                                    <p className={`${config.text} text-sm`}>{hazard.text}</p>
                                </div>
                            </motion.div>
                        );
                    })}
                </div>
            )}

            {/* Low Priority Notes */}
            {lowHazards.length > 0 && (
                <details className="group">
                    <summary className="cursor-pointer list-none">
                        <div className="flex items-center gap-2 text-blue-700 hover:text-blue-800">
                            <span className="inline-block px-3 py-1 bg-blue-100 rounded-full text-sm font-semibold">
                                ℹ️ Additional Notes ({lowHazards.length})
                            </span>
                            <span className="text-sm group-open:rotate-90 transition-transform">▶</span>
                        </div>
                    </summary>
                    <div className="mt-3 space-y-2 ml-4">
                        {lowHazards.map((hazard, idx) => (
                            <div key={`low-${idx}`} className="text-sm text-gray-700 flex items-start gap-2">
                                <span className="text-blue-500">•</span>
                                <span>{hazard.text}</span>
                            </div>
                        ))}
                    </div>
                </details>
            )}
        </div>
    );
}
