/**
 * BuildingCodeCard - Building code compliance display with clickable sources
 * 
 * Features:
 * - Code reference with hover preview
 * - Requirement description
 * - Why it matters explanation
 * - Clickable source citations (from Google Search grounding)
 * - Compliance status indicator
 */

import React, { useState } from 'react';
import { ExternalLink, Info, CheckCircle, AlertCircle } from 'lucide-react';

interface BuildingCodeCardProps {
    code: {
        code_reference: string;
        requirement?: string;
        why_it_matters?: string;
        compliant?: boolean;
        sources?: Array<{
            title: string;
            url: string;
            snippet?: string;
        }>;
        search_query?: string;
    };
    index: number;
}

export const BuildingCodeCard: React.FC<BuildingCodeCardProps> = ({ code, index }) => {
    const [showSources, setShowSources] = useState(false);
    const [hoveredSource, setHoveredSource] = useState<number | null>(null);

    const codeRef = code.code_reference || `Code ${index + 1}`;
    const hasSources = code.sources && code.sources.length > 0;

    return (
        <div className="border border-gray-200 rounded-lg p-4 space-y-3 bg-white hover:shadow-md transition-shadow">
            {/* Code Reference Header */}
            <div className="flex items-start justify-between">
                <div className="flex-1">
                    <div className="flex items-center gap-2">
                        <div className="font-semibold text-gray-900">{codeRef}</div>
                        {code.compliant !== undefined && (
                            <div className="flex items-center gap-1">
                                {code.compliant ? (
                                    <CheckCircle className="w-4 h-4 text-green-600" />
                                ) : (
                                    <AlertCircle className="w-4 h-4 text-yellow-600" />
                                )}
                            </div>
                        )}
                    </div>
                    {code.requirement && (
                        <div className="text-sm text-gray-700 mt-2">
                            {code.requirement}
                        </div>
                    )}
                </div>
            </div>

            {/* Why It Matters */}
            {code.why_it_matters && (
                <div className="bg-blue-50 rounded-lg p-3 flex items-start gap-2">
                    <Info className="w-4 h-4 text-blue-600 flex-shrink-0 mt-0.5" />
                    <div className="text-sm text-blue-900">
                        <strong>Why it matters:</strong> {code.why_it_matters}
                    </div>
                </div>
            )}

            {/* Sources Section */}
            {hasSources && (
                <div className="border-t border-gray-200 pt-3">
                    <button
                        onClick={() => setShowSources(!showSources)}
                        className="flex items-center gap-2 text-sm text-purple-600 hover:text-purple-700 font-medium"
                    >
                        <ExternalLink className="w-4 h-4" />
                        {showSources ? 'Hide' : 'Show'} Sources ({code.sources!.length})
                    </button>

                    {showSources && (
                        <div className="mt-3 space-y-2">
                            {code.sources!.map((source, idx) => (
                                <div
                                    key={idx}
                                    className="relative"
                                    onMouseEnter={() => setHoveredSource(idx)}
                                    onMouseLeave={() => setHoveredSource(null)}
                                >
                                    <a
                                        href={source.url}
                                        target="_blank"
                                        rel="noopener noreferrer"
                                        className="flex items-center justify-between p-2 bg-gray-50 rounded hover:bg-gray-100 transition-colors group"
                                    >
                                        <div className="flex-1 min-w-0">
                                            <div className="text-sm font-medium text-gray-900 truncate group-hover:text-purple-600">
                                                {source.title}
                                            </div>
                                            <div className="text-xs text-gray-500 truncate">
                                                {new URL(source.url).hostname}
                                            </div>
                                        </div>
                                        <ExternalLink className="w-4 h-4 text-gray-400 group-hover:text-purple-600 flex-shrink-0 ml-2" />
                                    </a>

                                    {/* Hover Preview */}
                                    {hoveredSource === idx && source.snippet && (
                                        <div className="absolute z-10 left-0 right-0 top-full mt-1 p-3 bg-white border border-gray-200 rounded-lg shadow-lg">
                                            <div className="text-xs text-gray-700 line-clamp-3">
                                                {source.snippet}
                                            </div>
                                        </div>
                                    )}
                                </div>
                            ))}
                        </div>
                    )}
                </div>
            )}

            {/* Search Query Info */}
            {code.search_query && !hasSources && (
                <div className="text-xs text-gray-500 bg-gray-50 rounded p-2">
                    💡 Search query used: "{code.search_query}"
                </div>
            )}

            {/* No Sources Fallback */}
            {!hasSources && (
                <div className="text-xs text-gray-500">
                    ℹ️ Consult your local building authority for specific requirements
                </div>
            )}
        </div>
    );
};

