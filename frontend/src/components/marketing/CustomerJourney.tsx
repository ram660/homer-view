/**
 * Customer Journey Timeline Component
 * Shows the transformation from problem to solution
 */

import React from 'react';
import { motion } from 'framer-motion';
import { Upload, Brain, Sparkles, CheckCircle, ArrowRight } from 'lucide-react';

interface JourneyStep {
  icon: React.ElementType;
  title: string;
  description: string;
  time: string;
  color: string;
  bgColor: string;
  example: string;
}

const journeySteps: JourneyStep[] = [
  {
    icon: Upload,
    title: 'SEE Your Space',
    description: 'Upload photos or describe your project in plain language',
    time: '30 seconds',
    color: 'text-blue-600',
    bgColor: 'bg-blue-50',
    example: '"I want to mount a heavy headboard but worried about it falling"'
  },
  {
    icon: Brain,
    title: 'UNDERSTAND the Details',
    description: 'AI analyzes your space, calculates costs, and identifies materials',
    time: '2 minutes',
    color: 'text-purple-600',
    bgColor: 'bg-purple-50',
    example: 'Cost: $45-75 | Materials: 2x toggle bolts (75lb rated) | Timeline: 30 min'
  },
  {
    icon: Sparkles,
    title: 'TRANSFORM with Confidence',
    description: 'Get step-by-step instructions, visual guides, and design previews',
    time: '2 minutes',
    color: 'text-primary-600',
    bgColor: 'bg-primary-50',
    example: 'Photorealistic preview + DIY guide OR contractor brief ready to share'
  },
  {
    icon: CheckCircle,
    title: 'Execute Your Vision',
    description: 'DIY with confidence or hire a pro with accurate specs',
    time: 'Your timeline',
    color: 'text-success-600',
    bgColor: 'bg-success-50',
    example: 'Confidence: 2/10 → 9/10 | Time saved: 8.5 hours | Money saved: $847'
  }
];

export const CustomerJourney: React.FC = () => {
  return (
    <section className="py-20 bg-gradient-to-br from-cream-200 to-cream-300">
      <div className="max-w-[1400px] mx-auto px-6 sm:px-8 lg:px-12">
        {/* Header */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true }}
          className="text-center mb-16"
        >
          <p className="text-primary-600 font-semibold text-sm uppercase tracking-wide mb-3">
            Your Journey
          </p>
          <h2 className="text-4xl lg:text-5xl font-bold text-slate-900 mb-4">
            From Confusion to Clarity in 5 Minutes
          </h2>
          <p className="text-xl text-slate-600 max-w-3xl mx-auto">
            See how HomeView AI transforms your home improvement experience
          </p>
        </motion.div>

        {/* Timeline */}
        <div className="relative">
          {/* Connection Line */}
          <div className="hidden lg:block absolute top-24 left-0 right-0 h-1 bg-gradient-to-r from-blue-200 via-purple-200 via-primary-200 to-success-200" />

          {/* Steps */}
          <div className="grid lg:grid-cols-4 gap-8">
            {journeySteps.map((step, index) => (
              <JourneyStepCard key={index} step={step} index={index} />
            ))}
          </div>
        </div>

        {/* CTA */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true }}
          className="mt-16 text-center"
        >
          <div className="inline-flex items-center gap-3 bg-primary-600 text-white px-8 py-4 rounded-xl font-semibold text-lg hover:bg-primary-700 transition-colors cursor-pointer shadow-lg hover:shadow-xl">
            <span>Start Your Journey</span>
            <ArrowRight className="w-5 h-5" />
          </div>
          <p className="text-sm text-slate-500 mt-4">Free beta access • No credit card required</p>
        </motion.div>
      </div>
    </section>
  );
};

// Journey Step Card Component
interface JourneyStepCardProps {
  step: JourneyStep;
  index: number;
}

const JourneyStepCard: React.FC<JourneyStepCardProps> = ({ step, index }) => {
  const Icon = step.icon;

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      whileInView={{ opacity: 1, y: 0 }}
      viewport={{ once: true }}
      transition={{ duration: 0.6, delay: index * 0.15 }}
      className="relative"
    >
      {/* Step Number & Icon */}
      <div className="flex flex-col items-center mb-6">
        <div className={`w-20 h-20 ${step.bgColor} rounded-2xl flex items-center justify-center shadow-lg relative z-10`}>
          <Icon className={`w-10 h-10 ${step.color}`} />
        </div>
        <div className="absolute top-0 -mt-3 bg-white border-2 border-slate-200 rounded-full w-8 h-8 flex items-center justify-center text-sm font-bold text-slate-600">
          {index + 1}
        </div>
      </div>

      {/* Content */}
      <div className="text-center">
        <h3 className={`text-xl font-bold ${step.color} mb-2`}>{step.title}</h3>
        <p className="text-slate-600 mb-3">{step.description}</p>

        {/* Time Badge */}
        <div className="inline-flex items-center gap-2 bg-slate-100 px-3 py-1 rounded-full text-sm font-semibold text-slate-700 mb-4">
          <span className="w-2 h-2 bg-success-500 rounded-full animate-pulse" />
          {step.time}
        </div>

        {/* Example */}
        <div className={`${step.bgColor} border-2 border-${step.color.replace('text-', '')}-200 rounded-xl p-4 text-left`}>
          <p className="text-xs text-slate-500 uppercase font-semibold mb-2">Example</p>
          <p className="text-sm text-slate-700 italic">"{step.example}"</p>
        </div>
      </div>

      {/* Arrow (Desktop Only) */}
      {index < journeySteps.length - 1 && (
        <div className="hidden lg:block absolute top-24 -right-4 z-20">
          <ArrowRight className="w-8 h-8 text-slate-300" />
        </div>
      )}
    </motion.div>
  );
};

export default CustomerJourney;

