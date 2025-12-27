import React from 'react';
import { PieChart, Pie, Cell, ResponsiveContainer, Legend, Tooltip } from 'recharts';

interface CostBreakdownData {
    materials: number;
    labor: number;
    tools: number;
    additional: number;
}

interface Props {
    data: CostBreakdownData;
    tier: 'budget' | 'mid_range' | 'premium';
    currency?: string;
}

const TIER_COLORS = {
    budget: {
        materials: '#10b981',
        labor: '#059669',
        tools: '#047857',
        additional: '#065f46'
    },
    mid_range: {
        materials: '#3b82f6',
        labor: '#2563eb',
        tools: '#1d4ed8',
        additional: '#1e40af'
    },
    premium: {
        materials: '#a855f7',
        labor: '#9333ea',
        tools: '#7e22ce',
        additional: '#6b21a8'
    }
};

export default function CostBreakdownChart({ data, tier, currency = 'CAD' }: Props) {
    const chartData = [
        { name: 'Materials', value: data.materials },
        { name: 'Labor', value: data.labor },
        { name: 'Tools', value: data.tools },
        { name: 'Additional Costs', value: data.additional }
    ].filter(item => item.value > 0);

    const colors = TIER_COLORS[tier];
    const COLORS = [colors.materials, colors.labor, colors.tools, colors.additional];

    const total = data.materials + data.labor + data.tools + data.additional;

    const CustomTooltip = ({ active, payload }: any) => {
        if (active && payload && payload.length) {
            const percentage = ((payload[0].value / total) * 100).toFixed(1);
            return (
                <div className="bg-white p-3 rounded-lg shadow-lg border border-gray-200">
                    <p className="font-semibold text-gray-900">{payload[0].name}</p>
                    <p className="text-sm text-gray-600">
                        ${payload[0].value.toLocaleString()} {currency}
                    </p>
                    <p className="text-xs text-gray-500">{percentage}% of total</p>
                </div>
            );
        }
        return null;
    };

    return (
        <div className="bg-white rounded-xl p-6 shadow-lg">
            <div className="mb-4">
                <h3 className="text-lg font-bold text-gray-800 capitalize">{tier.replace('_', '-')} Tier Breakdown</h3>
                <p className="text-sm text-gray-600">Total: ${total.toLocaleString()} {currency}</p>
            </div>

            {chartData.length > 0 ? (
                <ResponsiveContainer width="100%" height={300}>
                    <PieChart>
                        <Pie
                            data={chartData}
                            cx="50%"
                            cy="50%"
                            labelLine={false}
                            label={({ name, percent }) => `${name}: ${(percent * 100).toFixed(0)}%`}
                            outerRadius={100}
                            fill="#8884d8"
                            dataKey="value"
                        >
                            {chartData.map((entry, index) => (
                                <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                            ))}
                        </Pie>
                        <Tooltip content={<CustomTooltip />} />
                        <Legend />
                    </PieChart>
                </ResponsiveContainer>
            ) : (
                <div className="flex items-center justify-center h-64 text-gray-400">
                    No cost data available
                </div>
            )}

            <div className="mt-4 grid grid-cols-2 gap-3">
                {chartData.map((item, idx) => (
                    <div key={idx} className="flex items-center gap-2">
                        <div 
                            className="w-4 h-4 rounded" 
                            style={{ backgroundColor: COLORS[idx] }}
                        />
                        <div>
                            <div className="text-xs text-gray-600">{item.name}</div>
                            <div className="text-sm font-semibold">${item.value.toLocaleString()}</div>
                        </div>
                    </div>
                ))}
            </div>
        </div>
    );
}
