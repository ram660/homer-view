/**
 * Enhanced 4 Barriers Component
 * Interactive cards with hover effects and expandable details
 */

import React, { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { ChevronDown, ChevronUp } from 'lucide-react';

interface Barrier {
  id: string;
  emoji: string;
  title: string;
  mentions: number;
  color: string;
  bgColor: string;
  borderColor: string;
  quotes: string[];
  solution: string;
  stats?: {
    label: string;
    value: string;
  };
}

const barriers: Barrier[] = [
  {
    id: 'knowledge',
    emoji: '🤔',
    title: 'Knowledge Barrier',
    mentions: 402,
    color: 'text-primary-600',
    bgColor: 'bg-primary-50',
    borderColor: 'border-primary-200',
    quotes: [
      "I don't even know what this is called to Google it.",
      "Is that leak a 1/10 or a 9/10 emergency?",
      "YouTube has 50 different ways to do this - which one is right?"
    ],
    solution: 'Get instant diagnosis before the $150 service call',
    stats: {
      label: 'Avg. Research Time Saved',
      value: '8.5 hours'
    }
  },
  {
    id: 'trust',
    emoji: '🤷',
    title: 'Trust Barrier',
    mentions: 298,
    color: 'text-slate-600',
    bgColor: 'bg-slate-50',
    borderColor: 'border-slate-200',
    quotes: [
      "Tired of 20 different answers on Reddit?",
      "Half the internet says DIY, the other half says call a pro.",
      "How do I know this advice isn't from someone who has no idea?"
    ],
    solution: 'Get one accurate plan from HomeView AI',
    stats: {
      label: 'Confidence Increase',
      value: '2/10 → 9/10'
    }
  },
  {
    id: 'cost',
    emoji: '💸',
    title: 'Cost Barrier',
    mentions: 219,
    color: 'text-primary-600',
    bgColor: 'bg-primary-50',
    borderColor: 'border-primary-200',
    quotes: [
      "Don't let a $10 filter turn into a $300 mistake.",
      "Contractors want $100-150 just to look at it.",
      "Got quoted $25K and $75K for the same project - which is real?"
    ],
    solution: 'Know the fix before you pay for diagnosis',
    stats: {
      label: 'Avg. Money Saved',
      value: '$847'
    }
  },
  {
    id: 'time',
    emoji: '⏰',
    title: 'Time Barrier',
    mentions: 187,
    color: 'text-slate-600',
    bgColor: 'bg-slate-50',
    borderColor: 'border-slate-200',
    quotes: [
      "Forum responses take hours/days—I need an answer NOW.",
      "Don't have time to research properly but too scared to ignore it.",
      "Spent 10 hours researching, still not confident in my decision."
    ],
    solution: '5-10 hours per project → 5 minutes',
    stats: {
      label: 'Time to Clarity',
      value: '5 minutes'
    }
  }
];

export const EnhancedBarriers: React.FC = () => {
  const [expandedId, setExpandedId] = useState<string | null>(null);

  return (
    <section className="py-16 bg-cream-300">
      <div className="max-w-[1400px] mx-auto px-6 sm:px-8 lg:px-12">
        {/* Header */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true }}
          transition={{ duration: 0.6 }}
          className="text-center mb-16"
        >
          <p className="text-primary-600 font-semibold text-sm uppercase tracking-wide mb-3">
            Based on 1,106+ Real Conversations
          </p>
          <h2 className="text-4xl lg:text-5xl font-bold text-slate-900 mb-4">
            The 4 Barriers Blocking Your Home Projects
          </h2>
          <p className="text-xl text-slate-600 max-w-3xl mx-auto">
            We analyzed over 1,000 homeowner conversations to understand what's really stopping you.
          </p>
        </motion.div>

        {/* Barriers Grid */}
        <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-6">
          {barriers.map((barrier, index) => (
            <BarrierCard
              key={barrier.id}
              barrier={barrier}
              index={index}
              isExpanded={expandedId === barrier.id}
              onToggle={() => setExpandedId(expandedId === barrier.id ? null : barrier.id)}
            />
          ))}
        </div>

        {/* The Outcome */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true }}
          transition={{ duration: 0.6, delay: 0.5 }}
          className="mt-16 bg-gradient-to-br from-slate-900 to-slate-800 rounded-2xl p-8 lg:p-12 text-white"
        >
          <div className="text-center mb-8">
            <h3 className="text-3xl font-bold mb-3">These Barriers Lead to Expensive Mistakes</h3>
            <p className="text-slate-300 text-lg">Real costs from real homeowners</p>
          </div>

          <div className="grid md:grid-cols-3 gap-6">
            <motion.div
              whileHover={{ scale: 1.05 }}
              className="bg-white/10 backdrop-blur-sm rounded-xl p-6 border border-white/20"
            >
              <div className="text-5xl font-bold text-primary-400 mb-2">$1,200</div>
              <p className="text-white font-semibold mb-2">Drilled Pipe Repair</p>
              <p className="text-slate-300 text-sm">Didn't know where pipes were located</p>
            </motion.div>

            <motion.div
              whileHover={{ scale: 1.05 }}
              className="bg-white/10 backdrop-blur-sm rounded-xl p-6 border border-white/20"
            >
              <div className="text-5xl font-bold text-primary-400 mb-2">$300</div>
              <p className="text-white font-semibold mb-2">Wasted Materials</p>
              <p className="text-slate-300 text-sm">Over-bought due to bad calculations</p>
            </motion.div>

            <motion.div
              whileHover={{ scale: 1.05 }}
              className="bg-white/10 backdrop-blur-sm rounded-xl p-6 border border-white/20"
            >
              <div className="text-5xl font-bold text-primary-400 mb-2">$150</div>
              <p className="text-white font-semibold mb-2">Contractor Diagnosis</p>
              <p className="text-slate-300 text-sm">Just to get someone to look at it</p>
            </motion.div>
          </div>

          <div className="mt-8 text-center">
            <p className="text-xl text-slate-200 italic">
              "Should have just paid someone from the start."
            </p>
            <p className="text-sm text-slate-400 mt-2">— Confidence dropped from 6.2/10 to 2/10 after failure</p>
          </div>
        </motion.div>
      </div>
    </section>
  );
};

