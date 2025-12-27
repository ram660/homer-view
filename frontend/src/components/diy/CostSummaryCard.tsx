/**
 * CostSummaryCard - Enhanced cost summary with breakdown and savings
 * 
 * Features:
 * - Total cost with breakdown
 * - DIY vs Professional comparison
 * - Savings calculator
 * - Material cost breakdown
 * - Export to shopping list
 */

import React, { useState } from 'react';
import { DollarSign, TrendingDown, Download, ChevronDown, ChevronUp } from 'lucide-react';

interface CostSummaryCardProps {
    totalCost: number;
    diyCost?: number;
    professionalCost?: number;
    materials?: Array<{
        item: string;
        name?: string;
        quantity: string;
        estimated_cost?: number;
    }>;
}

export const CostSummaryCard: React.FC<CostSummaryCardProps> = ({
    totalCost,
    diyCost,
    professionalCost,
    materials = []
}) => {
    const [showBreakdown, setShowBreakdown] = useState(false);

    const savings = professionalCost && diyCost ? professionalCost - diyCost : 0;
    const savingsPercent = professionalCost && diyCost ? ((savings / professionalCost) * 100).toFixed(0) : 0;

    const exportShoppingList = () => {
        const list = materials
            .map(m => `${m.item || m.name} - ${m.quantity} - $${m.estimated_cost?.toFixed(2) || 'TBD'}`)
            .join('\n');
        
        const blob = new Blob([list], { type: 'text/plain' });
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = 'shopping-list.txt';
        a.click();
        URL.revokeObjectURL(url);
    };

    return (
        <div className="bg-gradient-to-br from-purple-600 to-blue-600 rounded-xl p-6 text-white shadow-lg">
            {/* Main Cost Display */}
            <div className="flex items-center justify-between mb-4">
                <div>
                    <div className="text-sm font-medium opacity-90">Total Estimated Cost</div>
                    <div className="text-4xl font-bold mt-1">${totalCost.toFixed(2)}</div>
                </div>
                <DollarSign className="w-12 h-12 opacity-50" />
            </div>

            {/* DIY vs Professional Comparison */}
            {diyCost && professionalCost && (
                <div className="bg-white/10 rounded-lg p-4 mb-4 backdrop-blur-sm">
                    <div className="grid grid-cols-2 gap-4 mb-3">
                        <div>
                            <div className="text-xs opacity-75">DIY Cost</div>
                            <div className="text-2xl font-bold">${diyCost.toFixed(0)}</div>
                        </div>
                        <div>
                            <div className="text-xs opacity-75">Professional Cost</div>
                            <div className="text-2xl font-bold">${professionalCost.toFixed(0)}</div>
                        </div>
                    </div>
                    <div className="flex items-center gap-2 bg-green-500/20 rounded-lg p-3">
                        <TrendingDown className="w-5 h-5 text-green-300" />
                        <div>
                            <div className="font-bold">Save ${savings.toFixed(0)}</div>
                            <div className="text-xs opacity-90">({savingsPercent}% savings by doing it yourself)</div>
                        </div>
                    </div>
                </div>
            )}

            {/* Material Breakdown Toggle */}
            {materials.length > 0 && (
                <div>
                    <button
                        onClick={() => setShowBreakdown(!showBreakdown)}
                        className="flex items-center justify-between w-full text-left py-2 hover:opacity-80 transition-opacity"
                    >
                        <span className="text-sm font-medium">Material Cost Breakdown ({materials.length} items)</span>
                        {showBreakdown ? <ChevronUp className="w-4 h-4" /> : <ChevronDown className="w-4 h-4" />}
                    </button>

                    {showBreakdown && (
                        <div className="mt-3 space-y-2 max-h-60 overflow-y-auto">
                            {materials.map((material, idx) => (
                                <div key={idx} className="flex items-center justify-between text-sm bg-white/10 rounded p-2">
                                    <div className="flex-1 min-w-0">
                                        <div className="font-medium truncate">{material.item || material.name}</div>
                                        <div className="text-xs opacity-75">{material.quantity}</div>
                                    </div>
                                    <div className="font-bold ml-2">
                                        ${material.estimated_cost?.toFixed(2) || 'TBD'}
                                    </div>
                                </div>
                            ))}
                        </div>
                    )}
                </div>
            )}

            {/* Export Button */}
            {materials.length > 0 && (
                <button
                    onClick={exportShoppingList}
                    className="mt-4 w-full bg-white/20 hover:bg-white/30 rounded-lg py-2 px-4 flex items-center justify-center gap-2 transition-colors"
                >
                    <Download className="w-4 h-4" />
                    <span className="text-sm font-medium">Export Shopping List</span>
                </button>
            )}
        </div>
    );
};

