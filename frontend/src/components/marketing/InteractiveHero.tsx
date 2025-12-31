/**
 * Interactive Hero Component
 * Live demo of SEE → UNDERSTAND → TRANSFORM workflow
 */

import React, { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { ArrowRight, Eye, Brain, Sparkles, Upload, CheckCircle } from 'lucide-react';
import { Button } from '../ui/Button';

type Phase = 'idle' | 'see' | 'understand' | 'transform' | 'complete';

interface DemoData {
  image: string;
  roomType: string;
  analysis: {
    materials: string[];
    condition: string;
  };
  estimate: {
    low: number;
    high: number;
    timeline: string;
  };
  transformImage: string;
}

const sampleData: DemoData = {
  image: '/samples/kitchen-before.jpg',
  roomType: 'Kitchen',
  analysis: {
    materials: ['Oak cabinets', 'Laminate countertops', 'Ceramic tile floor'],
    condition: 'Good condition, outdated style'
  },
  estimate: {
    low: 15000,
    high: 25000,
    timeline: '2-3 weeks'
  },
  transformImage: '/samples/kitchen-after.jpg'
};

export const InteractiveHero: React.FC = () => {
  const [currentPhase, setCurrentPhase] = useState<Phase>('idle');
  const [showDemo, setShowDemo] = useState(false);

  const startDemo = () => {
    setShowDemo(true);
    setCurrentPhase('see');

    // Simulate phase progression
    setTimeout(() => setCurrentPhase('understand'), 2000);
    setTimeout(() => setCurrentPhase('transform'), 4000);
    setTimeout(() => setCurrentPhase('complete'), 6000);
  };

  const resetDemo = () => {
    setCurrentPhase('idle');
    setShowDemo(false);
  };

  return (
    <div className="grid lg:grid-cols-2 gap-12 items-center">
      {/* Left: Content */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.6 }}
      >
        <h1 className="text-5xl lg:text-6xl font-bold text-slate-900 mb-6 leading-tight">
          Stop guessing.{' '}
          <span className="text-primary-600">Start building.</span>
          <span className="block text-slate-900 mt-2">
            AI-powered precision for every project.
          </span>
        </h1>

        <p className="text-xl text-slate-600 mb-8 leading-relaxed">
          Get <strong>clarity</strong> on what's possible, <strong>confidence</strong> in your decisions, and <strong>control</strong> over your projects. Transform complexity into clarity in minutes, not weeks.
        </p>

        {/* 3 Phases */}
        <div className="space-y-4 mb-8">
          <PhaseIndicator
            icon={Eye}
            title="SEE"
            description="Upload photos, describe your vision"
            active={currentPhase === 'see'}
            complete={['understand', 'transform', 'complete'].includes(currentPhase)}
          />
          <PhaseIndicator
            icon={Brain}
            title="UNDERSTAND"
            description="Get instant cost estimates & material calculations"
            active={currentPhase === 'understand'}
            complete={['transform', 'complete'].includes(currentPhase)}
          />
          <PhaseIndicator
            icon={Sparkles}
            title="TRANSFORM"
            description="Visualize designs before you commit"
            active={currentPhase === 'transform'}
            complete={currentPhase === 'complete'}
          />
        </div>

        <div className="flex flex-col sm:flex-row gap-4">
          {!showDemo ? (
            <Button
              variant="primary"
              size="lg"
              rightIcon={<ArrowRight className="w-5 h-5" />}
              onClick={startDemo}
            >
              See It In Action
            </Button>
          ) : (
            <Button
              variant="outline"
              size="lg"
              onClick={resetDemo}
            >
              Try Again
            </Button>
          )}
        </div>

        {/* Trust Indicators */}
        <div className="flex flex-wrap items-center gap-6 mt-8 text-sm text-slate-600">
          <div className="flex items-center space-x-2">
            <CheckCircle className="w-5 h-5 text-success-500" />
            <span>Powered by Gemini 2.5 Flash</span>
          </div>
          <div className="flex items-center space-x-2">
            <CheckCircle className="w-5 h-5 text-success-500" />
            <span>Free Beta Access</span>
          </div>
        </div>
      </motion.div>

      {/* Right: Interactive Demo */}
      <DemoArea
        phase={currentPhase}
        data={sampleData}
        showDemo={showDemo}
      />
    </div>
  );
};

// Phase Indicator Component
interface PhaseIndicatorProps {
  icon: React.ElementType;
  title: string;
  description: string;
  active: boolean;
  complete: boolean;
}

