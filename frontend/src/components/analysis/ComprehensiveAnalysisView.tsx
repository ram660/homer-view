/**
 * ComprehensiveAnalysis Component
 * 
 * Displays comprehensive room analysis results from enhanced prompts:
 * - Dimension Analysis (50+ fields)
 * - Hazard Detection (100+ hazards)
 * - Object Inventory (30-50 objects)
 * - Material Catalog (10-20 materials)
 * - Color Palette (7 colors with paint matches)
 * - Renovation Opportunities
 * - Storage Summary (database metrics)
 */

import React, { useState } from 'react';
import {
    Home, AlertTriangle, Package, Palette, Lightbulb,
    DollarSign, Clock, Wrench, Database, ChevronDown,
    ChevronUp, ExternalLink, Copy, CheckCircle2
} from 'lucide-react';
import type {
    ComprehensiveAnalysisResponse,
    ObjectInventoryItem,
    MaterialCatalogItem,
    RenovationOpportunity
} from '../types/comprehensive-analysis';

interface Props {
    analysis: ComprehensiveAnalysisResponse;
}

export function ComprehensiveAnalysisView({ analysis }: Props) {
    const [expandedSections, setExpandedSections] = useState<Set<string>>(new Set(['summary']));
    const [copiedColor, setCopiedColor] = useState<string | null>(null);

    const toggleSection = (section: string) => {
        const newExpanded = new Set(expandedSections);
        if (newExpanded.has(section)) {
            newExpanded.delete(section);
        } else {
            newExpanded.add(section);
        }
        setExpandedSections(newExpanded);
    };

    const copyToClipboard = async (text: string, id: string) => {
        await navigator.clipboard.writeText(text);
        setCopiedColor(id);
        setTimeout(() => setCopiedColor(null), 2000);
    };

    return (
        <div className="space-y-4">
            {/* Summary Card */}
            <Section
                title="Analysis Summary"
                icon={<Home className="w-5 h-5" />}
                isExpanded={expandedSections.has('summary')}
                onToggle={() => toggleSection('summary')}
            >
                <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                    <Metric
                        label="Objects Detected"
                        value={analysis.summary?.objects_detected || 0}
                        icon={<Package className="w-4 h-4" />}
                    />
                    <Metric
                        label="Materials Found"
                        value={analysis.summary?.materials_cataloged || 0}
                        icon={<Palette className="w-4 h-4" />}
                    />
                    <Metric
                        label="Opportunities"
                        value={analysis.summary?.renovation_opportunities_count || 0}
                        icon={<Lightbulb className="w-4 h-4" />}
                    />
                    <Metric
                        label="Hazards"
                        value={analysis.hazard_analysis.total_hazards}
                        icon={<AlertTriangle className="w-4 h-4" />}
                        highlight={analysis.hazard_analysis.high_severity_count > 0}
                    />
                </div>
            </Section>

            {/* Dimensions */}
            <Section
                title="Room Dimensions"
                icon={<Home className="w-5 h-5" />}
                isExpanded={expandedSections.has('dimensions')}
                onToggle={() => toggleSection('dimensions')}
            >
                <div className="grid grid-cols-2 md:grid-cols-3 gap-4">
                    <DimensionCard
                        label="Width"
                        value={`${analysis.dimension_analysis.dimensions.width_m.toFixed(1)}m`}
                        subValue={`${(analysis.dimension_analysis.dimensions.width_m * 3.281).toFixed(1)}ft`}
                    />
                    <DimensionCard
                        label="Length"
                        value={`${analysis.dimension_analysis.dimensions.length_m.toFixed(1)}m`}
                        subValue={`${(analysis.dimension_analysis.dimensions.length_m * 3.281).toFixed(1)}ft`}
                    />
                    <DimensionCard
                        label="Ceiling Height"
                        value={`${analysis.dimension_analysis.dimensions.ceiling_height_m.toFixed(1)}m`}
                        subValue={`${(analysis.dimension_analysis.dimensions.ceiling_height_m * 3.281).toFixed(1)}ft`}
                    />
                    <DimensionCard
                        label="Floor Area"
                        value={`${analysis.dimension_analysis.dimensions.floor_area_m2.toFixed(1)}m²`}
                        subValue={`${(analysis.dimension_analysis.dimensions.floor_area_m2 * 10.764).toFixed(0)} sq ft`}
                    />
                    <DimensionCard
                        label="Room Type"
                        value={analysis.dimension_analysis.room_type}
                        subValue={`${(analysis.dimension_analysis.confidence * 100).toFixed(0)}% confidence`}
                    />
                    <DimensionCard
                        label="Method"
                        value={analysis.dimension_analysis.method}
                        subValue={analysis.dimension_analysis.reference_objects?.join(', ')}
                    />
                </div>
            </Section>

            {/* Hazards */}
            {analysis.hazard_analysis.total_hazards > 0 && (
                <Section
                    title="Safety Hazards"
                    icon={<AlertTriangle className="w-5 h-5 text-red-500" />}
                    isExpanded={expandedSections.has('hazards')}
                    onToggle={() => toggleSection('hazards')}
                    badge={analysis.hazard_analysis.high_severity_count > 0 ?
                        `${analysis.hazard_analysis.high_severity_count} High` : undefined
                    }
                >
                    <div className="space-y-3">
                        {analysis.hazard_analysis.hazards_identified.map((hazard, idx) => (
                            <HazardCard key={idx} hazard={hazard} />
                        ))}
                    </div>
                </Section>
            )}

            {/* Color Palette */}
            <Section
                title="Color Palette"
                icon={<Palette className="w-5 h-5" />}
                isExpanded={expandedSections.has('colors')}
                onToggle={() => toggleSection('colors')}
            >
                <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
                    {analysis.image_analysis.color_palette.dominant_colors.map((color, idx) => (
                        <ColorCard
                            key={idx}
                            color={color}
                            onCopy={copyToClipboard}
                            isCopied={copiedColor === color.hex_code}
                        />
                    ))}
                </div>
            </Section>

            {/* Objects */}
            <Section
                title="Object Inventory"
                icon={<Package className="w-5 h-5" />}
                isExpanded={expandedSections.has('objects')}
                onToggle={() => toggleSection('objects')}
                badge={`${analysis.image_analysis.object_inventory.length} items`}
            >
                <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-3">
                    {analysis.image_analysis.object_inventory.slice(0, 12).map((obj, idx) => (
                        <ObjectCard key={idx} object={obj} />
                    ))}
                </div>
                {analysis.image_analysis.object_inventory.length > 12 && (
                    <div className="mt-3 text-sm text-gray-500 text-center">
                        +{analysis.image_analysis.object_inventory.length - 12} more objects
                    </div>
                )}
            </Section>

            {/* Materials */}
            <Section
                title="Material Catalog"
                icon={<Wrench className="w-5 h-5" />}
                isExpanded={expandedSections.has('materials')}
                onToggle={() => toggleSection('materials')}
            >
                <div className="space-y-3">
                    {analysis.image_analysis.material_catalog.map((material, idx) => (
                        <MaterialCard key={idx} material={material} />
                    ))}
                </div>
            </Section>

            {/* Renovation Opportunities */}
            <Section
                title="Renovation Opportunities"
                icon={<Lightbulb className="w-5 h-5" />}
                isExpanded={expandedSections.has('opportunities')}
                onToggle={() => toggleSection('opportunities')}
            >
                <div className="space-y-3">
                    {analysis.image_analysis.renovation_opportunities.map((opp, idx) => (
                        <OpportunityCard key={idx} opportunity={opp} />
                    ))}
                </div>
            </Section>

            {/* Storage Summary */}
            {analysis.storage_summary && (
                <Section
                    title="Database Storage"
                    icon={<Database className="w-5 h-5" />}
                    isExpanded={expandedSections.has('storage')}
                    onToggle={() => toggleSection('storage')}
                >
                    <div className="grid grid-cols-2 md:grid-cols-4 gap-3 text-sm">
                        <StorageMetric label="Objects" value={analysis.storage_summary.objects_stored} />
                        <StorageMetric label="Materials" value={analysis.storage_summary.materials_stored} />
                        <StorageMetric label="Colors" value={analysis.storage_summary.colors_stored} />
                        <StorageMetric label="Opportunities" value={analysis.storage_summary.opportunities_stored} />
                        <StorageMetric label="Fixtures" value={analysis.storage_summary.fixtures_stored} />
                        <StorageMetric label="Hazards" value={analysis.storage_summary.hazards_stored} />
                        <StorageMetric
                            label="Total Rows"
                            value={analysis.storage_summary.total_normalized_rows}
                            highlight
                        />
                        <div className="col-span-1 text-gray-500 text-xs pt-2">
                            ID: {analysis.storage_summary.transformation_id.slice(0, 12)}...
                        </div>
                    </div>
                </Section>
            )}
        </div>
    );
}

