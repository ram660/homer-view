/**
 * AI Accessibility Hooks
 * Enhance accessibility for AI features
 */

import { useEffect, useRef } from 'react';

// ============================================================================
// Announce to Screen Readers
// ============================================================================

export const useScreenReaderAnnouncement = () => {
  const announcerRef = useRef<HTMLDivElement | null>(null);

  useEffect(() => {
    // Create live region for announcements
    if (!announcerRef.current) {
      const announcer = document.createElement('div');
      announcer.setAttribute('role', 'status');
      announcer.setAttribute('aria-live', 'polite');
      announcer.setAttribute('aria-atomic', 'true');
      announcer.className = 'sr-only'; // Screen reader only
      announcer.style.position = 'absolute';
      announcer.style.left = '-10000px';
      announcer.style.width = '1px';
      announcer.style.height = '1px';
      announcer.style.overflow = 'hidden';
      document.body.appendChild(announcer);
      announcerRef.current = announcer;
    }

    return () => {
      if (announcerRef.current) {
        document.body.removeChild(announcerRef.current);
        announcerRef.current = null;
      }
    };
  }, []);

  const announce = (message: string, priority: 'polite' | 'assertive' = 'polite') => {
    if (announcerRef.current) {
      announcerRef.current.setAttribute('aria-live', priority);
      announcerRef.current.textContent = message;

      // Clear after announcement
      setTimeout(() => {
        if (announcerRef.current) {
          announcerRef.current.textContent = '';
        }
      }, 1000);
    }
  };

  return { announce };
};

// ============================================================================
// AI Streaming Accessibility
// ============================================================================

export interface UseAIStreamingAccessibilityOptions {
  onStreamStart?: () => void;
  onStreamEnd?: () => void;
  announceInterval?: number; // Announce progress every N seconds
}

export const useAIStreamingAccessibility = (
  isStreaming: boolean,
  options: UseAIStreamingAccessibilityOptions = {}
) => {
  const { onStreamStart, onStreamEnd, announceInterval = 5000 } = options;
  const { announce } = useScreenReaderAnnouncement();
  const intervalRef = useRef<NodeJS.Timeout | null>(null);

  useEffect(() => {
    if (isStreaming) {
      announce('AI is generating content', 'polite');
      onStreamStart?.();

      // Periodic announcements during streaming
      intervalRef.current = setInterval(() => {
        announce('AI is still generating', 'polite');
      }, announceInterval);
    } else {
      if (intervalRef.current) {
        clearInterval(intervalRef.current);
        intervalRef.current = null;
      }

      // Only announce completion if we were previously streaming
      if (onStreamEnd) {
        announce('AI generation complete', 'polite');
        onStreamEnd();
      }
    }

    return () => {
      if (intervalRef.current) {
        clearInterval(intervalRef.current);
      }
    };
  }, [isStreaming, announce, onStreamStart, onStreamEnd, announceInterval]);

  return { announce };
};

// ============================================================================
// Keyboard Shortcuts for AI Actions
// ============================================================================

export interface AIKeyboardShortcut {
  key: string;
  ctrlKey?: boolean;
  shiftKey?: boolean;
  altKey?: boolean;
  metaKey?: boolean;
  action: () => void;
  description: string;
}

export const useAIKeyboardShortcuts = (shortcuts: AIKeyboardShortcut[]) => {
  useEffect(() => {
    const handleKeyDown = (event: KeyboardEvent) => {
      for (const shortcut of shortcuts) {
        const ctrlMatch = shortcut.ctrlKey === undefined || shortcut.ctrlKey === event.ctrlKey;
        const shiftMatch = shortcut.shiftKey === undefined || shortcut.shiftKey === event.shiftKey;
        const altMatch = shortcut.altKey === undefined || shortcut.altKey === event.altKey;
        const metaMatch = shortcut.metaKey === undefined || shortcut.metaKey === event.metaKey;
        const keyMatch = shortcut.key.toLowerCase() === event.key.toLowerCase();

        if (ctrlMatch && shiftMatch && altMatch && metaMatch && keyMatch) {
          event.preventDefault();
          shortcut.action();
          break;
        }
      }
    };

    window.addEventListener('keydown', handleKeyDown);

    return () => {
      window.removeEventListener('keydown', handleKeyDown);
    };
  }, [shortcuts]);

  return shortcuts;
};

// ============================================================================
// Focus Management for AI Responses
// ============================================================================

export const useAIFocusManagement = () => {
  const focusRef = useRef<HTMLElement | null>(null);

  const setFocusTarget = (element: HTMLElement | null) => {
    focusRef.current = element;
  };

  const focusOnResponse = () => {
    if (focusRef.current) {
      focusRef.current.focus();
      focusRef.current.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
    }
  };

  return { setFocusTarget, focusOnResponse, focusRef };
};

