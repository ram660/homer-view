import React, { useState } from 'react';
import { motion } from 'framer-motion';
import { FileDown, LayoutGrid, Package, DollarSign, Clock, Shield, ShoppingBag } from 'lucide-react';
import MaterialTakeoffTable from '../cost/MaterialTakeoffTable';
import CostBreakdownChart from '../cost/CostBreakdownChart';
import TierComparisonView from '../cost/TierComparisonView';
import SafetyDashboard from '../cost/SafetyDashboard';

interface CostEstimate {
    project_summary?: {
        project_type: string;
        room_type?: string;
        complexity_level: string;
        confidence_level?: string;
        image_limitations?: string;
    };
    spatial_analysis?: {
        reference_anchor_used: string;
        scale_factor: string;
        dimensions: {
            length: string;
            width: string;
            total_area: string;
            calculation_notes?: string;
        };
    };
    material_takeoff?: Array<{
        item_category: string;
        item_name: string;
        specifications?: string;
        quantity_with_waste: string;
        budget_unit_cost: number;
        mid_range_unit_cost: number;
        premium_unit_cost: number;
        waste_factor_applied?: string;
    }>;
    cost_estimates?: {
        budget?: { material_total: string; regional_multiplier_applied?: string };
        mid_range?: { material_total: string };
        premium?: { material_total: string };
        cost_breakdown_notes?: string;
    };
    labor_costs?: {
        diy_option: {
            estimated_hours: number;
            skill_level_required: string;
            time_commitment: string;
            difficulty_rating: string;
            learning_curve: string;
        };
        professional_option: {
            estimated_cost_low: number;
            estimated_cost_high: number;
            contractor_type: string;
        };
    };
    total_project_cost?: {
        budget_diy?: { low: number; high: number; currency: string };
        budget_professional?: { low: number; high: number; currency: string };
        mid_range_professional?: { low: number; high: number; currency: string };
        premium_professional?: { low: number; high: number; currency: string };
    };
    safety_observations?: {
        immediate_hazards: string[] | null;
        potential_issues: string[];
        testing_recommended?: string[];
    };
    product_sourcing?: {
        search_queries: string[];
        suggested_retailers: string;
    };
    timeline_estimate?: {
        diy: string;
        professional: string;
        factors_affecting_timeline?: string[];
    };
    visual_aids?: {
        cost_breakdown_chart?: string;
        timeline_visualization?: string;
        diy_vs_professional?: string;
        budget_planning_guide?: string;
        before_after_transformation?: {
            before_image: string;
            after_image: string;
            transformation_description: string;
            project_type: string;
        };
    };
}

interface Props {
    estimate: CostEstimate;
    onExportPDF: () => void;
}

type Tab = 'overview' | 'materials' | 'costs' | 'labor' | 'safety' | 'shopping';