// Helper Components

function Section({
    title,
    icon,
    children,
    isExpanded,
    onToggle,
    badge
}: {
    title: string;
    icon: React.ReactNode;
    children: React.ReactNode;
    isExpanded: boolean;
    onToggle: () => void;
    badge?: string;
}) {
    return (
        <div className="bg-white rounded-lg shadow-sm border border-gray-200">
            <button
                onClick={onToggle}
                className="w-full px-4 py-3 flex items-center justify-between hover:bg-gray-50 transition-colors"
            >
                <div className="flex items-center gap-2">
                    {icon}
                    <h3 className="font-semibold text-gray-900">{title}</h3>
                    {badge && (
                        <span className="px-2 py-0.5 text-xs bg-blue-100 text-blue-700 rounded-full">
                            {badge}
                        </span>
                    )}
                </div>
                {isExpanded ? <ChevronUp className="w-5 h-5" /> : <ChevronDown className="w-5 h-5" />}
            </button>
            {isExpanded && (
                <div className="px-4 pb-4">
                    {children}
                </div>
            )}
        </div>
    );
}

function Metric({ label, value, icon, highlight }: any) {
    return (
        <div className={`p-3 rounded-lg ${highlight ? 'bg-red-50' : 'bg-gray-50'}`}>
            <div className="flex items-center gap-2 text-gray-600 text-sm mb-1">
                {icon}
                <span>{label}</span>
            </div>
            <div className={`text-2xl font-bold ${highlight ? 'text-red-600' : 'text-gray-900'}`}>
                {value}
            </div>
        </div>
    );
}

