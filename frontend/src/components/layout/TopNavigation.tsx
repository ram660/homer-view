import React from 'react';
import { useLocation, useNavigate } from 'react-router-dom';
import {
  MessageSquare,
  Palette,
  Compass,
  Users,
  Briefcase,
  Bell,
  Settings,
  Image,
  FileText,
  Wrench,
  Lightbulb,
  Sparkles
} from 'lucide-react';
import { useAuth } from '../../contexts/AuthContext';

export const TopNavigation: React.FC = () => {
  const navigate = useNavigate();
  const location = useLocation();
  const { user } = useAuth();

  const navItems = [
    { id: 'chat', label: 'Chat', icon: MessageSquare, path: '/dashboard/chat' },
    { id: 'studio', label: 'Design Studio', icon: Palette, path: '/dashboard/studio' },
    { id: 'unified-plan', label: 'Unified Plan', icon: FileText, path: '/dashboard/unified-plan' },
    { id: 'fix-repair', label: 'Fix & Repair', icon: Wrench, path: '/dashboard/fix-repair' },
    { id: 'fill-space', label: 'Fill Space', icon: Lightbulb, path: '/dashboard/fill-space' },
    { id: 'design-ideas', label: 'Design Ideas', icon: Sparkles, path: '/dashboard/design-ideas' },
    { id: 'gallery', label: 'Gallery', icon: Image, path: '/dashboard/gallery' },
    { id: 'explore', label: 'Explore', icon: Compass, path: '/dashboard/explore' },
    { id: 'community', label: 'Community', icon: Users, path: '/dashboard/community' },
    { id: 'jobs', label: 'Jobs', icon: Briefcase, path: '/dashboard/jobs' },
  ];

  return (
    <header className="h-16 bg-white border-b border-slate-200 flex items-center justify-between px-4 sticky top-0 z-50">
      {/* Logo Area */}
      <div className="flex items-center gap-3 w-64">
        <div className="w-8 h-8 bg-gradient-to-br from-primary-500 to-primary-600 rounded-lg flex items-center justify-center text-white font-bold">
          <svg
            viewBox="0 0 24 24"
            fill="none"
            stroke="currentColor"
            strokeWidth="3"
            strokeLinecap="round"
            strokeLinejoin="round"
            className="w-5 h-5"
          >
            <path d="M3 9l9-7 9 7v11a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z" />
          </svg>
        </div>
        <div>
          <h1 className="text-lg font-bold text-slate-900 leading-none">HomeView AI</h1>
          <p className="text-xs text-slate-500 font-medium">Your Home, Reimagined</p>
        </div>
      </div>

      {/* Center Navigation */}
      <nav className="flex items-center gap-1">
        {navItems.map((item) => {
          const isActive = location.pathname.startsWith(item.path);
          return (
            <button
              key={item.id}
              onClick={() => navigate(item.path)}
              className={`
                flex items-center gap-2 px-4 py-2 rounded-full text-sm font-medium transition-all duration-200
                ${isActive
                  ? 'bg-primary-50 text-primary-600 shadow-sm ring-1 ring-primary-100'
                  : 'text-slate-600 hover:bg-slate-50 hover:text-slate-900'
                }
              `}
            >
              <item.icon className={`w-4 h-4 ${isActive ? 'text-primary-600' : 'text-slate-400'}`} />
              {item.label}
            </button>
          );
        })}
      </nav>

      {/* Right Actions */}
      <div className="flex items-center gap-3 w-64 justify-end">
        <button className="p-2 text-slate-400 hover:text-slate-600 hover:bg-slate-50 rounded-full transition-colors relative">
          <Bell className="w-5 h-5" />
          <span className="absolute top-2 right-2 w-2 h-2 bg-danger-500 rounded-full border-2 border-white"></span>
        </button>
        <button className="p-2 text-slate-400 hover:text-slate-600 hover:bg-slate-50 rounded-full transition-colors">
          <Settings className="w-5 h-5" />
        </button>

        <div className="h-8 w-px bg-slate-200 mx-1" />

        <div className="flex items-center gap-2 pl-1 cursor-pointer hover:bg-slate-50 p-1 rounded-lg transition-colors">
          <div className="w-8 h-8 rounded-full bg-gradient-to-r from-blue-100 to-indigo-100 flex items-center justify-center text-primary-700 font-semibold text-sm border border-slate-200">
            {user?.email?.[0].toUpperCase() || 'U'}
          </div>
        </div>
      </div>
    </header>
  );
};
