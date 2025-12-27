/**
 * URLPreview Component
 * Detects and shows previews for URLs (YouTube, products, images)
 */

import React, { useState, useEffect } from 'react';
import { ExternalLink, Youtube, Package, Image as ImageIcon, X } from 'lucide-react';

interface URLPreviewProps {
    url: string;
    onRemove?: () => void;
}

interface PreviewData {
    type: 'youtube' | 'product' | 'image' | 'generic';
    title?: string;
    thumbnail?: string;
    description?: string;
    domain?: string;
}

export const URLPreview: React.FC<URLPreviewProps> = ({ url, onRemove }) => {
    const [preview, setPreview] = useState<PreviewData | null>(null);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        detectURLType(url);
    }, [url]);

    const detectURLType = (url: string) => {
        try {
            const urlObj = new URL(url);
            const hostname = urlObj.hostname.toLowerCase();

            // YouTube detection
            if (hostname.includes('youtube.com') || hostname.includes('youtu.be')) {
                const videoId = extractYouTubeID(url);
                setPreview({
                    type: 'youtube',
                    title: 'YouTube Video',
                    thumbnail: videoId ? `https://img.youtube.com/vi/${videoId}/mqdefault.jpg` : undefined,
                    description: 'Click to analyze this tutorial',
                    domain: 'youtube.com'
                });
                setLoading(false);
                return;
            }

            // Product URL detection
            if (hostname.includes('amazon.com') || 
                hostname.includes('homedepot.com') || 
                hostname.includes('lowes.com') ||
                hostname.includes('wayfair.com')) {
                setPreview({
                    type: 'product',
                    title: 'Product Link',
                    description: `From ${hostname.replace('www.', '')}`,
                    domain: hostname.replace('www.', '')
                });
                setLoading(false);
                return;
            }

            // Image URL detection
            if (url.match(/\.(jpg|jpeg|png|gif|webp)$/i)) {
                setPreview({
                    type: 'image',
                    title: 'Image URL',
                    thumbnail: url,
                    domain: hostname
                });
                setLoading(false);
                return;
            }

            // Generic URL
            setPreview({
                type: 'generic',
                title: 'Link',
                domain: hostname,
                description: url
            });
            setLoading(false);

        } catch (e) {
            setLoading(false);
        }
    };

    const extractYouTubeID = (url: string): string | null => {
        const patterns = [
            /(?:youtube\.com\/watch\?v=|youtu\.be\/)([^&\n?#]+)/,
            /youtube\.com\/embed\/([^&\n?#]+)/,
        ];

        for (const pattern of patterns) {
            const match = url.match(pattern);
            if (match && match[1]) return match[1];
        }
        return null;
    };

    if (loading || !preview) return null;

    const getIcon = () => {
        switch (preview.type) {
            case 'youtube': return <Youtube className="w-5 h-5 text-red-600" />;
            case 'product': return <Package className="w-5 h-5 text-blue-600" />;
            case 'image': return <ImageIcon className="w-5 h-5 text-green-600" />;
            default: return <ExternalLink className="w-5 h-5 text-gray-600" />;
        }
    };

    return (
        <div className="flex items-start gap-3 p-3 bg-gray-50 dark:bg-gray-800 border border-gray-200 dark:border-gray-700 rounded-lg">
            {/* Thumbnail or Icon */}
            <div className="flex-shrink-0">
                {preview.thumbnail ? (
                    <img
                        src={preview.thumbnail}
                        alt={preview.title}
                        className="w-20 h-20 object-cover rounded"
                    />
                ) : (
                    <div className="w-20 h-20 bg-gray-200 dark:bg-gray-700 rounded flex items-center justify-center">
                        {getIcon()}
                    </div>
                )}
            </div>

            {/* Info */}
            <div className="flex-1 min-w-0">
                <div className="flex items-start justify-between gap-2">
                    <div className="flex-1">
                        <div className="flex items-center gap-2">
                            {getIcon()}
                            <p className="text-sm font-semibold text-gray-900 dark:text-gray-100">
                                {preview.title}
                            </p>
                        </div>
                        {preview.description && (
                            <p className="text-xs text-gray-600 dark:text-gray-400 mt-1 truncate">
                                {preview.description}
                            </p>
                        )}
                        {preview.domain && (
                            <p className="text-xs text-gray-500 dark:text-gray-500 mt-1">
                                {preview.domain}
                            </p>
                        )}
                    </div>

                    {/* Remove button */}
                    {onRemove && (
                        <button
                            onClick={onRemove}
                            className="p-1 hover:bg-gray-200 dark:hover:bg-gray-700 rounded transition-colors"
                            title="Remove URL"
                        >
                            <X className="w-4 h-4 text-gray-500" />
                        </button>
                    )}
                </div>
            </div>
        </div>
    );
};