export default function CostEstimatorResults({ estimate, onExportPDF }: Props) {
    const [activeTab, setActiveTab] = useState<Tab>('overview');

    const tabs: Array<{ id: Tab; label: string; icon: React.ElementType }> = [
        { id: 'overview', label: 'Overview', icon: LayoutGrid },
        { id: 'materials', label: 'Materials', icon: Package },
        { id: 'costs', label: 'Costs', icon: DollarSign },
        { id: 'labor', label: 'Labor & Timeline', icon: Clock },
        { id: 'safety', label: 'Safety', icon: Shield },
        { id: 'shopping', label: 'Shopping', icon: ShoppingBag },
    ];

    const exportCSV = () => {
        if (!estimate.material_takeoff) return;
        
        const headers = ['Item Name', ' Category', 'Specifications', 'Quantity', 'Budget Cost', 'Mid-Range Cost', 'Premium Cost'];
        const rows = estimate.material_takeoff.map(item => [
            item.item_name,
            item.item_category,
            item.specifications || '',
            item.quantity_with_waste,
            `$${item.budget_unit_cost.toFixed(2)}`,
            `$${item.mid_range_unit_cost.toFixed(2)}`,
            `$${item.premium_unit_cost.toFixed(2)}`
        ]);

        const csvContent = [headers.join(','), ...rows.map(row => row.join(','))].join('\n');
        const blob = new Blob([csvContent], { type: 'text/csv' });
        const url = URL.createObjectURL(blob);
        const link = document.createElement('a');
        link.href = url;
        link.download = 'materials_estimate.csv';
        link.click();
        URL.revokeObjectURL(url);
    };

    const createShoppingList = () => {
        if (!estimate.material_takeoff) return;
        
        let content = '🛠️ SHOPPING LIST\n\n';
        content += `Project: ${estimate.project_summary?.project_type || 'Unknown'}\n\n`;
        
        // Group by category
        const byCategory: Record<string, typeof estimate.material_takeoff> = {};
        estimate.material_takeoff.forEach(item => {
            if (!byCategory[item.item_category]) {
                byCategory[item.item_category] = [];
            }
            byCategory[item.item_category].push(item);
        });

        Object.entries(byCategory).forEach(([category, items]) => {
            content += `\n${category.toUpperCase()}\n`;
            content += '─'.repeat(40) + '\n';
            items.forEach(item => {
                content += `☐ ${item.quantity_with_waste} - ${item.item_name}\n`;
                if (item.specifications) {
                    content += `  ${item.specifications}\n`;
                }
            });
        });

        content += `\n\n📍 Suggested Retailers:\n${estimate.product_sourcing?.suggested_retailers || 'N/A'}\n`;

        const blob = new Blob([content], { type: 'text/plain' });
        const url = URL.createObjectURL(blob);
        const link = document.createElement('a');
        link.href = url;
        link.download = 'shopping_list.txt';
        link.click();
        URL.revokeObjectURL(url);
    };

    return (
        <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            className="space-y-6"
        >
            {/* Header with Export */}
            <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4">
                <div>
                    <h2 className="text-3xl font-bold text-gray-800">Cost Estimate Results</h2>
                    {estimate.project_summary && (
                        <p className="text-gray-600 mt-1">{estimate.project_summary.project_type}</p>
                    )}
                </div>
                <button
                    onClick={onExportPDF}
                    className="bg-gradient-to-r from-purple-600 to-pink-600 text-white py-3 px-6 rounded-lg font-semibold hover:shadow-lg transition-all flex items-center gap-2"
                >
                    <FileDown className="w-5 h-5" />
                    Export PDF
                </button>
            </div>

            {/* Tabs */}
            <div className="bg-white rounded-xl shadow-lg overflow-hidden">
                <div className="border-b border-gray-200">
                    <nav className="flex overflow-x-auto">
                        {tabs.map(tab => {
                            const Icon = tab.icon;
                            const isActive = activeTab === tab.id;
                            return (
                                <button
                                    key={tab.id}
                                    onClick={() => setActiveTab(tab.id)}
                                    className={`
                                        flex items-center gap-2 px-6 py-4 text-sm font-semibold whitespace-nowrap
                                        border-b-2 transition-all
                                        ${isActive 
                                            ? 'border-blue-600 text-blue-600 bg-blue-50' 
                                            : 'border-transparent text-gray-600 hover:text-gray-800 hover:bg-gray-50'
                                        }
                                    `}
                                >
                                    <Icon className="w-5 h-5" />
                                    {tab.label}
                                </button>
                            );
                        })}
                    </nav>
                </div>

                <div className="p-6">
                    {activeTab === 'overview' && (
                        <OverviewTab estimate={estimate} />
                    )}
                    {activeTab === 'materials' && estimate.material_takeoff && (
                        <MaterialTakeoffTable 
                            materials={estimate.material_takeoff}
                            onExportCSV={exportCSV}
                            onCreateShoppingList={createShoppingList}
                        />
                    )}
                    {activeTab === 'costs' && (
                        <CostsTab estimate={estimate} />
                    )}
                    {activeTab === 'labor' && (
                        <LaborTimelineTab estimate={estimate} />
                    )}
                    {activeTab === 'safety' && estimate.safety_observations && (
                        <SafetyDashboard safety={estimate.safety_observations} />
                    )}
                    {activeTab === 'shopping' && (
                        <ShoppingTab estimate={estimate} onCreateList={createShoppingList} />
                    )}
                </div>
            </div>
        </motion.div>
    );
}

