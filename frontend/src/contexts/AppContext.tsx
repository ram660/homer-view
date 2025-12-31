/**
 * Unified Application Context
 * Centralized state management for the entire HomeView AI application
 */
import React, { createContext, useContext, useState, ReactNode } from 'react';

// ============================================================================
// TYPES
// ============================================================================

export interface ProjectDimensions {
    room_length_m?: number;
    room_width_m?: number;
    ceiling_height_m?: number;
    floor_area_sqft?: number;
}

export interface ProjectData {
    id?: string;
    type?: string;
    images?: string[];
    dimensions?: ProjectDimensions;
    description?: string;
    budget?: number;
    timeline?: string;
}

export interface AppSettings {
    theme: 'light' | 'dark';
    notifications: boolean;
    autoSave: boolean;
}

interface AppContextType {
    // Project State
    currentProject: ProjectData | null;
    setCurrentProject: (project: ProjectData | null) => void;
    updateProject: (updates: Partial<ProjectData>) => void;
    clearProject: () => void;

    // App Settings
    settings: AppSettings;
    updateSettings: (updates: Partial<AppSettings>) => void;

    // Navigation State
    currentPage: string;
    setCurrentPage: (page: string) => void;

    // Loading States
    isLoading: boolean;
    setIsLoading: (loading: boolean) => void;
}

// ============================================================================
// CONTEXT CREATION
// ============================================================================

const AppContext = createContext<AppContextType | undefined>(undefined);

// ============================================================================
// PROVIDER COMPONENT
// ============================================================================

export const AppProvider: React.FC<{ children: ReactNode }> = ({ children }) => {
    // Project State
    const [currentProject, setCurrentProjectState] = useState<ProjectData | null>(null);

    // App Settings
    const [settings, setSettings] = useState<AppSettings>({
        theme: 'light',
        notifications: true,
        autoSave: true,
    });

    // Navigation State
    const [currentPage, setCurrentPage] = useState<string>('dashboard');

    // Loading State
    const [isLoading, setIsLoading] = useState<boolean>(false);

    // ============================================================================
    // METHODS
    // ============================================================================

    const setCurrentProject = (project: ProjectData | null) => {
        setCurrentProjectState(project);
        if (project) {
            // Auto-save to localStorage
            localStorage.setItem('homerview_current_project', JSON.stringify(project));
        } else {
            localStorage.removeItem('homerview_current_project');
        }
    };

    const updateProject = (updates: Partial<ProjectData>) => {
        setCurrentProjectState((prev) => {
            if (!prev) return { ...updates };
            const updated = { ...prev, ...updates };
            localStorage.setItem('homerview_current_project', JSON.stringify(updated));
            return updated;
        });
    };

    const clearProject = () => {
        setCurrentProjectState(null);
        localStorage.removeItem('homerview_current_project');
    };

    const updateSettings = (updates: Partial<AppSettings>) => {
        setSettings((prev) => {
            const updated = { ...prev, ...updates };
            localStorage.setItem('homerview_settings', JSON.stringify(updated));
            return updated;
        });
    };

    // Load persisted data on mount
    React.useEffect(() => {
        // Load project
        const savedProject = localStorage.getItem('homerview_current_project');
        if (savedProject) {
            try {
                setCurrentProjectState(JSON.parse(savedProject));
            } catch (e) {
                console.error('Failed to parse saved project:', e);
            }
        }

        // Load settings
        const savedSettings = localStorage.getItem('homerview_settings');
        if (savedSettings) {
            try {
                setSettings(JSON.parse(savedSettings));
            } catch (e) {
                console.error('Failed to parse saved settings:', e);
            }
        }
    }, []);

    // ============================================================================
    // CONTEXT VALUE
    // ============================================================================

    const value: AppContextType = {
        currentProject,
        setCurrentProject,
        updateProject,
        clearProject,
        settings,
        updateSettings,
        currentPage,
        setCurrentPage,
        isLoading,
        setIsLoading,
    };

    return <AppContext.Provider value={value}>{children}</AppContext.Provider>;
};

// ============================================================================
// CUSTOM HOOK
// ============================================================================

export const useApp = (): AppContextType => {
    const context = useContext(AppContext);
    if (!context) {
        throw new Error('useApp must be used within an AppProvider');
    }
    return context;
};
