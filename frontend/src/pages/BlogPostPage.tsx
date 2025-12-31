/**
 * HomeView AI - Blog Post Page
 *
 * Individual blog post page with:
 * - Full article content
 * - Author info
 * - Related posts
 * - SEO optimization
 */

import React from 'react';
import { Link, useParams } from 'react-router-dom';
import { motion } from 'framer-motion';
import { ArrowLeft, ArrowRight, Calendar, Clock, Tag, Share2 } from 'lucide-react';
import { Button } from '../components/ui/Button';
import SEO from '../components/SEO';

// Blog post content (will be replaced with CMS or MDX)
const blogPostsContent: Record<string, {
  title: string;
  category: string;
  date: string;
  readTime: string;
  author: string;
  content: string[];
}> = {
  'paint-calculator-guide': {
    title: 'How to Calculate Paint Needed for Any Room',
    category: 'DIY Guides',
    date: 'December 28, 2024',
    readTime: '5 min read',
    author: 'HomeView Team',
    content: [
      'Calculating the right amount of paint for your project is crucial to avoid waste and save money. In this comprehensive guide, we\'ll walk you through the exact formula used by professionals.',
      '## The Basic Formula',
      'The standard formula for calculating paint coverage is: **Total Square Feet ÷ Coverage per Gallon = Gallons Needed**',
      'Most paints cover approximately 350-400 square feet per gallon. However, this can vary based on:',
      '- Surface texture (smooth vs. textured)',
      '- Paint quality (premium paints often have better coverage)',
      '- Color change (dark to light requires more coats)',
      '- Application method (brush, roller, or sprayer)',
      '## Step-by-Step Calculation',
      '1. **Measure your walls**: Multiply length × height for each wall',
      '2. **Add them together**: Sum all wall areas',
      '3. **Subtract openings**: Deduct windows and doors (approximately 20 sq ft each)',
      '4. **Divide by coverage**: Use 350 sq ft per gallon as a conservative estimate',
      '5. **Add 10% buffer**: Account for touch-ups and waste',
      '## Pro Tips',
      '- Always buy slightly more than calculated—running out mid-project is frustrating',
      '- Keep leftover paint for future touch-ups',
      '- Different finishes (matte, satin, gloss) may have different coverage rates',
      '- Primer typically requires the same amount as paint',
      '## How HomeView Helps',
      'HomeView\'s AI-powered Material Calculator does all this math instantly. Just upload a photo of your room, and our AI will:',
      '- Measure wall dimensions automatically',
      '- Account for windows, doors, and trim',
      '- Recommend the exact amount of paint needed',
      '- Suggest specific products from local retailers',
      '- Calculate total costs with current pricing',
      'Try it free today and eliminate the guesswork from your next painting project!',
    ],
  },
  'homerview-vs-paintit': {
    title: 'HomeView vs. Paintit.ai: Honest Comparison',
    category: 'Product Comparison',
    date: 'December 27, 2024',
    readTime: '8 min read',
    author: 'HomeView Team',
    content: [
      'When it comes to AI-powered home improvement tools, HomeView and Paintit.ai are two popular options. But which one is right for you? Let\'s break down the key differences.',
      '## Feature Comparison',
      '### HomeView AI',
      '- **8 Complete Workflows**: Design visualization, cost estimation, material calculations, buyer reports, and more',
      '- **Google Gemini 2.0 Flash**: Advanced multimodal AI with search grounding (zero hallucinations)',
      '- **Comprehensive Analysis**: 500+ field analysis for complete project planning',
      '- **Cost Estimation**: Real-time pricing from local retailers',
      '- **Material Lists**: Exact quantities with product recommendations',
      '- **Sustainability Tracking**: Environmental impact analysis',
      '- **Free Beta**: Currently free during beta period',
      '### Paintit.ai',
      '- **Focus**: Primarily paint color visualization',
      '- **Limited Scope**: Mainly focused on aesthetic changes',
      '- **No Cost Estimation**: Doesn\'t provide material costs or quantities',
      '- **Paid Service**: Subscription required',
      '## When to Use HomeView',
      'Choose HomeView if you need:',
      '- Complete project planning (not just visualization)',
      '- Accurate cost estimates and material lists',
      '- Multiple workflow types (repair, renovation, buying)',
      '- Verified information with source citations',
      '- Sustainability and waste reduction tracking',
      '## When to Use Paintit.ai',
      'Choose Paintit.ai if you:',
      '- Only need paint color visualization',
      '- Don\'t need cost or material calculations',
      '- Want a simple, focused tool',
      '## The Verdict',
      'HomeView offers significantly more value for homeowners planning actual projects. While Paintit.ai excels at color visualization, HomeView provides end-to-end project planning with accurate costs, materials, and expert guidance.',
      'Try HomeView free during our beta period and see the difference comprehensive AI planning makes!',
    ],
  },
  'google-search-grounding': {
    title: 'Why Google Search Grounding Eliminates AI Hallucinations',
    category: 'Technology',
    date: 'December 26, 2024',
    readTime: '6 min read',
    author: 'HomeView Team',
    content: [
      'AI hallucinations—when AI generates false or misleading information—are a major concern for home improvement projects. One wrong measurement or incorrect material recommendation could cost you thousands. Here\'s how Google\'s Search Grounding technology solves this problem.',
      '## What is Search Grounding?',
      'Search Grounding is Google\'s technology that connects AI responses to verified web sources in real-time. Instead of relying solely on training data, the AI searches the web and cites authoritative sources for every claim.',
      '## Why This Matters for Home Improvement',
      'Traditional AI models can "hallucinate" information like:',
      '- Incorrect building code requirements',
      '- Wrong material specifications',
      '- Outdated pricing information',
      '- Unsafe DIY instructions',
      'With Search Grounding, every recommendation is backed by current, verified sources.',
      '## How HomeView Uses Search Grounding',
      'When you ask HomeView a question, our AI:',
      '1. **Searches** authoritative sources (manufacturer specs, building codes, expert guides)',
      '2. **Verifies** information against multiple sources',
      '3. **Cites** sources so you can verify yourself',
      '4. **Updates** in real-time as new information becomes available',
      '## Real-World Example',
      '**Without Search Grounding:**',
      '"You need 2x4 studs spaced 16 inches apart." (May be outdated or incorrect for your region)',
      '**With Search Grounding:**',
      '"According to the 2024 International Building Code, you need 2x4 studs spaced 16 inches on center for non-load-bearing walls in residential construction. [Source: ICC Building Code]"',
      '## The Bottom Line',
      'Search Grounding transforms AI from a "best guess" tool into a reliable research assistant. For home improvement projects where accuracy matters, this technology is game-changing.',
      'Experience the difference yourself—try HomeView free today!',
    ],
  },
};

