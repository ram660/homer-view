/**
 * AppShell Component
 * Unified application layout with sidebar, main content, and right panel
 * Pattern: Modern AI startup single-page layout
 */

import React from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { useNavigate, useLocation } from 'react-router-dom';
import {
    MessageSquare,
    Wand2,
    FolderKanban,
    Images,
    Compass,
    Users,
    Briefcase,
    Workflow,
    Menu,
    X,
    Settings,
    LogOut,
    ChevronLeft,
    ChevronRight
} from 'lucide-react';
import { useUIStore } from '../../stores/uiStore';
import { useSessionStore } from '../../stores/sessionStore';
import { ArtifactPanel } from '../ui/ArtifactPanel';
import { tokens } from '../../styles/tokens';

interface NavItem {
    id: string;
    label: string;
    icon: React.ComponentType<{ className?: string }>;
    path: string;
    badge?: number;
}

const navItems: NavItem[] = [
    { id: 'chat', label: 'Chat', icon: MessageSquare, path: '/dashboard/chat' },
    { id: 'studio', label: 'Design Studio', icon: Wand2, path: '/dashboard/studio' },
    { id: 'plan', label: 'Project Plan', icon: FolderKanban, path: '/dashboard/unified-plan' },
    { id: 'workflows', label: 'Workflows', icon: Workflow, path: '/dashboard/workflows' },
    { id: 'gallery', label: 'Gallery', icon: Images, path: '/dashboard/gallery' },
    { id: 'explore', label: 'Explore', icon: Compass, path: '/dashboard/explore' },
    { id: 'community', label: 'Community', icon: Users, path: '/dashboard/community' },
    { id: 'jobs', label: 'Contractors', icon: Briefcase, path: '/dashboard/jobs' },
];

export interface AppShellProps {
    children: React.ReactNode;
    rightPanel?: React.ReactNode;
}

