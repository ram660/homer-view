import React from 'react';
import { motion } from 'framer-motion';
import { Check, Star } from 'lucide-react';

interface TierData {
    name: string;
    total: { low: number; high: number; currency: string };
    recommended?: boolean;
    features: string[];
    quality: string;
}

interface Props {
    budgetDIY?: { low: number; high: number; currency: string };
    budgetProfessional?: { low: number; high: number; currency: string };
    midRangeProfessional?: { low: number; high: number; currency: string };
    premiumProfessional?: { low: number; high: number; currency: string };
    showDIY?: boolean;
}

export default function TierComparisonView({ 
    budgetDIY, 
    budgetProfessional, 
    midRangeProfessional, 
    premiumProfessional,
    showDIY = true 
}: Props) {
    const tiers: TierData[] = [];

    if (showDIY && budgetDIY) {
        tiers.push({
            name: 'Budget DIY',
            total: budgetDIY,
            features: [
                'Basic quality materials',
                'Self-installation',
                'Standard finishes',
                'Economy tools'
            ],
            quality: 'Budget'
        });
    }

    if (budgetProfessional) {
        tiers.push({
            name: 'Budget Professional',
            total: budgetProfessional,
            features: [
                'Basic quality materials',
                'Professional installation',
                'Standard finishes',
                'Licensed contractor'
            ],
            quality: 'Budget'
        });
    }

    if (midRangeProfessional) {
        tiers.push({
            name: 'Mid-Range Professional',
            total: midRangeProfessional,
            recommended: true,
            features: [
                'Quality materials',
                'Experienced professionals',
                'Better finishes',
                'Warranty included',
                'Licensed & insured'
            ],
            quality: 'Mid-Range'
        });
    }

    if (premiumProfessional) {
        tiers.push({
            name: 'Premium Professional',
            total: premiumProfessional,
            features: [
                'Premium materials',
                'Top-rated contractors',
                'High-end finishes',
                'Extended warranty',
                'Licensed & insured',
                'Project management'
            ],
            quality: 'Premium'
        });
    }

    const getTierColor = (name: string) => {
        if (name.includes('Budget')) return 'green';
        if (name.includes('Mid-Range')) return 'blue';
        if (name.includes('Premium')) return 'purple';
        return 'gray';
    };

    return (
        <div className="space-y-6">
            <div className="text-center">
                <h3 className="text-2xl font-bold text-gray-800 mb-2">Compare Project Costs</h3>
                <p className="text-gray-600">Choose the tier that matches your budget and quality expectations</p>
            </div>

            <div className="grid md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-6">
                {tiers.map((tier, idx) => {
                    const color = getTierColor(tier.name);
                    const colorClasses = {
                        green: {
                            border: 'border-green-200',
                            bg: 'bg-green-50',
                            headerBg: 'bg-green-600',
                            badgeBg: 'bg-green-100',
                            badgeText: 'text-green-800',
                            text: 'text-green-700'
                        },
                        blue: {
                            border: 'border-blue-300',
                            bg: 'bg-blue-50',
                            headerBg: 'bg-gradient-to-br from-blue-600 to-blue-700',
                            badgeBg: 'bg-blue-100',
                            badgeText: 'text-blue-800',
                            text: 'text-blue-700'
                        },
                        purple: {
                            border: 'border-purple-200',
                            bg: 'bg-purple-50',
                            headerBg: 'bg-gradient-to-br from-purple-600 to-purple-700',
                            badgeBg: 'bg-purple-100',
                            badgeText: 'text-purple-800',
                            text: 'text-purple-700'
                        },
                        gray: {
                            border: 'border-gray-200',
                            bg: 'bg-gray-50',
                            headerBg: 'bg-gray-600',
                            badgeBg: 'bg-gray-100',
                            badgeText: 'text-gray-800',
                            text: 'text-gray-700'
                        }
                    }[color];

                    return (
                        <motion.div
                            key={idx}
                            initial={{ opacity: 0, y: 20 }}
                            animate={{ opacity: 1, y: 0 }}
                            transition={{ delay: idx * 0.1 }}
                            className={`
                                relative rounded-xl border-2 ${colorClasses.border} 
                                ${tier.recommended ? 'ring-4 ring-blue-200 scale-105' : ''} 
                                shadow-lg hover:shadow-xl transition-all bg-white overflow-hidden
                            `}
                        >
                            {tier.recommended && (
                                <div className="absolute top-3 right-3 z-10">
                                    <div className="bg-yellow-400 text-yellow-900 px-3 py-1 rounded-full text-xs font-bold flex items-center gap-1">
                                        <Star className="w-3 h-3 fill-current" />
                                        Recommended
                                    </div>
                                </div>
                            )}

                            <div className={`${colorClasses.headerBg} text-white p-4`}>
                                <h4 className="text-xl font-bold mb-1">{tier.name}</h4>
                                <div className="text-3xl font-bold">
                                    ${tier.total.low.toLocaleString()} - ${tier.total.high.toLocaleString()}
                                </div>
                                <div className="text-sm opacity-90">{tier.total.currency}</div>
                            </div>

                            <div className="p-6">
                                <div className={`inline-block px-3 py-1 ${colorClasses.badgeBg} ${colorClasses.badgeText} rounded-full text-sm font-semibold mb-4`}>
                                    {tier.quality} Quality
                                </div>

                                <ul className="space-y-3">
                                    {tier.features.map((feature, fIdx) => (
                                        <li key={fIdx} className="flex items-start gap-2">
                                            <Check className={`w-5 h-5 ${colorClasses.text} flex-shrink-0 mt-0.5`} />
                                            <span className="text-sm text-gray-700">{feature}</span>
                                        </li>
                                    ))}
                                </ul>
                            </div>
                        </motion.div>
                    );
                })}
            </div>

            {tiers.length === 0 && (
                <div className="text-center py-12 text-gray-500">
                    No cost tiers available
                </div>
            )}
        </div>
    );
}
