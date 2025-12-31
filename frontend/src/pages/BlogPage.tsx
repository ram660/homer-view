/**
 * HomeView AI - Blog Page
 *
 * Blog listing page with:
 * - Featured blog posts
 * - Category filtering
 * - Search functionality
 * - SEO-optimized content
 */

import React, { useState } from 'react';
import { Link } from 'react-router-dom';
import { motion } from 'framer-motion';
import { ArrowRight, Calendar, Clock, Tag } from 'lucide-react';
import { Button } from '../components/ui/Button';
import SEO from '../components/SEO';

// Blog post type
interface BlogPost {
  id: string;
  title: string;
  excerpt: string;
  category: string;
  date: string;
  readTime: string;
  image: string;
  author: string;
}

// Sample blog posts (will be replaced with CMS or MDX)
const blogPosts: BlogPost[] = [
  {
    id: 'paint-calculator-guide',
    title: 'How to Calculate Paint Needed for Any Room',
    excerpt: 'Learn the exact formula to calculate paint quantities and avoid waste. Includes tips for different surfaces and finishes.',
    category: 'DIY Guides',
    date: 'December 28, 2024',
    readTime: '5 min read',
    image: '/assets/blog/paint-calculator.jpg',
    author: 'HomeView Team',
  },
  {
    id: 'homerview-vs-paintit',
    title: 'HomeView vs. Paintit.ai: Honest Comparison',
    excerpt: 'A detailed comparison of AI home improvement tools. See how HomeView stacks up against the competition.',
    category: 'Product Comparison',
    date: 'December 27, 2024',
    readTime: '8 min read',
    image: '/assets/blog/comparison.jpg',
    author: 'HomeView Team',
  },
  {
    id: 'google-search-grounding',
    title: 'Why Google Search Grounding Eliminates AI Hallucinations',
    excerpt: 'Discover how Google\'s Search Grounding technology ensures accurate, verified answers for your home projects.',
    category: 'Technology',
    date: 'December 26, 2024',
    readTime: '6 min read',
    image: '/assets/blog/search-grounding.jpg',
    author: 'HomeView Team',
  },
];

const BlogPage: React.FC = () => {
  const [selectedCategory, setSelectedCategory] = useState<string>('All');

  const categories = ['All', 'DIY Guides', 'Product Comparison', 'Technology', 'Cost Savings'];

  const filteredPosts = selectedCategory === 'All'
    ? blogPosts
    : blogPosts.filter(post => post.category === selectedCategory);

  return (
    <div className="min-h-screen bg-cream-300">
      <SEO
        title="Blog - Home Improvement Tips & Guides | HomeView AI"
        description="Expert home improvement tips, DIY guides, and renovation insights. Learn how to save money, avoid mistakes, and plan better projects with AI-powered tools."
        keywords="home improvement blog, DIY guides, renovation tips, cost savings, home repair advice, AI home improvement"
        url="/blog"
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

      {/* Hero */}
      <section className="py-20 bg-gradient-subtle">
        <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 text-center">
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.6 }}
          >
            <h1 className="text-5xl lg:text-6xl font-bold text-slate-900 mb-6">
              HomeView Blog
            </h1>
            <p className="text-xl text-slate-600 max-w-2xl mx-auto">
              Expert tips, guides, and insights to help you plan smarter home improvement projects
            </p>
          </motion.div>
        </div>
      </section>

      {/* Category Filter */}
      <section className="py-8 bg-cream-200 border-b border-cream-400">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex flex-wrap gap-3 justify-center">
            {categories.map((category) => (
              <button
                key={category}
                onClick={() => setSelectedCategory(category)}
                className={`px-6 py-2 rounded-full font-medium transition-all ${selectedCategory === category
                  ? 'bg-primary-600 text-white shadow-lg'
                  : 'bg-slate-100 text-slate-700 hover:bg-slate-200'
                  }`}
              >
                {category}
              </button>
            ))}
          </div>
        </div>
      </section>

      {/* Blog Posts Grid */}
      <section className="py-20 bg-cream-200">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-8">
            {filteredPosts.map((post, index) => (
              <BlogCard key={post.id} post={post} index={index} />
            ))}
          </div>
        </div>
      </section>
    </div>
  );
};

export default BlogPage;

// Blog Card Component
const BlogCard: React.FC<{ post: BlogPost; index: number }> = ({ post, index }) => {
  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      whileInView={{ opacity: 1, y: 0 }}
      viewport={{ once: true }}
      transition={{ duration: 0.6, delay: index * 0.1 }}
    >
      <Link to={`/blog/${post.id}`}>
        <div className="group bg-white rounded-xl overflow-hidden shadow-card hover:shadow-xl transition-all duration-300 border border-slate-100 h-full">
          {/* Image */}
          <div className="aspect-[16/9] bg-gradient-to-br from-slate-200 to-slate-300 overflow-hidden">
            <div className="w-full h-full flex items-center justify-center">
              <span className="text-slate-500 text-sm">Blog Image Placeholder</span>
            </div>
          </div>

          {/* Content */}
          <div className="p-6">
            {/* Category & Read Time */}
            <div className="flex items-center gap-4 mb-3 text-sm text-slate-600">
              <div className="flex items-center gap-1">
                <Tag className="w-4 h-4" />
                <span>{post.category}</span>
              </div>
              <div className="flex items-center gap-1">
                <Clock className="w-4 h-4" />
                <span>{post.readTime}</span>
              </div>
            </div>

            {/* Title */}
            <h3 className="text-xl font-bold text-slate-900 mb-3 group-hover:text-primary-600 transition-colors">
              {post.title}
            </h3>

            {/* Excerpt */}
            <p className="text-slate-600 mb-4 line-clamp-3">
              {post.excerpt}
            </p>

            {/* Meta */}
            <div className="flex items-center justify-between pt-4 border-t border-slate-100">
              <div className="flex items-center gap-2 text-sm text-slate-500">
                <Calendar className="w-4 h-4" />
                <span>{post.date}</span>
              </div>
              <ArrowRight className="w-5 h-5 text-primary-600 group-hover:translate-x-1 transition-transform" />
            </div>
          </div>
        </div>
      </Link>
    </motion.div>
  );
};