export const AppShell: React.FC<AppShellProps> = ({ children, rightPanel }) => {
    const navigate = useNavigate();
    const location = useLocation();

    const {
        sidebarCollapsed,
        toggleSidebar,
        artifactPanelOpen,
        currentArtifact,
        closeArtifactPanel
    } = useUIStore();

    const { user, currentProject } = useSessionStore();

    const isActive = (path: string) => location.pathname === path;

    return (
        <div className="flex h-screen bg-cream-200 dark:bg-gray-900">
            {/* Sidebar */}
            <motion.aside
                animate={{ width: sidebarCollapsed ? '80px' : '256px' }}
                transition={{ duration: 0.3, ease: [0.4, 0, 0.2, 1] }}
                className="flex-shrink-0 bg-cream-100 dark:bg-gray-900 border-r border-cream-400 dark:border-gray-800
                   flex flex-col relative"
            >
                {/* Logo & Collapse Button */}
                <div className="h-16 flex items-center justify-between px-4 border-b border-cream-400 dark:border-gray-800">
                    {!sidebarCollapsed && (
                        <motion.div
                            initial={{ opacity: 0 }}
                            animate={{ opacity: 1 }}
                            exit={{ opacity: 0 }}
                            className="flex items-center gap-2"
                        >
                            <div className="w-8 h-8 bg-gradient-to-br from-blue-500 to-purple-600 rounded-lg" />
                            <span className="font-bold text-lg text-gray-900 dark:text-white">
                                HomeView AI
                            </span>
                        </motion.div>
                    )}

                    <button
                        onClick={toggleSidebar}
                        className="p-2 hover:bg-gray-100 dark:hover:bg-gray-800 rounded-lg transition-colors"
                    >
                        {sidebarCollapsed ? (
                            <ChevronRight className="w-5 h-5 text-gray-600 dark:text-gray-400" />
                        ) : (
                            <ChevronLeft className="w-5 h-5 text-gray-600 dark:text-gray-400" />
                        )}
                    </button>
                </div>

                {/* Navigation */}
                <nav className="flex-1 p-3 space-y-1 overflow-y-auto">
                    {navItems.map((item) => {
                        const Icon = item.icon;
                        const active = isActive(item.path);

                        return (
                            <button
                                key={item.id}
                                onClick={() => navigate(item.path)}
                                className={`
                  w-full flex items-center gap-3 px-3 py-2.5 rounded-lg transition-all
                  ${active
                                        ? 'bg-blue-50 dark:bg-blue-900/20 text-blue-700 dark:text-blue-400 font-medium'
                                        : 'text-gray-700 dark:text-gray-300 hover:bg-gray-100 dark:hover:bg-gray-800'
                                    }
                  ${sidebarCollapsed ? 'justify-center' : ''}
                `}
                                title={sidebarCollapsed ? item.label : undefined}
                            >
                                <Icon className="w-5 h-5 flex-shrink-0" />
                                {!sidebarCollapsed && (
                                    <span className="flex-1 text-left text-sm">{item.label}</span>
                                )}
                                {!sidebarCollapsed && item.badge && (
                                    <span className="px-2 py-0.5 bg-blue-500 text-white text-xs rounded-full">
                                        {item.badge}
                                    </span>
                                )}
                            </button>
                        );
                    })}
                </nav>

                {/* Current Project Indicator */}
                {currentProject && !sidebarCollapsed && (
                    <div className="p-3 border-t border-gray-200 dark:border-gray-800">
                        <div className="bg-blue-50 dark:bg-blue-900/20 rounded-lg p-3">
                            <p className="text-xs text-gray-600 dark:text-gray-400 mb-1">Active Project</p>
                            <p className="text-sm font-medium text-gray-900 dark:text-white truncate">
                                {currentProject.title}
                            </p>
                            <p className="text-xs text-blue-600 dark:text-blue-400 mt-1 capitalize">
                                {currentProject.status}
                            </p>
                        </div>
                    </div>
                )}

                {/* User Profile */}
                <div className="p-3 border-t border-gray-200 dark:border-gray-800">
                    {!sidebarCollapsed ? (
                        <div className="flex items-center gap-3">
                            <div className="w-8 h-8 bg-gradient-to-br from-green-400 to-blue-500 rounded-full 
                            flex items-center justify-center text-white text-sm font-medium">
                                {user?.name?.charAt(0) || 'U'}
                            </div>
                            <div className="flex-1 min-w-0">
                                <p className="text-sm font-medium text-gray-900 dark:text-white truncate">
                                    {user?.name || 'Demo User'}
                                </p>
                                <p className="text-xs text-gray-500 dark:text-gray-400 truncate">
                                    {user?.email || 'demo@homerview.ai'}
                                </p>
                            </div>
                            <button className="p-1.5 hover:bg-gray-100 dark:hover:bg-gray-800 rounded-lg">
                                <Settings className="w-4 h-4 text-gray-600 dark:text-gray-400" />
                            </button>
                        </div>
                    ) : (
                        <div className="flex justify-center">
                            <div className="w-8 h-8 bg-gradient-to-br from-green-400 to-blue-500 rounded-full 
                            flex items-center justify-center text-white text-sm font-medium">
                                {user?.name?.charAt(0) || 'U'}
                            </div>
                        </div>
                    )}
                </div>
            </motion.aside>

            {/* Main Content */}
            <div className="flex-1 flex flex-col min-w-0">
                {/* Main Area */}
                <main className="flex-1 overflow-hidden">
                    {children}
                </main>
            </div>

            {/* Right Panel (Contextual) */}
            <AnimatePresence>
                {rightPanel && (
                    <motion.aside
                        initial={{ width: 0, opacity: 0 }}
                        animate={{ width: 384, opacity: 1 }}
                        exit={{ width: 0, opacity: 0 }}
                        transition={{ duration: 0.3, ease: [0.4, 0, 0.2, 1] }}
                        className="flex-shrink-0 border-l border-gray-200 dark:border-gray-800 
                       bg-white dark:bg-gray-900 overflow-hidden"
                    >
                        <div className="h-full overflow-y-auto p-6">
                            {rightPanel}
                        </div>
                    </motion.aside>
                )}
            </AnimatePresence>

            {/* Artifact Panel (Global) */}
            <ArtifactPanel
                artifact={currentArtifact}
                isOpen={artifactPanelOpen}
                onClose={closeArtifactPanel}
            />
        </div>
    );
};
