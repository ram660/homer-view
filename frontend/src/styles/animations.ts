/**
 * Animation Utilities - Framer Motion Variants
 * Modern AI startup animation patterns
 */

import { Variants } from 'framer-motion';

// Fade animations
export const fadeIn: Variants = {
    hidden: { opacity: 0 },
    visible: { opacity: 1, transition: { duration: 0.3 } },
};

export const fadeInUp: Variants = {
    hidden: { opacity: 0, y: 20 },
    visible: {
        opacity: 1,
        y: 0,
        transition: { duration: 0.4, ease: [0.4, 0, 0.2, 1] }
    },
};

export const fadeInDown: Variants = {
    hidden: { opacity: 0, y: -20 },
    visible: {
        opacity: 1,
        y: 0,
        transition: { duration: 0.4, ease: [0.4, 0, 0.2, 1] }
    },
};

// Scale animations
export const scaleIn: Variants = {
    hidden: { scale: 0.95, opacity: 0 },
    visible: {
        scale: 1,
        opacity: 1,
        transition: { duration: 0.3, ease: [0.4, 0, 0.2, 1] }
    },
};

// Slide animations
export const slideInFromRight: Variants = {
    hidden: { x: '100%', opacity: 0 },
    visible: {
        x: 0,
        opacity: 1,
        transition: { duration: 0.4, ease: [0.4, 0, 0.2, 1] }
    },
    exit: {
        x: '100%',
        opacity: 0,
        transition: { duration: 0.3 }
    },
};

export const slideInFromLeft: Variants = {
    hidden: { x: '-100%', opacity: 0 },
    visible: {
        x: 0,
        opacity: 1,
        transition: { duration: 0.4, ease: [0.4, 0, 0.2, 1] }
    },
};

// Stagger children (for lists)
export const staggerContainer: Variants = {
    hidden: { opacity: 0 },
    visible: {
        opacity: 1,
        transition: {
            staggerChildren: 0.1,
        },
    },
};

export const staggerItem: Variants = {
    hidden: { opacity: 0, y: 10 },
    visible: {
        opacity: 1,
        y: 0,
        transition: { duration: 0.3 }
    },
};

// Thinking bubble pulse
export const thinkingPulse: Variants = {
    pulse: {
        scale: [1, 1.02, 1],
        opacity: [0.8, 1, 0.8],
        transition: {
            duration: 2,
            repeat: Infinity,
            ease: "easeInOut",
        },
    },
};

// Shimmer effect (for skeleton loaders)
export const shimmer: Variants = {
    shimmer: {
        backgroundPosition: ['200% 0', '-200% 0'],
        transition: {
            duration: 2,
            repeat: Infinity,
            ease: "linear",
        },
    },
};

// Progressive reveal (for data streaming)
export const progressiveReveal: Variants = {
    hidden: {
        opacity: 0,
        height: 0,
        transition: { duration: 0 }
    },
    visible: {
        opacity: 1,
        height: 'auto',
        transition: {
            height: { duration: 0.4 },
            opacity: { duration: 0.3, delay: 0.1 }
        }
    },
};

// Modal backdrop
export const backdropFade: Variants = {
    hidden: { opacity: 0 },
    visible: { opacity: 1, transition: { duration: 0.2 } },
    exit: { opacity: 0, transition: { duration: 0.2 } },
};

// Count-up animation (for numbers)
export const countUp = (from: number, to: number, duration: number = 1) => ({
    initial: from,
    animate: to,
    transition: { duration, ease: "easeOut" }
});

// Typing indicator (3 dots)
export const typingDot: Variants = {
    typing: (i: number) => ({
        y: [0, -8, 0],
        transition: {
            duration: 0.6,
            repeat: Infinity,
            delay: i * 0.15,
            ease: "easeInOut",
        },
    }),
};

// Expand/collapse
export const expandCollapse: Variants = {
    collapsed: {
        height: 0,
        opacity: 0,
        transition: { duration: 0.3 }
    },
    expanded: {
        height: 'auto',
        opacity: 1,
        transition: { duration: 0.3 }
    },
};
