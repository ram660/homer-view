/**
 * The 3 Cs Interactive Section
 * Clarity, Confidence, Control - Click to explore
 */

import React, { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { Lightbulb, Shield, Sliders, CheckCircle, X } from 'lucide-react';

type CType = 'clarity' | 'confidence' | 'control';

interface CContent {
  icon: React.ElementType;
  title: string;
  subtitle: string;
  description: string;
  before: {
    title: string;
    items: string[];
  };
  after: {
    title: string;
    items: string[];
  };
  color: string;
  bgColor: string;
  borderColor: string;
}

const content: Record<CType, CContent> = {
  clarity: {
    icon: Lightbulb,
    title: 'Clarity',
    subtitle: 'Understand what\'s possible and what it takes',
    description: 'No more confusion. Get clear explanations, visual breakdowns, and step-by-step guidance in plain language.',
    before: {
      title: 'Without HomeView',
      items: [
        '5-10 hours of Google research',
        'Conflicting advice from forums',
        'Confusing contractor jargon',
        'No idea what\'s realistic'
      ]
    },
    after: {
      title: 'With HomeView AI',
      items: [
        '5 minutes to clear understanding',
        'One accurate, verified answer',
        'Plain language explanations',
        'Visual examples of what\'s possible'
      ]
    },
    color: 'text-blue-600',
    bgColor: 'bg-blue-50',
    borderColor: 'border-blue-500'
  },
  confidence: {
    icon: Shield,
    title: 'Confidence',
    subtitle: 'Trust the information and make informed decisions',
    description: 'Know you\'re getting fair prices. Spot overcharging. Negotiate with contractors from a position of knowledge.',
    before: {
      title: 'Without HomeView',
      items: [
        'Contractor quotes: $25K to $75K for same project',
        'No idea if prices are fair',
        'Fear of being overcharged',
        'Can\'t verify contractor claims'
      ]
    },
    after: {
      title: 'With HomeView AI',
      items: [
        'Realistic cost range: $35K - $45K',
        'Verified against market data',
        'Know what\'s included in quotes',
        'Negotiate with confidence'
      ]
    },
    color: 'text-green-600',
    bgColor: 'bg-green-50',
    borderColor: 'border-green-500'
  },
  control: {
    icon: Sliders,
    title: 'Control',
    subtitle: 'You\'re in charge of your project and timeline',
    description: 'Set your own budget. Choose what to DIY vs. hire. Plan at your own pace. Change your mind anytime.',
    before: {
      title: 'Without HomeView',
      items: [
        'Contractors push their timeline',
        'Forced into expensive options',
        'Can\'t explore alternatives',
        'Locked into decisions'
      ]
    },
    after: {
      title: 'With HomeView AI',
      items: [
        'You set the timeline',
        'Explore budget-friendly options',
        'Compare multiple approaches',
        'Change plans anytime'
      ]
    },
    color: 'text-purple-600',
    bgColor: 'bg-purple-50',
    borderColor: 'border-purple-500'
  }
};

export const ThreeCsSection: React.FC = () => {
  const [activeC, setActiveC] = useState<CType>('clarity');

  return (
    <section className="py-20 bg-cream-300">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        {/* Header */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true }}
          className="text-center mb-12"
        >
          <p className="text-primary-600 font-semibold text-sm uppercase tracking-wide mb-3">
            What We Deliver
          </p>
          <h2 className="text-4xl lg:text-5xl font-bold text-slate-900 mb-4">
            The 3 Cs
          </h2>
          <p className="text-xl text-slate-600 max-w-3xl mx-auto">
            Every homeowner deserves these three things when planning a project
          </p>
        </motion.div>

        {/* Tabs */}
        <div className="flex justify-center gap-4 mb-12">
          {(Object.keys(content) as CType[]).map((c) => {
            const { icon: Icon, title, color, bgColor, borderColor } = content[c];
            const isActive = activeC === c;

            return (
              <button
                key={c}
                onClick={() => setActiveC(c)}
                className={`flex items-center gap-3 px-6 py-4 rounded-xl font-semibold transition-all ${isActive
                    ? `${bgColor} ${color} border-2 ${borderColor} shadow-lg scale-105`
                    : 'bg-slate-50 text-slate-600 border-2 border-slate-200 hover:border-slate-300'
                  }`}
              >
                <Icon className="w-5 h-5" />
                <span>{title}</span>
              </button>
            );
          })}
        </div>

        {/* Content */}
        <AnimatePresence mode="wait">
          <motion.div
            key={activeC}
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -20 }}
            transition={{ duration: 0.3 }}
          >
            <CContentDisplay content={content[activeC]} />
          </motion.div>
        </AnimatePresence>
      </div>
    </section>
  );
};

// Content Display Component
const CContentDisplay: React.FC<{ content: CContent }> = ({ content }) => {
  const { icon: Icon, subtitle, description, before, after, color, bgColor } = content;

  return (
    <div className="space-y-8">
      {/* Description */}
      <div className={`${bgColor} rounded-2xl p-8 border-2 ${content.borderColor}`}>
        <div className="flex items-start gap-4">
          <div className={`w-12 h-12 rounded-xl ${color} bg-white flex items-center justify-center`}>
            <Icon className="w-6 h-6" />
          </div>
          <div>
            <h3 className={`text-2xl font-bold ${color} mb-2`}>{subtitle}</h3>
            <p className="text-lg text-slate-700">{description}</p>
          </div>
        </div>
      </div>

      {/* Before/After Comparison */}
      <div className="grid md:grid-cols-2 gap-6">
        {/* Before */}
        <div className="bg-slate-50 rounded-xl p-6 border-2 border-slate-200">
          <div className="flex items-center gap-2 mb-4">
            <X className="w-5 h-5 text-red-500" />
            <h4 className="font-bold text-slate-900">{before.title}</h4>
          </div>
          <ul className="space-y-3">
            {before.items.map((item, index) => (
              <li key={index} className="flex items-start gap-2 text-slate-600">
                <X className="w-4 h-4 text-red-500 mt-0.5 flex-shrink-0" />
                <span>{item}</span>
              </li>
            ))}
          </ul>
        </div>

        {/* After */}
        <div className={`${bgColor} rounded-xl p-6 border-2 ${content.borderColor}`}>
          <div className="flex items-center gap-2 mb-4">
            <CheckCircle className={`w-5 h-5 ${color}`} />
            <h4 className={`font-bold ${color}`}>{after.title}</h4>
          </div>
          <ul className="space-y-3">
            {after.items.map((item, index) => (
              <li key={index} className="flex items-start gap-2 text-slate-700">
                <CheckCircle className={`w-4 h-4 ${color} mt-0.5 flex-shrink-0`} />
                <span>{item}</span>
              </li>
            ))}
          </ul>
        </div>
      </div>
    </div>
  );
};

export default ThreeCsSection;

