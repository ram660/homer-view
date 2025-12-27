/**
 * Advanced Animation Variants
 * 
 * Extended animation library with sophisticated transitions
 * for polished UI interactions
 */

import type { Variants } from 'framer-motion';

/**
 * Page transition animations
 */
export const pageTransition: Variants = {
    initial: {
        opacity: 0,
        y: 20
    },
    animate: {
        opacity: 1,
        y: 0,
        transition: {
            duration: 0.5,
            ease: [0.22, 1, 0.36, 1] // Custom easing
        }
    },
    exit: {
        opacity: 0,
        y: -20,
        transition: {
            duration: 0.3
        }
    }
};

/**
 * Smooth scale and fade for cards
 */
export const cardHover: Variants = {
    rest: {
        scale: 1,
        y: 0,
        transition: {
            duration: 0.2,
            ease: 'easeOut'
        }
    },
    hover: {
        scale: 1.02,
        y: -4,
        transition: {
            duration: 0.2,
            ease: 'easeOut'
        }
    },
    tap: {
        scale: 0.98,
        transition: {
            duration: 0.1
        }
    }
};

/**
 * Magnetic hover effect (elements attract cursor)
 */
export const magneticHover = {
    initial: { x: 0, y: 0 },
    // Custom logic needed in component for cursor tracking
};

/**
 * Ripple effect for clicks
 */
export const ripple: Variants = {
    initial: {
        scale: 0,
        opacity: 0.5
    },
    animate: {
        scale: 2.5,
        opacity: 0,
        transition: {
            duration: 0.6,
            ease: 'easeOut'
        }
    }
};

/**
 * Morphing shape transitions
 */
export const morph: Variants = {
    square: {
        borderRadius: '8px',
        transition: {
            duration: 0.4,
            ease: [0.22, 1, 0.36, 1]
        }
    },
    circle: {
        borderRadius: '50%',
        transition: {
            duration: 0.4,
            ease: [0.22, 1, 0.36, 1]
        }
    },
    pill: {
        borderRadius: '9999px',
        transition: {
            duration: 0.4,
            ease: [0.22, 1, 0.36, 1]
        }
    }
};

/**
 * Spring bounce animation
 */
export const springBounce: Variants = {
    initial: {
        scale: 0,
        opacity: 0
    },
    animate: {
        scale: 1,
        opacity: 1,
        transition: {
            type: 'spring',
            stiffness: 260,
            damping: 20,
            mass: 1
        }
    },
    exit: {
        scale: 0,
        opacity: 0,
        transition: {
            duration: 0.2
        }
    }
};

/**
 * Rubber band effect
 */
export const rubberBand: Variants = {
    animate: {
        scale: [1, 1.25, 0.75, 1.15, 0.95, 1.05, 1],
        transition: {
            duration: 0.8,
            times: [0, 0.3, 0.4, 0.5, 0.65, 0.75, 1]
        }
    }
};

/**
 * Pulse glow effect
 */
export const pulseGlow: Variants = {
    animate: {
        boxShadow: [
            '0 0 0 0 rgba(59, 130, 246, 0.7)',
            '0 0 0 10px rgba(59, 130, 246, 0)',
            '0 0 0 0 rgba(59, 130, 246, 0)'
        ],
        transition: {
            duration: 2,
            repeat: Infinity,
            ease: 'easeInOut'
        }
    }
};

/**
 * Typewriter cursor blink
 */
export const cursorBlink: Variants = {
    animate: {
        opacity: [1, 1, 0, 0],
        transition: {
            duration: 1,
            repeat: Infinity,
            times: [0, 0.5, 0.5, 1]
        }
    }
};

/**
 * Progress bar fill animation
 */
export const progressFill = (value: number): Variants => ({
    initial: {
        width: '0%'
    },
    animate: {
        width: `${value}%`,
        transition: {
            duration: 1,
            ease: 'easeOut'
        }
    }
});

/**
 * Number counting animation
 */
export const numberCount = (from: number, to: number): Variants => ({
    initial: {
        opacity: 0,
        y: 20
    },
    animate: {
        opacity: 1,
        y: 0,
        transition: {
            duration: 0.5
        }
    }
});

/**
 * Flip card animation
 */
export const flipCard: Variants = {
    front: {
        rotateY: 0,
        transition: {
            duration: 0.6,
            ease: [0.22, 1, 0.36, 1]
        }
    },
    back: {
        rotateY: 180,
        transition: {
            duration: 0.6,
            ease: [0.22, 1, 0.36, 1]
        }
    }
};

/**
 * Accordion expand/collapse
 */
export const accordion: Variants = {
    collapsed: {
        height: 0,
        opacity: 0,
        transition: {
            height: {
                duration: 0.3,
                ease: [0.22, 1, 0.36, 1]
            },
            opacity: {
                duration: 0.2
            }
        }
    },
    expanded: {
        height: 'auto',
        opacity: 1,
        transition: {
            height: {
                duration: 0.3,
                ease: [0.22, 1, 0.36, 1]
            },
            opacity: {
                duration: 0.3,
                delay: 0.1
            }
        }
    }
};

/**
 * Drawer slide animations
 */
