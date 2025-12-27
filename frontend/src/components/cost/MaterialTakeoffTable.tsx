import React, { useState, useMemo } from 'react';
import { motion } from 'framer-motion';
import { Search, ChevronUp, ChevronDown, ShoppingCart, Download } from 'lucide-react';

interface MaterialItem {
    item_category: string;
    item_name: string;
    specifications?: string;
    quantity_with_waste: string;
    budget_unit_cost: number;
    mid_range_unit_cost: number;
    premium_unit_cost: number;
    waste_factor_applied?: string;
}

interface Props {
    materials: MaterialItem[];
    onExportCSV?: () => void;
    onCreateShoppingList?: () => void;
}

type SortField = 'item_name' | 'item_category' | 'budget_unit_cost' | 'mid_range_unit_cost' | 'premium_unit_cost';
type SortDirection = 'asc' | 'desc';

export default function MaterialTakeoffTable({ materials, onExportCSV, onCreateShoppingList }: Props) {
    const [searchTerm, setSearchTerm] = useState('');
    const [categoryFilter, setCategoryFilter] = useState<string>('all');
    const [sortField, setSortField] = useState<SortField>('item_category');
    const [sortDirection, setSortDirection] = useState<SortDirection>('asc');

    // Extract unique categories from materials
    const categories = useMemo(() => {
        const cats = new Set<string>();
        materials.forEach(m => cats.add(m.item_category));
        return ['all', ...Array.from(cats)];
    }, [materials]);

    // Filter and sort materials
    const filteredMaterials = useMemo(() => {
        let filtered = materials;

        // Apply search
        if (searchTerm) {
            filtered = filtered.filter(m => 
                m.item_name.toLowerCase().includes(searchTerm.toLowerCase()) ||
                m.item_category.toLowerCase().includes(searchTerm.toLowerCase()) ||
                (m.specifications && m.specifications.toLowerCase().includes(searchTerm.toLowerCase()))
            );
        }

        // Apply category filter
        if (categoryFilter !== 'all') {
            filtered = filtered.filter(m => m.item_category === categoryFilter);
        }

        // Apply sort
        filtered.sort((a, b) => {
            let aVal: any = a[sortField];
            let bVal: any = b[sortField];

            if (typeof aVal === 'string') {
                aVal = aVal.toLowerCase();
                bVal = bVal.toLowerCase();
            }

            if (aVal < bVal) return sortDirection === 'asc' ? -1 : 1;
            if (aVal > bVal) return sortDirection === 'asc' ? 1 : -1;
            return 0;
        });

        return filtered;
    }, [materials, searchTerm, categoryFilter, sortField, sortDirection]);

    // Calculate totals
    const totals = useMemo(() => {
        return filteredMaterials.reduce((acc, item) => {
            acc.budget += item.budget_unit_cost;
            acc.midRange += item.mid_range_unit_cost;
            acc.premium += item.premium_unit_cost;
            return acc;
        }, { budget: 0, midRange: 0, premium: 0 });
    }, [filteredMaterials]);

    const handleSort = (field: SortField) => {
        if (sortField === field) {
            setSortDirection(sortDirection === 'asc' ? 'desc' : 'asc');
        } else {
            setSortField(field);
            setSortDirection('asc');
        }
    };

    const SortIcon = ({ field }: { field: SortField }) => {
        if (sortField !== field) return null;
        return sortDirection === 'asc' ? 
            <ChevronUp className="w-4 h-4 inline ml-1" /> : 
            <ChevronDown className="w-4 h-4 inline ml-1" />;
    };

    return (
        <div className="space-y-4">
            {/* Controls */}
            <div className="flex flex-col sm:flex-row gap-4 items-start sm:items-center justify-between">
                <div className="flex-1 max-w-md">
                    <div className="relative">
                        <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-400 w-5 h-5" />
                        <input
                            type="text"
                            placeholder="Search materials..."
                            value={searchTerm}
                            onChange={(e) => setSearchTerm(e.target.value)}
                            className="w-full pl-10 pr-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                        />
                    </div>
                </div>

                <div className="flex gap-2">
                    <select
                        value={categoryFilter}
                        onChange={(e) => setCategoryFilter(e.target.value)}
                        className="px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                    >
                        {categories.map(cat => (
                            <option key={cat} value={cat}>
                                {cat === 'all' ? 'All Categories' : cat}
                            </option>
                        ))}
                    </select>

                    {onExportCSV && (
                        <button
                            onClick={onExportCSV}
                            className="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors flex items-center gap-2"
                        >
                            <Download className="w-4 h-4" />
                            Export CSV
                        </button>
                    )}

                    {onCreateShoppingList && (
                        <button
                            onClick={onCreateShoppingList}
                            className="px-4 py-2 bg-gradient-to-r from-purple-600 to-pink-600 text-white rounded-lg hover:shadow-lg transition-all flex items-center gap-2"
                        >
                            <ShoppingCart className="w-4 h-4" />
                            Shopping List
                        </button>
                    )}
                </div>
            </div>

            {/* Table */}
            <div className="overflow-x-auto rounded-lg border border-gray-200">
                <table className="w-full">
                    <thead className="bg-gray-50 border-b border-gray-200">
                        <tr>
                            <th 
                                className="px-4 py-3 text-left text-sm font-semibold text-gray-700 cursor-pointer hover:bg-gray-100"
                                onClick={() => handleSort('item_name')}
                            >
                                Item Name <SortIcon field="item_name" />
                            </th>
                            <th 
                                className="px-4 py-3 text-left text-sm font-semibold text-gray-700 cursor-pointer hover:bg-gray-100"
                                onClick={() => handleSort('item_category')}
                            >
                                Category <SortIcon field="item_category" />
                            </th>
                            <th className="px-4 py-3 text-left text-sm font-semibold text-gray-700">
                                Specifications
                            </th>
                            <th className="px-4 py-3 text-left text-sm font-semibold text-gray-700">
                                Quantity
                            </th>
                            <th 
                                className="px-4 py-3 text-right text-sm font-semibold text-gray-700 cursor-pointer hover:bg-gray-100"
                                onClick={() => handleSort('budget_unit_cost')}
                            >
                                Budget <SortIcon field="budget_unit_cost" />
                            </th>
                            <th 
                                className="px-4 py-3 text-right text-sm font-semibold text-gray-700 cursor-pointer hover:bg-gray-100"
                                onClick={() => handleSort('mid_range_unit_cost')}
                            >
                                Mid-Range <SortIcon field="mid_range_unit_cost" />
                            </th>
                            <th 
                                className="px-4 py-3 text-right text-sm font-semibold text-gray-700 cursor-pointer hover:bg-gray-100"
                                onClick={() => handleSort('premium_unit_cost')}
                            >
                                Premium <SortIcon field="premium_unit_cost" />
                            </th>
                        </tr>
                    </thead>
                    <tbody className="bg-white divide-y divide-gray-200">
                        {filteredMaterials.map((item, idx) => (
                            <motion.tr
                                key={idx}
                                initial={{ opacity: 0 }}
                                animate={{ opacity: 1 }}
                                transition={{ delay: idx * 0.05 }}
                                className="hover:bg-gray-50 transition-colors"
                            >
                                <td className="px-4 py-3 text-sm font-medium text-gray-900">
                                    {item.item_name}
                                </td>
                                <td className="px-4 py-3 text-sm text-gray-600">
                                    <span className="inline-block px-2 py-1 bg-blue-100 text-blue-800 rounded-full text-xs">
                                        {item.item_category}
                                    </span>
                                </td>
                                <td className="px-4 py-3 text-xs text-gray-500 max-w-xs">
                                    {item.specifications || '-'}
                                </td>
                                <td className="px-4 py-3 text-sm text-gray-900">
                                    {item.quantity_with_waste}
                                    {item.waste_factor_applied && (
                                        <span className="text-xs text-gray-500 ml-1">
                                            ({item.waste_factor_applied})
                                        </span>
                                    )}
                                </td>
                                <td className="px-4 py-3 text-sm text-right">
                                    <span className="inline-block px-3 py-1 bg-green-50 text-green-700 font-semibold rounded">
                                        ${item.budget_unit_cost.toFixed(2)}
                                    </span>
                                </td>
                                <td className="px-4 py-3 text-sm text-right">
                                    <span className="inline-block px-3 py-1 bg-blue-50 text-blue-700 font-semibold rounded">
                                        ${item.mid_range_unit_cost.toFixed(2)}
                                    </span>
                                </td>
                                <td className="px-4 py-3 text-sm text-right">
                                    <span className="inline-block px-3 py-1 bg-purple-50 text-purple-700 font-semibold rounded">
                                        ${item.premium_unit_cost.toFixed(2)}
                                    </span>
                                </td>
                            </motion.tr>
                        ))}
                    </tbody>
                    <tfoot className="bg-gray-100 border-t-2 border-gray-300">
                        <tr>
                            <td colSpan={4} className="px-4 py-3 text-sm font-bold text-gray-900">
                                Total ({filteredMaterials.length} items)
                            </td>
                            <td className="px-4 py-3 text-sm text-right">
                                <span className="inline-block px-3 py-1 bg-green-600 text-white font-bold rounded">
                                    ${totals.budget.toFixed(2)}
                                </span>
                            </td>
                            <td className="px-4 py-3 text-sm text-right">
                                <span className="inline-block px-3 py-1 bg-blue-600 text-white font-bold rounded">
                                    ${totals.midRange.toFixed(2)}
                                </span>
                            </td>
                            <td className="px-4 py-3 text-sm text-right">
                                <span className="inline-block px-3 py-1 bg-purple-600 text-white font-bold rounded">
                                    ${totals.premium.toFixed(2)}
                                </span>
                            </td>
                        </tr>
                    </tfoot>
                </table>
            </div>

            {filteredMaterials.length === 0 && (
                <div className="text-center py-8 text-gray-500">
                    No materials found matching your criteria
                </div>
            )}
        </div>
    );
}
