/**
 * SkeletonLoader Component
 * Loading placeholders for various content types
 * Pattern: Modern shimmer effect like LinkedIn/Facebook
 */

import React from 'react';
import { motion } from 'framer-motion';

interface SkeletonProps {
    className?: string;
    variant?: 'text' | 'title' | 'circular' | 'rectangular' | 'card';
    width?: string | number;
    height?: string | number;
    count?: number;
}

export const Skeleton: React.FC<SkeletonProps> = ({
    className = '',
    variant = 'text',
    width,
    height,
    count = 1,
}) => {
    const baseClasses = 'bg-gray-200 dark:bg-gray-700 animate-pulse';

    const variantClasses = {
        text: 'h-4 rounded',
        title: 'h-6 rounded',
        circular: 'rounded-full',
        rectangular: 'rounded-lg',
        card: 'h-32 rounded-lg',
    };

    const skeletonElement = (
        <div
            className={`${baseClasses} ${variantClasses[variant]} ${className}`}
            style={{
                width: width || (variant === 'text' ? '100%' : undefined),
                height: height || undefined,
            }}
        />
    );

    if (count === 1) return skeletonElement;

    return (
        <div className="space-y-3">
            {Array.from({ length: count }).map((_, index) => (
                <React.Fragment key={index}>{skeletonElement}</React.Fragment>
            ))}
        </div>
    );
};

// Specialized skeleton components
export const SkeletonText: React.FC<{ lines?: number; className?: string }> = ({
    lines = 3,
    className = '',
}) => (
    <div className={`space-y-2 ${className}`}>
        {Array.from({ length: lines }).map((_, i) => (
            <Skeleton
                key={i}
                variant="text"
                width={i === lines - 1 ? '75%' : '100%'}
            />
        ))}
    </div>
);

export const SkeletonCard: React.FC<{ className?: string }> = ({
    className = '',
}) => (
    <div className={`border border-gray-200 dark:border-gray-700 rounded-lg p-4 ${className}`}>
        <div className="flex items-start gap-3">
            <Skeleton variant="circular" width={40} height={40} />
            <div className="flex-1 space-y-3">
                <Skeleton variant="title" width="60%" />
                <SkeletonText lines={2} />
            </div>
        </div>
    </div>
);

export const SkeletonImage: React.FC<{
    aspectRatio?: '16/9' | '4/3' | '1/1';
    className?: string;
}> = ({
    aspectRatio = '16/9',
    className = ''
}) => (
        <div
            className={`relative overflow-hidden bg-gray-200 dark:bg-gray-700 rounded-lg ${className}`}
            style={{ aspectRatio }}
        >
            <motion.div
                className="absolute inset-0 bg-gradient-to-r from-transparent via-white/20 to-transparent"
                animate={{
                    x: ['-100%', '100%'],
                }}
                transition={{
                    duration: 1.5,
                    repeat: Infinity,
                    ease: 'linear',
                }}
            />
        </div>
    );

export const SkeletonChatMessage: React.FC<{
    isUser?: boolean;
    className?: string;
}> = ({
    isUser = false,
    className = ''
}) => (
        <div className={`flex ${isUser ? 'justify-end' : 'justify-start'} ${className}`}>
            <div className={`flex gap-3 max-w-[80%] ${isUser ? 'flex-row-reverse' : 'flex-row'}`}>
                <Skeleton variant="circular" width={32} height={32} />
                <div className="space-y-2 flex-1">
                    <Skeleton variant="rectangular" width="100%" height={60} />
                </div>
            </div>
        </div>
    );

export const SkeletonAnalysisPanel: React.FC<{ className?: string }> = ({
    className = '',
}) => (
    <div className={`space-y-4 ${className}`}>
        {/* Header */}
        <div className="flex items-center justify-between">
            <Skeleton variant="title" width={200} />
            <Skeleton variant="rectangular" width={80} height={32} />
        </div>

        {/* Stats Grid */}
        <div className="grid grid-cols-3 gap-4">
            {[1, 2, 3].map((i) => (
                <div key={i} className="space-y-2">
                    <Skeleton variant="text" width="60%" />
                    <Skeleton variant="title" width="80%" />
                </div>
            ))}
        </div>

        {/* Content sections */}
        <div className="space-y-4">
            {[1, 2, 3].map((i) => (
                <div key={i} className="border border-gray-200 dark:border-gray-700 rounded-lg p-4">
                    <Skeleton variant="title" width="40%" className="mb-3" />
                    <SkeletonText lines={3} />
                </div>
            ))}
        </div>
    </div>
);