// Overview Tab Component
function OverviewTab({ estimate }: { estimate: CostEstimate }) {
    return (
        <div className="space-y-6">
            {/* Key Metrics */}
            <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-4">
                {estimate.total_project_cost?.budget_diy && (
                    <div className="bg-gradient-to-br from-green-50 to-green-100 rounded-xl p-6">
                        <div className="text-sm text-green-700 font-semibold mb-1">Total Cost (DIY)</div>
                        <div className="text-2xl font-bold text-green-800">
                            ${estimate.total_project_cost.budget_diy.low.toLocaleString()} - ${estimate.total_project_cost.budget_diy.high.toLocaleString()}
                        </div>
                        <div className="text-xs text-green-600 mt-1">{estimate.total_project_cost.budget_diy.currency}</div>
                    </div>
                )}
                {estimate.spatial_analysis && estimate.spatial_analysis.scale_factor !== 'N/A' && (
                    <div className="bg-gradient-to-br from-blue-50 to-blue-100 rounded-xl p-6">
                        <div className="text-sm text-blue-700 font-semibold mb-1">Project Area</div>
                        <div className="text-2xl font-bold text-blue-800">{estimate.spatial_analysis.dimensions.total_area}</div>
                        <div className="text-xs text-blue-600 mt-1">{estimate.spatial_analysis.reference_anchor_used}</div>
                    </div>
                )}
                {estimate.labor_costs && (
                    <div className="bg-gradient-to-br from-purple-50 to-purple-100 rounded-xl p-6">
                        <div className="text-sm text-purple-700 font-semibold mb-1">Est. Time (DIY)</div>
                        <div className="text-2xl font-bold text-purple-800">{estimate.labor_costs.diy_option.estimated_hours} hrs</div>
                        <div className="text-xs text-purple-600 mt-1">{estimate.labor_costs.diy_option.time_commitment}</div>
                    </div>
                )}
                {estimate.project_summary && (
                    <div className="bg-gradient-to-br from-orange-50 to-orange-100 rounded-xl p-6">
                        <div className="text-sm text-orange-700 font-semibold mb-1">Complexity</div>
                        <div className="text-2xl font-bold text-orange-800">{estimate.project_summary.complexity_level}</div>
                        {estimate.project_summary.confidence_level && (
                            <div className="text-xs text-orange-600 mt-1">Confidence: {estimate.project_summary.confidence_level}</div>
                        )}
                    </div>
                )}
            </div>

            {/* Critical Warnings */}
            {estimate.safety_observations?.immediate_hazards && estimate.safety_observations.immediate_hazards.length > 0 && (
                <div className="bg-red-50 border-2 border-red-400 rounded-xl p-6">
                    <h3 className="text-lg font-bold text-red-800 mb-3 flex items-center gap-2">
                        <Shield className="w-5 h-5" />
                        🚨 Critical Safety Warnings
                    </h3>
                    <ul className="space-y-2">
                        {estimate.safety_observations.immediate_hazards.map((hazard, idx) => (
                            <li key={idx} className="flex items-start gap-2">
                                <span className="text-red-600 font-bold">!</span>
                                <span className="text-red-800">{hazard}</span>
                            </li>
                        ))}
                    </ul>
                </div>
            )}

            {/* Project Summary */}
            {estimate.project_summary && (
                <div className="bg-white border border-gray-200 rounded-xl p-6">
                    <h3 className="text-xl font-bold text-gray-800 mb-4">📋 Project Summary</h3>
                    <div className="grid md:grid-cols-3 gap-4">
                        <div>
                            <div className="text-sm text-gray-600">Project Type</div>
                            <div className="font-semibold text-gray-900">{estimate.project_summary.project_type}</div>
                        </div>
                        <div>
                            <div className="text-sm text-gray-600">Complexity</div>
                            <div className="font-semibold text-gray-900">{estimate.project_summary.complexity_level}</div>
                        </div>
                        {estimate.project_summary.confidence_level && (
                            <div>
                                <div className="text-sm text-gray-600">Confidence</div>
                                <div className="font-semibold text-gray-900">{estimate.project_summary.confidence_level}</div>
                            </div>
                        )}
                    </div>
                    {estimate.project_summary.image_limitations && (
                        <div className="mt-4 bg-yellow-50 border border-yellow-200 rounded-lg p-3">
                            <div className="flex items-start gap-2">
                                <span className="text-yellow-600">⚠️</span>
                                <span className="text-sm text-gray-700">{estimate.project_summary.image_limitations}</span>
                            </div>
                        </div>
                    )}
                </div>
            )}

            {/* Before/After Images */}
            {estimate.visual_aids?.before_after_transformation && 
             typeof estimate.visual_aids.before_after_transformation === 'object' && (
                <div className="bg-white border border-gray-200 rounded-xl p-6">
                    <h3 className="text-xl font-bold text-gray-800 mb-4">📸 Transformation Preview</h3>
                    <p className="text-gray-600 mb-4">{estimate.visual_aids.before_after_transformation.transformation_description}</p>
                    <div className="grid md:grid-cols-2 gap-6">
                        <div>
                            <h4 className="font-semibold text-gray-700 mb-2">Before</h4>
                            <img 
                                src={estimate.visual_aids.before_after_transformation.before_image}
                                alt="Before"
                                className="w-full h-auto rounded-lg border-2 border-gray-200"
                            />
                        </div>
                        <div>
                            <h4 className="font-semibold text-gray-700 mb-2">After</h4>
                            <img 
                                src={estimate.visual_aids.before_after_transformation.after_image}
                                alt="After"
                                className="w-full h-auto rounded-lg border-2 border-blue-300"
                            />
                        </div>
                    </div>
                </div>
            )}
        </div>
    );
}

