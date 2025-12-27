/**
 * Material Editor
 * Edit materials inline with live cost recalculation
 * Supports material swapping, quantity adjustments, and alternative suggestions
 */

import { motion, AnimatePresence } from 'framer-motion';
import { useState, useEffect } from 'react';
import {
    Edit3,
    Check,
    X,
    TrendingUp,
    TrendingDown,
    Sparkles,
    Leaf,
    DollarSign,
    AlertCircle
} from 'lucide-react';
import { fadeInUp, scaleIn } from '../../styles/animations';

export interface Material {
    id: string;
    name: string;
    category: string;
    quantity: number;
    unit: string;
    unit_cost_cad: number;
    total_cost_cad: number;
    sustainability_score?: number;
    alternatives?: MaterialAlternative[];
    editable?: boolean;
}

export interface MaterialAlternative {
    name: string;
    unit_cost_cad: number;
    cost_difference: number;
    sustainability_score?: number;
    pros?: string[];
    cons?: string[];
}

export interface MaterialEditorProps {
    materials: Material[];
    onMaterialUpdate?: (materialId: string, updates: Partial<Material>) => void;
    onTotalCostChange?: (oldCost: number, newCost: number) => void;
    showAlternatives?: boolean;
    allowQuantityEdit?: boolean;
}

