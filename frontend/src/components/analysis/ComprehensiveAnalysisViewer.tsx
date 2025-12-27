/**
 * Comprehensive Analysis Viewer
 * Displays 500+ fields from backend comprehensive analysis
 * with progressive reveal animation as data streams in
 */

import { motion, AnimatePresence } from 'framer-motion';
import { useState, useEffect } from 'react';
import {
    Home,
    Ruler,
    Package,
    Palette,
    AlertTriangle,
    TrendingUp,
    ChevronDown,
    ChevronRight
} from 'lucide-react';
import { fadeInUp, staggerContainer, staggerItem, progressiveReveal } from '../../styles/animations';
import { tokens } from '../../styles/tokens';

// TypeScript interfaces for comprehensive analysis data
export interface ComprehensiveAnalysis {
    scene?: SceneAnalysis;
    dimensions?: DimensionAnalysis;
    objects?: ObjectAnalysis[];
    materials?: MaterialAnalysis[];
    colors?: ColorAnalysis[];
    hazards?: HazardAnalysis[];
    opportunities?: OpportunityAnalysis[];
    metadata?: AnalysisMetadata;
}

export interface SceneAnalysis {
    primary_room_type?: string;
    secondary_spaces?: string[];
    architectural_style?: string;
    era?: string;
    condition_summary?: string;
    overall_condition?: 'excellent' | 'good' | 'fair' | 'poor';
    natural_light?: 'abundant' | 'moderate' | 'limited';
    ceiling_type?: string;
    floor_plan?: string;
}

export interface DimensionAnalysis {
    room_length_m?: number;
    room_width_m?: number;
    ceiling_height_m?: number;
    floor_area_m2?: number;
    measurement_confidence?: number;
    detection_method?: string;
    reference_objects?: string[];
}

export interface ObjectAnalysis {
    name: string;
    category?: string;
    location?: string;
    condition?: 'excellent' | 'good' | 'fair' | 'poor';
    estimated_value?: number;
    replacement_cost?: number;
    material?: string;
    color?: string;
    dimensions?: string;
}

export interface MaterialAnalysis {
    surface: string;
    material_type: string;
    color: string;
    finish?: string;
    condition?: 'excellent' | 'good' | 'fair' | 'poor';
    age_estimate?: string;
    replacement_recommendation?: boolean;
    estimated_cost?: number;
}

export interface ColorAnalysis {
    hex_code: string;
    percentage: number;
    location: string;
    paint_brand_match?: {
        brand: string;
        name: string;
        code: string;
    };
}

export interface HazardAnalysis {
    type: string;
    severity: 'critical' | 'high' | 'moderate' | 'low';
    location: string;
    description: string;
    remediation_cost?: number;
    professional_required: boolean;
    urgency?: string;
}

export interface OpportunityAnalysis {
    project_name: string;
    category: string;
    roi_estimate?: number;
    cost_range: { min: number; max: number };
    time_estimate_hours?: number;
    difficulty: 'beginner' | 'intermediate' | 'advanced' | 'professional';
    impact: 'low' | 'medium' | 'high';
}

export interface AnalysisMetadata {
    analysis_timestamp?: string;
    model_version?: string;
    confidence_score?: number;
    processing_time_ms?: number;
}

export interface ComprehensiveAnalysisViewerProps {
    analysis: ComprehensiveAnalysis;
    isStreaming?: boolean;
    onSectionExpand?: (section: string) => void;
}