function DimensionCard({ label, value, subValue }: any) {
    return (
        <div className="p-3 bg-gray-50 rounded-lg">
            <div className="text-sm text-gray-600">{label}</div>
            <div className="text-lg font-semibold text-gray-900">{value}</div>
            {subValue && <div className="text-xs text-gray-500">{subValue}</div>}
        </div>
    );
}

function HazardCard({ hazard }: { hazard: any }) {
    const severityColors = {
        CRITICAL: 'bg-red-100 text-red-800 border-red-300',
        HIGH: 'bg-orange-100 text-orange-800 border-orange-300',
        MODERATE: 'bg-yellow-100 text-yellow-800 border-yellow-300',
        LOW: 'bg-blue-100 text-blue-800 border-blue-300'
    };

    return (
        <div className={`p-3 rounded-lg border ${severityColors[hazard.severity]}`}>
            <div className="flex items-start justify-between">
                <div className="flex-1">
                    <div className="font-semibold">{hazard.hazard_type}</div>
                    <div className="text-sm mt-1">{hazard.location}</div>
                    <div className="text-sm mt-1">{hazard.visual_evidence}</div>
                    <div className="text-sm mt-2 font-medium">→ {hazard.immediate_action}</div>
                </div>
                <div className="text-xs px-2 py-1 bg-white rounded">
                    {hazard.severity}
                </div>
            </div>
            {hazard.estimated_cost_cad && (
                <div className="mt-2 text-sm">
                    Est. Cost: ${hazard.estimated_cost_cad.toFixed(0)} CAD
                </div>
            )}
        </div>
    );
}

function ColorCard({ color, onCopy, isCopied }: any) {
    return (
        <div className="flex items-center gap-3 p-3 bg-gray-50 rounded-lg">
            <div
                className="w-16 h-16 rounded-lg border-2 border-gray-300 shadow-sm"
                style={{ backgroundColor: color.hex_code }}
            />
            <div className="flex-1">
                <div className="font-medium">{color.color_name}</div>
                <button
                    onClick={() => onCopy(color.hex_code, color.hex_code)}
                    className="flex items-center gap-1 text-sm text-gray-600 hover:text-gray-900"
                >
                    {color.hex_code}
                    {isCopied ? <CheckCircle2 className="w-3 h-3 text-green-600" /> : <Copy className="w-3 h-3" />}
                </button>
                <div className="text-xs text-gray-500">{color.percentage.toFixed(0)}% of image</div>
                {color.benjamin_moore_match && (
                    <div className="text-xs text-gray-500 mt-1">
                        BM: {color.benjamin_moore_match}
                    </div>
                )}
            </div>
        </div>
    );
}