// Costs Tab Component
function CostsTab({ estimate }: { estimate: CostEstimate }) {
    return (
        <div className="space-y-6">
            {/* Tier Comparison */}
            <TierComparisonView
                budgetDIY={estimate.total_project_cost?.budget_diy}
                budgetProfessional={estimate.total_project_cost?.budget_professional}
                midRangeProfessional={estimate.total_project_cost?.mid_range_professional}
                premiumProfessional={estimate.total_project_cost?.premium_professional}
            />

            {/* Cost Breakdown Charts */}
            {estimate.labor_costs && estimate.material_takeoff && (
                <div className="grid md:grid-cols-3 gap-6">
                    {estimate.cost_estimates?.budget && (
                        <CostBreakdownChart
                            data={{
                                materials: parseFloat(estimate.cost_estimates.budget.material_total.replace(/[^0-9.-]/g, '')),
                                labor: estimate.labor_costs.professional_option.estimated_cost_low,
                                tools: 0,
                                additional: 0
                            }}
                            tier="budget"
                            currency={estimate.total_project_cost?.budget_diy?.currency || 'CAD'}
                        />
                    )}
                    {estimate.cost_estimates?.mid_range && (
                        <CostBreakdownChart
                            data={{
                                materials: parseFloat(estimate.cost_estimates.mid_range.material_total.replace(/[^0-9.-]/g, '')),
                                labor: (estimate.labor_costs.professional_option.estimated_cost_low + estimate.labor_costs.professional_option.estimated_cost_high) / 2,
                                tools: 0,
                                additional: 0
                            }}
                            tier="mid_range"
                            currency={estimate.total_project_cost?.budget_diy?.currency || 'CAD'}
                        />
                    )}
                    {estimate.cost_estimates?.premium && (
                        <CostBreakdownChart
                            data={{
                                materials: parseFloat(estimate.cost_estimates.premium.material_total.replace(/[^0-9.-]/g, '')),
                                labor: estimate.labor_costs.professional_option.estimated_cost_high,
                                tools: 0,
                                additional: 0
                            }}
                            tier="premium"
                            currency={estimate.total_project_cost?.budget_diy?.currency || 'CAD'}
                        />
                    )}
                </div>
            )}
        </div>
    );
}

