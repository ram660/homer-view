/**
 * MaterialCardWithCode - Enhanced material card with code execution display
 * 
 * Features:
 * - Material details (name, quantity, cost)
 * - Expandable Python code view
 * - Execution results display
 * - Supplier links with web search results
 * - Calculation method indicator
 */

import React, { useState } from 'react';
import { Code, ChevronDown, ChevronUp, CheckCircle, ExternalLink, ShoppingCart, DollarSign, Clock } from 'lucide-react';

interface MaterialCardProps {
    material: {
        item: string;
        name?: string;
        quantity: string;
        purpose?: string;
        estimated_cost?: number;
        calculation_code?: string;
        calculation_result?: string;
        calculation_method?: string;
        actual_price_range?: {
            min?: number;
            max?: number;
            avg?: number;
        };
        supplier_links?: Array<{
            name: string;
            url: string;
            price?: number;
            in_stock?: boolean;
        }>;
        price_sources?: Array<{
            retailer: string;
            url: string;
            price: number;
            timestamp?: string;
        }>;
        last_price_update?: string;
        availability?: string;
    };
    index: number;
}

export const MaterialCardWithCode: React.FC<MaterialCardProps> = ({ material, index }) => {
    const [showCode, setShowCode] = useState(false);
    const [showSuppliers, setShowSuppliers] = useState(false);
    const [showPriceSources, setShowPriceSources] = useState(false);

    const materialName = material.item || material.name || 'Unknown Material';
    const hasCodeExecution = material.calculation_code && material.calculation_code.trim().length > 0;
    const hasSuppliers = (material.supplier_links && material.supplier_links.length > 0) ||
        (material.price_sources && material.price_sources.length > 0);
    const hasPriceSources = material.price_sources && material.price_sources.length > 0;
    const hasPriceRange = material.actual_price_range &&
        (material.actual_price_range.min || material.actual_price_range.max || material.actual_price_range.avg);

    const formatTimestamp = (timestamp?: string) => {
        if (!timestamp) return 'Recently';
        try {
            const date = new Date(timestamp);
            const now = new Date();
            const diffMs = now.getTime() - date.getTime();
            const diffMins = Math.floor(diffMs / 60000);

            if (diffMins < 60) return `${diffMins}m ago`;
            if (diffMins < 1440) return `${Math.floor(diffMins / 60)}h ago`;
            return `${Math.floor(diffMins / 1440)}d ago`;
        } catch {
            return 'Recently';
        }
    };

    return (
        <div className="border border-gray-200 rounded-lg p-4 space-y-3 bg-white hover:shadow-md transition-shadow">
            {/* Material Header */}
            <div className="flex items-start justify-between">
                <div className="flex-1">
                    <div className="font-semibold text-gray-900">{materialName}</div>
                    <div className="text-sm text-gray-600 mt-1">
                        Quantity: {material.quantity}
                    </div>
                    {material.purpose && (
                        <div className="text-sm text-gray-500 mt-1 italic">
                            {material.purpose}
                        </div>
                    )}
                </div>
                <div className="text-right">
                    {hasPriceRange ? (
                        <div>
                            <div className="text-lg font-bold text-gray-900">
                                ${material.actual_price_range!.avg?.toFixed(2) || material.actual_price_range!.min?.toFixed(2)}
                            </div>
                            {material.actual_price_range!.min && material.actual_price_range!.max && (
                                <div className="text-xs text-gray-500">
                                    ${material.actual_price_range!.min.toFixed(2)} - ${material.actual_price_range!.max.toFixed(2)}
                                </div>
                            )}
                            {material.last_price_update && (
                                <div className="text-xs text-gray-400 flex items-center gap-1 justify-end mt-1">
                                    <Clock className="w-3 h-3" />
                                    {formatTimestamp(material.last_price_update)}
                                </div>
                            )}
                        </div>
                    ) : material.estimated_cost ? (
                        <div className="text-lg font-bold text-gray-900">
                            ${material.estimated_cost.toFixed(2)}
                        </div>
                    ) : null}
                    {material.calculation_method && (
                        <div className="text-xs text-gray-500 mt-1">
                            {material.calculation_method === 'code_execution' ? (
                                <span className="bg-green-100 text-green-700 px-2 py-0.5 rounded-full">
                                    ✓ Code Verified
                                </span>
                            ) : (
                                <span className="bg-blue-100 text-blue-700 px-2 py-0.5 rounded-full">
                                    AI Estimate
                                </span>
                            )}
                        </div>
                    )}
                    {material.availability && material.availability !== 'Unknown' && (
                        <div className="text-xs mt-1">
                            {material.availability === 'Available' ? (
                                <span className="bg-green-100 text-green-700 px-2 py-0.5 rounded-full">
                                    ✓ In Stock
                                </span>
                            ) : material.availability === 'Limited' ? (
                                <span className="bg-yellow-100 text-yellow-700 px-2 py-0.5 rounded-full">
                                    ⚠ Limited
                                </span>
                            ) : (
                                <span className="bg-red-100 text-red-700 px-2 py-0.5 rounded-full">
                                    ✗ Out of Stock
                                </span>
                            )}
                        </div>
                    )}
                </div>
            </div>

            {/* Code Execution Section */}
            {hasCodeExecution && (
                <div className="border-t border-gray-200 pt-3">
                    <button
                        onClick={() => setShowCode(!showCode)}
                        className="flex items-center gap-2 text-sm text-blue-600 hover:text-blue-700 font-medium"
                    >
                        <Code className="w-4 h-4" />
                        {showCode ? 'Hide' : 'Show'} Calculation Code
                        {showCode ? <ChevronUp className="w-4 h-4" /> : <ChevronDown className="w-4 h-4" />}
                    </button>

                    {showCode && (
                        <div className="mt-3 space-y-2">
                            <div className="bg-gray-900 rounded-lg p-3 overflow-x-auto">
                                <div className="text-xs text-green-400 mb-2 font-mono">
                                    # Python Code (executed by Gemini 2.5 Flash)
                                </div>
                                <pre className="text-xs text-gray-100 font-mono whitespace-pre-wrap">
                                    {material.calculation_code}
                                </pre>
                            </div>
                            {material.calculation_result && (
                                <div className="bg-blue-50 rounded-lg p-3">
                                    <div className="text-xs text-blue-600 font-medium mb-1">
                                        Execution Result:
                                    </div>
                                    <div className="text-sm text-gray-900 font-mono">
                                        {material.calculation_result}
                                    </div>
                                </div>
                            )}
                            <div className="flex items-center gap-2 text-xs text-gray-600">
                                <CheckCircle className="w-3 h-3 text-green-600" />
                                Calculated using Gemini Code Execution for accuracy
                            </div>
                        </div>
                    )}
                </div>
            )}

            {/* Price Sources Section (Google Search Results) */}
            {hasPriceSources && (
                <div className="border-t border-gray-200 pt-3">
                    <button
                        onClick={() => setShowPriceSources(!showPriceSources)}
                        className="flex items-center gap-2 text-sm text-green-600 hover:text-green-700 font-medium"
                    >
                        <DollarSign className="w-4 h-4" />
                        {showPriceSources ? 'Hide' : 'Show'} Verified Pricing ({material.price_sources!.length} sources)
                        {showPriceSources ? <ChevronUp className="w-4 h-4" /> : <ChevronDown className="w-4 h-4" />}
                    </button>

                    {showPriceSources && (
                        <div className="mt-3 space-y-2">
                            <div className="text-xs text-gray-500 mb-2 flex items-center gap-1">
                                <CheckCircle className="w-3 h-3 text-green-600" />
                                Prices verified with Google Search grounding
                            </div>
                            {material.price_sources!.map((source, idx) => (
                                <a
                                    key={idx}
                                    href={source.url}
                                    target="_blank"
                                    rel="noopener noreferrer"
                                    className="flex items-center justify-between p-3 bg-gradient-to-r from-green-50 to-blue-50 rounded-lg hover:from-green-100 hover:to-blue-100 transition-colors border border-green-200"
                                >
                                    <div className="flex-1">
                                        <div className="text-sm font-semibold text-gray-900">{source.retailer}</div>
                                        {source.timestamp && (
                                            <div className="text-xs text-gray-500 flex items-center gap-1 mt-1">
                                                <Clock className="w-3 h-3" />
                                                Updated {formatTimestamp(source.timestamp)}
                                            </div>
                                        )}
                                    </div>
                                    <div className="flex items-center gap-2">
                                        <div className="text-lg font-bold text-green-700">
                                            ${source.price.toFixed(2)}
                                        </div>
                                        <ExternalLink className="w-4 h-4 text-gray-600" />
                                    </div>
                                </a>
                            ))}
                        </div>
                    )}
                </div>
            )}

            {/* Supplier Links Section */}
            {hasSuppliers && !hasPriceSources && (
                <div className="border-t border-gray-200 pt-3">
                    <button
                        onClick={() => setShowSuppliers(!showSuppliers)}
                        className="flex items-center gap-2 text-sm text-purple-600 hover:text-purple-700 font-medium"
                    >
                        <ShoppingCart className="w-4 h-4" />
                        {showSuppliers ? 'Hide' : 'Show'} Where to Buy
                        {showSuppliers ? <ChevronUp className="w-4 h-4" /> : <ChevronDown className="w-4 h-4" />}
                    </button>

                    {showSuppliers && (
                        <div className="mt-3 space-y-2">
                            {material.supplier_links && material.supplier_links.map((supplier, idx) => (
                                <a
                                    key={idx}
                                    href={supplier.url}
                                    target="_blank"
                                    rel="noopener noreferrer"
                                    className="flex items-center justify-between p-2 bg-gray-50 rounded hover:bg-gray-100 transition-colors"
                                >
                                    <div className="flex-1">
                                        <span className="text-sm font-medium text-gray-900">{supplier.name}</span>
                                        {supplier.price && (
                                            <div className="text-xs text-gray-600 mt-1">
                                                ${supplier.price.toFixed(2)}
                                            </div>
                                        )}
                                    </div>
                                    <div className="flex items-center gap-2">
                                        {supplier.in_stock && (
                                            <span className="text-xs bg-green-100 text-green-700 px-2 py-0.5 rounded-full">
                                                In Stock
                                            </span>
                                        )}
                                        <ExternalLink className="w-4 h-4 text-gray-600" />
                                    </div>
                                </a>
                            ))}
                        </div>
                    )}
                </div>
            )}
        </div>
    );
};

