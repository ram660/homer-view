/**
 * Theme Configuration - Light/Dark Mode Support
 * Based on modern AI startup design patterns
 */

import { tokens } from './tokens';

export type Theme = 'light' | 'dark';

export const lightTheme = {
    // Background colors
    bg: {
        primary: '#ffffff',
        secondary: tokens.colors.neutral[50],
        tertiary: tokens.colors.neutral[100],
        hover: tokens.colors.neutral[100],
        active: tokens.colors.neutral[200],
    },

    // Text colors
    text: {
        primary: tokens.colors.neutral[900],
        secondary: tokens.colors.neutral[600],
        tertiary: tokens.colors.neutral[500],
        disabled: tokens.colors.neutral[400],
        inverse: '#ffffff',
    },

    // Border colors
    border: {
        default: tokens.colors.neutral[200],
        hover: tokens.colors.neutral[300],
        focus: tokens.colors.primary[500],
    },

    // Component-specific
    sidebar: {
        bg: '#ffffff',
        border: tokens.colors.neutral[200],
        hover: tokens.colors.neutral[100],
        active: tokens.colors.primary[50],
        activeText: tokens.colors.primary[700],
    },

    chat: {
        userBg: tokens.colors.primary[500],
        userText: '#ffffff',
        aiBg: tokens.colors.neutral[100],
        aiText: tokens.colors.neutral[900],
    },

    thinking: {
        bg: tokens.colors.ai.thinking + '10', // 10% opacity
        border: tokens.colors.ai.thinking + '30',
        text: tokens.colors.ai.thinking,
    },

    artifact: {
        bg: tokens.colors.neutral[50],
        border: tokens.colors.neutral[200],
    },
} as const;

export const darkTheme = {
    // Background colors
    bg: {
        primary: tokens.colors.neutral[900],
        secondary: tokens.colors.neutral[800],
        tertiary: tokens.colors.neutral[700],
        hover: tokens.colors.neutral[800],
        active: tokens.colors.neutral[700],
    },

    // Text colors
    text: {
        primary: tokens.colors.neutral[50],
        secondary: tokens.colors.neutral[300],
        tertiary: tokens.colors.neutral[400],
        disabled: tokens.colors.neutral[500],
        inverse: tokens.colors.neutral[900],
    },

    // Border colors
    border: {
        default: tokens.colors.neutral[700],
        hover: tokens.colors.neutral[600],
        focus: tokens.colors.primary[400],
    },

    // Component-specific
    sidebar: {
        bg: tokens.colors.neutral[900],
        border: tokens.colors.neutral[800],
        hover: tokens.colors.neutral[800],
        active: tokens.colors.neutral[800],
        activeText: tokens.colors.primary[400],
    },

    chat: {
        userBg: tokens.colors.primary[600],
        userText: '#ffffff',
        aiBg: tokens.colors.neutral[800],
        aiText: tokens.colors.neutral[100],
    },

    thinking: {
        bg: tokens.colors.ai.thinking + '20', // 20% opacity
        border: tokens.colors.ai.thinking + '40',
        text: tokens.colors.ai.thinking,
    },

    artifact: {
        bg: tokens.colors.neutral[800],
        border: tokens.colors.neutral[700],
    },
} as const;

// Theme helper functions
export const getTheme = (theme: Theme) => {
    return theme === 'dark' ? darkTheme : lightTheme;
};

export type ThemeColors = typeof lightTheme;
