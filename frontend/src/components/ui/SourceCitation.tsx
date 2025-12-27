/**
 * SourceCitation Component
 * Perplexity-style inline citations with hover cards
 */

import React, { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { ExternalLink, FileText, Globe } from 'lucide-react';

export interface Source {
    id: string;
    title: string;
    url?: string;
    section?: string;
    preview?: string;
    type: 'code' | 'document' | 'web';
}

export interface SourceCitationProps {
    sourceId: string;
    sources: Source[];
    className?: string;
}

export const SourceCitation: React.FC<SourceCitationProps> = ({
    sourceId,
    sources,
    className = '',
}) => {
    const [isHovered, setIsHovered] = useState(false);

    const source = sources.find(s => s.id === sourceId);
    if (!source) return null;

    const citationNumber = sources.findIndex(s => s.id === sourceId) + 1;

    const getIcon = () => {
        switch (source.type) {
            case 'code':
                return <FileText className="w-3 h-3" />;
            case 'web':
                return <Globe className="w-3 h-3" />;
            default:
                return <FileText className="w-3 h-3" />;
        }
    };

    return (
        <span
            className={`relative inline-block ${className}`}
            onMouseEnter={() => setIsHovered(true)}
            onMouseLeave={() => setIsHovered(false)}
        >
            <sup className="inline-flex items-center justify-center w-4 h-4 text-[10px] font-semibold 
                     bg-blue-100 dark:bg-blue-900/30 text-blue-700 dark:text-blue-400 
                     rounded cursor-help mx-0.5">
                {citationNumber}
            </sup>

            {/* Hover Card */}
            <AnimatePresence>
                {isHovered && (
                    <motion.div
                        initial={{ opacity: 0, y: 5, scale: 0.95 }}
                        animate={{ opacity: 1, y: 0, scale: 1 }}
                        exit={{ opacity: 0, y: 5, scale: 0.95 }}
                        transition={{ duration: 0.15 }}
                        className="absolute bottom-full left-1/2 -translate-x-1/2 mb-2 z-50 w-80"
                    >
                        <div className="bg-white dark:bg-gray-800 border border-gray-200 dark:border-gray-700 
                          rounded-lg shadow-lg p-4">
                            {/* Header */}
                            <div className="flex items-start gap-2 mb-2">
                                <div className="p-1.5 bg-blue-50 dark:bg-blue-900/20 rounded text-blue-600 dark:text-blue-400">
                                    {getIcon()}
                                </div>
                                <div className="flex-1 min-w-0">
                                    <h4 className="text-sm font-semibold text-gray-900 dark:text-white truncate">
                                        {source.title}
                                    </h4>
                                    {source.section && (
                                        <p className="text-xs text-gray-500 dark:text-gray-400">
                                            {source.section}
                                        </p>
                                    )}
                                </div>
                            </div>

                            {/* Preview */}
                            {source.preview && (
                                <p className="text-xs text-gray-700 dark:text-gray-300 mb-3 line-clamp-3">
                                    {source.preview}
                                </p>
                            )}

                            {/* Link */}
                            {source.url && (
                                <a
                                    href={source.url}
                                    target="_blank"
                                    rel="noopener noreferrer"
                                    className="flex items-center gap-1 text-xs text-blue-600 dark:text-blue-400 
                           hover:underline"
                                >
                                    <ExternalLink className="w-3 h-3" />
                                    <span>View source</span>
                                </a>
                            )}

                            {/* Arrow */}
                            <div className="absolute top-full left-1/2 -translate-x-1/2 -mt-px">
                                <div className="w-3 h-3 bg-white dark:bg-gray-800 border-r border-b 
                              border-gray-200 dark:border-gray-700 rotate-45" />
                            </div>
                        </div>
                    </motion.div>
                )}
            </AnimatePresence>
        </span>
    );
};

export interface CitationListProps {
    sources: Source[];
    className?: string;
}

export const CitationList: React.FC<CitationListProps> = ({
    sources,
    className = '',
}) => {
    if (sources.length === 0) return null;

    return (
        <div className={`mt-6 pt-6 border-t border-gray-200 dark:border-gray-700 ${className}`}>
            <h3 className="text-sm font-semibold text-gray-700 dark:text-gray-300 mb-3">
                Sources
            </h3>
            <div className="space-y-2">
                {sources.map((source, index) => (
                    <div key={source.id} className="flex gap-3 text-sm">
                        <span className="flex-shrink-0 w-5 h-5 flex items-center justify-center 
                           bg-blue-100 dark:bg-blue-900/30 text-blue-700 dark:text-blue-400 
                           rounded text-xs font-semibold">
                            {index + 1}
                        </span>
                        <div className="flex-1 min-w-0">
                            {source.url ? (
                                <a
                                    href={source.url}
                                    target="_blank"
                                    rel="noopener noreferrer"
                                    className="text-gray-900 dark:text-white hover:text-blue-600 
                           dark:hover:text-blue-400 font-medium truncate block"
                                >
                                    {source.title}
                                </a>
                            ) : (
                                <span className="text-gray-900 dark:text-white font-medium block truncate">
                                    {source.title}
                                </span>
                            )}
                            {source.section && (
                                <p className="text-xs text-gray-500 dark:text-gray-400">
                                    {source.section}
                                </p>
                            )}
                        </div>
                    </div>
                ))}
            </div>
        </div>
    );
};