export const ComprehensiveAnalysisViewer: React.FC<ComprehensiveAnalysisViewerProps> = ({
    analysis,
    isStreaming = false,
    onSectionExpand
}) => {
    const [expandedSections, setExpandedSections] = useState<Set<string>>(new Set(['scene', 'dimensions']));

    const toggleSection = (section: string) => {
        const newExpanded = new Set(expandedSections);
        if (newExpanded.has(section)) {
            newExpanded.delete(section);
        } else {
            newExpanded.add(section);
            onSectionExpand?.(section);
        }
        setExpandedSections(newExpanded);
    };

    const sections = [
        { id: 'scene', title: 'Scene Analysis', icon: Home, data: analysis.scene },
        { id: 'dimensions', title: 'Room Dimensions', icon: Ruler, data: analysis.dimensions },
        { id: 'objects', title: `Objects Detected (${analysis.objects?.length || 0})`, icon: Package, data: analysis.objects },
        { id: 'materials', title: `Materials (${analysis.materials?.length || 0})`, icon: Palette, data: analysis.materials },
        { id: 'colors', title: `Color Palette (${analysis.colors?.length || 0})`, icon: Palette, data: analysis.colors },
        { id: 'hazards', title: `Hazards (${analysis.hazards?.length || 0})`, icon: AlertTriangle, data: analysis.hazards },
        { id: 'opportunities', title: `Opportunities (${analysis.opportunities?.length || 0})`, icon: TrendingUp, data: analysis.opportunities }
    ];

    return (
        <motion.div
            className="space-y-4"
            variants={staggerContainer}
            initial="initial"
            animate="animate"
        >
            {sections.map((section, index) => {
                const hasData = section.data && (Array.isArray(section.data) ? section.data.length > 0 : Object.keys(section.data).length > 0);
                const isExpanded = expandedSections.has(section.id);
                const Icon = section.icon;

                if (!hasData && !isStreaming) return null;

                return (
                    <motion.div
                        key={section.id}
                        variants={staggerItem}
                        className="bg-white dark:bg-gray-800 rounded-lg shadow-sm border border-gray-200 dark:border-gray-700 overflow-hidden"
                    >
                        {/* Section Header */}
                        <button
                            onClick={() => toggleSection(section.id)}
                            className="w-full px-6 py-4 flex items-center justify-between hover:bg-gray-50 dark:hover:bg-gray-700 transition-colors"
                        >
                            <div className="flex items-center gap-3">
                                <Icon className="w-5 h-5 text-blue-500" />
                                <h3 className="text-lg font-semibold text-slate-900 dark:text-white">
                                    {section.title}
                                </h3>
                                {hasData && (
                                    <span className="text-sm text-slate-500 dark:text-slate-400">
                                        {Array.isArray(section.data) ? `${section.data.length} items` : 'Available'}
                                    </span>
                                )}
                            </div>
                            {isExpanded ? (
                                <ChevronDown className="w-5 h-5 text-slate-400" />
                            ) : (
                                <ChevronRight className="w-5 h-5 text-slate-400" />
                            )}
                        </button>

                        {/* Section Content */}
                        <AnimatePresence>
                            {isExpanded && (
                                <motion.div
                                    initial={{ height: 0, opacity: 0 }}
                                    animate={{ height: 'auto', opacity: 1 }}
                                    exit={{ height: 0, opacity: 0 }}
                                    transition={{ duration: 0.3 }}
                                    className="border-t border-slate-200 dark:border-slate-700"
                                >
                                    <div className="p-6">
                                        {section.id === 'scene' && analysis.scene && (
                                            <SceneSection data={analysis.scene} />
                                        )}
                                        {section.id === 'dimensions' && analysis.dimensions && (
                                            <DimensionsSection data={analysis.dimensions} />
                                        )}
                                        {section.id === 'objects' && analysis.objects && (
                                            <ObjectsSection data={analysis.objects} />
                                        )}
                                        {section.id === 'materials' && analysis.materials && (
                                            <MaterialsSection data={analysis.materials} />
                                        )}
                                        {section.id === 'colors' && analysis.colors && (
                                            <ColorsSection data={analysis.colors} />
                                        )}
                                        {section.id === 'hazards' && analysis.hazards && (
                                            <HazardsSection data={analysis.hazards} />
                                        )}
                                        {section.id === 'opportunities' && analysis.opportunities && (
                                            <OpportunitiesSection data={analysis.opportunities} />
                                        )}
                                    </div>
                                </motion.div>
                            )}
                        </AnimatePresence>
                    </motion.div>
                );
            })}
        </motion.div>
    );
};

