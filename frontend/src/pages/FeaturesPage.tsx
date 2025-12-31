/**
 * HomeView AI - Features Page
 * 
 * Detailed features page with:
 * - 8 workflows detailed descriptions
 * - Comparison matrix (HomeView vs. competitors)
 * - How it works section
 * - Interactive demos
 */

import React from 'react';
import { Link } from 'react-router-dom';
import { motion } from 'framer-motion';
import {
  ArrowRight,
  Calculator,
  Palette,
  Wrench,
  ShoppingCart,
  DollarSign,
  Hammer,
  Home,
  Armchair,
  CheckCircle,
  X
} from 'lucide-react';
import { Button } from '../components/ui/Button';
import SEO from '../components/SEO';

const FeaturesPage: React.FC = () => {
  return (
    <div className="min-h-screen bg-cream-300">
      <SEO
        title="Features - 8 AI-Powered Workflows for Home Improvement"
        description="Explore HomeView's 8 complete workflows: Design Studio, Cost Estimator, Material Calculator, Fix & Repair, Buyer Report, and more. Professional-grade AI tools for every home project."
        keywords="home improvement features, AI design studio, cost estimator, material calculator, renovation workflows, home repair tools"
        url="/features"
      />
      {/* Header */}
      <header className="sticky top-0 z-50 bg-cream-100/95 backdrop-blur-md border-b border-cream-400">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center h-16">
            <Link to="/" className="flex items-center space-x-3">
              <img
                src="/logo.png"
                alt="HomeView AI Logo"
                className="w-10 h-10 object-contain"
              />
              <span className="text-xl font-bold text-gradient-brand">HomeView</span>
            </Link>
            <nav className="hidden md:flex items-center space-x-8">
              <Link to="/features" className="text-primary-600 font-medium">Features</Link>
              <Link to="/pricing" className="text-slate-700 hover:text-primary-600 transition-colors">Pricing</Link>
              <Link to="/about" className="text-slate-700 hover:text-primary-600 transition-colors">About</Link>
              <Link to="/blog" className="text-slate-700 hover:text-primary-600 transition-colors">Blog</Link>
            </nav>
            <Link to="/dashboard/chat">
              <Button variant="primary" size="sm" rightIcon={<ArrowRight className="w-4 h-4" />}>
                Start Free Beta
              </Button>
            </Link>
          </div>
        </div>
      </header>

      {/* Hero */}
      <section className="py-20 bg-gradient-subtle">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 text-center">
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.6 }}
          >
            <h1 className="text-5xl lg:text-6xl font-bold text-slate-900 mb-6">
              8 AI Workflows.
              <span className="block text-gradient-brand mt-2">One Powerful Platform.</span>
            </h1>
            <p className="text-xl text-slate-600 max-w-3xl mx-auto mb-8">
              Everything you need to plan, design, and execute your renovation project—powered by Google's most advanced AI.
            </p>
          </motion.div>
        </div>
      </section>

      {/* Workflows Grid */}
      <section className="py-20 bg-cream-200">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="grid lg:grid-cols-2 gap-12">
            {workflows.map((workflow, index) => (
              <WorkflowDetailCard key={workflow.title} workflow={workflow} index={index} />
            ))}
          </div>
        </div>
      </section>

      {/* Comparison Matrix */}
      <section className="py-20 bg-cream-300">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true }}
            transition={{ duration: 0.6 }}
            className="text-center mb-16"
          >
            <h2 className="text-4xl font-bold text-slate-900 mb-4">
              HomeView vs. Competitors
            </h2>
            <p className="text-xl text-slate-600">
              The only platform that does it all
            </p>
          </motion.div>

          <div className="bg-white rounded-2xl shadow-card overflow-hidden">
            <div className="overflow-x-auto">
              <table className="w-full">
                <thead className="bg-slate-50">
                  <tr>
                    <th className="px-6 py-4 text-left text-sm font-bold text-slate-900">Feature</th>
                    <th className="px-6 py-4 text-center text-sm font-bold text-primary-600">HomeView</th>
                    <th className="px-6 py-4 text-center text-sm font-medium text-slate-600">Design Tools</th>
                    <th className="px-6 py-4 text-center text-sm font-medium text-slate-600">Estimation Tools</th>
                    <th className="px-6 py-4 text-center text-sm font-medium text-slate-600">Sustainability Tools</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-200">
                  {comparisonFeatures.map((feature, index) => (
                    <tr key={index} className="hover:bg-slate-50 transition-colors">
                      <td className="px-6 py-4 text-sm text-slate-900">{feature.name}</td>
                      <td className="px-6 py-4 text-center">
                        {feature.homerview ? (
                          <CheckCircle className="w-5 h-5 text-success-500 mx-auto" />
                        ) : (
                          <X className="w-5 h-5 text-slate-300 mx-auto" />
                        )}
                      </td>
                      <td className="px-6 py-4 text-center">
                        {feature.designTools ? (
                          <CheckCircle className="w-5 h-5 text-success-500 mx-auto" />
                        ) : (
                          <X className="w-5 h-5 text-slate-300 mx-auto" />
                        )}
                      </td>
                      <td className="px-6 py-4 text-center">
                        {feature.estimationTools ? (
                          <CheckCircle className="w-5 h-5 text-success-500 mx-auto" />
                        ) : (
                          <X className="w-5 h-5 text-slate-300 mx-auto" />
                        )}
                      </td>
                      <td className="px-6 py-4 text-center">
                        {feature.sustainabilityTools ? (
                          <CheckCircle className="w-5 h-5 text-success-500 mx-auto" />
                        ) : (
                          <X className="w-5 h-5 text-slate-300 mx-auto" />
                        )}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </div>
      </section>

      {/* CTA */}
      <section className="py-20 bg-gradient-brand text-white">
        <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 text-center">
          <h2 className="text-4xl font-bold mb-6">Ready to Get Started?</h2>
          <p className="text-xl mb-8 opacity-90">
            Join 10,000+ homeowners using HomeView to plan smarter renovations
          </p>
          <Link to="/dashboard/chat">
            <Button
              variant="secondary"
              size="lg"
              rightIcon={<ArrowRight className="w-5 h-5" />}
              className="bg-white text-primary-600 hover:bg-slate-50"
            >
              Start Free Beta
            </Button>
          </Link>
        </div>
      </section>
    </div>
  );
};

// Workflows data
const workflows = [
  {
    icon: Calculator,
    title: 'Material Calculator',
    description: 'Never over-buy materials again with AI-powered precision calculations',
    features: [
      'Upload room photos for instant analysis',
      'Precise measurements using computer vision',
      '2-step review process for accuracy',
      'Real-time pricing from major North American retailers',
      'Waste reduction: 15-20% less over-buying',
    ],
    link: '/dashboard/workflows',
  },
  {
    icon: Palette,
    title: 'Design Studio',
    description: 'Visualize your renovation before spending a dollar',
    features: [
      'AI-powered design transformations',
      'Multiple style options (modern, traditional, etc.)',
      'Before/after comparisons',
      'High-quality renders in seconds',
      'Export designs for contractor quotes',
    ],
    link: '/dashboard/studio',
  },
  {
    icon: Wrench,
    title: 'Fix & Repair',
    description: 'Diagnose issues and get repair guidance before calling a pro',
    features: [
      'Upload photos of problems',
      'AI diagnosis with confidence scores',
      'Step-by-step repair instructions',
      'DIY vs. pro recommendations',
      'Material and tool lists',
    ],
    link: '/dashboard/fix-repair',
  },
  {
    icon: ShoppingCart,
    title: 'Product Comparison',
    description: 'Find the best value across North American retailers',
    features: [
      'Multi-retailer price comparison',
      'Quality ratings and reviews',
      'Sustainability scores',
      'Availability checking',
      'Direct purchase links',
    ],
    link: '/dashboard/workflows',
  },
  {
    icon: DollarSign,
    title: 'Cost Estimator',
    description: 'Know exactly what your project will cost',
    features: [
      'Detailed cost breakdowns',
      'Labor + materials estimates',
      'Regional pricing (Vancouver, Toronto, Calgary)',
      'Budget planning tools',
      'ROI calculations for upgrades',
    ],
    link: '/dashboard/workflows',
  },
  {
    icon: Hammer,
    title: 'Installation Assessment',
    description: 'Honest DIY feasibility ratings—no sugar-coating',
    features: [
      'Skill level requirements',
      'Time estimates',
      'Tool requirements',
      'Safety considerations',
      'When to hire a professional',
    ],
    link: '/dashboard/workflows',
  },
  {
    icon: Home,
    title: 'Buyer Report',
    description: 'Evaluate properties with renovation cost insights',
    features: [
      'Renovation cost estimates',
      'Issue identification',
      'Upgrade recommendations',
      'ROI projections',
      'Negotiation leverage data',
    ],
    link: '/dashboard/workflows',
  },
  {
    icon: Armchair,
    title: 'Space Filler',
    description: 'Transform empty spaces with AI-powered design',
    features: [
      'Furniture placement suggestions',
      'Style matching',
      'Budget-conscious options',
      'Shoppable product links',
      'Room layout optimization',
    ],
    link: '/dashboard/fill-space',
  },
];

// Comparison features
const comparisonFeatures = [
  { name: 'AI Design Visualization', homerview: true, designTools: true, estimationTools: false, sustainabilityTools: false },
  { name: 'Material Calculations', homerview: true, designTools: false, estimationTools: true, sustainabilityTools: false },
  { name: 'Cost Estimation (Real Pricing)', homerview: true, designTools: false, estimationTools: true, sustainabilityTools: false },
  { name: 'DIY Feasibility Assessment', homerview: true, designTools: false, estimationTools: false, sustainabilityTools: false },
  { name: 'Issue Diagnosis & Repair', homerview: true, designTools: false, estimationTools: false, sustainabilityTools: false },
  { name: 'Product Comparison', homerview: true, designTools: false, estimationTools: false, sustainabilityTools: false },
  { name: 'Environmental Impact', homerview: true, designTools: false, estimationTools: false, sustainabilityTools: true },
  { name: 'Google Search Grounding', homerview: true, designTools: false, estimationTools: false, sustainabilityTools: false },
  { name: 'North American Suppliers', homerview: true, designTools: false, estimationTools: false, sustainabilityTools: false },
  { name: 'Building Code Compliance', homerview: true, designTools: false, estimationTools: false, sustainabilityTools: false },
];

// Workflow Detail Card Component
const WorkflowDetailCard: React.FC<{ workflow: typeof workflows[0]; index: number }> = ({ workflow, index }) => {
  const Icon = workflow.icon;

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      whileInView={{ opacity: 1, y: 0 }}
      viewport={{ once: true }}
      transition={{ duration: 0.6, delay: index * 0.1 }}
      className="bg-white rounded-xl p-8 shadow-card border border-slate-100"
    >
      <div className="flex items-start space-x-4 mb-6">
        <div className="w-14 h-14 bg-primary-50 rounded-lg flex items-center justify-center flex-shrink-0">
          <Icon className="w-7 h-7 text-primary-600" />
        </div>
        <div>
          <h3 className="text-2xl font-bold text-slate-900 mb-2">{workflow.title}</h3>
          <p className="text-slate-600">{workflow.description}</p>
        </div>
      </div>

      <ul className="space-y-3 mb-6">
        {workflow.features.map((feature, idx) => (
          <li key={idx} className="flex items-start space-x-3">
            <CheckCircle className="w-5 h-5 text-success-500 flex-shrink-0 mt-0.5" />
            <span className="text-slate-700">{feature}</span>
          </li>
        ))}
      </ul>

      <Link to={workflow.link}>
        <Button variant="outline" fullWidth rightIcon={<ArrowRight className="w-4 h-4" />}>
          Try {workflow.title}
        </Button>
      </Link>
    </motion.div>
  );
};

export default FeaturesPage;