// Labor & Timeline Tab Component
function LaborTimelineTab({ estimate }: { estimate: CostEstimate }) {
    return (
        <div className="space-y-6">
            {/* DIY vs Professional */}
            {estimate.labor_costs && (
                <div className="grid md:grid-cols-2 gap-6">
                    {/* DIY Section */}
                    <div className="bg-blue-50 rounded-xl p-6 border-2 border-blue-200">
                        <h3 className="text-xl font-bold text-blue-800 mb-4">🔨 DIY Option</h3>
                        <div className="space-y-4">
                            <div>
                                <div className="text-sm text-blue-700 font-semibold">Estimated Time</div>
                                <div className="text-3xl font-bold text-blue-900">{estimate.labor_costs.diy_option.estimated_hours} hours</div>
                                <div className="text-sm text-blue-600">{estimate.labor_costs.diy_option.time_commitment}</div>
                            </div>
                            <div>
                                <div className="text-sm text-blue-700 font-semibold">Skill Level Required</div>
                                <div className="text-lg text-blue-900">{estimate.labor_costs.diy_option.skill_level_required}</div>
                            </div>
                            <div>
                                <div className="text-sm text-blue-700 font-semibold">Difficulty</div>
                                <div className="text-lg text-blue-900">{estimate.labor_costs.diy_option.difficulty_rating}</div>
                            </div>
                            {estimate.labor_costs.diy_option.learning_curve && (
                                <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-3 mt-4">
                                    <div className="text-xs font-semibold text-yellow-800 mb-1">Learning Curve</div>
                                    <p className="text-sm text-gray-700">{estimate.labor_costs.diy_option.learning_curve}</p>
                                </div>
                            )}
                        </div>
                    </div>

                    {/* Professional Section */}
                    <div className="bg-green-50 rounded-xl p-6 border-2 border-green-200">
                        <h3 className="text-xl font-bold text-green-800 mb-4">🏗️ Professional Option</h3>
                        <div className="space-y-4">
                            <div>
                                <div className="text-sm text-green-700 font-semibold">Labor Cost</div>
                                <div className="text-3xl font-bold text-green-900">
                                    ${estimate.labor_costs.professional_option.estimated_cost_low.toLocaleString()} - ${estimate.labor_costs.professional_option.estimated_cost_high.toLocaleString()}
                                </div>
                            </div>
                            <div>
                                <div className="text-sm text-green-700 font-semibold">Contractor Type</div>
                                <div className="text-lg text-green-900">{estimate.labor_costs.professional_option.contractor_type}</div>
                            </div>
                        </div>
                    </div>
                </div>
            )}

            {/* Timeline */}
            {estimate.timeline_estimate && (
                <div className="bg-white border border-gray-200 rounded-xl p-6">
                    <h3 className="text-xl font-bold text-gray-800 mb-4">📅 Project Timeline</h3>
                    <div className="grid md:grid-cols-2 gap-6 mb-4">
                        <div className="bg-blue-50 rounded-lg p-4">
                            <div className="text-sm text-gray-600 mb-1">DIY Timeline</div>
                            <div className="text-2xl font-bold text-blue-600">{estimate.timeline_estimate.diy}</div>
                        </div>
                        <div className="bg-green-50 rounded-lg p-4">
                            <div className="text-sm text-gray-600 mb-1">Professional Timeline</div>
                            <div className="text-2xl font-bold text-green-600">{estimate.timeline_estimate.professional}</div>
                        </div>
                    </div>
                    {estimate.timeline_estimate.factors_affecting_timeline && estimate.timeline_estimate.factors_affecting_timeline.length > 0 && (
                        <div>
                            <h4 className="font-semibold text-gray-700 mb-2">Factors Affecting Timeline</h4>
                            <ul className="space-y-1">
                                {estimate.timeline_estimate.factors_affecting_timeline.map((factor, idx) => (
                                    <li key={idx} className="flex items-start gap-2 text-sm text-gray-700">
                                        <span className="text-blue-500">•</span>
                                        <span>{factor}</span>
                                    </li>
                                ))}
                            </ul>
                        </div>
                    )}
                </div>
            )}
        </div>
    );
}