// Individual section components
const SceneSection: React.FC<{ data: SceneAnalysis }> = ({ data }) => (
    <div className="grid grid-cols-2 gap-4">
        <DataField label="Room Type" value={data.primary_room_type} />
        <DataField label="Architectural Style" value={data.architectural_style} />
        <DataField label="Era" value={data.era} />
        <DataField label="Overall Condition" value={data.overall_condition} badge />
        <DataField label="Natural Light" value={data.natural_light} />
        <DataField label="Ceiling Type" value={data.ceiling_type} />
        {data.secondary_spaces && data.secondary_spaces.length > 0 && (
            <div className="col-span-2">
                <DataField
                    label="Connected Spaces"
                    value={data.secondary_spaces.join(', ')}
                />
            </div>
        )}
        {data.condition_summary && (
            <div className="col-span-2">
                <DataField label="Condition Summary" value={data.condition_summary} />
            </div>
        )}
    </div>
);

const DimensionsSection: React.FC<{ data: DimensionAnalysis }> = ({ data }) => (
    <div className="space-y-4">
        <div className="grid grid-cols-3 gap-4">
            <DataField
                label="Length"
                value={data.room_length_m ? `${data.room_length_m.toFixed(2)} m` : undefined}
            />
            <DataField
                label="Width"
                value={data.room_width_m ? `${data.room_width_m.toFixed(2)} m` : undefined}
            />
            <DataField
                label="Height"
                value={data.ceiling_height_m ? `${data.ceiling_height_m.toFixed(2)} m` : undefined}
            />
        </div>
        <DataField
            label="Floor Area"
            value={data.floor_area_m2 ? `${data.floor_area_m2.toFixed(2)} m²` : undefined}
            large
        />
        {data.measurement_confidence && (
            <div className="flex items-center gap-2">
                <span className="text-sm text-slate-600 dark:text-slate-400">Confidence:</span>
                <div className="flex-1 bg-gray-200 dark:bg-gray-700 rounded-full h-2">
                    <div
                        className="bg-blue-500 h-2 rounded-full transition-all"
                        style={{ width: `${data.measurement_confidence * 100}%` }}
                    />
                </div>
                <span className="text-sm font-medium text-slate-900 dark:text-white">
                    {(data.measurement_confidence * 100).toFixed(0)}%
                </span>
            </div>
        )}
        {data.detection_method && (
            <DataField label="Detection Method" value={data.detection_method} />
        )}
    </div>
);

const ObjectsSection: React.FC<{ data: ObjectAnalysis[] }> = ({ data }) => (
    <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
        {data.map((obj, index) => (
            <motion.div
                key={index}
                variants={fadeInUp}
                className="p-4 bg-slate-50 dark:bg-slate-700 rounded-lg border border-slate-200 dark:border-slate-600"
            >
                <h4 className="font-semibold text-slate-900 dark:text-white mb-2">{obj.name}</h4>
                <div className="space-y-1 text-sm">
                    {obj.location && <div className="text-slate-600 dark:text-slate-400">📍 {obj.location}</div>}
                    {obj.condition && (
                        <div className="flex items-center gap-2">
                            <ConditionBadge condition={obj.condition} />
                        </div>
                    )}
                    {obj.replacement_cost && (
                        <div className="text-slate-600 dark:text-slate-400">
                            💰 ${obj.replacement_cost.toFixed(2)} CAD
                        </div>
                    )}
                </div>
            </motion.div>
        ))}
    </div>
);

const MaterialsSection: React.FC<{ data: MaterialAnalysis[] }> = ({ data }) => (
    <div className="space-y-3">
        {data.map((material, index) => (
            <motion.div
                key={index}
                variants={fadeInUp}
                className="p-4 bg-slate-50 dark:bg-slate-700 rounded-lg border border-slate-200 dark:border-slate-600"
            >
                <div className="flex items-start justify-between mb-2">
                    <div>
                        <h4 className="font-semibold text-slate-900 dark:text-white">{material.surface}</h4>
                        <p className="text-sm text-slate-600 dark:text-slate-400">
                            {material.material_type} • {material.color}
                        </p>
                    </div>
                    {material.condition && <ConditionBadge condition={material.condition} />}
                </div>
                {material.finish && (
                    <div className="text-sm text-slate-600 dark:text-slate-400 mb-1">
                        Finish: {material.finish}
                    </div>
                )}
                {material.replacement_recommendation && (
                    <div className="mt-2 text-sm text-warning-600 dark:text-warning-400 flex items-center gap-2">
                        <AlertTriangle className="w-4 h-4" />
                        Replacement recommended
                    </div>
                )}
            </motion.div>
        ))}
    </div>
);

