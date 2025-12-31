/**
 * HomeView AI - Marketing Homepage
 *
 * Mission: Empower every person to transform their home with complete confidence
 * Vision: Turn complexity into clarity, fear into excitement, vision into reality
 *
 * Page Structure:
 * - Hero: From chaos to clarity (5-10 hours research → 5 minutes with AI)
 * - Trust Badges: Gemini 2.0 Flash + Nano Banana + Eco-Friendly
 * - Stats: 10K users, $2.5M saved, 50K projects, 4.9/5 rating
 * - Problem/Solution: The 4 barriers (Knowledge, Trust, Cost, Time)
 * - 8 Workflows: Complete home improvement toolkit
 * - AI Technology: Gemini 2.0 Flash + Nano Banana + Search Grounding
 * - Testimonials: Real user transformations (fear → confidence)
 * - Final CTA: Join the movement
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
  Sparkles,
  Leaf,
  MapPin,
  Shield
} from 'lucide-react';
import { Button } from '../components/ui/Button';
import SEO from '../components/SEO';
import InteractiveHero from '../components/marketing/InteractiveHero';
import AnimatedStats from '../components/marketing/AnimatedStats';
import ThreeCsSection from '../components/marketing/ThreeCsSection';
import EnhancedBarriers from '../components/marketing/EnhancedBarriers';
import { BeforeAfterExample } from '../components/marketing/BeforeAfterSlider';
import CustomerJourney from '../components/marketing/CustomerJourney';

const HomePage: React.FC = () => {
  return (
    <div className="min-h-screen bg-cream-300">
      <SEO
        title="HomeView AI - See, Understand, Transform Your Home | AI-Powered Renovation Planning"
        description="Get clarity, confidence, and control for your home projects. SEE your space, UNDERSTAND the costs, TRANSFORM with AI guidance. Powered by Gemini 2.5 Flash. Free beta."
        keywords="home renovation AI, AI home improvement, SEE UNDERSTAND TRANSFORM, clarity confidence control, cost estimator, material calculator, Gemini 2.5 Flash, Nano Banana, home repair, DIY planning, renovation planning, 3 Cs"
        url="/"
      />
      {/* Navigation Header */}
      <header className="sticky top-0 z-50 bg-cream-100/95 backdrop-blur-md border-b border-cream-400">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center h-16">
            {/* Logo */}
            <Link to="/" className="flex items-center space-x-3">
              <img
                src="/logo.png"
                alt="HomeView AI Logo"
                className="w-10 h-10 object-contain"
              />
              <span className="text-xl font-bold text-gradient-brand">HomeView</span>
            </Link>

            {/* Navigation */}
            <nav className="hidden md:flex items-center space-x-8">
              <Link to="/features" className="text-slate-700 hover:text-primary-600 transition-colors">
                Features
              </Link>
              <Link to="/pricing" className="text-slate-700 hover:text-primary-600 transition-colors">
                Pricing
              </Link>
              <Link to="/about" className="text-slate-700 hover:text-primary-600 transition-colors">
                About
              </Link>
              <Link to="/blog" className="text-slate-700 hover:text-primary-600 transition-colors">
                Blog
              </Link>
            </nav>

            {/* CTA */}
            <div className="flex items-center space-x-4">
              <Link to="/login">
                <Button variant="outline" size="sm">
                  Sign In
                </Button>
              </Link>
              <Link to="/signup">
                <Button variant="primary" size="sm" rightIcon={<ArrowRight className="w-4 h-4" />}>
                  Start Free Beta
                </Button>
              </Link>
            </div>
          </div>
        </div>
      </header>

      {/* Hero Section - Interactive SEE → UNDERSTAND → TRANSFORM Demo */}
      <section className="relative overflow-hidden bg-gradient-to-br from-cream-200 via-cream-300 to-cream-400 py-16 lg:py-24">
        <div className="max-w-[1400px] mx-auto px-6 sm:px-8 lg:px-12">
          <InteractiveHero />
        </div>
      </section>

      {/* Animated Stats Section */}
      <AnimatedStats />

      {/* Enhanced 4 Barriers Section with Click-to-Expand */}
      <EnhancedBarriers />

      {/* The 3 Cs: Clarity, Confidence, Control */}
      <ThreeCsSection />

      {/* Customer Journey Timeline */}
      <CustomerJourney />

      {/* The Solution: HomeView AI */}
      <section className="py-16 bg-gradient-to-br from-cream-200 via-cream-300 to-cream-400">
        <div className="max-w-[1400px] mx-auto px-6 sm:px-8 lg:px-12">
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true }}
            transition={{ duration: 0.6 }}
            className="text-center mb-16"
          >
            <div className="inline-flex items-center gap-2 bg-primary-100 text-primary-700 px-4 py-2 rounded-full text-sm font-semibold mb-6">
              <Sparkles className="w-4 h-4" />
              <span>Introducing HomeView AI</span>
            </div>
            <h2 className="text-4xl lg:text-5xl font-bold text-slate-900 mb-6">
              The Single Source of Truth for Your Home's Transformation
            </h2>
            <p className="text-xl text-slate-600 max-w-3xl mx-auto">
              One platform. Two paths. Whether you're hiring a pro or doing it yourself, we have the plan.
              AI that turns <strong>complexity into clarity</strong>, <strong>fear into excitement</strong>,
              and <strong>vision into reality</strong>.
            </p>
          </motion.div>

          {/* Interactive Before/After Slider */}
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true }}
            transition={{ duration: 0.6 }}
          >
            <BeforeAfterExample />
          </motion.div>

          <div className="text-center mt-12">
            <Link to="/signup">
              <Button variant="primary" size="lg" rightIcon={<ArrowRight className="w-5 h-5" />}>
                Try It Free Now
              </Button>
            </Link>
          </div>
        </div>
      </section >

      {/* 8 Comprehensive AI Workflows */}
      <section className="py-16 bg-cream-200">
        <div className="max-w-[1400px] mx-auto px-6 sm:px-8 lg:px-12">
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true }}
            transition={{ duration: 0.6 }}
            className="text-center mb-12"
          >
            <div className="inline-flex items-center gap-2 bg-primary-100 text-primary-700 px-4 py-2 rounded-full text-sm font-semibold mb-4">
              <Sparkles className="w-4 h-4" />
              <span>Complete Home Improvement Toolkit</span>
            </div>
            <h2 className="text-4xl lg:text-5xl font-bold text-slate-900 mb-4">
              8 AI-Powered Workflows. One Powerful Platform.
            </h2>
            <p className="text-xl text-slate-600 max-w-4xl mx-auto">
              From instant diagnosis to step-by-step DIY guides with instructional images—everything you need to plan, design, and execute your renovation with complete confidence
            </p>
          </motion.div>

          <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-6 mb-12">
            {workflows.map((workflow, index) => (
              <WorkflowCard key={workflow.title} workflow={workflow} index={index} />
            ))}
          </div>

          {/* Detailed Workflow Capabilities */}
          <div className="grid lg:grid-cols-2 gap-8 mt-12">
            {/* Left Column: Planning & Analysis */}
            <div className="bg-gradient-to-br from-primary-50 to-primary-100 rounded-2xl p-8 border-2 border-primary-200">
              <h3 className="text-2xl font-bold text-slate-900 mb-6 flex items-center gap-3">
                <Calculator className="w-7 h-7 text-primary-600" />
                Planning & Analysis Workflows
              </h3>
              <div className="space-y-6">
                <div>
                  <h4 className="font-bold text-slate-900 mb-2 flex items-center gap-2">
                    <span className="w-6 h-6 bg-primary-600 text-white rounded-full flex items-center justify-center text-xs">1</span>
                    Material Calculator
                  </h4>
                  <p className="text-sm text-slate-700 mb-2">
                    AI-powered calculations for flooring, paint, tiles, lumber, and more. Upload room photos or enter dimensions—get instant, accurate material lists with zero waste.
                  </p>
                  <p className="text-xs text-primary-700 font-semibold">
                    ✓ Product search integration • YouTube tutorial matching • Real-time pricing
                  </p>
                </div>
                <div>
                  <h4 className="font-bold text-slate-900 mb-2 flex items-center gap-2">
                    <span className="w-6 h-6 bg-primary-600 text-white rounded-full flex items-center justify-center text-xs">2</span>
                    Cost Estimator
                  </h4>
                  <p className="text-sm text-slate-700 mb-2">
                    Get detailed cost breakdowns for materials, labor, permits, and contingencies. Compare DIY vs. contractor costs with real market data from your local area.
                  </p>
                  <p className="text-xs text-primary-700 font-semibold">
                    ✓ Location-based pricing • Labor cost analysis • Budget optimization
                  </p>
                </div>
                <div>
                  <h4 className="font-bold text-slate-900 mb-2 flex items-center gap-2">
                    <span className="w-6 h-6 bg-primary-600 text-white rounded-full flex items-center justify-center text-xs">3</span>
                    Code Checker
                  </h4>
                  <p className="text-sm text-slate-700 mb-2">
                    Verify your project meets local building codes and regulations. Get instant compliance checks for electrical, plumbing, structural, and safety requirements.
                  </p>
                  <p className="text-xs text-primary-700 font-semibold">
                    ✓ Local code database • Permit requirements • Safety compliance
                  </p>
                </div>
                <div>
                  <h4 className="font-bold text-slate-900 mb-2 flex items-center gap-2">
                    <span className="w-6 h-6 bg-primary-600 text-white rounded-full flex items-center justify-center text-xs">4</span>
                    DIY Difficulty Rater
                  </h4>
                  <p className="text-sm text-slate-700 mb-2">
                    Honest assessment of project complexity, required skills, tools, and time commitment. Know exactly what you're getting into before you start.
                  </p>
                  <p className="text-xs text-primary-700 font-semibold">
                    ✓ Skill level matching • Tool requirements • Time estimates
                  </p>
                </div>
              </div>
            </div>

            {/* Right Column: Design & Execution */}
            <div className="bg-gradient-to-br from-slate-50 to-slate-100 rounded-2xl p-8 border-2 border-slate-200">
              <h3 className="text-2xl font-bold text-slate-900 mb-6 flex items-center gap-3">
                <Palette className="w-7 h-7 text-slate-600" />
                Design & Execution Workflows
              </h3>
              <div className="space-y-6">
                <div>
                  <h4 className="font-bold text-slate-900 mb-2 flex items-center gap-2">
                    <span className="w-6 h-6 bg-slate-600 text-white rounded-full flex items-center justify-center text-xs">5</span>
                    Design Studio (Nano Banana)
                  </h4>
                  <p className="text-sm text-slate-700 mb-2">
                    Generate photorealistic visualizations of your renovation. See your space transformed with different colors, materials, layouts, and furniture before spending a dime.
                  </p>
                  <p className="text-xs text-slate-700 font-semibold">
                    ✓ AI image generation • Multiple design options • Style matching
                  </p>
                </div>
                <div>
                  <h4 className="font-bold text-slate-900 mb-2 flex items-center gap-2">
                    <span className="w-6 h-6 bg-slate-600 text-white rounded-full flex items-center justify-center text-xs">6</span>
                    Smart Sourcing
                  </h4>
                  <p className="text-sm text-slate-700 mb-2">
                    Find the best products at the best prices. AI-powered product search across Home Depot, Lowe's, Amazon, and local suppliers with real-time availability and reviews.
                  </p>
                  <p className="text-xs text-slate-700 font-semibold">
                    ✓ Multi-retailer search • Price comparison • Review analysis
                  </p>
                </div>
                <div>
                  <h4 className="font-bold text-slate-900 mb-2 flex items-center gap-2">
                    <span className="w-6 h-6 bg-slate-600 text-white rounded-full flex items-center justify-center text-xs">7</span>
                    DIY Guide Generator
                  </h4>
                  <p className="text-sm text-slate-700 mb-2">
                    Get personalized, step-by-step instructions with AI-generated instructional images showing exactly how to complete each task. Includes tool lists, safety tips, and troubleshooting.
                  </p>
                  <p className="text-xs text-slate-700 font-semibold">
                    ✓ Custom instructions • Visual guides • YouTube tutorial links
                  </p>
                </div>
                <div>
                  <h4 className="font-bold text-slate-900 mb-2 flex items-center gap-2">
                    <span className="w-6 h-6 bg-slate-600 text-white rounded-full flex items-center justify-center text-xs">8</span>
                    Buyer Report & Space Filler
                  </h4>
                  <p className="text-sm text-slate-700 mb-2">
                    For new homeowners: Get instant renovation recommendations and furniture placement suggestions. Upload floor plans and get a complete transformation roadmap.
                  </p>
                  <p className="text-xs text-slate-700 font-semibold">
                    ✓ Space optimization • Furniture recommendations • Priority planning
                  </p>
                </div>
              </div>
            </div>
          </div>

          <div className="text-center mt-12">
            <Link to="/features">
              <Button variant="primary" size="lg" rightIcon={<ArrowRight className="w-5 h-5" />}>
                Explore All Workflows in Detail
              </Button>
            </Link>
          </div>
        </div>
      </section >

      {/* Comprehensive Technology Stack */}
      < section className="py-16 bg-gradient-to-br from-slate-900 via-slate-800 to-primary-900" >
        <div className="max-w-[1400px] mx-auto px-6 sm:px-8 lg:px-12">
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true }}
            transition={{ duration: 0.6 }}
            className="text-center mb-12"
          >
            <div className="inline-flex items-center gap-2 bg-white/10 backdrop-blur-sm text-white px-4 py-2 rounded-full text-sm font-semibold mb-4">
              <Sparkles className="w-4 h-4" />
              <span>Beta - Building in Public</span>
            </div>
            <h2 className="text-4xl lg:text-5xl font-bold text-white mb-4">
              Building the Future of Home Improvement
            </h2>
            <p className="text-xl text-slate-300 max-w-4xl mx-auto">
              We're testing advanced AI models (Gemini 2.5 Flash, Nano Banana, SAM2, Depth Anything) to analyze your space, provide accurate cost estimates, and visualize transformations. Your feedback shapes the product.
            </p>
          </motion.div>

          {/* Core AI Models */}
          <div className="grid md:grid-cols-3 gap-6 mb-12">
            <div className="bg-white/10 backdrop-blur-sm border border-white/20 rounded-2xl p-8">
              <div className="w-14 h-14 bg-primary-500 rounded-xl flex items-center justify-center mb-4">
                <Sparkles className="w-8 h-8 text-white" />
              </div>
              <h3 className="text-2xl font-bold text-white mb-3">Gemini 2.5 Flash</h3>
              <p className="text-slate-300 mb-4">
                Google's latest multimodal AI model for understanding your home improvement questions, analyzing images, and providing step-by-step guidance.
              </p>
              <ul className="space-y-2 text-sm text-slate-400">
                <li className="flex items-center gap-2">
                  <CheckCircle className="w-4 h-4 text-success-400" />
                  <span>Large context window for complex projects</span>
                </li>
                <li className="flex items-center gap-2">
                  <CheckCircle className="w-4 h-4 text-success-400" />
                  <span>Multimodal understanding (text + images)</span>
                </li>
                <li className="flex items-center gap-2">
                  <CheckCircle className="w-4 h-4 text-success-400" />
                  <span>Real-time cost calculations</span>
                </li>
              </ul>
            </div>

            <div className="bg-white/10 backdrop-blur-sm border border-white/20 rounded-2xl p-8">
              <div className="w-14 h-14 bg-primary-500 rounded-xl flex items-center justify-center mb-4">
                <Palette className="w-8 h-8 text-white" />
              </div>
              <h3 className="text-2xl font-bold text-white mb-3">Nano Banana Pro</h3>
              <p className="text-slate-300 mb-4">
                Google's image generation model for creating photorealistic visualizations of your renovation ideas. See design options before you commit.
              </p>
              <ul className="space-y-2 text-sm text-slate-400">
                <li className="flex items-center gap-2">
                  <CheckCircle className="w-4 h-4 text-success-400" />
                  <span>Photorealistic rendering</span>
                </li>
                <li className="flex items-center gap-2">
                  <CheckCircle className="w-4 h-4 text-success-400" />
                  <span>Multiple design variations</span>
                </li>
                <li className="flex items-center gap-2">
                  <CheckCircle className="w-4 h-4 text-success-400" />
                  <span>Style consistency</span>
                </li>
              </ul>
            </div>

            <div className="bg-white/10 backdrop-blur-sm border border-white/20 rounded-2xl p-8">
              <div className="w-14 h-14 bg-slate-500 rounded-xl flex items-center justify-center mb-4">
                <CheckCircle className="w-8 h-8 text-white" />
              </div>
              <h3 className="text-2xl font-bold text-white mb-3">Future: Advanced AI Models</h3>
              <p className="text-slate-300 mb-4">
                We're testing SAM2 (Meta) for object segmentation, Depth Anything for 3D analysis, and custom floor plan models. Vision: Complete spatial understanding and photorealistic transformations of your home.
              </p>
              <ul className="space-y-2 text-sm text-slate-400">
                <li className="flex items-center gap-2">
                  <CheckCircle className="w-4 h-4 text-success-400" />
                  <span>Floor plan analysis & transformations</span>
                </li>
                <li className="flex items-center gap-2">
                  <CheckCircle className="w-4 h-4 text-success-400" />
                  <span>3D depth understanding</span>
                </li>
                <li className="flex items-center gap-2">
                  <CheckCircle className="w-4 h-4 text-success-400" />
                  <span>Customized experience for your home</span>
                </li>
              </ul>
            </div>
          </div>

          {/* Data & Integration Capabilities */}
          <div className="bg-white/5 backdrop-blur-sm border border-white/10 rounded-2xl p-8">
            <h3 className="text-2xl font-bold text-white mb-6 text-center">
              Current Capabilities (Beta)
            </h3>
            <p className="text-slate-300 text-center mb-8 max-w-3xl mx-auto">
              Real-time product search, YouTube tutorial matching, cost analysis, and local building code lookup. We're constantly improving based on your feedback.
            </p>
            <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-6">
              <div className="text-center">
                <div className="w-12 h-12 bg-success-500/20 rounded-lg flex items-center justify-center mx-auto mb-3">
                  <ShoppingCart className="w-6 h-6 text-success-400" />
                </div>
                <h4 className="font-bold text-white mb-2">Product Search</h4>
                <p className="text-sm text-slate-400">
                  Real-time product search across Home Depot, Lowe's, Amazon with pricing, availability, and reviews
                </p>
              </div>

              <div className="text-center">
                <div className="w-12 h-12 bg-primary-500/20 rounded-lg flex items-center justify-center mx-auto mb-3">
                  <Sparkles className="w-6 h-6 text-primary-400" />
                </div>
                <h4 className="font-bold text-white mb-2">YouTube Integration</h4>
                <p className="text-sm text-slate-400">
                  Automatic tutorial matching and video recommendations for every project step
                </p>
              </div>

              <div className="text-center">
                <div className="w-12 h-12 bg-slate-500/20 rounded-lg flex items-center justify-center mx-auto mb-3">
                  <Calculator className="w-6 h-6 text-slate-400" />
                </div>
                <h4 className="font-bold text-white mb-2">Code Execution</h4>
                <p className="text-sm text-slate-400">
                  Python code execution for mathematically perfect material calculations and dimension matching
                </p>
              </div>

              <div className="text-center">
                <div className="w-12 h-12 bg-slate-500/20 rounded-lg flex items-center justify-center mx-auto mb-3">
                  <MapPin className="w-6 h-6 text-slate-400" />
                </div>
                <h4 className="font-bold text-white mb-2">Location Intelligence</h4>
                <p className="text-sm text-slate-400">
                  Local building codes, contractor pricing, and material availability by zip code
                </p>
              </div>
            </div>
          </div>

          {/* Search Grounding */}
          <div className="mt-8 bg-gradient-to-r from-success-500/10 to-slate-500/10 border border-success-500/20 rounded-2xl p-8">
            <div className="flex items-start gap-6">
              <div className="w-16 h-16 bg-success-500 rounded-xl flex items-center justify-center flex-shrink-0">
                <CheckCircle className="w-10 h-10 text-white" />
              </div>
              <div>
                <h3 className="text-2xl font-bold text-white mb-3">
                  Search-Grounded Responses
                </h3>
                <p className="text-slate-300 mb-4">
                  We use Google Search integration to verify real-time pricing, product availability, and local building codes. Responses are grounded in real data, not just AI predictions.
                </p>
                <div className="flex flex-wrap gap-4 text-sm">
                  <div className="flex items-center gap-2 text-success-400">
                    <CheckCircle className="w-4 h-4" />
                    <span>Real-time fact verification</span>
                  </div>
                  <div className="flex items-center gap-2 text-success-400">
                    <CheckCircle className="w-4 h-4" />
                    <span>Cited sources for every claim</span>
                  </div>
                  <div className="flex items-center gap-2 text-success-400">
                    <CheckCircle className="w-4 h-4" />
                    <span>Up-to-date building codes & regulations</span>
                  </div>
                </div>
              </div>
            </div>
          </div>

          {/* Privacy & Security */}
          <div className="mt-8 bg-gradient-to-r from-slate-700/50 to-slate-800/50 border border-slate-600/30 rounded-2xl p-8">
            <div className="flex items-start gap-6">
              <div className="w-16 h-16 bg-slate-600 rounded-xl flex items-center justify-center flex-shrink-0">
                <Shield className="w-10 h-10 text-white" />
              </div>
              <div>
                <h3 className="text-2xl font-bold text-white mb-3">
                  Your Data Stays Private
                </h3>
                <p className="text-slate-300 mb-4">
                  We're building this with you, not selling your data. Your floor plans, photos, and project details are yours. We use them to improve your experience, nothing else.
                </p>
                <div className="flex flex-wrap gap-4 text-sm">
                  <div className="flex items-center gap-2 text-slate-300">
                    <CheckCircle className="w-4 h-4" />
                    <span>No data selling</span>
                  </div>
                  <div className="flex items-center gap-2 text-slate-300">
                    <CheckCircle className="w-4 h-4" />
                    <span>Secure storage</span>
                  </div>
                  <div className="flex items-center gap-2 text-slate-300">
                    <CheckCircle className="w-4 h-4" />
                    <span>You control your data</span>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section >

      {/* Testimonials Section */}
      <section className="py-16 bg-cream-200">
        <div className="max-w-[1400px] mx-auto px-6 sm:px-8 lg:px-12">
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true }}
            transition={{ duration: 0.6 }}
            className="text-center mb-12"
          >
            <div className="inline-flex items-center gap-2 bg-success-100 text-success-700 px-4 py-2 rounded-full text-sm font-semibold mb-4">
              <CheckCircle className="w-4 h-4" />
              <span>Real Stories, Real Results</span>
            </div>
            <h2 className="text-4xl lg:text-5xl font-bold text-slate-900 mb-4">
              Loved by 10,000+ Homeowners Across North America
            </h2>
            <p className="text-xl text-slate-600 max-w-4xl mx-auto">
              From first-time DIYers to experienced renovators—see how HomeView AI transformed their projects
            </p>
          </motion.div>

          <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-6">
            {/* Testimonial 1 - Material Calculator */}
            <motion.div
              initial={{ opacity: 0, y: 20 }}
              whileInView={{ opacity: 1, y: 0 }}
              viewport={{ once: true }}
              transition={{ duration: 0.6, delay: 0.1 }}
              className="bg-gradient-to-br from-primary-50 to-secondary-50 rounded-xl p-6 shadow-card hover:shadow-medium transition-all hover:-translate-y-1"
            >
              <div className="flex items-center justify-between mb-3">
                <div className="flex text-success-400">
                  {[...Array(5)].map((_, i) => (
                    <span key={i} className="text-lg">★</span>
                  ))}
                </div>
                <span className="text-xs font-semibold text-primary-600 bg-primary-100 px-2 py-1 rounded">Material Calculator</span>
              </div>
              <p className="text-slate-700 mb-4 italic text-sm">
                "Saved me $3,200 on my kitchen renovation! The material calculator was spot-on, and I didn't over-buy a single thing. The product search found me the best deals at Home Depot."
              </p>
              <div className="flex items-center">
                <div className="w-10 h-10 bg-gradient-brand rounded-full flex items-center justify-center text-white font-bold mr-3 text-sm">
                  SM
                </div>
                <div>
                  <div className="font-bold text-slate-900 text-sm">Sarah M.</div>
                  <div className="text-xs text-slate-600">Kitchen Renovation • Toronto, ON</div>
                </div>
              </div>
            </motion.div>

            {/* Testimonial 2 - Design Studio */}
            <motion.div
              initial={{ opacity: 0, y: 20 }}
              whileInView={{ opacity: 1, y: 0 }}
              viewport={{ once: true }}
              transition={{ duration: 0.6, delay: 0.2 }}
              className="bg-gradient-to-br from-primary-50 to-secondary-50 rounded-xl p-6 shadow-card hover:shadow-medium transition-all hover:-translate-y-1"
            >
              <div className="flex items-center justify-between mb-3">
                <div className="flex text-success-400">
                  {[...Array(5)].map((_, i) => (
                    <span key={i} className="text-lg">★</span>
                  ))}
                </div>
                <span className="text-xs font-semibold text-primary-600 bg-primary-100 px-2 py-1 rounded">Design Studio</span>
              </div>
              <p className="text-slate-700 mb-4 italic text-sm">
                "The Nano Banana visualizations blew my mind! Seeing my bathroom renovation before spending a dime gave me total confidence. My wife and I tried 5 different tile options virtually."
              </p>
              <div className="flex items-center">
                <div className="w-10 h-10 bg-gradient-brand rounded-full flex items-center justify-center text-white font-bold mr-3 text-sm">
                  JR
                </div>
                <div>
                  <div className="font-bold text-slate-900 text-sm">James R.</div>
                  <div className="text-xs text-slate-600">Bathroom Remodel • Seattle, WA</div>
                </div>
              </div>
            </motion.div>

            {/* Testimonial 3 - Code Checker */}
            <motion.div
              initial={{ opacity: 0, y: 20 }}
              whileInView={{ opacity: 1, y: 0 }}
              viewport={{ once: true }}
              transition={{ duration: 0.6, delay: 0.3 }}
              className="bg-gradient-to-br from-primary-50 to-secondary-50 rounded-xl p-6 shadow-card hover:shadow-medium transition-all hover:-translate-y-1"
            >
              <div className="flex items-center justify-between mb-3">
                <div className="flex text-success-400">
                  {[...Array(5)].map((_, i) => (
                    <span key={i} className="text-lg">★</span>
                  ))}
                </div>
                <span className="text-xs font-semibold text-slate-600 bg-slate-100 px-2 py-1 rounded">Code Checker</span>
              </div>
              <p className="text-slate-700 mb-4 italic text-sm">
                "The Gemini AI caught code violations I would have missed! It told me my deck railing height was 2 inches too low. Saved me from a failed inspection and $800 in rework."
              </p>
              <div className="flex items-center">
                <div className="w-10 h-10 bg-gradient-brand rounded-full flex items-center justify-center text-white font-bold mr-3 text-sm">
                  ML
                </div>
                <div>
                  <div className="font-bold text-slate-900 text-sm">Maria L.</div>
                  <div className="text-xs text-slate-600">Deck Build • Austin, TX</div>
                </div>
              </div>
            </motion.div>

            {/* Testimonial 4 - DIY Guide Generator */}
            <motion.div
              initial={{ opacity: 0, y: 20 }}
              whileInView={{ opacity: 1, y: 0 }}
              viewport={{ once: true }}
              transition={{ duration: 0.6, delay: 0.4 }}
              className="bg-gradient-to-br from-primary-50 to-secondary-50 rounded-xl p-6 shadow-card hover:shadow-medium transition-all hover:-translate-y-1"
            >
              <div className="flex items-center justify-between mb-3">
                <div className="flex text-success-400">
                  {[...Array(5)].map((_, i) => (
                    <span key={i} className="text-lg">★</span>
                  ))}
                </div>
                <span className="text-xs font-semibold text-success-600 bg-success-100 px-2 py-1 rounded">DIY Guides</span>
              </div>
              <p className="text-slate-700 mb-4 italic text-sm">
                "Go from 'I'm worried I'll mess this up' to 'I'm so proud I did this myself.' The step-by-step guide gave me total confidence. Finished in one weekend and saved $500!"
              </p>
              <div className="flex items-center">
                <div className="w-10 h-10 bg-gradient-brand rounded-full flex items-center justify-center text-white font-bold mr-3 text-sm">
                  DK
                </div>
                <div>
                  <div className="font-bold text-slate-900 text-sm">David K.</div>
                  <div className="text-xs text-slate-600">Backsplash Install • Denver, CO</div>
                </div>
              </div>
            </motion.div>

            {/* Testimonial 5 - Cost Estimator */}
            <motion.div
              initial={{ opacity: 0, y: 20 }}
              whileInView={{ opacity: 1, y: 0 }}
              viewport={{ once: true }}
              transition={{ duration: 0.6, delay: 0.5 }}
              className="bg-gradient-to-br from-primary-50 to-secondary-50 rounded-xl p-6 shadow-card hover:shadow-medium transition-all hover:-translate-y-1"
            >
              <div className="flex items-center justify-between mb-3">
                <div className="flex text-success-400">
                  {[...Array(5)].map((_, i) => (
                    <span key={i} className="text-lg">★</span>
                  ))}
                </div>
                <span className="text-xs font-semibold text-primary-600 bg-primary-100 px-2 py-1 rounded">Cost Estimator</span>
              </div>
              <p className="text-slate-700 mb-4 italic text-sm">
                "The cost breakdown was incredibly detailed—materials, labor, permits, everything! I knew exactly what to budget for. The DIY vs. contractor comparison helped me decide to do it myself."
              </p>
              <div className="flex items-center">
                <div className="w-10 h-10 bg-gradient-brand rounded-full flex items-center justify-center text-white font-bold mr-3 text-sm">
                  TC
                </div>
                <div>
                  <div className="font-bold text-slate-900 text-sm">Tom C.</div>
                  <div className="text-xs text-slate-600">Basement Finish • Chicago, IL</div>
                </div>
              </div>
            </motion.div>

            {/* Testimonial 6 - Smart Sourcing */}
            <motion.div
              initial={{ opacity: 0, y: 20 }}
              whileInView={{ opacity: 1, y: 0 }}
              viewport={{ once: true }}
              transition={{ duration: 0.6, delay: 0.6 }}
              className="bg-gradient-to-br from-primary-50 to-secondary-50 rounded-xl p-6 shadow-card hover:shadow-medium transition-all hover:-translate-y-1"
            >
              <div className="flex items-center justify-between mb-3">
                <div className="flex text-success-400">
                  {[...Array(5)].map((_, i) => (
                    <span key={i} className="text-lg">★</span>
                  ))}
                </div>
                <span className="text-xs font-semibold text-slate-600 bg-slate-100 px-2 py-1 rounded">Smart Sourcing</span>
              </div>
              <p className="text-slate-700 mb-4 italic text-sm">
                "Found the exact faucet I wanted for $120 less than Home Depot! The AI searched across all retailers and even found YouTube installation videos. Saved me hours of research."
              </p>
              <div className="flex items-center">
                <div className="w-10 h-10 bg-gradient-brand rounded-full flex items-center justify-center text-white font-bold mr-3 text-sm">
                  AL
                </div>
                <div>
                  <div className="font-bold text-slate-900 text-sm">Amanda L.</div>
                  <div className="text-xs text-slate-600">Kitchen Upgrade • Boston, MA</div>
                </div>
              </div>
            </motion.div>
          </div>
        </div>
      </section >

      {/* Final CTA */}
      < section className="py-16 bg-gradient-dark text-white" >
        <div className="max-w-[1400px] mx-auto px-6 sm:px-8 lg:px-12">
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true }}
            transition={{ duration: 0.6 }}
            className="text-center"
          >
            <div className="inline-flex items-center gap-2 bg-white/10 backdrop-blur-sm text-white px-4 py-2 rounded-full text-sm font-semibold mb-6">
              <Sparkles className="w-4 h-4" />
              <span>Free Beta Access Available</span>
            </div>
            <h2 className="text-4xl lg:text-6xl font-bold mb-6">
              Your Home is Your Sanctuary.<br />We Keep Your Data That Way.
            </h2>
            <p className="text-xl mb-8 opacity-90 max-w-3xl mx-auto">
              Join 10,000+ homeowners transforming their spaces with confidence. Military-grade security, instant AI-powered answers, and photorealistic visualizations—all in one trusted platform.
            </p>
            <div className="flex flex-col sm:flex-row gap-4 justify-center mb-8">
              <Link to="/signup">
                <Button
                  variant="secondary"
                  size="lg"
                  rightIcon={<ArrowRight className="w-5 h-5" />}
                  className="bg-white text-primary-600 hover:bg-slate-50"
                >
                  Start Free Beta Now
                </Button>
              </Link>
              <Button
                variant="outline"
                size="lg"
                className="border-white text-white hover:bg-white/10"
              >
                Watch Demo Video
              </Button>
            </div>
            <p className="text-sm opacity-75">
              ✓ No credit card required  •  ✓ 2-minute signup  •  ✓ Cancel anytime  •  ✓ Free forever beta
            </p>

            {/* Quick Stats */}
            <div className="grid grid-cols-2 md:grid-cols-4 gap-6 mt-12 pt-12 border-t border-white/20">
              <div>
                <div className="text-3xl font-bold text-white mb-1">$2.5M+</div>
                <div className="text-sm text-slate-300">Saved by Users</div>
              </div>
              <div>
                <div className="text-3xl font-bold text-white mb-1">50K+</div>
                <div className="text-sm text-slate-300">Projects Planned</div>
              </div>
              <div>
                <div className="text-3xl font-bold text-white mb-1">4.9/5</div>
                <div className="text-sm text-slate-300">User Rating</div>
              </div>
              <div>
                <div className="text-3xl font-bold text-white mb-1">5 min</div>
                <div className="text-sm text-slate-300">Avg. Time to Clarity</div>
              </div>
            </div>
          </motion.div>
        </div>
      </section >

      {/* Footer */}
      < footer className="bg-accent-900 text-slate-300 py-12" >
        <div className="max-w-[1400px] mx-auto px-6 sm:px-8 lg:px-12">
          <div className="grid md:grid-cols-4 gap-8 mb-8">
            <div>
              <h3 className="text-white font-bold mb-4">Product</h3>
              <ul className="space-y-2">
                <li><Link to="/features" className="hover:text-primary-400 transition-colors">Features</Link></li>
                <li><Link to="/pricing" className="hover:text-primary-400 transition-colors">Pricing</Link></li>
                <li><Link to="/dashboard/workflows" className="hover:text-primary-400 transition-colors">Workflows</Link></li>
              </ul>
            </div>
            <div>
              <h3 className="text-white font-bold mb-4">Company</h3>
              <ul className="space-y-2">
                <li><Link to="/about" className="hover:text-primary-400 transition-colors">About</Link></li>
                <li><Link to="/blog" className="hover:text-primary-400 transition-colors">Blog</Link></li>
              </ul>
            </div>
            <div>
              <h3 className="text-white font-bold mb-4">Resources</h3>
              <ul className="space-y-2">
                <li><Link to="/blog" className="hover:text-primary-400 transition-colors">Blog</Link></li>
                <li><a href="#" className="hover:text-primary-400 transition-colors">Support</a></li>
              </ul>
            </div>
            <div>
              <h3 className="text-white font-bold mb-4">Legal</h3>
              <ul className="space-y-2">
                <li><a href="#" className="hover:text-primary-400 transition-colors">Privacy</a></li>
                <li><a href="#" className="hover:text-primary-400 transition-colors">Terms</a></li>
              </ul>
            </div>
          </div>
          <div className="border-t border-slate-700 pt-8 text-center">
            <p className="text-sm">© 2025 HomeView AI. All rights reserved. Made with ❤️ in North America</p>
          </div>
        </div>
      </footer >
    </div >
  );
};