const PhaseIndicator: React.FC<PhaseIndicatorProps> = ({
  icon: Icon,
  title,
  description,
  active,
  complete
}) => {
  return (
    <motion.div
      className={`flex items-start gap-4 p-4 rounded-xl transition-all ${active
        ? 'bg-primary-50 border-2 border-primary-500'
        : complete
          ? 'bg-success-50 border-2 border-success-500'
          : 'bg-slate-50 border-2 border-slate-200'
        }`}
      animate={active ? { scale: [1, 1.02, 1] } : {}}
      transition={{ duration: 1, repeat: active ? Infinity : 0 }}
    >
      <div className={`w-10 h-10 rounded-lg flex items-center justify-center ${active
        ? 'bg-primary-500'
        : complete
          ? 'bg-success-500'
          : 'bg-slate-300'
        }`}>
        {complete ? (
          <CheckCircle className="w-6 h-6 text-white" />
        ) : (
          <Icon className="w-6 h-6 text-white" />
        )}
      </div>
      <div className="flex-1">
        <h3 className="font-bold text-slate-900">{title}</h3>
        <p className="text-sm text-slate-600">{description}</p>
      </div>
    </motion.div>
  );
};

// Demo Area Component (to be continued in next file)
interface DemoAreaProps {
  phase: Phase;
  data: DemoData;
  showDemo: boolean;
}

const DemoArea: React.FC<DemoAreaProps> = ({ phase, data, showDemo }) => {
  if (!showDemo) {
    return (
      <motion.div
        initial={{ opacity: 0, scale: 0.95 }}
        animate={{ opacity: 1, scale: 1 }}
        className="bg-gradient-to-br from-primary-50 to-primary-100 rounded-2xl p-12 flex items-center justify-center border-2 border-primary-200"
      >
        <div className="text-center">
          <Upload className="w-16 h-16 text-primary-400 mx-auto mb-4" />
          <p className="text-lg text-primary-700 font-medium">
            Click "See It In Action" to start the demo
          </p>
        </div>
      </motion.div>
    );
  }

  return (
    <motion.div
      initial={{ opacity: 0, scale: 0.95 }}
      animate={{ opacity: 1, scale: 1 }}
      className="bg-white rounded-2xl shadow-2xl overflow-hidden border border-slate-200"
    >
      <AnimatePresence mode="wait">
        {phase === 'see' && <SeePhase data={data} />}
        {phase === 'understand' && <UnderstandPhase data={data} />}
        {(phase === 'transform' || phase === 'complete') && <TransformPhase data={data} />}
      </AnimatePresence>
    </motion.div>
  );
};

// Phase Components (simplified for demo)
const SeePhase: React.FC<{ data: DemoData }> = ({ data }) => (
  <motion.div
    key="see"
    initial={{ opacity: 0 }}
    animate={{ opacity: 1 }}
    exit={{ opacity: 0 }}
    className="p-6"
  >
    <div className="flex items-center gap-2 mb-4">
      <Eye className="w-5 h-5 text-primary-600" />
      <h3 className="font-bold text-slate-900">SEE: Analyzing your space...</h3>
    </div>
    <div className="bg-slate-100 rounded-lg h-64 flex items-center justify-center">
      <p className="text-slate-500">Sample {data.roomType} Image</p>
    </div>
  </motion.div>
);

const UnderstandPhase: React.FC<{ data: DemoData }> = ({ data }) => (
  <motion.div
    key="understand"
    initial={{ opacity: 0 }}
    animate={{ opacity: 1 }}
    exit={{ opacity: 0 }}
    className="p-6"
  >
    <div className="flex items-center gap-2 mb-4">
      <Brain className="w-5 h-5 text-primary-600" />
      <h3 className="font-bold text-slate-900">UNDERSTAND: Cost Analysis</h3>
    </div>
    <div className="space-y-4">
      <div className="bg-primary-50 p-4 rounded-lg">
        <p className="text-sm text-slate-600 mb-2">Estimated Cost</p>
        <p className="text-3xl font-bold text-primary-600">
          ${data.estimate.low.toLocaleString()} - ${data.estimate.high.toLocaleString()}
        </p>
      </div>
      <div className="bg-slate-50 p-4 rounded-lg">
        <p className="text-sm text-slate-600 mb-2">Timeline</p>
        <p className="text-lg font-semibold text-slate-900">{data.estimate.timeline}</p>
      </div>
    </div>
  </motion.div>
);

const TransformPhase: React.FC<{ data: DemoData }> = ({ data }) => (
  <motion.div
    key="transform"
    initial={{ opacity: 0 }}
    animate={{ opacity: 1 }}
    exit={{ opacity: 0 }}
    className="p-6"
  >
    <div className="flex items-center gap-2 mb-4">
      <Sparkles className="w-5 h-5 text-primary-600" />
      <h3 className="font-bold text-slate-900">TRANSFORM: Your New {data.roomType}</h3>
    </div>
    <div className="bg-gradient-to-br from-primary-100 to-primary-200 rounded-lg h-64 flex items-center justify-center">
      <p className="text-primary-700 font-medium">Photorealistic Design Preview</p>
    </div>
  </motion.div>
);

export default InteractiveHero;

