/**
 * HomeView AI - Pricing Page
 *
 * Pricing page with:
 * - Beta pricing (FREE)
 * - Future pricing ($9.99/month USD or CAD)
 * - FAQ section
 * - Comparison with alternatives
 */

import React, { useState } from 'react';
import { Link } from 'react-router-dom';
import { motion } from 'framer-motion';
import { ArrowRight, CheckCircle, HelpCircle } from 'lucide-react';
import { Button } from '../components/ui/Button';
import SEO from '../components/SEO';

const PricingPage: React.FC = () => {
  const [openFaq, setOpenFaq] = useState<number | null>(null);

  return (
    <div className="min-h-screen bg-cream-300">
      <SEO
        title="Pricing - Free Beta | HomeView AI"
        description="HomeView is FREE during beta! Future pricing: $9.99/month. Save hundreds compared to contractor consultations ($100-150) and design software ($50-100/month). No credit card required."
        keywords="HomeView pricing, free home improvement AI, renovation cost savings, affordable design software, beta pricing"
        url="/pricing"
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
              <Link to="/pricing" className="text-primary-600 font-medium">Pricing</Link>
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
        <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 text-center">
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.6 }}
          >
            <h1 className="text-5xl lg:text-6xl font-bold text-slate-900 mb-6">
              Free During Beta.
              <span className="block text-gradient-brand mt-2">Affordable Forever.</span>
            </h1>
            <p className="text-xl text-slate-600">
              Professional-grade renovation planning at 97% lower cost than alternatives
            </p>
          </motion.div>
        </div>
      </section>

      {/* Pricing Card */}
      <section className="py-20 bg-cream-200">
        <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8">
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true }}
            transition={{ duration: 0.6 }}
            className="relative"
          >
            {/* Beta Badge */}
            <div className="absolute -top-6 left-1/2 transform -translate-x-1/2">
              <div className="bg-success-500 text-white px-6 py-2 rounded-full text-sm font-bold shadow-lg">
                🎉 LIMITED TIME BETA OFFER
              </div>
            </div>

            <div className="bg-white rounded-2xl shadow-2xl border-4 border-primary-200 p-12">
              <div className="text-center mb-8">
                <h2 className="text-3xl font-bold text-slate-900 mb-2">Beta Access</h2>
                <div className="flex items-baseline justify-center space-x-2 mb-4">
                  <span className="text-6xl font-bold text-gradient-brand">FREE</span>
                </div>
                <p className="text-slate-600">Full access during beta period</p>
              </div>

              <ul className="space-y-4 mb-8">
                {betaFeatures.map((feature, index) => (
                  <li key={index} className="flex items-start space-x-3">
                    <CheckCircle className="w-6 h-6 text-success-500 flex-shrink-0 mt-0.5" />
                    <span className="text-lg text-slate-700">{feature}</span>
                  </li>
                ))}
              </ul>

              <Link to="/dashboard/chat">
                <Button variant="primary" size="lg" fullWidth rightIcon={<ArrowRight className="w-5 h-5" />}>
                  Join Free Beta Now
                </Button>
              </Link>

              <div className="mt-8 pt-8 border-t border-slate-200">
                <p className="text-center text-slate-600 mb-2">
                  <strong>Future pricing:</strong> $9.99/month USD or CAD after beta
                </p>
                <p className="text-center text-sm text-slate-500">
                  Beta users get lifetime 50% discount ($4.99/month)
                </p>
              </div>
            </div>
          </motion.div>
        </div>
      </section>

      {/* Why Free? */}
      <section className="py-20 bg-cream-300">
        <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8">
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true }}
            transition={{ duration: 0.6 }}
            className="bg-primary-50 rounded-2xl p-8 border-2 border-primary-200"
          >
            <div className="flex items-start space-x-4">
              <HelpCircle className="w-8 h-8 text-primary-600 flex-shrink-0" />
              <div>
                <h3 className="text-2xl font-bold text-slate-900 mb-4">Why is it free?</h3>
                <p className="text-lg text-slate-700 mb-4 leading-relaxed">
                  We use Google's context caching technology to reduce AI costs by 97%. We're passing those savings to you during beta.
                </p>
                <p className="text-lg text-slate-700 leading-relaxed">
                  After launch, we'll charge $9.99/month (USD or CAD)—still 97% cheaper than hiring a designer ($200+/hour) or using professional estimation tools ($200-500/month).
                </p>
              </div>
            </div>
          </motion.div>
        </div>
      </section>

      {/* Comparison */}
      <section className="py-20 bg-cream-200">
        <div className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8">
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true }}
            transition={{ duration: 0.6 }}
            className="text-center mb-16"
          >
            <h2 className="text-4xl font-bold text-slate-900 mb-4">
              Compare the Savings
            </h2>
            <p className="text-xl text-slate-600">
              Professional-grade planning without the professional price tag
            </p>
          </motion.div>

          <div className="grid md:grid-cols-3 gap-8">
            {comparisons.map((item, index) => (
              <ComparisonCard key={item.name} item={item} index={index} />
            ))}
          </div>
        </div>
      </section>

      {/* FAQ */}
      <section className="py-20 bg-cream-300">
        <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8">
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true }}
            transition={{ duration: 0.6 }}
            className="text-center mb-16"
          >
            <h2 className="text-4xl font-bold text-slate-900 mb-4">
              Frequently Asked Questions
            </h2>
          </motion.div>

          <div className="space-y-4">
            {faqs.map((faq, index) => (
              <FAQItem
                key={index}
                faq={faq}
                index={index}
                isOpen={openFaq === index}
                onClick={() => setOpenFaq(openFaq === index ? null : index)}
              />
            ))}
          </div>
        </div>
      </section>

      {/* CTA */}
      <section className="py-20 bg-gradient-dark text-white">
        <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 text-center">
          <h2 className="text-4xl font-bold mb-6">Ready to Save Money?</h2>
          <p className="text-xl mb-8 opacity-90">
            Join 10,000+ homeowners planning smarter renovations with HomeView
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
          <p className="text-sm mt-6 opacity-75">
            No credit card required • 2-minute signup • Cancel anytime
          </p>
        </div>
      </section>
    </div>
  );
};