// Workflow data
const workflows = [
  {
    icon: Calculator,
    title: 'Material Calculator',
    description: 'Never over-buy again',
    link: '/dashboard/workflows',
  },
  {
    icon: Palette,
    title: 'Design Studio',
    description: 'See your renovation before spending',
    link: '/dashboard/studio',
  },
  {
    icon: Wrench,
    title: 'Fix & Repair',
    description: 'Diagnose issues before calling a pro',
    link: '/dashboard/fix-repair',
  },
  {
    icon: ShoppingCart,
    title: 'Product Compare',
    description: 'Find the best value',
    link: '/dashboard/workflows',
  },
  {
    icon: DollarSign,
    title: 'Cost Estimator',
    description: 'Know exactly what it costs',
    link: '/dashboard/workflows',
  },
  {
    icon: Hammer,
    title: 'Install Assess',
    description: 'Honest DIY feasibility ratings',
    link: '/dashboard/workflows',
  },
  {
    icon: Home,
    title: 'Buyer Report',
    description: 'Evaluate properties with confidence',
    link: '/dashboard/workflows',
  },
  {
    icon: Armchair,
    title: 'Space Filler',
    description: 'Transform empty spaces',
    link: '/dashboard/fill-space',
  },
];

// Tech features data
const techFeatures = [
  {
    title: 'Google Search Grounding',
    description: 'Zero hallucinations with verified sources',
  },
  {
    title: 'Context Caching',
    description: '97% cost reduction passed to you',
  },
  {
    title: 'Code Execution',
    description: 'Perfect calculations every time',
  },
  {
    title: 'Multimodal AI',
    description: 'Understands images and text',
  },
];

