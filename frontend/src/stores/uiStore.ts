/**
 * UI Store - Global UI State Management
 * Using Zustand for lightweight state management
 */

import { create } from 'zustand';
import { Artifact } from '../components/ui/ArtifactPanel';

type Theme = 'light' | 'dark' | 'system';

interface UIState {
    // Theme
    theme: Theme;
    setTheme: (theme: Theme) => void;

    // Sidebar
    sidebarCollapsed: boolean;
    toggleSidebar: () => void;
    setSidebarCollapsed: (collapsed: boolean) => void;

    // Artifact Panel
    artifactPanelOpen: boolean;
    currentArtifact: Artifact | null;
    openArtifactPanel: (artifact: Artifact) => void;
    closeArtifactPanel: () => void;

    // Right Panel
    rightPanelContent: 'analysis' | 'cost' | 'materials' | 'timeline' | null;
    setRightPanelContent: (content: UIState['rightPanelContent']) => void;

    // Loading States
    isLoading: boolean;
    loadingMessage: string;
    setLoading: (isLoading: boolean, message?: string) => void;
}

export const useUIStore = create<UIState>((set) => ({
    // Theme
    theme: 'system',
    setTheme: (theme) => set({ theme }),

    // Sidebar
    sidebarCollapsed: false,
    toggleSidebar: () => set((state) => ({ sidebarCollapsed: !state.sidebarCollapsed })),
    setSidebarCollapsed: (collapsed) => set({ sidebarCollapsed: collapsed }),

    // Artifact Panel
    artifactPanelOpen: false,
    currentArtifact: null,
    openArtifactPanel: (artifact) => set({ artifactPanelOpen: true, currentArtifact: artifact }),
    closeArtifactPanel: () => set({ artifactPanelOpen: false, currentArtifact: null }),

    // Right Panel
    rightPanelContent: null,
    setRightPanelContent: (content) => set({ rightPanelContent: content }),

    // Loading
    isLoading: false,
    loadingMessage: '',
    setLoading: (isLoading, message = '') => set({ isLoading, loadingMessage: message }),
}));
