/**
 * AnalysisCards Component
 * Modern, information-dense cards for displaying transformation analysis
 * Includes cost breakdown, materials, objects inventory, and spatial data
 */

import React, { useState } from 'react';
import {
    DollarSign,
    Palette,
    Package,
    Ruler,
    AlertTriangle,
    ChevronDown,
    ChevronUp,
    ExternalLink,
    ShoppingBag,
    Youtube,
    TrendingUp,
    Clock,
    Hammer
} from 'lucide-react';

export interface Material {
    name: string;
    quantity: number;
    unit: string;
    unit_cost_cad: number;
    total_cost_cad: number;
    search_links?: {
        home_depot?: string;
        lowes?: string;
        amazon?: string;
    };
}

export interface DetectedObject {
    name: string;
    location: string;
    condition: string;
    material?: string;
    estimated_value?: number;
}

export interface CostAnalysis {
    materials: Material[];
    total_material_cost: number;
    estimated_labor_hours: number;
    total_labor_cost: number;
    total_project_cost: number;
}

export interface SpatialAnalysis {
    room_type: string;
    dimensions?: {
        width_m: number;
        length_m: number;
        ceiling_height_m: number;
        floor_area_m2: number;
    };
}

export interface Tutorial {
    title: string;
    url: string;
    duration?: string;
    thumbnail?: string;
}

interface AnalysisCardsProps {
    costAnalysis?: any;
    spatialAnalysis?: SpatialAnalysis;
    objects?: DetectedObject[];
    tutorials?: Tutorial[];
}