// Shopping Tab Component
function ShoppingTab({ estimate, onCreateList }: { estimate: CostEstimate; onCreateList: () => void }) {
    return (
        <div className="space-y-6">
            {/* Action Buttons */}
            <div className="flex gap-4">
                <button
                    onClick={onCreateList}
                    className="bg-gradient-to-r from-purple-600 to-pink-600 text-white py-3 px-6 rounded-lg font-semibold hover:shadow-lg transition-all flex items-center gap-2"
                >
                    <ShoppingBag className="w-5 h-5" />
                    Download Shopping List
                </button>
            </div>

            {/* Suggested Retailers */}
            {estimate.product_sourcing?.suggested_retailers && (
                <div className="bg-white border border-gray-200 rounded-xl p-6">
                    <h3 className="text-xl font-bold text-gray-800 mb-3">🏬 Suggested Retailers</h3>
                    <p className="text-gray-700">{estimate.product_sourcing.suggested_retailers}</p>
                </div>
            )}

            {/* Search Queries */}
            {estimate.product_sourcing?.search_queries && estimate.product_sourcing.search_queries.length > 0 && (
                <div className="bg-white border border-gray-200 rounded-xl p-6">
                    <h3 className="text-xl font-bold text-gray-800 mb-4">🔍 Product Search Links</h3>
                    <div className="grid gap-3">
                        {estimate.product_sourcing.search_queries.map((query, idx) => (
                            <a
                                key={idx}
                                href={`https://www.google.com/search?q=${encodeURIComponent(query)}`}
                                target="_blank"
                                rel="noopener noreferrer"
                                className="flex items-center gap-3 bg-blue-50 hover:bg-blue-100 p-4 rounded-lg transition-colors group"
                            >
                                <ShoppingBag className="w-5 h-5 text-blue-600 flex-shrink-0" />
                                <span className="text-blue-700 group-hover:text-blue-900">{query}</span>
                            </a>
                        ))}
                    </div>
                </div>
            )}

            {/* Material Summary by Category */}
            {estimate.material_takeoff && (
                <div className="bg-white border border-gray-200 rounded-xl p-6">
                    <h3 className="text-xl font-bold text-gray-800 mb-4">📦 Materials by Category</h3>
                    {(() => {
                        const byCategory: Record<string, typeof estimate.material_takeoff> = {};
                        estimate.material_takeoff.forEach(item => {
                            if (!byCategory[item.item_category]) {
                                byCategory[item.item_category] = [];
                            }
                            byCategory[item.item_category].push(item);
                        });

                        return Object.entries(byCategory).map(([category, items]) => (
                            <div key={category} className="mb-4 last:mb-0">
                                <h4 className="font-semibold text-gray-700 mb-2">{category}</h4>
                                <ul className="space-y-2 ml-4">
                                    {items.map((item, idx) => (
                                        <li key={idx} className="text-sm text-gray-600 flex items-start gap-2">
                                            <span className="text-blue-500">□</span>
                                            <span>
                                                {item.quantity_with_waste} - {item.item_name}
                                                {item.specifications && <span className="text-gray-500 text-xs ml-2">({item.specifications})</span>}
                                            </span>
                                        </li>
                                    ))}
                                </ul>
                            </div>
                        ));
                    })()}
                </div>
            )}
        </div>
    );
}
