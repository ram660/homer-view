/**
 * HomeView AI - About Page
 *
 * Our Mission: Empower every person to see, understand, and transform their home with complete confidence
 * Our Vision: Turn complexity into clarity, fear into excitement, vision into reality
 *
 * Page Content:
 * - Mission: Solve the 4 barriers (Knowledge, Trust, Cost, Time)
 * - Technology: Gemini 2.0 Flash + Nano Banana (SEE, UNDERSTAND, TRANSFORM)
 * - Goals: 1M homeowners, $500M saved, 15-20% waste reduction
 * - Values: Accuracy, Sustainability, Honesty, AI-Powered Intelligence
 * - Team: Building the future of home improvement
 */

import React from 'react';
import { Link } from 'react-router-dom';
import { motion } from 'framer-motion';
import { ArrowRight, Sparkles, Leaf, MapPin, Target, Users, Zap } from 'lucide-react';
import { Button } from '../components/ui/Button';
import SEO from '../components/SEO';

const AboutPage: React.FC = () => {
  return (
    <div className="min-h-screen bg-cream-300">
      <SEO
        title="About HomeView AI - Our Mission to Transform Home Improvement"
        description="Learn about HomeView's mission to help 1 million homeowners save $500+ per project while reducing material waste by 15-20%. Powered by Google Gemini and Nano Banana AI technology."
        keywords="about HomeView, AI home improvement mission, sustainable renovation, Google Gemini, Nano Banana, home improvement technology"
        url="/about"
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
              <Link to="/features" className="text-slate-700 hover:text-primary-600 transition-colors">Features</Link>
              <Link to="/pricing" className="text-slate-700 hover:text-primary-600 transition-colors">Pricing</Link>
              <Link to="/about" className="text-primary-600 font-medium">About</Link>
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
        <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 text-center">
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.6 }}
          >
            <h1 className="text-5xl lg:text-6xl font-bold text-slate-900 mb-6">
              Making Home Improvement
              <span className="block text-gradient-brand mt-2">Smarter & Sustainable</span>
            </h1>
            <p className="text-xl text-slate-600 leading-relaxed">
              We're on a mission to eliminate waste, reduce costs, and empower homeowners with AI-powered renovation planning.
            </p>
          </motion.div>
        </div>
      </section>

      {/* Mission */}
      <section className="py-20 bg-cream-200">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="grid lg:grid-cols-2 gap-12 items-center">
            <motion.div
              initial={{ opacity: 0, x: -20 }}
              whileInView={{ opacity: 1, x: 0 }}
              viewport={{ once: true }}
              transition={{ duration: 0.6 }}
            >
              <h2 className="text-4xl font-bold text-slate-900 mb-6">Our Mission</h2>
              <p className="text-lg text-slate-600 mb-6 leading-relaxed">
                Every year, homeowners waste billions of dollars on over-bought materials, design mistakes, and unnecessary contractor fees. We believe AI can change that.
              </p>
              <p className="text-lg text-slate-600 mb-6 leading-relaxed">
                HomeView combines Gemini 2.0 Flash intelligence with Nano Banana's stunning visualizations to give you professional-grade renovation planning—without the professional price tag.
              </p>
              <p className="text-lg text-slate-600 leading-relaxed">
                Our goal: Help 1 million homeowners save $500+ per project while reducing material waste by 15-20%.
              </p>
            </motion.div>
            <motion.div
              initial={{ opacity: 0, x: 20 }}
              whileInView={{ opacity: 1, x: 0 }}
              viewport={{ once: true }}
              transition={{ duration: 0.6 }}
              className="bg-gradient-to-br from-primary-50 to-secondary-50 rounded-2xl p-12"
            >
              <div className="space-y-8">
                <div className="flex items-start space-x-4">
                  <div className="w-12 h-12 bg-primary-500 rounded-lg flex items-center justify-center flex-shrink-0">
                    <Target className="w-6 h-6 text-white" />
                  </div>
                  <div>
                    <h3 className="text-xl font-bold text-slate-900 mb-2">1M Homeowners</h3>
                    <p className="text-slate-600">Help 1 million homeowners plan smarter renovations</p>
                  </div>
                </div>
                <div className="flex items-start space-x-4">
                  <div className="w-12 h-12 bg-success-500 rounded-lg flex items-center justify-center flex-shrink-0">
                    <Leaf className="w-6 h-6 text-white" />
                  </div>
                  <div>
                    <h3 className="text-xl font-bold text-slate-900 mb-2">15-20% Waste Reduction</h3>
                    <p className="text-slate-600">Eliminate material over-buying with precise calculations</p>
                  </div>
                </div>
                <div className="flex items-start space-x-4">
                  <div className="w-12 h-12 bg-accent-500 rounded-lg flex items-center justify-center flex-shrink-0">
                    <Users className="w-6 h-6 text-white" />
                  </div>
                  <div>
                    <h3 className="text-xl font-bold text-slate-900 mb-2">$500M+ Saved</h3>
                    <p className="text-slate-600">Collective savings for homeowners worldwide</p>
                  </div>
                </div>
              </div>
            </motion.div>
          </div>
        </div>
      </section>

      {/* Values */}
      <section className="py-20 bg-cream-300">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true }}
            transition={{ duration: 0.6 }}
            className="text-center mb-16"
          >
            <h2 className="text-4xl font-bold text-slate-900 mb-4">Our Values</h2>
            <p className="text-xl text-slate-600">What drives us every day</p>
          </motion.div>

          <div className="grid md:grid-cols-3 gap-8">
            {values.map((value, index) => (
              <ValueCard key={value.title} value={value} index={index} />
            ))}
          </div>
        </div>
      </section>

      {/* Technology Partnership */}
      <section className="py-20 bg-cream-200">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="grid lg:grid-cols-2 gap-12 items-center">
            <motion.div
              initial={{ opacity: 0, x: -20 }}
              whileInView={{ opacity: 1, x: 0 }}
              viewport={{ once: true }}
              transition={{ duration: 0.6 }}
              className="order-2 lg:order-1"
            >
              <div className="inline-flex items-center space-x-2 bg-primary-50 text-primary-700 px-4 py-2 rounded-full text-sm font-medium mb-6">
                <Sparkles className="w-4 h-4" />
                <span>Powered by Google AI</span>
              </div>
              <h2 className="text-4xl font-bold text-slate-900 mb-6">
                Built with Google Gemini & Nano Banana
              </h2>
              <p className="text-lg text-slate-600 mb-6 leading-relaxed">
                We're proud to be powered by cutting-edge AI technology including Google Gemini and Nano Banana for unmatched performance.
              </p>
              <ul className="space-y-4">
                <li className="flex items-start space-x-3">
                  <Zap className="w-5 h-5 text-primary-600 flex-shrink-0 mt-1" />
                  <span className="text-slate-700"><strong>Search Grounding:</strong> Zero hallucinations with verified sources</span>
                </li>
                <li className="flex items-start space-x-3">
                  <Zap className="w-5 h-5 text-primary-600 flex-shrink-0 mt-1" />
                  <span className="text-slate-700"><strong>Context Caching:</strong> 97% cost reduction passed to you</span>
                </li>
                <li className="flex items-start space-x-3">
                  <Zap className="w-5 h-5 text-primary-600 flex-shrink-0 mt-1" />
                  <span className="text-slate-700"><strong>Code Execution:</strong> Perfect calculations every time</span>
                </li>
              </ul>
            </motion.div>
            <motion.div
              initial={{ opacity: 0, x: 20 }}
              whileInView={{ opacity: 1, x: 0 }}
              viewport={{ once: true }}
              transition={{ duration: 0.6 }}
              className="order-1 lg:order-2"
            >
              <div className="bg-gradient-to-br from-primary-50 to-secondary-50 rounded-2xl p-12 flex items-center justify-center aspect-square border-2 border-primary-200">
                <div className="text-center space-y-8">
                  {/* Google Gemini Section */}
                  <div className="space-y-3">
                    <div className="bg-white rounded-xl p-6 shadow-lg">
                      <Sparkles className="w-20 h-20 text-primary-600 mx-auto" />
                    </div>
                    <p className="text-2xl font-bold text-slate-900">Google Gemini</p>
                    <p className="text-sm text-slate-600">Advanced AI Technology</p>
                  </div>

                  {/* Divider */}
                  <div className="flex items-center justify-center">
                    <div className="h-px bg-gradient-brand w-32"></div>
                  </div>

                  {/* Nano Banana Section */}
                  <div className="space-y-3">
                    <div className="bg-white rounded-xl p-6 shadow-lg">
                      <img
                        src="/assets/homerview-logo.png"
                        alt="Nano Banana"
                        className="w-20 h-20 mx-auto object-contain"
                      />
                    </div>
                    <p className="text-xl font-bold text-slate-900">Nano Banana</p>
                    <p className="text-sm text-slate-600">Innovation Partner</p>
                  </div>
                </div>
              </div>
            </motion.div>
          </div>
        </div>
      </section>

      {/* CTA */}
      <section className="py-20 bg-gradient-dark text-white">
        <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 text-center">
          <h2 className="text-4xl font-bold mb-6">Join Our Mission</h2>
          <p className="text-xl mb-8 opacity-90">
            Be part of the movement to make home improvement smarter and more sustainable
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

