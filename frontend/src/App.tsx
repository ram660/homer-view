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
import FillSpaceWorkflow from './components/workflows/FillSpaceWorkflow';
import DesignIdeasWorkflow from './components/workflows/DesignIdeasWorkflow';
import './index.css';

function App() {
  return (
    <Routes>
      {/* Root redirect to chat dashboard */}
      <Route path="/" element={<Navigate to="/dashboard/chat" replace />} />

      {/* ========================================
          MAIN APPLICATION ROUTES
          ======================================== */}

      {/* Chat Studio - Enhanced AI chat with thinking process */}
      <Route path="/dashboard/chat" element={<ChatStudioPage />} />

      {/* Studio - Modern AI-Powered Design Studio */}
      <Route path="/dashboard/studio" element={<DesignStudioPage />} />
      
      {/* Legacy Studio - Keep for reference */}
      <Route path="/dashboard/studio/legacy" element={<StudioHomePage />} />

      {/* Unified Plan - Smart DIY guide with comprehensive analysis */}
      <Route path="/dashboard/unified-plan" element={<UnifiedProjectPlanPage />} />

      {/* Gallery - Saved transformations and project history */}
      <Route path="/dashboard/gallery" element={<GalleryPage />} />

      {/* Explore - Browse inspiration and design ideas */}
      <Route path="/dashboard/explore" element={<ExplorePage />} />

      {/* Community - Connect with homeowners */}
      <Route path="/dashboard/community" element={<CommunityPage />} />

      {/* Jobs - Find contractors and professionals */}
      <Route path="/dashboard/jobs" element={<JobsPage />} />

      {/* Workflows - Specialized workflow mini-apps */}
      <Route path="/dashboard/workflows" element={<WorkflowsPage />} />

      {/* Fix & Repair Workflow */}
      <Route path="/dashboard/fix-repair" element={<WorkflowsPage />} />

      {/* Fill in Space Workflow */}
      <Route path="/dashboard/fill-space" element={<FillSpaceWorkflow />} />

      {/* Design Ideas Workflow */}
      <Route path="/dashboard/design-ideas" element={<DesignIdeasWorkflow />} />

      {/* ========================================
          FALLBACK ROUTES
          ======================================== */}

      {/* Catch-all: redirect to chat dashboard */}
      <Route path="*" element={<Navigate to="/dashboard/chat" replace />} />
    </Routes>
  );
}

export default App;