// Barrier Card Component
interface BarrierCardProps {
  barrier: Barrier;
  index: number;
  isExpanded: boolean;
  onToggle: () => void;
}

const BarrierCard: React.FC<BarrierCardProps> = ({ barrier, index, isExpanded, onToggle }) => {
  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      whileInView={{ opacity: 1, y: 0 }}
      viewport={{ once: true }}
      transition={{ duration: 0.6, delay: index * 0.1 }}
      whileHover={{ y: -8, boxShadow: '0 20px 40px rgba(0,0,0,0.1)' }}
      className={`${barrier.bgColor} border-2 ${barrier.borderColor} rounded-xl p-6 cursor-pointer transition-all`}
      onClick={onToggle}
    >
      {/* Header */}
      <div className="flex items-center justify-between mb-4">
        <div className="w-12 h-12 bg-white rounded-lg flex items-center justify-center shadow-sm">
          <span className="text-2xl">{barrier.emoji}</span>
        </div>
        <span className={`text-sm font-bold ${barrier.color}`}>{barrier.mentions} mentions</span>
      </div>

      {/* Title */}
      <h3 className="text-xl font-bold text-slate-900 mb-3">{barrier.title}</h3>

      {/* First Quote (Always Visible) */}
      <p className={`text-sm text-slate-700 italic border-l-2 ${barrier.borderColor} pl-3 mb-3`}>
        "{barrier.quotes[0]}"
      </p>

      {/* Expandable Content */}
      <AnimatePresence>
        {isExpanded && (
          <motion.div
            initial={{ opacity: 0, height: 0 }}
            animate={{ opacity: 1, height: 'auto' }}
            exit={{ opacity: 0, height: 0 }}
            transition={{ duration: 0.3 }}
            className="space-y-3 mb-4"
          >
            {barrier.quotes.slice(1).map((quote, i) => (
              <p key={i} className={`text-sm text-slate-700 italic border-l-2 ${barrier.borderColor} pl-3`}>
                "{quote}"
              </p>
            ))}
            {barrier.stats && (
              <div className="bg-white rounded-lg p-3 mt-4">
                <p className="text-xs text-slate-600 mb-1">{barrier.stats.label}</p>
                <p className={`text-lg font-bold ${barrier.color}`}>{barrier.stats.value}</p>
              </div>
            )}
          </motion.div>
        )}
      </AnimatePresence>

      {/* Solution */}
      <div className={`pt-3 border-t ${barrier.borderColor} flex items-center justify-between`}>
        <p className={`text-xs ${barrier.color} font-semibold flex-1`}>{barrier.solution}</p>
        {isExpanded ? (
          <ChevronUp className={`w-4 h-4 ${barrier.color} ml-2`} />
        ) : (
          <ChevronDown className={`w-4 h-4 ${barrier.color} ml-2`} />
        )}
      </div>
    </motion.div>
  );
};

export default EnhancedBarriers;