const BlogPostPage: React.FC = () => {
  const { postId } = useParams<{ postId: string }>();
  const post = postId ? blogPostsContent[postId] : null;

  if (!post) {
    return (
      <div className="min-h-screen bg-white flex items-center justify-center">
        <div className="text-center">
          <h1 className="text-4xl font-bold text-slate-900 mb-4">Post Not Found</h1>
          <Link to="/blog">
            <Button variant="primary">Back to Blog</Button>
          </Link>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-white">
      <SEO
        title={post.title}
        description={post.content[0]}
        keywords={`${post.category}, home improvement, DIY, renovation tips`}
        url={`/blog/${postId}`}
        type="article"
        author={post.author}
        publishedTime={new Date(post.date).toISOString()}
      />
      {/* Header */}
      <header className="sticky top-0 z-50 bg-white/80 backdrop-blur-md border-b border-slate-200">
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
              <Link to="/about" className="text-slate-700 hover:text-primary-600 transition-colors">About</Link>
              <Link to="/blog" className="text-primary-600 font-medium">Blog</Link>
            </nav>
            <Link to="/dashboard/chat">
              <Button variant="primary" size="sm" rightIcon={<ArrowRight className="w-4 h-4" />}>
                Start Free Beta
              </Button>
            </Link>
          </div>
        </div>
      </header>

      {/* Back to Blog */}
      <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 pt-8">
        <Link to="/blog" className="inline-flex items-center gap-2 text-primary-600 hover:text-primary-700 font-medium">
          <ArrowLeft className="w-4 h-4" />
          Back to Blog
        </Link>
      </div>

      {/* Article */}
      <article className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6 }}
        >
          {/* Meta */}
          <div className="flex flex-wrap items-center gap-4 mb-6 text-sm text-slate-600">
            <div className="flex items-center gap-1">
              <Tag className="w-4 h-4" />
              <span>{post.category}</span>
            </div>
            <div className="flex items-center gap-1">
              <Calendar className="w-4 h-4" />
              <span>{post.date}</span>
            </div>
            <div className="flex items-center gap-1">
              <Clock className="w-4 h-4" />
              <span>{post.readTime}</span>
            </div>
          </div>

          {/* Title */}
          <h1 className="text-4xl lg:text-5xl font-bold text-slate-900 mb-6">
            {post.title}
          </h1>

          {/* Author */}
          <div className="flex items-center justify-between mb-12 pb-6 border-b border-slate-200">
            <div className="flex items-center gap-3">
              <div className="w-12 h-12 bg-gradient-brand rounded-full"></div>
              <div>
                <p className="font-semibold text-slate-900">{post.author}</p>
                <p className="text-sm text-slate-600">HomeView AI</p>
              </div>
            </div>
            <button className="flex items-center gap-2 text-slate-600 hover:text-primary-600 transition-colors">
              <Share2 className="w-5 h-5" />
              <span className="text-sm font-medium">Share</span>
            </button>
          </div>

          {/* Content */}
          <div className="prose prose-lg max-w-none">
            {post.content.map((paragraph, index) => {
              if (paragraph.startsWith('## ')) {
                return (
                  <h2 key={index} className="text-3xl font-bold text-slate-900 mt-12 mb-6">
                    {paragraph.replace('## ', '')}
                  </h2>
                );
              } else if (paragraph.startsWith('### ')) {
                return (
                  <h3 key={index} className="text-2xl font-bold text-slate-900 mt-8 mb-4">
                    {paragraph.replace('### ', '')}
                  </h3>
                );
              } else if (paragraph.startsWith('- ')) {
                return (
                  <li key={index} className="text-slate-700 leading-relaxed ml-6">
                    {paragraph.replace('- ', '')}
                  </li>
                );
              } else {
                return (
                  <p key={index} className="text-slate-700 leading-relaxed mb-6">
                    {paragraph}
                  </p>
                );
              }
            })}
          </div>
        </motion.div>
      </article>

      {/* CTA */}
      <section className="py-20 bg-gradient-brand text-white">
        <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 text-center">
          <h2 className="text-4xl font-bold mb-6">Ready to Try HomeView?</h2>
          <p className="text-xl mb-8 opacity-90">
            Join 10,000+ homeowners planning smarter renovations with AI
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

export default BlogPostPage;

