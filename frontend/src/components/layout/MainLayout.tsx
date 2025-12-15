import React, { useState } from 'react';
import { TopNavigation } from './TopNavigation';
import { ProjectSidebar } from './ProjectSidebar';
import { ContextSidebar } from './ContextSidebar';

interface MainLayoutProps {
  children: React.ReactNode;
  showProjectSidebar?: boolean;
  showContextSidebar?: boolean;
}

export const MainLayout: React.FC<MainLayoutProps> = ({ 
  children, 
  showProjectSidebar = true,
  showContextSidebar = false 
}) => {
  const [selectedProjectId, setSelectedProjectId] = useState<string | null>(null);

  return (
    <div className="min-h-screen bg-white font-sans">
      <TopNavigation />
      
      <div className="flex max-w-[1920px] mx-auto">
        {/* Left Sidebar - Projects */}
        {showProjectSidebar && (
          <div className="hidden lg:block shrink-0">
            <ProjectSidebar 
              selectedProjectId={selectedProjectId}
              onProjectSelect={setSelectedProjectId}
            />
          </div>
        )}

        {/* Main Content Area - Pass selectedProjectId as context */}
        <main className="flex-1 min-w-0 bg-white">
          {/* Clone children and inject projectId if needed */}
          {children}
        </main>

        {/* Right Sidebar - Context (Budget, Tasks) */}
        {showContextSidebar && (
          <div className="hidden xl:block shrink-0">
            <ContextSidebar projectId={selectedProjectId} />
          </div>
        )}
      </div>
    </div>
  );
};