const ColorsSection: React.FC<{ data: ColorAnalysis[] }> = ({ data }) => (
    <div className="grid grid-cols-2 md:grid-cols-3 gap-3">
        {data.map((color, index) => (
            <motion.div
                key={index}
                variants={fadeInUp}
                className="p-4 bg-slate-50 dark:bg-slate-700 rounded-lg border border-slate-200 dark:border-slate-600"
            >
                <div className="flex items-center gap-3 mb-2">
                    <div
                        className="w-12 h-12 rounded-lg border-2 border-white dark:border-slate-600 shadow-sm"
                        style={{ backgroundColor: color.hex_code }}
                    />
                    <div className="flex-1">
                        <div className="font-mono text-sm font-semibold text-slate-900 dark:text-white">
                            {color.hex_code}
                        </div>
                        <div className="text-sm text-slate-600 dark:text-slate-400">
                            {color.percentage.toFixed(1)}%
                        </div>
                    </div>
                </div>
                <div className="text-sm text-slate-600 dark:text-slate-400">
                    📍 {color.location}
                </div>
                {color.paint_brand_match && (
                    <div className="mt-2 pt-2 border-t border-slate-200 dark:border-slate-600 text-sm">
                        <div className="font-medium text-slate-900 dark:text-white">
                            {color.paint_brand_match.brand}
                        </div>
                        <div className="text-slate-600 dark:text-slate-400">
                            {color.paint_brand_match.name}
                        </div>
                    </div>
                )}
            </motion.div>
        ))}
    </div>
);

const HazardsSection: React.FC<{ data: HazardAnalysis[] }> = ({ data }) => (
    <div className="space-y-3">
        {data.map((hazard, index) => (
            <motion.div
                key={index}
                variants={fadeInUp}
                className={`p-4 rounded-lg border-2 ${getSeverityStyles(hazard.severity)}`}
            >
                <div className="flex items-start justify-between mb-2">
                    <div className="flex items-center gap-2">
                        <AlertTriangle className="w-5 h-5" />
                        <h4 className="font-semibold">{hazard.type}</h4>
                    </div>
                    <SeverityBadge severity={hazard.severity} />
                </div>
                <p className="text-sm mb-2">{hazard.description}</p>
                <div className="text-sm opacity-75">📍 {hazard.location}</div>
                {hazard.professional_required && (
                    <div className="mt-2 text-sm font-medium">
                        ⚠️ Professional remediation required
                    </div>
                )}
                {hazard.remediation_cost && (
                    <div className="mt-2 text-sm">
                        Estimated cost: ${hazard.remediation_cost.toFixed(2)} CAD
                    </div>
                )}
            </motion.div>
        ))}
    </div>
);

const OpportunitiesSection: React.FC<{ data: OpportunityAnalysis[] }> = ({ data }) => (
    <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
        {data.map((opp, index) => (
            <motion.div
                key={index}
                variants={fadeInUp}
                className="p-4 bg-gradient-to-br from-blue-50 to-purple-50 dark:from-blue-900/20 dark:to-purple-900/20 rounded-lg border border-blue-200 dark:border-blue-700"
            >
                <h4 className="font-semibold text-slate-900 dark:text-white mb-2">
                    {opp.project_name}
                </h4>
                <div className="space-y-2 text-sm">
                    <div className="flex items-center justify-between">
                        <span className="text-slate-600 dark:text-slate-400">ROI</span>
                        {opp.roi_estimate && (
                            <span className="font-semibold text-success-600 dark:text-success-400">
                                +{opp.roi_estimate}%
                            </span>
                        )}
                    </div>
                    <div className="flex items-center justify-between">
                        <span className="text-slate-600 dark:text-slate-400">Cost</span>
                        <span className="font-medium text-slate-900 dark:text-white">
                            ${opp.cost_range.min} - ${opp.cost_range.max} CAD
                        </span>
                    </div>
                    <div className="flex items-center justify-between">
                        <span className="text-slate-600 dark:text-slate-400">Difficulty</span>
                        <DifficultyBadge difficulty={opp.difficulty} />
                    </div>
                    {opp.impact && (
                        <div className="flex items-center justify-between">
                            <span className="text-slate-600 dark:text-slate-400">Impact</span>
                            <ImpactBadge impact={opp.impact} />
                        </div>
                    )}
                </div>
            </motion.div>
        ))}
    </div>
);