// Beta features
const betaFeatures = [
  'All 8 AI workflows',
  'Unlimited projects',
  'Gemini 2.0 Flash + Nano Banana AI',
  'PDF exports',
  'Priority support',
  'Early access to new features',
  'Lifetime 50% discount after beta',
];

// Comparison data
const comparisons = [
  {
    name: 'HomeView',
    price: 'FREE (Beta)',
    futurePrice: '$9.99/mo',
    features: ['8 workflows', 'Unlimited use', 'Gemini + Nano Banana AI'],
    highlight: true,
  },
  {
    name: 'Design Tools',
    price: '$10-30/mo',
    futurePrice: null,
    features: ['Design only', 'No calculations', 'Generic pricing'],
    highlight: false,
  },
  {
    name: 'Contractor Tools',
    price: '$200-500/mo',
    futurePrice: null,
    features: ['Pros only', 'Complex', 'Expensive'],
    highlight: false,
  },
];

// FAQ data
const faqs = [
  {
    question: 'How long is the beta period?',
    answer: 'The beta period will run until we reach 10,000 users or March 2026, whichever comes first. All beta users will receive a lifetime 50% discount ($4.99/month instead of $9.99/month).',
  },
  {
    question: 'Do I need a credit card to sign up?',
    answer: 'No! The beta is completely free with no credit card required. We won\'t ask for payment information until the beta period ends.',
  },
  {
    question: 'What happens after the beta?',
    answer: 'After beta, pricing will be $9.99/month (USD or CAD). Beta users get a lifetime 50% discount ($4.99/month). You can cancel anytime with no penalties.',
  },
  {
    question: 'Can I use HomeView for commercial projects?',
    answer: 'The current beta is designed for homeowners and DIY projects. We\'re working on an Enterprise plan for contractors and professionals. Contact us for early access.',
  },
  {
    question: 'Is my data secure?',
    answer: 'Yes! We use industry-standard encryption and never share your data with third parties. Your project photos and information are stored securely on Google Cloud.',
  },
  {
    question: 'Do you offer refunds?',
    answer: 'Yes! We offer a 30-day money-back guarantee after the beta period ends. If you\'re not satisfied, we\'ll refund your subscription—no questions asked.',
  },
];

// Comparison Card Component
const ComparisonCard: React.FC<{ item: typeof comparisons[0]; index: number }> = ({ item, index }) => {
  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      whileInView={{ opacity: 1, y: 0 }}
      viewport={{ once: true }}
      transition={{ duration: 0.6, delay: index * 0.1 }}
      className={`rounded-xl p-8 ${item.highlight
        ? 'bg-gradient-brand text-white shadow-2xl scale-105'
        : 'bg-white shadow-card border border-slate-200'
        }`}
    >
      <h3 className={`text-2xl font-bold mb-4 ${item.highlight ? 'text-white' : 'text-slate-900'}`}>
        {item.name}
      </h3>
      <div className="mb-6">
        <div className={`text-4xl font-bold mb-2 ${item.highlight ? 'text-white' : 'text-slate-900'}`}>
          {item.price}
        </div>
        {item.futurePrice && (
          <div className={`text-sm ${item.highlight ? 'text-white/80' : 'text-slate-500'}`}>
            Then {item.futurePrice}
          </div>
        )}
      </div>
      <ul className="space-y-3">
        {item.features.map((feature, idx) => (
          <li key={idx} className="flex items-start space-x-2">
            <CheckCircle className={`w-5 h-5 flex-shrink-0 mt-0.5 ${item.highlight ? 'text-white' : 'text-success-500'
              }`} />
            <span className={item.highlight ? 'text-white' : 'text-slate-700'}>{feature}</span>
          </li>
        ))}
      </ul>
    </motion.div>
  );
};

// FAQ Item Component
const FAQItem: React.FC<{
  faq: typeof faqs[0];
  index: number;
  isOpen: boolean;
  onClick: () => void;
}> = ({ faq, index, isOpen, onClick }) => {
  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      whileInView={{ opacity: 1, y: 0 }}
      viewport={{ once: true }}
      transition={{ duration: 0.6, delay: index * 0.05 }}
      className="bg-white rounded-xl shadow-card overflow-hidden"
    >
      <button
        onClick={onClick}
        className="w-full px-8 py-6 text-left flex items-center justify-between hover:bg-slate-50 transition-colors"
      >
        <span className="text-lg font-bold text-slate-900">{faq.question}</span>
        <motion.div
          animate={{ rotate: isOpen ? 180 : 0 }}
          transition={{ duration: 0.3 }}
        >
          <ArrowRight className="w-5 h-5 text-slate-400 transform rotate-90" />
        </motion.div>
      </button>
      <motion.div
        initial={false}
        animate={{
          height: isOpen ? 'auto' : 0,
          opacity: isOpen ? 1 : 0,
        }}
        transition={{ duration: 0.3 }}
        className="overflow-hidden"
      >
        <div className="px-8 pb-6 text-slate-600 leading-relaxed">
          {faq.answer}
        </div>
      </motion.div>
    </motion.div>
  );
};

export default PricingPage;

