/**
 * Workflows Page - Specialized workflow mini-apps
 *
 * Provides standalone workflow tools for:
 * - Buyer Report Generation
 * - Product Comparison
 * - Material Quantity Calculator
 * - Cost Estimation (future)
 * - Installation Assessment (future)
 */

import React, { useState } from 'react';
import { motion } from 'framer-motion';
import BuyerReportWorkflow from '../components/workflows/BuyerReportWorkflow';
import MaterialCalculatorWorkflow from '../components/workflows/MaterialCalculatorWorkflow';
import ProductComparisonWorkflow from '../components/workflows/ProductComparisonWorkflow';
import CostEstimatorWorkflow from '../components/workflows/CostEstimatorWorkflow';
import InstallationAssessmentWorkflow from '../components/workflows/InstallationAssessmentWorkflow';
import FillSpaceWorkflow from '../components/workflows/FillSpaceWorkflow';
import DesignIdeasWorkflow from '../components/workflows/DesignIdeasWorkflow';
import FixRepairWorkflow from '../components/workflows/FixRepairWorkflow';

interface WorkflowCard {
  id: string;
  title: string;
  description: string;
  icon: string;
  status: 'active' | 'coming-soon';
  component?: React.ComponentType;
}

const workflows: WorkflowCard[] = [
  {
    id: 'buyer-report',
    title: 'Buyer Report',
    description: 'Get comprehensive product analysis with reviews, comparisons, and recommendations',
    icon: '📊',
    status: 'active',
    component: BuyerReportWorkflow,
  },
  {
    id: 'product-comparison',
    title: 'Product Comparison',
    description: 'Compare 2-3 products side-by-side with AI-powered insights and pricing',
    icon: '⚖️',
    status: 'active',
    component: ProductComparisonWorkflow,
  },
  {
    id: 'cost-estimation',
    title: 'Cost Estimator',
    description: 'Estimate project costs with material and labor breakdown',
    icon: '💰',
    status: 'active',
    component: CostEstimatorWorkflow,
  },
  {
    id: 'material-calculator',
    title: 'Material Calculator',
    description: 'Calculate exact quantities of materials needed for your project',
    icon: '📐',
    status: 'active',
    component: MaterialCalculatorWorkflow,
  },
  {
    id: 'installation-assessment',
    title: 'Installation Assessment',
    description: 'Assess installation difficulty and get step-by-step guidance',
    icon: '🔧',
    status: 'active',
    component: InstallationAssessmentWorkflow,
  },
  {
    id: 'fill-space',
    title: 'Fill in Space',
    description: 'Transform unused spaces with product recommendations and shopping lists',
    icon: '💡',
    status: 'active',
    component: FillSpaceWorkflow,
  },
  {
    id: 'design-ideas',
    title: 'Design Ideas Comparison',
    description: 'Get 3-5 design options with objective comparison and AI recommendations',
    icon: '✨',
    status: 'active',
    component: DesignIdeasWorkflow,
  },
  {
    id: 'fix-repair',
    title: 'Fix & Repair',
    description: 'Diagnose problems and get step-by-step repair guidance with visual aids',
    icon: '🔨',
    status: 'active',
    component: FixRepairWorkflow,
  },
];

export default function WorkflowsPage() {
  const [selectedWorkflow, setSelectedWorkflow] = useState<string | null>(null);

  const selectedWorkflowData = workflows.find(w => w.id === selectedWorkflow);

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-50 via-blue-50 to-indigo-50">
      {/* Header */}
      <div className="bg-white border-b border-slate-200 shadow-sm">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
          <div className="flex items-center justify-between">
            <div>
              <h1 className="text-3xl font-bold text-slate-900">Workflow Tools</h1>
              <p className="mt-1 text-sm text-slate-600">
                Specialized mini-apps for product analysis and project planning
              </p>
            </div>
            {selectedWorkflow && (
              <button
                onClick={() => setSelectedWorkflow(null)}
                className="px-4 py-2 text-sm font-medium text-slate-700 bg-white border border-slate-300 rounded-lg hover:bg-slate-50 transition-colors"
              >
                ← Back to Workflows
              </button>
            )}
          </div>
        </div>
      </div>

      {/* Content */}
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {!selectedWorkflow ? (
          /* Workflow Grid */
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {workflows.map((workflow, index) => (
              <motion.div
                key={workflow.id}
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: index * 0.1 }}
                className={`bg-white rounded-xl shadow-sm border border-slate-200 p-6 ${workflow.status === 'active'
                  ? 'hover:shadow-md hover:border-blue-300 cursor-pointer transition-all'
                  : 'opacity-60'
                  }`}
                onClick={() => workflow.status === 'active' && setSelectedWorkflow(workflow.id)}
              >
                <div className="flex items-start justify-between mb-4">
                  <div className="text-4xl">{workflow.icon}</div>
                  {workflow.status === 'coming-soon' && (
                    <span className="px-2 py-1 text-xs font-medium text-amber-700 bg-amber-100 rounded-full">
                      Coming Soon
                    </span>
                  )}
                </div>
                <h3 className="text-lg font-semibold text-slate-900 mb-2">
                  {workflow.title}
                </h3>
                <p className="text-sm text-slate-600">
                  {workflow.description}
                </p>
              </motion.div>
            ))}
          </div>
        ) : (
          /* Selected Workflow */
          <motion.div
            initial={{ opacity: 0, scale: 0.95 }}
            animate={{ opacity: 1, scale: 1 }}
            className="bg-white rounded-xl shadow-sm border border-slate-200 p-8"
          >
            {selectedWorkflowData?.component && (
              <selectedWorkflowData.component />
            )}
          </motion.div>
        )}
      </div>
    </div>
  );
}