// Utility components
const DataField: React.FC<{ label: string; value?: string; badge?: boolean; large?: boolean }> = ({
    label,
    value,
    badge = false,
    large = false
}) => {
    if (!value) return null;

    return (
        <div>
            <div className="text-sm text-slate-600 dark:text-slate-400 mb-1">{label}</div>
            {badge ? (
                <ConditionBadge condition={value as any} />
            ) : (
                <div className={`${large ? 'text-2xl font-bold' : 'text-base font-medium'} text-slate-900 dark:text-white`}>
                    {value}
                </div>
            )}
        </div>
    );
};

const ConditionBadge: React.FC<{ condition: string }> = ({ condition }) => {
    const styles = {
        excellent: 'bg-success-100 text-success-700 dark:bg-success-900/30 dark:text-success-400',
        good: 'bg-info-100 text-info-700 dark:bg-info-900/30 dark:text-info-400',
        fair: 'bg-warning-100 text-warning-700 dark:bg-warning-900/30 dark:text-warning-400',
        poor: 'bg-danger-100 text-danger-700 dark:bg-danger-900/30 dark:text-danger-400'
    };

    return (
        <span className={`px-2 py-1 rounded-full text-xs font-medium ${styles[condition as keyof typeof styles] || styles.fair}`}>
            {condition}
        </span>
    );
};

const SeverityBadge: React.FC<{ severity: string }> = ({ severity }) => {
    const styles = {
        critical: 'bg-danger-500 text-white',
        high: 'bg-warning-500 text-white',
        moderate: 'bg-info-500 text-white',
        low: 'bg-slate-500 text-white'
    };

    return (
        <span className={`px-3 py-1 rounded-full text-xs font-bold uppercase ${styles[severity as keyof typeof styles] || styles.low}`}>
            {severity}
        </span>
    );
};

const DifficultyBadge: React.FC<{ difficulty: string }> = ({ difficulty }) => {
    const styles = {
        beginner: 'bg-success-100 text-success-700 dark:bg-success-900/30 dark:text-success-400',
        intermediate: 'bg-info-100 text-info-700 dark:bg-info-900/30 dark:text-info-400',
        advanced: 'bg-warning-100 text-warning-700 dark:bg-warning-900/30 dark:text-warning-400',
        professional: 'bg-danger-100 text-danger-700 dark:bg-danger-900/30 dark:text-danger-400'
    };

    return (
        <span className={`px-2 py-1 rounded-full text-xs font-medium ${styles[difficulty as keyof typeof styles] || styles.intermediate}`}>
            {difficulty}
        </span>
    );
};

const ImpactBadge: React.FC<{ impact: string }> = ({ impact }) => {
    const styles = {
        low: 'bg-slate-100 text-slate-700 dark:bg-slate-700 dark:text-slate-300',
        medium: 'bg-info-100 text-info-700 dark:bg-info-900/30 dark:text-info-400',
        high: 'bg-success-100 text-success-700 dark:bg-success-900/30 dark:text-success-400'
    };

    return (
        <span className={`px-2 py-1 rounded-full text-xs font-medium ${styles[impact as keyof typeof styles] || styles.medium}`}>
            {impact}
        </span>
    );
};

const getSeverityStyles = (severity: string) => {
    const styles = {
        critical: 'bg-danger-50 border-danger-300 text-danger-900 dark:bg-danger-900/20 dark:border-danger-700 dark:text-danger-200',
        high: 'bg-warning-50 border-warning-300 text-warning-900 dark:bg-warning-900/20 dark:border-warning-700 dark:text-warning-200',
        moderate: 'bg-info-50 border-info-300 text-info-900 dark:bg-info-900/20 dark:border-info-700 dark:text-info-200',
        low: 'bg-slate-50 border-slate-300 text-slate-900 dark:bg-slate-700 dark:border-slate-600 dark:text-slate-200'
    };

    return styles[severity as keyof typeof styles] || styles.low;
};