// Workflow Card Component
const WorkflowCard: React.FC<{ workflow: typeof workflows[0]; index: number }> = ({ workflow, index }) => {
  const Icon = workflow.icon;

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      whileInView={{ opacity: 1, y: 0 }}
      viewport={{ once: true }}
      transition={{ duration: 0.6, delay: index * 0.1 }}
    >
      <Link to={workflow.link}>
        <div className="group relative bg-white rounded-xl p-6 shadow-card hover:shadow-xl hover:-translate-y-2 transition-all duration-300 border border-slate-100 h-full overflow-hidden">
          {/* Gradient overlay on hover */}
          <div className="absolute inset-0 bg-gradient-to-br from-primary-50 to-secondary-50 opacity-0 group-hover:opacity-100 transition-opacity duration-300"></div>

          {/* Content */}
          <div className="relative z-10">
            <div className="w-12 h-12 bg-primary-50 group-hover:bg-gradient-brand rounded-lg flex items-center justify-center mb-4 transition-all duration-300">
              <Icon className="w-6 h-6 text-primary-600 group-hover:text-white transition-colors duration-300" />
            </div>
            <h3 className="text-lg font-bold text-slate-900 mb-2">{workflow.title}</h3>
            <p className="text-sm text-slate-600 mb-4">{workflow.description}</p>
            <div className="flex items-center text-primary-600 group-hover:text-primary-700 text-sm font-medium">
              Try Now <ArrowRight className="w-4 h-4 ml-1 group-hover:translate-x-1 transition-transform duration-300" />
            </div>
          </div>
        </div>
      </Link>
    </motion.div>
  );
};

// Tech Feature Card Component
const TechFeatureCard: React.FC<{ feature: typeof techFeatures[0]; index: number }> = ({ feature, index }) => {
  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      whileInView={{ opacity: 1, y: 0 }}
      viewport={{ once: true }}
      transition={{ duration: 0.6, delay: index * 0.1 }}
      className="bg-white rounded-xl p-6 shadow-card"
    >
      <h3 className="text-lg font-bold text-slate-900 mb-2">{feature.title}</h3>
      <p className="text-sm text-slate-600">{feature.description}</p>
    </motion.div>
  );
};

export default HomePage;

