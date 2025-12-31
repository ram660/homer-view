/**
 * HomeView AI - Main Application Router
 * 
 * Unified application structure:
 * - Chat Dashboard: AI-powered chat interface for renovation advice
 * - Design Studio: Image transformation and visualization
 * - Unified Plan: Smart DIY guide generator (500+ field analysis)
 * - Gallery: Saved transformations and projects
 * - Explore: Browse inspiration and ideas
 * - Community: Connect with other homeowners
 * - Jobs: Find and hire contractors
 */

import { Routes, Route, Navigate } from 'react-router-dom';
import { ChatStudioPage } from './pages/ChatStudioPage';
import DesignStudioPage from './pages/DesignStudioPage';
import StudioHomePage from './pages/StudioHomePage';
import { ExplorePage } from './pages/ExplorePage';
import { CommunityPage } from './pages/CommunityPage';
import { JobsPage } from './pages/JobsPage';
import GalleryPage from './pages/GalleryPage';
import UnifiedProjectPlanPage from './pages/UnifiedProjectPlanPage';
import WorkflowsPage from './pages/WorkflowsPage';
import HomePage from './pages/HomePage';
import FeaturesPage from './pages/FeaturesPage';
import AboutPage from './pages/AboutPage';
import PricingPage from './pages/PricingPage';
import BlogPage from './pages/BlogPage';
import BlogPostPage from './pages/BlogPostPage';
import { SignUpPage } from './pages/SignUpPage';
import { LoginPage } from './pages/LoginPage';
import { ProtectedRoute } from './components/auth/ProtectedRoute';
import './index.css';

function App() {
  return (
    <Routes>
      {/* ========================================
          MARKETING PAGES
          ======================================== */}

      {/* Homepage - Marketing landing page */}
      <Route path="/" element={<HomePage />} />

      {/* Features Page */}
      <Route path="/features" element={<FeaturesPage />} />

      {/* About Page */}
      <Route path="/about" element={<AboutPage />} />

      {/* Pricing Page */}
      <Route path="/pricing" element={<PricingPage />} />

      {/* Blog Pages */}
      <Route path="/blog" element={<BlogPage />} />
      <Route path="/blog/:postId" element={<BlogPostPage />} />

      {/* ========================================
          AUTHENTICATION PAGES
          ======================================== */}

      {/* Sign Up Page */}
      <Route path="/signup" element={<SignUpPage />} />

      {/* Login Page */}
      <Route path="/login" element={<LoginPage />} />

      {/* ========================================
          MAIN APPLICATION ROUTES (PROTECTED)
          ======================================== */}

      {/* Chat Studio - Enhanced AI chat with thinking process */}
      <Route path="/dashboard/chat" element={<ProtectedRoute><ChatStudioPage /></ProtectedRoute>} />

      {/* Studio - Modern AI-Powered Design Studio */}
      <Route path="/dashboard/studio" element={<ProtectedRoute><DesignStudioPage /></ProtectedRoute>} />

      {/* Legacy Studio - Keep for reference */}
      <Route path="/dashboard/studio/legacy" element={<ProtectedRoute><StudioHomePage /></ProtectedRoute>} />

      {/* Unified Plan - Smart DIY guide with comprehensive analysis */}
      <Route path="/dashboard/unified-plan" element={<ProtectedRoute><UnifiedProjectPlanPage /></ProtectedRoute>} />

      {/* Gallery - Saved transformations and project history */}
      <Route path="/dashboard/gallery" element={<ProtectedRoute><GalleryPage /></ProtectedRoute>} />

      {/* Explore - Browse inspiration and design ideas */}
      <Route path="/dashboard/explore" element={<ProtectedRoute><ExplorePage /></ProtectedRoute>} />

      {/* Community - Connect with homeowners */}
      <Route path="/dashboard/community" element={<ProtectedRoute><CommunityPage /></ProtectedRoute>} />

      {/* Jobs - Find contractors and professionals */}
      <Route path="/dashboard/jobs" element={<ProtectedRoute><JobsPage /></ProtectedRoute>} />

      {/* Workflows - Specialized workflow mini-apps hub */}
      <Route path="/dashboard/workflows" element={<ProtectedRoute><WorkflowsPage /></ProtectedRoute>} />

      {/* ========================================
          FALLBACK ROUTES
          ======================================== */}

      {/* Catch-all: redirect to chat dashboard */}
      <Route path="*" element={<Navigate to="/dashboard/chat" replace />} />
    </Routes>
  );
}

export default App;

