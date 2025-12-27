/**
 * Session Store - User Session & Project State
 * Manages current session, user data, and active projects
 */

import { create } from 'zustand';

export interface User {
    id: string;
    email: string;
    name: string;
}

export interface Project {
    id: string;
    title: string;
    type: 'kitchen' | 'bathroom' | 'living_room' | 'outdoor' | 'multi_room';
    status: 'planning' | 'in_progress' | 'completed';
    createdAt: string;
    updatedAt: string;
}

export interface SessionData {
    sessionId: string;
    dimensions?: {
        width_m: number;
        length_m: number;
        ceiling_height_m: number;
        floor_area_m2: number;
    };
    transformationId?: string;
    analysisComplete?: boolean;
}

interface SessionState {
    // User
    user: User | null;
    setUser: (user: User | null) => void;

    // Current Project
    currentProject: Project | null;
    setCurrentProject: (project: Project | null) => void;

    // Session
    sessionData: SessionData | null;
    updateSessionData: (data: Partial<SessionData>) => void;
    clearSession: () => void;

    // Recent Projects
    recentProjects: Project[];
    setRecentProjects: (projects: Project[]) => void;
    addRecentProject: (project: Project) => void;
}

export const useSessionStore = create<SessionState>((set) => ({
    // User
    user: null,
    setUser: (user) => set({ user }),

    // Current Project
    currentProject: null,
    setCurrentProject: (currentProject) => set({ currentProject }),

    // Session
    sessionData: null,
    updateSessionData: (data) =>
        set((state) => ({
            sessionData: state.sessionData
                ? { ...state.sessionData, ...data }
                : { sessionId: crypto.randomUUID(), ...data }
        })),
    clearSession: () => set({ sessionData: null }),

    // Recent Projects
    recentProjects: [],
    setRecentProjects: (recentProjects) => set({ recentProjects }),
    addRecentProject: (project) =>
        set((state) => ({
            recentProjects: [project, ...state.recentProjects.filter(p => p.id !== project.id)].slice(0, 10)
        })),
}));
