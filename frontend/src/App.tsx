import { Routes, Route, Navigate } from 'react-router-dom';
import { DashboardPage } from './pages/DashboardPage';
import { DesignStudioPage } from './pages/DesignStudioPage';
import { ExplorePage } from './pages/ExplorePage';
import { CommunityPage } from './pages/CommunityPage';
import { JobsPage } from './pages/JobsPage';
import GalleryPage from './pages/GalleryPage';
import UnifiedProjectPlanPage from './pages/UnifiedProjectPlanPage';
import './index.css';

function App() {
  return (
    <Routes>
      {/* Redirect root to chat dashboard */}
      <Route path="/" element={<Navigate to="/dashboard/chat" replace />} />

      {/* Main Feature Routes */}
      <Route path="/dashboard/chat" element={<DashboardPage />} />
      <Route path="/dashboard/studio" element={<DesignStudioPage />} />
      <Route path="/dashboard/unified-plan" element={<UnifiedProjectPlanPage />} />
      <Route path="/dashboard/explore" element={<ExplorePage />} />
      <Route path="/dashboard/gallery" element={<GalleryPage />} />
      <Route path="/dashboard/community" element={<CommunityPage />} />
      <Route path="/dashboard/jobs" element={<JobsPage />} />

      {/* Legacy/Other Routes - redirect to chat for now or keep if needed */}
      <Route path="*" element={<Navigate to="/dashboard/chat" replace />} />
    </Routes>
  );
}

export default App;