export const drawer = {
    left: {
        initial: { x: '-100%' },
        animate: { x: 0 },
        exit: { x: '-100%' }
    },
    right: {
        initial: { x: '100%' },
        animate: { x: 0 },
        exit: { x: '100%' }
    },
    top: {
        initial: { y: '-100%' },
        animate: { y: 0 },
        exit: { y: '-100%' }
    },
    bottom: {
        initial: { y: '100%' },
        animate: { y: 0 },
        exit: { y: '100%' }
    }
};

/**
 * Toast notification entrance
 */
export const toastSlide: Variants = {
    initial: {
        x: 400,
        opacity: 0
    },
    animate: {
        x: 0,
        opacity: 1,
        transition: {
            type: 'spring',
            stiffness: 300,
            damping: 30
        }
    },
    exit: {
        x: 400,
        opacity: 0,
        transition: {
            duration: 0.2
        }
    }
};

/**
 * Modal backdrop fade
 */
export const modalBackdrop: Variants = {
    initial: {
        opacity: 0
    },
    animate: {
        opacity: 1,
        transition: {
            duration: 0.2
        }
    },
    exit: {
        opacity: 0,
        transition: {
            duration: 0.2
        }
    }
};

/**
 * Modal content scale
 */
export const modalContent: Variants = {
    initial: {
        scale: 0.9,
        opacity: 0
    },
    animate: {
        scale: 1,
        opacity: 1,
        transition: {
            type: 'spring',
            stiffness: 300,
            damping: 25
        }
    },
    exit: {
        scale: 0.9,
        opacity: 0,
        transition: {
            duration: 0.2
        }
    }
};

/**
 * Loading spinner rotation
 */
export const spinnerRotate: Variants = {
    animate: {
        rotate: 360,
        transition: {
            duration: 1,
            repeat: Infinity,
            ease: 'linear'
        }
    }
};

/**
 * Skeleton shimmer effect
 */
export const skeletonShimmer: Variants = {
    animate: {
        backgroundPosition: ['200% 0', '-200% 0'],
        transition: {
            duration: 2,
            repeat: Infinity,
            ease: 'linear'
        }
    }
};

/**
 * 3D perspective tilt (parallax effect)
 */
export const parallaxTilt: Variants = {
    rest: {
        rotateX: 0,
        rotateY: 0,
        scale: 1,
        transition: {
            duration: 0.3
        }
    },
    // Custom logic needed for mouse tracking
};

/**
 * Confetti burst animation
 */
export const confettiBurst: Variants = {
    initial: {
        scale: 0,
        y: 0,
        opacity: 1
    },
    animate: (i: number) => ({
        scale: [0, 1, 1],
        y: [0, -100 - Math.random() * 100],
        x: [(Math.random() - 0.5) * 200],
        opacity: [1, 1, 0],
        rotate: [0, Math.random() * 360],
        transition: {
            duration: 1 + Math.random() * 0.5,
            delay: i * 0.02,
            ease: [0.22, 1, 0.36, 1]
        }
    })
};

/**
 * Typing indicator dots
 */
export const typingDots: Variants = {
    animate: (i: number) => ({
        y: [0, -10, 0],
        transition: {
            duration: 0.6,
            repeat: Infinity,
            delay: i * 0.15,
            ease: 'easeInOut'
        }
    })
};

/**
 * Image reveal with blur
 */
export const imageReveal: Variants = {
    initial: {
        opacity: 0,
        filter: 'blur(20px)',
        scale: 1.1
    },
    animate: {
        opacity: 1,
        filter: 'blur(0px)',
        scale: 1,
        transition: {
            duration: 0.8,
            ease: [0.22, 1, 0.36, 1]
        }
    }
};

/**
 * Text gradient animation
 */
export const textGradient: Variants = {
    animate: {
        backgroundPosition: ['0% 50%', '100% 50%', '0% 50%'],
        transition: {
            duration: 3,
            repeat: Infinity,
            ease: 'linear'
        }
    }
};

/**
 * Hover lift with shadow
 */
export const liftWithShadow: Variants = {
    rest: {
        y: 0,
        boxShadow: '0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06)',
        transition: {
            duration: 0.2
        }
    },
    hover: {
        y: -8,
        boxShadow: '0 20px 25px -5px rgba(0, 0, 0, 0.1), 0 10px 10px -5px rgba(0, 0, 0, 0.04)',
        transition: {
            duration: 0.2
        }
    }
};

/**
 * Stagger children with custom delay
 */
export const staggerCustom = (delayBetween: number = 0.1): Variants => ({
    animate: {
        transition: {
            staggerChildren: delayBetween,
            delayChildren: 0.2
        }
    }
});

/**
 * Zoom in from center
 */
export const zoomIn: Variants = {
    initial: {
        scale: 0,
        opacity: 0
    },
    animate: {
        scale: 1,
        opacity: 1,
        transition: {
            duration: 0.3,
            ease: [0.22, 1, 0.36, 1]
        }
    },
    exit: {
        scale: 0,
        opacity: 0,
        transition: {
            duration: 0.2
        }
    }
};

/**
 * Rotate with scale
 */
export const rotateScale: Variants = {
    initial: {
        rotate: -180,
        scale: 0
    },
    animate: {
        rotate: 0,
        scale: 1,
        transition: {
            type: 'spring',
            stiffness: 200,
            damping: 15
        }
    }
};
