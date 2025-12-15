import React, { useState } from 'react';
import { Menu } from 'lucide-react';
import { SessionSidebar } from '../sidebar/SessionSidebar';
import { useAuth } from '../../contexts/AuthContext';

interface PageLayoutProps {
  children: React.ReactNode;
}

export const PageLayout: React.FC<PageLayoutProps> = ({ children }) => {
  const [showSidebar, setShowSidebar] = useState(false);
  const { user } = useAuth();

  return (
    <div className="relative min-h-screen">
      {/* Floating Session Button */}
      {user && (
        <button
          onClick={() => setShowSidebar(true)}
          className="fixed bottom-6 right-6 z-30 p-4 bg-gradient-to-r from-primary-500 to-primary-600 hover:from-primary-600 hover:to-primary-700 text-white rounded-full shadow-lg hover:shadow-xl transition-all"
          title="View Sessions"
        >
          <Menu className="w-6 h-6" />
        </button>
      )}

      {/* Main Content */}
      {children}

      {/* Session Sidebar */}
      {user && (
        <SessionSidebar
          isOpen={showSidebar}
          onClose={() => setShowSidebar(false)}
          userId={user.email}
          onSessionSelect={(sessionId) => {
            console.log('Selected session:', sessionId);
            // TODO: Navigate to session page or load session data
          }}
        />
      )}
    </div>
  );
};