function ObjectCard({ object }: { object: ObjectInventoryItem }) {
    return (
        <div className="p-3 bg-gray-50 rounded-lg">
            <div className="font-medium text-gray-900">{object.name}</div>
            <div className="text-sm text-gray-600">{object.type} • {object.location}</div>
            <div className="flex items-center gap-2 mt-2">
                <span className={`px-2 py-0.5 text-xs rounded-full ${object.condition === 'excellent' ? 'bg-green-100 text-green-700' :
                        object.condition === 'good' ? 'bg-blue-100 text-blue-700' :
                            object.condition === 'fair' ? 'bg-yellow-100 text-yellow-700' :
                                'bg-red-100 text-red-700'
                    }`}>
                    {object.condition}
                </span>
                {object.estimated_value && (
                    <span className="text-xs text-gray-500">${object.estimated_value}</span>
                )}
            </div>
        </div>
    );
}

function MaterialCard({ material }: { material: MaterialCatalogItem }) {
    return (
        <div className="p-3 bg-gray-50 rounded-lg">
            <div className="flex items-start justify-between">
                <div>
                    <div className="font-medium">{material.surface}</div>
                    <div className="text-sm text-gray-600">
                        {material.material} • {material.color} • {material.finish}
                    </div>
                    {material.paint_matches && material.paint_matches.length > 0 && (
                        <div className="mt-2 text-xs text-gray-600">
                            Paint matches:
                            {material.paint_matches.map((match, idx) => (
                                <div key={idx} className="ml-2">
                                    {match.brand} {match.code} - {match.name}
                                </div>
                            ))}
                        </div>
                    )}
                </div>
                {material.estimated_cost_per_m2 && (
                    <div className="text-sm font-medium">
                        ${material.estimated_cost_per_m2}/m²
                    </div>
                )}
            </div>
        </div>
    );
}

function OpportunityCard({ opportunity }: { opportunity: RenovationOpportunity }) {
    const categoryColors = {
        quick_win: 'bg-green-100 text-green-700',
        medium_project: 'bg-blue-100 text-blue-700',
        major_renovation: 'bg-purple-100 text-purple-700',
        layout_change: 'bg-orange-100 text-orange-700'
    };

    return (
        <div className="p-4 bg-gray-50 rounded-lg">
            <div className="flex items-start justify-between">
                <div className="flex-1">
                    <div className="flex items-center gap-2">
                        <span className={`px-2 py-1 text-xs rounded-full ${categoryColors[opportunity.category]}`}>
                            {opportunity.category.replace('_', ' ')}
                        </span>
                        {opportunity.diy_friendly && (
                            <span className="px-2 py-1 text-xs bg-blue-50 text-blue-700 rounded-full">
                                DIY Friendly
                            </span>
                        )}
                    </div>
                    <h4 className="font-semibold mt-2">{opportunity.title}</h4>
                    <p className="text-sm text-gray-600 mt-1">{opportunity.description}</p>
                    <div className="flex items-center gap-4 mt-3 text-sm">
                        <div className="flex items-center gap-1 text-gray-600">
                            <DollarSign className="w-4 h-4" />
                            ${opportunity.estimated_cost.toFixed(0)}
                        </div>
                        <div className="flex items-center gap-1 text-gray-600">
                            <Clock className="w-4 h-4" />
                            {opportunity.estimated_time_hours}h
                        </div>
                        <div className={`px-2 py-0.5 rounded-full text-xs ${opportunity.roi_impact === 'high' ? 'bg-green-100 text-green-700' :
                                opportunity.roi_impact === 'medium' ? 'bg-yellow-100 text-yellow-700' :
                                    'bg-gray-100 text-gray-700'
                            }`}>
                            {opportunity.roi_impact} ROI
                        </div>
                    </div>
                </div>
            </div>
        </div>
    );
}

function StorageMetric({ label, value, highlight }: any) {
    return (
        <div className={`p-2 rounded ${highlight ? 'bg-blue-50' : 'bg-gray-50'}`}>
            <div className="text-xs text-gray-600">{label}</div>
            <div className={`text-lg font-semibold ${highlight ? 'text-blue-700' : 'text-gray-900'}`}>
                {value}
            </div>
        </div>
    );
}