const values = [
  {
    icon: Sparkles,
    title: 'Accuracy First',
    description: 'We use Google Search Grounding to eliminate AI hallucinations. Every recommendation is backed by verified sources.',
  },
  {
    icon: Leaf,
    title: 'Sustainability Matters',
    description: 'Reducing material waste by 15-20% isn\'t just good for your wallet—it\'s good for the planet.',
  },
  {
    icon: Sparkles,
    title: 'AI-Powered Intelligence',
    description: 'Gemini 2.0 Flash for smart analysis and Nano Banana for photorealistic visualizations. Advanced AI technology that delivers professional results.',
  },
];

const ValueCard: React.FC<{ value: typeof values[0]; index: number }> = ({ value, index }) => {
  const Icon = value.icon;

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      whileInView={{ opacity: 1, y: 0 }}
      viewport={{ once: true }}
      transition={{ duration: 0.6, delay: index * 0.1 }}
      className="bg-white rounded-xl p-8 shadow-card"
    >
      <div className="w-14 h-14 bg-primary-50 rounded-lg flex items-center justify-center mb-6">
        <Icon className="w-7 h-7 text-primary-600" />
      </div>
      <h3 className="text-xl font-bold text-slate-900 mb-3">{value.title}</h3>
      <p className="text-slate-600 leading-relaxed">{value.description}</p>
    </motion.div>
  );
};

export default AboutPage;