export const MaterialEditor: React.FC<MaterialEditorProps> = ({
    materials,
    onMaterialUpdate,
    onTotalCostChange,
    showAlternatives = true,
    allowQuantityEdit = true
}) => {
    const [editingId, setEditingId] = useState<string | null>(null);
    const [localMaterials, setLocalMaterials] = useState<Material[]>(materials);
    const [expandedAlternatives, setExpandedAlternatives] = useState<Set<string>>(new Set());

    useEffect(() => {
        setLocalMaterials(materials);
    }, [materials]);

    const totalCost = localMaterials.reduce((sum, m) => sum + m.total_cost_cad, 0);

    const handleQuantityChange = (materialId: string, newQuantity: number) => {
        const material = localMaterials.find(m => m.id === materialId);
        if (!material) return;

        const oldTotal = totalCost;
        const updatedMaterials = localMaterials.map(m => {
            if (m.id === materialId) {
                const total = newQuantity * m.unit_cost_cad;
                return { ...m, quantity: newQuantity, total_cost_cad: total };
            }
            return m;
        });

        setLocalMaterials(updatedMaterials);

        const newTotal = updatedMaterials.reduce((sum, m) => sum + m.total_cost_cad, 0);
        onTotalCostChange?.(oldTotal, newTotal);
        onMaterialUpdate?.(materialId, { quantity: newQuantity, total_cost_cad: newQuantity * material.unit_cost_cad });
    };

    const handleMaterialSwap = (materialId: string, alternative: MaterialAlternative) => {
        const material = localMaterials.find(m => m.id === materialId);
        if (!material) return;

        const oldTotal = totalCost;
        const updatedMaterials = localMaterials.map(m => {
            if (m.id === materialId) {
                const total = m.quantity * alternative.unit_cost_cad;
                return {
                    ...m,
                    name: alternative.name,
                    unit_cost_cad: alternative.unit_cost_cad,
                    total_cost_cad: total,
                    sustainability_score: alternative.sustainability_score
                };
            }
            return m;
        });

        setLocalMaterials(updatedMaterials);

        const newTotal = updatedMaterials.reduce((sum, m) => sum + m.total_cost_cad, 0);
        onTotalCostChange?.(oldTotal, newTotal);
        onMaterialUpdate?.(materialId, {
            name: alternative.name,
            unit_cost_cad: alternative.unit_cost_cad,
            total_cost_cad: material.quantity * alternative.unit_cost_cad,
            sustainability_score: alternative.sustainability_score
        });

        setExpandedAlternatives(prev => {
            const next = new Set(prev);
            next.delete(materialId);
            return next;
        });
    };

    const toggleAlternatives = (materialId: string) => {
        setExpandedAlternatives(prev => {
            const next = new Set(prev);
            if (next.has(materialId)) {
                next.delete(materialId);
            } else {
                next.add(materialId);
            }
            return next;
        });
    };

    return (
        <div className="space-y-4">
            {/* Cost Summary */}
            <motion.div
                variants={fadeInUp}
                className="bg-gradient-to-br from-primary-50 to-accent-50 dark:from-primary-900/20 dark:to-accent-900/20 rounded-lg p-6 border border-primary-200 dark:border-primary-700"
            >
                <div className="flex items-center justify-between">
                    <div>
                        <h3 className="text-sm font-medium text-slate-600 dark:text-slate-400 mb-1">
                            Total Material Cost
                        </h3>
                        <div className="text-3xl font-bold text-slate-900 dark:text-white">
                            ${totalCost.toFixed(2)} CAD
                        </div>
                    </div>
                    <div className="flex items-center gap-2 text-sm text-slate-600 dark:text-slate-400">
                        <Sparkles className="w-4 h-4" />
                        {localMaterials.length} materials
                    </div>
                </div>
            </motion.div>

            {/* Materials List */}
            <div className="space-y-3">
                {localMaterials.map((material, index) => (
                    <motion.div
                        key={material.id}
                        variants={fadeInUp}
                        custom={index}
                        className="bg-white dark:bg-slate-800 rounded-lg shadow-sm border border-slate-200 dark:border-slate-700 overflow-hidden"
                    >
                        {/* Material Header */}
                        <div className="p-4">
                            <div className="flex items-start justify-between gap-4">
                                <div className="flex-1">
                                    <div className="flex items-center gap-2 mb-1">
                                        <h4 className="font-semibold text-slate-900 dark:text-white">
                                            {material.name}
                                        </h4>
                                        {material.sustainability_score && (
                                            <div className="flex items-center gap-1 px-2 py-0.5 bg-success-100 dark:bg-success-900/30 rounded-full text-xs font-medium text-success-700 dark:text-success-400">
                                                <Leaf className="w-3 h-3" />
                                                {material.sustainability_score}/100
                                            </div>
                                        )}
                                    </div>
                                    <div className="text-sm text-slate-600 dark:text-slate-400">
                                        {material.category}
                                    </div>
                                </div>

                                <div className="text-right">
                                    <div className="text-xl font-bold text-slate-900 dark:text-white">
                                        ${material.total_cost_cad.toFixed(2)}
                                    </div>
                                    <div className="text-sm text-slate-600 dark:text-slate-400">
                                        ${material.unit_cost_cad.toFixed(2)} / {material.unit}
                                    </div>
                                </div>
                            </div>

                            {/* Quantity Editor */}
                            {allowQuantityEdit && material.editable !== false && (
                                <div className="mt-4 flex items-center gap-3">
                                    <label className="text-sm font-medium text-slate-700 dark:text-slate-300">
                                        Quantity:
                                    </label>
                                    <div className="flex items-center gap-2">
                                        <button
                                            onClick={() => handleQuantityChange(material.id, Math.max(0, material.quantity - 1))}
                                            className="w-8 h-8 flex items-center justify-center bg-slate-100 dark:bg-slate-700 hover:bg-slate-200 dark:hover:bg-slate-600 rounded-lg text-slate-700 dark:text-slate-300 transition-colors"
                                        >
                                            -
                                        </button>
                                        <input
                                            type="number"
                                            value={material.quantity}
                                            onChange={(e) => handleQuantityChange(material.id, parseFloat(e.target.value) || 0)}
                                            className="w-20 px-3 py-1.5 text-center bg-slate-50 dark:bg-slate-700 border border-slate-200 dark:border-slate-600 rounded-lg text-slate-900 dark:text-white font-medium focus:outline-none focus:ring-2 focus:ring-primary-500"
                                        />
                                        <button
                                            onClick={() => handleQuantityChange(material.id, material.quantity + 1)}
                                            className="w-8 h-8 flex items-center justify-center bg-slate-100 dark:bg-slate-700 hover:bg-slate-200 dark:hover:bg-slate-600 rounded-lg text-slate-700 dark:text-slate-300 transition-colors"
                                        >
                                            +
                                        </button>
                                        <span className="text-sm text-slate-600 dark:text-slate-400 ml-2">
                                            {material.unit}
                                        </span>
                                    </div>
                                </div>
                            )}

                            {/* Alternatives Toggle */}
                            {showAlternatives && material.alternatives && material.alternatives.length > 0 && (
                                <button
                                    onClick={() => toggleAlternatives(material.id)}
                                    className="mt-3 w-full flex items-center justify-center gap-2 px-4 py-2 bg-slate-50 dark:bg-slate-700 hover:bg-slate-100 dark:hover:bg-slate-600 rounded-lg text-sm font-medium text-slate-700 dark:text-slate-300 transition-colors"
                                >
                                    <Sparkles className="w-4 h-4" />
                                    {expandedAlternatives.has(material.id) ? 'Hide' : 'Show'} Alternatives ({material.alternatives.length})
                                </button>
                            )}
                        </div>

                        {/* Alternatives Panel */}
                        <AnimatePresence>
                            {expandedAlternatives.has(material.id) && material.alternatives && (
                                <motion.div
                                    initial={{ height: 0, opacity: 0 }}
                                    animate={{ height: 'auto', opacity: 1 }}
                                    exit={{ height: 0, opacity: 0 }}
                                    transition={{ duration: 0.3 }}
                                    className="border-t border-slate-200 dark:border-slate-700 bg-slate-50 dark:bg-slate-700/50"
                                >
                                    <div className="p-4 space-y-3">
                                        {material.alternatives.map((alt, altIndex) => (
                                            <motion.div
                                                key={altIndex}
                                                variants={scaleIn}
                                                custom={altIndex}
                                                className="p-3 bg-white dark:bg-slate-800 rounded-lg border border-slate-200 dark:border-slate-600"
                                            >
                                                <div className="flex items-start justify-between gap-3 mb-2">
                                                    <div className="flex-1">
                                                        <h5 className="font-medium text-slate-900 dark:text-white mb-1">
                                                            {alt.name}
                                                        </h5>
                                                        <div className="flex items-center gap-3 text-sm">
                                                            <div className="flex items-center gap-1">
                                                                <DollarSign className="w-4 h-4 text-slate-400" />
                                                                ${alt.unit_cost_cad.toFixed(2)} / {material.unit}
                                                            </div>
                                                            {alt.sustainability_score && (
                                                                <div className="flex items-center gap-1 text-success-600 dark:text-success-400">
                                                                    <Leaf className="w-4 h-4" />
                                                                    {alt.sustainability_score}/100
                                                                </div>
                                                            )}
                                                        </div>
                                                    </div>

                                                    <div className="text-right">
                                                        <div className={`flex items-center gap-1 text-sm font-semibold ${alt.cost_difference < 0
                                                                ? 'text-success-600 dark:text-success-400'
                                                                : 'text-danger-600 dark:text-danger-400'
                                                            }`}>
                                                            {alt.cost_difference < 0 ? (
                                                                <>
                                                                    <TrendingDown className="w-4 h-4" />
                                                                    Save ${Math.abs(alt.cost_difference).toFixed(2)}
                                                                </>
                                                            ) : (
                                                                <>
                                                                    <TrendingUp className="w-4 h-4" />
                                                                    +${alt.cost_difference.toFixed(2)}
                                                                </>
                                                            )}
                                                        </div>
                                                    </div>
                                                </div>

                                                {/* Pros & Cons */}
                                                {(alt.pros || alt.cons) && (
                                                    <div className="grid grid-cols-2 gap-3 mb-3 text-sm">
                                                        {alt.pros && alt.pros.length > 0 && (
                                                            <div>
                                                                <div className="text-xs font-medium text-success-600 dark:text-success-400 mb-1">
                                                                    Pros
                                                                </div>
                                                                <ul className="space-y-1">
                                                                    {alt.pros.map((pro, i) => (
                                                                        <li key={i} className="flex items-start gap-1 text-slate-600 dark:text-slate-400">
                                                                            <Check className="w-3 h-3 mt-0.5 flex-shrink-0 text-success-500" />
                                                                            <span>{pro}</span>
                                                                        </li>
                                                                    ))}
                                                                </ul>
                                                            </div>
                                                        )}
                                                        {alt.cons && alt.cons.length > 0 && (
                                                            <div>
                                                                <div className="text-xs font-medium text-danger-600 dark:text-danger-400 mb-1">
                                                                    Cons
                                                                </div>
                                                                <ul className="space-y-1">
                                                                    {alt.cons.map((con, i) => (
                                                                        <li key={i} className="flex items-start gap-1 text-slate-600 dark:text-slate-400">
                                                                            <AlertCircle className="w-3 h-3 mt-0.5 flex-shrink-0 text-danger-500" />
                                                                            <span>{con}</span>
                                                                        </li>
                                                                    ))}
                                                                </ul>
                                                            </div>
                                                        )}
                                                    </div>
                                                )}

                                                {/* Swap Button */}
                                                <button
                                                    onClick={() => handleMaterialSwap(material.id, alt)}
                                                    className="w-full px-4 py-2 bg-primary-500 hover:bg-primary-600 text-white rounded-lg font-medium transition-colors"
                                                >
                                                    Switch to {alt.name}
                                                </button>
                                            </motion.div>
                                        ))}
                                    </div>
                                </motion.div>
                            )}
                        </AnimatePresence>
                    </motion.div>
                ))}
            </div>
        </div>
    );
};