export const AnalysisCards: React.FC<AnalysisCardsProps> = ({
    costAnalysis,
    spatialAnalysis,
    objects = [],
    tutorials = []
}) => {
    const [expandedSections, setExpandedSections] = useState<Set<string>>(new Set(['cost']));

    const toggleSection = (section: string) => {
        setExpandedSections(prev => {
            const next = new Set(prev);
            if (next.has(section)) {
                next.delete(section);
            } else {
                next.add(section);
            }
            return next;
        });
    };

    const formatCurrency = (value: unknown) => {
        const n = typeof value === 'number' ? value : Number(value);
        const safe = Number.isFinite(n) ? n : 0;
        return `$${safe.toLocaleString('en-CA', { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`;
    };

    // Normalize cost analysis across different shapes used in the app.
    const normalizedCost = React.useMemo(() => {
        if (!costAnalysis) return null;

        const materialsFromLegacy = Array.isArray(costAnalysis.materials) ? costAnalysis.materials : null;
        const materialsFromNew = Array.isArray(costAnalysis.materials_needed)
            ? costAnalysis.materials_needed.map((m: any) => ({
                name: m.material ?? m.name ?? 'Material',
                quantity: Number(m.quantity ?? 0),
                unit: m.unit ?? 'unit',
                unit_cost_cad: Number(m.cost_per_unit ?? m.unit_cost_cad ?? m.unit_cost ?? 0),
                total_cost_cad: Number(m.total_cost ?? m.total_cost_cad ?? 0),
            }))
            : null;

        const materials = materialsFromLegacy || materialsFromNew || [];

        const costSummary = costAnalysis.cost_summary || {};

        const total_material_cost = costAnalysis.total_material_cost ?? costSummary.materials_total ?? 0;
        const total_labor_cost = costAnalysis.total_labor_cost ?? costSummary.labor_total ?? 0;
        const total_project_cost =
            costAnalysis.total_project_cost ??
            costSummary.most_likely ??
            costSummary.total_min ??
            costSummary.total_max ??
            (Number(total_material_cost) + Number(total_labor_cost));

        const estimated_labor_hours =
            costAnalysis.estimated_labor_hours ??
            (Array.isArray(costAnalysis.labor_breakdown)
                ? costAnalysis.labor_breakdown.reduce((sum: number, item: any) => sum + Number(item?.hours ?? 0), 0)
                : 0);

        return {
            materials,
            total_material_cost: Number(total_material_cost) || 0,
            estimated_labor_hours: Number(estimated_labor_hours) || 0,
            total_labor_cost: Number(total_labor_cost) || 0,
            total_project_cost: Number(total_project_cost) || 0,
        } as CostAnalysis;
    }, [costAnalysis]);

    const formatDimension = (value: number, unit: string = 'm') => {
        return `${value.toFixed(2)}${unit}`;
    };

    if (!normalizedCost && !spatialAnalysis && objects.length === 0) {
        return null;
    }

    return (
        <div className="space-y-4">
            {/* Cost Breakdown Card */}
            {normalizedCost && (
                <div className="bg-white rounded-lg border border-gray-200 shadow-sm overflow-hidden">
                    <button
                        onClick={() => toggleSection('cost')}
                        className="w-full px-6 py-4 flex items-center justify-between hover:bg-gray-50 transition-colors"
                    >
                        <div className="flex items-center gap-3">
                            <div className="w-10 h-10 rounded-lg bg-green-100 flex items-center justify-center">
                                <DollarSign className="w-5 h-5 text-green-600" />
                            </div>
                            <div className="text-left">
                                <h3 className="text-lg font-semibold text-gray-900">Cost Analysis</h3>
                                <p className="text-sm text-gray-500">
                                    Total: {formatCurrency(normalizedCost.total_project_cost)}
                                </p>
                            </div>
                        </div>
                        {expandedSections.has('cost') ? (
                            <ChevronUp className="w-5 h-5 text-gray-400" />
                        ) : (
                            <ChevronDown className="w-5 h-5 text-gray-400" />
                        )}
                    </button>

                    {expandedSections.has('cost') && (
                        <div className="px-6 pb-6 border-t border-gray-100">
                            {/* Cost Summary */}
                            <div className="grid grid-cols-3 gap-4 mb-6 mt-4">
                                <div className="bg-blue-50 rounded-lg p-4">
                                    <div className="text-sm text-blue-600 font-medium mb-1">Materials</div>
                                    <div className="text-2xl font-bold text-blue-900">
                                        {formatCurrency(normalizedCost.total_material_cost)}
                                    </div>
                                </div>
                                <div className="bg-purple-50 rounded-lg p-4">
                                    <div className="text-sm text-purple-600 font-medium mb-1">Labor</div>
                                    <div className="text-2xl font-bold text-purple-900">
                                        {formatCurrency(normalizedCost.total_labor_cost)}
                                    </div>
                                    <div className="text-xs text-purple-600 mt-1">
                                        {normalizedCost.estimated_labor_hours} hours
                                    </div>
                                </div>
                                <div className="bg-green-50 rounded-lg p-4">
                                    <div className="text-sm text-green-600 font-medium mb-1">Total</div>
                                    <div className="text-2xl font-bold text-green-900">
                                        {formatCurrency(normalizedCost.total_project_cost)}
                                    </div>
                                </div>
                            </div>

                            {/* Materials List */}
                            <div className="space-y-3">
                                <h4 className="text-sm font-semibold text-gray-900 flex items-center gap-2">
                                    <Package className="w-4 h-4" />
                                    Materials Breakdown
                                </h4>
                                {normalizedCost.materials.map((material, index) => (
                                    <div
                                        key={index}
                                        className="bg-gray-50 rounded-lg p-4 hover:bg-gray-100 transition-colors"
                                    >
                                        <div className="flex items-start justify-between mb-2">
                                            <div className="flex-1">
                                                <h5 className="font-medium text-gray-900">{material.name}</h5>
                                                <p className="text-sm text-gray-600 mt-1">
                                                    {material.quantity} {material.unit} × {formatCurrency(material.unit_cost_cad)}
                                                </p>
                                            </div>
                                            <div className="text-right">
                                                <div className="text-lg font-bold text-gray-900">
                                                    {formatCurrency(material.total_cost_cad)}
                                                </div>
                                            </div>
                                        </div>

                                        {/* Retailer Links */}
                                        {material.search_links && (
                                            <div className="flex items-center gap-2 mt-3 pt-3 border-t border-gray-200">
                                                <ShoppingBag className="w-4 h-4 text-gray-400" />
                                                <span className="text-xs text-gray-500 mr-2">Shop:</span>
                                                {material.search_links.home_depot && (
                                                    <a
                                                        href={material.search_links.home_depot}
                                                        target="_blank"
                                                        rel="noopener noreferrer"
                                                        className="text-xs px-2 py-1 bg-orange-100 text-orange-700 rounded hover:bg-orange-200 transition-colors"
                                                    >
                                                        Home Depot
                                                    </a>
                                                )}
                                                {material.search_links.lowes && (
                                                    <a
                                                        href={material.search_links.lowes}
                                                        target="_blank"
                                                        rel="noopener noreferrer"
                                                        className="text-xs px-2 py-1 bg-blue-100 text-blue-700 rounded hover:bg-blue-200 transition-colors"
                                                    >
                                                        Lowe's
                                                    </a>
                                                )}
                                                {material.search_links.amazon && (
                                                    <a
                                                        href={material.search_links.amazon}
                                                        target="_blank"
                                                        rel="noopener noreferrer"
                                                        className="text-xs px-2 py-1 bg-yellow-100 text-yellow-700 rounded hover:bg-yellow-200 transition-colors"
                                                    >
                                                        Amazon
                                                    </a>
                                                )}
                                            </div>
                                        )}
                                    </div>
                                ))}
                            </div>

                            {/* Labor Estimate */}
                            <div className="mt-6 pt-6 border-t border-gray-200">
                                <div className="flex items-center justify-between">
                                    <div className="flex items-center gap-2">
                                        <Clock className="w-4 h-4 text-gray-500" />
                                        <span className="text-sm text-gray-600">Estimated Time</span>
                                    </div>
                                    <span className="font-semibold text-gray-900">
                                        {costAnalysis.estimated_labor_hours} hours
                                    </span>
                                </div>
                                <div className="flex items-center justify-between mt-2">
                                    <div className="flex items-center gap-2">
                                        <Hammer className="w-4 h-4 text-gray-500" />
                                        <span className="text-sm text-gray-600">Labor Cost</span>
                                    </div>
                                    <span className="font-semibold text-gray-900">
                                        {formatCurrency(costAnalysis.total_labor_cost)}
                                    </span>
                                </div>
                            </div>
                        </div>
                    )}
                </div>
            )}

            {/* Spatial Analysis Card */}
            {spatialAnalysis?.dimensions && (
                <div className="bg-white rounded-lg border border-gray-200 shadow-sm overflow-hidden">
                    <button
                        onClick={() => toggleSection('spatial')}
                        className="w-full px-6 py-4 flex items-center justify-between hover:bg-gray-50 transition-colors"
                    >
                        <div className="flex items-center gap-3">
                            <div className="w-10 h-10 rounded-lg bg-blue-100 flex items-center justify-center">
                                <Ruler className="w-5 h-5 text-blue-600" />
                            </div>
                            <div className="text-left">
                                <h3 className="text-lg font-semibold text-gray-900">Room Dimensions</h3>
                                <p className="text-sm text-gray-500 capitalize">
                                    {spatialAnalysis.room_type} • {formatDimension(spatialAnalysis.dimensions.floor_area_m2)} m²
                                </p>
                            </div>
                        </div>
                        {expandedSections.has('spatial') ? (
                            <ChevronUp className="w-5 h-5 text-gray-400" />
                        ) : (
                            <ChevronDown className="w-5 h-5 text-gray-400" />
                        )}
                    </button>

                    {expandedSections.has('spatial') && (
                        <div className="px-6 pb-6 border-t border-gray-100">
                            <div className="grid grid-cols-2 gap-4 mt-4">
                                <div className="bg-gray-50 rounded-lg p-4">
                                    <div className="text-sm text-gray-600 mb-1">Width</div>
                                    <div className="text-xl font-bold text-gray-900">
                                        {formatDimension(spatialAnalysis.dimensions.width_m)}
                                    </div>
                                </div>
                                <div className="bg-gray-50 rounded-lg p-4">
                                    <div className="text-sm text-gray-600 mb-1">Length</div>
                                    <div className="text-xl font-bold text-gray-900">
                                        {formatDimension(spatialAnalysis.dimensions.length_m)}
                                    </div>
                                </div>
                                <div className="bg-gray-50 rounded-lg p-4">
                                    <div className="text-sm text-gray-600 mb-1">Height</div>
                                    <div className="text-xl font-bold text-gray-900">
                                        {formatDimension(spatialAnalysis.dimensions.ceiling_height_m)}
                                    </div>
                                </div>
                                <div className="bg-gray-50 rounded-lg p-4">
                                    <div className="text-sm text-gray-600 mb-1">Floor Area</div>
                                    <div className="text-xl font-bold text-gray-900">
                                        {formatDimension(spatialAnalysis.dimensions.floor_area_m2)} m²
                                    </div>
                                </div>
                            </div>
                        </div>
                    )}
                </div>
            )}

            {/* Detected Objects Card */}
            {objects.length > 0 && (
                <div className="bg-white rounded-lg border border-gray-200 shadow-sm overflow-hidden">
                    <button
                        onClick={() => toggleSection('objects')}
                        className="w-full px-6 py-4 flex items-center justify-between hover:bg-gray-50 transition-colors"
                    >
                        <div className="flex items-center gap-3">
                            <div className="w-10 h-10 rounded-lg bg-purple-100 flex items-center justify-center">
                                <Package className="w-5 h-5 text-purple-600" />
                            </div>
                            <div className="text-left">
                                <h3 className="text-lg font-semibold text-gray-900">Detected Objects</h3>
                                <p className="text-sm text-gray-500">{objects.length} items identified</p>
                            </div>
                        </div>
                        {expandedSections.has('objects') ? (
                            <ChevronUp className="w-5 h-5 text-gray-400" />
                        ) : (
                            <ChevronDown className="w-5 h-5 text-gray-400" />
                        )}
                    </button>

                    {expandedSections.has('objects') && (
                        <div className="px-6 pb-6 border-t border-gray-100">
                            <div className="space-y-2 mt-4">
                                {objects.map((obj, index) => (
                                    <div key={index} className="bg-gray-50 rounded-lg p-3 hover:bg-gray-100 transition-colors">
                                        <div className="flex items-center justify-between">
                                            <div>
                                                <h5 className="font-medium text-gray-900">{obj.name}</h5>
                                                <p className="text-sm text-gray-600">
                                                    {obj.location} • <span className="capitalize">{obj.condition}</span>
                                                </p>
                                            </div>
                                            {obj.estimated_value && (
                                                <span className="text-sm font-semibold text-gray-700">
                                                    {formatCurrency(obj.estimated_value)}
                                                </span>
                                            )}
                                        </div>
                                    </div>
                                ))}
                            </div>
                        </div>
                    )}
                </div>
            )}

            {/* DIY Tutorials Card */}
            {tutorials.length > 0 && (
                <div className="bg-white rounded-lg border border-gray-200 shadow-sm overflow-hidden">
                    <button
                        onClick={() => toggleSection('tutorials')}
                        className="w-full px-6 py-4 flex items-center justify-between hover:bg-gray-50 transition-colors"
                    >
                        <div className="flex items-center gap-3">
                            <div className="w-10 h-10 rounded-lg bg-red-100 flex items-center justify-center">
                                <Youtube className="w-5 h-5 text-red-600" />
                            </div>
                            <div className="text-left">
                                <h3 className="text-lg font-semibold text-gray-900">DIY Tutorials</h3>
                                <p className="text-sm text-gray-500">{tutorials.length} helpful videos</p>
                            </div>
                        </div>
                        {expandedSections.has('tutorials') ? (
                            <ChevronUp className="w-5 h-5 text-gray-400" />
                        ) : (
                            <ChevronDown className="w-5 h-5 text-gray-400" />
                        )}
                    </button>

                    {expandedSections.has('tutorials') && (
                        <div className="px-6 pb-6 border-t border-gray-100">
                            <div className="space-y-3 mt-4">
                                {tutorials.map((tutorial, index) => (
                                    <a
                                        key={index}
                                        href={tutorial.url}
                                        target="_blank"
                                        rel="noopener noreferrer"
                                        className="flex items-center gap-3 bg-gray-50 rounded-lg p-3 hover:bg-gray-100 transition-colors group"
                                    >
                                        {tutorial.thumbnail ? (
                                            <img
                                                src={tutorial.thumbnail}
                                                alt={tutorial.title}
                                                className="w-20 h-14 object-cover rounded"
                                            />
                                        ) : (
                                            <div className="w-20 h-14 bg-gray-200 rounded flex items-center justify-center">
                                                <Youtube className="w-6 h-6 text-gray-400" />
                                            </div>
                                        )}
                                        <div className="flex-1">
                                            <h5 className="font-medium text-gray-900 group-hover:text-purple-600 transition-colors">
                                                {tutorial.title}
                                            </h5>
                                            {tutorial.duration && (
                                                <p className="text-sm text-gray-500 mt-1">{tutorial.duration}</p>
                                            )}
                                        </div>
                                        <ExternalLink className="w-4 h-4 text-gray-400 group-hover:text-purple-600 transition-colors" />
                                    </a>
                                ))}
                            </div>
                        </div>
                    )}
                </div>
            )}
        </div>
    );
};
