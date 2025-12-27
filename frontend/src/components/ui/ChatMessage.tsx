/**
 * ChatMessage Component
 * Enhanced message display with markdown, images, and streaming support
 */

import React, { useState } from 'react';
import { motion } from 'framer-motion';
import { Bot, User, Copy, Check, ExternalLink, Download } from 'lucide-react';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import { CodeBlock } from './CodeBlock';
import { StreamingText } from './StreamingText';
import { Source, SourceCitation, CitationList } from './SourceCitation';
import { fadeInUp } from '../../styles/animations';
import { RecommendationButtons } from '../chat/RecommendationButtons';
import { ProductCard } from '../chat/ProductCard';
import { VideoCard } from '../chat/VideoCard';
import type { RecommendationButton, ProductData, VideoAnalysis } from '../../services/api';

export interface GeneratedImage {
    url: string;
    storage: string;
    type: string;
    title?: string;
}

export interface ChatMessageProps {
    id: string;
    type: 'user' | 'assistant';
    content: string;
    timestamp: Date;
    images?: string[];
    isStreaming?: boolean;
    sources?: Source[];
    recommendations?: {
        title?: string;
        buttons: RecommendationButton[];
    };
    products?: ProductData[];
    videos?: VideoAnalysis[];
    generatedImages?: GeneratedImage[];
    onRecommendationClick?: (button: RecommendationButton) => void;
    className?: string;
}

export const ChatMessage: React.FC<ChatMessageProps> = ({
    id,
    type,
    content,
    timestamp,
    images,
    isStreaming = false,
    sources = [],
    recommendations,
    products,
    videos,
    generatedImages,
    onRecommendationClick,
    className = '',
}) => {
    const [copied, setCopied] = React.useState(false);

    const handleCopy = () => {
        navigator.clipboard.writeText(content);
        setCopied(true);
        setTimeout(() => setCopied(false), 2000);
    };

    const isUser = type === 'user';

    // Render content with proper markdown formatting
    const renderContentWithCitations = () => {
        if (isUser) {
            // User messages - plain text
            return <p className="whitespace-pre-wrap">{content}</p>;
        }

        if (isStreaming) {
            // Streaming messages
            return <StreamingText text={content} isComplete={false} />;
        }

        // Assistant messages - render as markdown
        if (sources.length === 0) {
            return (
                <ReactMarkdown
                    remarkPlugins={[remarkGfm]}
                    components={{
                        a: ({ node, ...props }) => <a {...props} className="text-blue-600 hover:underline" target="_blank" rel="noopener noreferrer" />,
                        code: ({ node, inline, className, children, ...props }: any) => {
                            const match = /language-(\w+)/.exec(className || '');
                            const language = match ? match[1] : '';
                            return (
                                <CodeBlock 
                                    language={language} 
                                    inline={inline}
                                >
                                    {String(children).replace(/\n$/, '')}
                                </CodeBlock>
                            );
                        },
                        ul: ({ node, ...props }) => <ul {...props} className="list-disc list-inside space-y-1 my-2" />,
                        ol: ({ node, ...props }) => <ol {...props} className="list-decimal list-inside space-y-1 my-2" />,
                    }}
                >
                    {content}
                </ReactMarkdown>
            );
        }

        // Split content by citation markers
        const parts = content.split(/(\[\d+\])/g);

        return (
            <p className="whitespace-pre-wrap">
                {parts.map((part, index) => {
                    const match = part.match(/\[(\d+)\]/);
                    if (match) {
                        const citationNum = parseInt(match[1]);
                        const sourceId = sources[citationNum - 1]?.id;
                        if (sourceId) {
                            return (
                                <SourceCitation
                                    key={index}
                                    sourceId={sourceId}
                                    sources={sources}
                                />
                            );
                        }
                    }
                    return <span key={index}>{part}</span>;
                })}
            </p>
        );
    };

    return (
        <motion.div
            variants={fadeInUp}
            initial="hidden"
            animate="visible"
            className={`flex ${isUser ? 'justify-end' : 'justify-start'} ${className}`}
        >
            <div className={`flex gap-3 max-w-[80%] ${isUser ? 'flex-row-reverse' : 'flex-row'}`}>
                {/* Avatar */}
                <div className={`
          flex-shrink-0 w-8 h-8 rounded-full flex items-center justify-center
          ${isUser
                        ? 'bg-gradient-to-br from-blue-500 to-purple-600'
                        : 'bg-gradient-to-br from-green-400 to-blue-500'
                    }
        `}>
                    {isUser ? (
                        <User className="w-5 h-5 text-white" />
                    ) : (
                        <Bot className="w-5 h-5 text-white" />
                    )}
                </div>

                {/* Message Content */}
                <div className={`flex-1 ${isUser ? 'items-end' : 'items-start'} flex flex-col gap-1`}>
                    {/* Message Bubble */}
                    <div className={`
            rounded-2xl px-4 py-3 text-sm
            ${isUser
                            ? 'bg-blue-600 text-white'
                            : 'bg-white dark:bg-gray-800 text-gray-900 dark:text-gray-100 border border-gray-200 dark:border-gray-700'
                        }
          `}>
                        {/* Images */}
                        {images && images.length > 0 && (
                            <div className={`grid gap-2 mb-3 ${images.length > 1 ? 'grid-cols-2' : ''}`}>
                                {images.map((img, idx) => (
                                    <img
                                        key={idx}
                                        src={img}
                                        alt={`Uploaded ${idx + 1}`}
                                        className="rounded-lg max-w-full h-auto"
                                    />
                                ))}
                            </div>
                        )}

                        {/* Text Content */}
                        <div className="prose prose-sm max-w-none dark:prose-invert">
                            {renderContentWithCitations()}
                        </div>

                        {/* Citations List */}
                        {!isUser && sources.length > 0 && (
                            <CitationList sources={sources} className="mt-3 pt-3 border-t border-gray-200 dark:border-gray-700" />
                        )}

                        {/* Product Cards */}
                        {!isUser && products && products.length > 0 && (
                            <div className="mt-4 space-y-3">
                                <p className="text-sm font-medium text-gray-700">Products Found:</p>
                                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                                    {products.map((product, index) => (
                                        <ProductCard key={index} product={product} index={index} />
                                    ))}
                                </div>
                            </div>
                        )}

                        {/* Video Cards */}
                        {!isUser && videos && videos.length > 0 && (
                            <div className="mt-4 space-y-3">
                                <p className="text-sm font-medium text-gray-700">📺 Tutorial Analysis:</p>
                                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                                    {videos.map((video, index) => (
                                        <VideoCard key={index} video={video} index={index} />
                                    ))}
                                </div>
                            </div>
                        )}

                        {/* Generated Images */}
                        {!isUser && generatedImages && generatedImages.length > 0 && (
                            <div className="mt-4 space-y-3">
                                {generatedImages.map((genImage, index) => (
                                    <div key={index} className="rounded-lg border border-gray-200 overflow-hidden bg-white shadow-sm">
                                        {genImage.title && (
                                            <div className="px-4 py-2 bg-gradient-to-r from-blue-50 to-indigo-50 border-b border-gray-200">
                                                <p className="text-sm font-semibold text-gray-800">{genImage.title}</p>
                                            </div>
                                        )}
                                        <div className="p-2 relative group">
                                            <img
                                                src={genImage.url}
                                                alt={genImage.title || `Generated ${genImage.type}`}
                                                className="w-full rounded-md"
                                                loading="lazy"
                                            />
                                            {/* Download button overlay */}
                                            <button
                                                onClick={() => {
                                                    const link = document.createElement('a');
                                                    link.href = genImage.url;
                                                    link.download = `${genImage.type || 'image'}-${Date.now()}.png`;
                                                    link.click();
                                                }}
                                                className="absolute top-4 right-4 p-2 bg-white/90 hover:bg-white rounded-lg shadow-lg opacity-0 group-hover:opacity-100 transition-opacity"
                                                title="Download image"
                                            >
                                                <Download className="w-5 h-5 text-gray-700" />
                                            </button>
                                        </div>
                                        <div className="px-4 py-2 bg-gray-50 border-t border-gray-200">
                                            <p className="text-xs text-gray-500">
                                                {genImage.type === 'repair_diagram' && '🛠️ AI-Generated Repair Diagram'}
                                                {genImage.type === 'safety_warning' && '⚠️ AI-Generated Safety Warning'}
                                                {genImage.type === 'tool_checklist' && '🔧 AI-Generated Tool Checklist'}
                                                {genImage.type === 'measurement_guide' && '📏 AI-Generated Measurement Guide'}
                                                {genImage.type === 'inspection_report' && '📋 AI-Generated Inspection Report'}
                                                {genImage.type === 'calculation_diagram' && '📐 AI-Generated Calculation Diagram'}
                                                {genImage.type === 'permit_checklist' && '📋 AI-Generated Permit Checklist'}
                                                {genImage.type === 'before_after_comparison' && '🔄 AI-Generated Before/After Comparison'}
                                                {genImage.type === 'comparison_table' && '⚖️ AI-Generated Product Comparison'}
                                                {!['repair_diagram', 'safety_warning', 'tool_checklist', 'measurement_guide', 'inspection_report', 'calculation_diagram', 'permit_checklist', 'before_after_comparison', 'comparison_table'].includes(genImage.type) && '🎨 AI-Generated Visual Aid'}
                                            </p>
                                        </div>
                                    </div>
                                ))}
                            </div>
                        )}

                        {/* Recommendation Buttons */}
                        {!isUser && recommendations && recommendations.buttons.length > 0 && onRecommendationClick && (
                            <RecommendationButtons
                                title={recommendations.title}
                                buttons={recommendations.buttons}
                                onButtonClick={onRecommendationClick}
                            />
                        )}
                    </div>

                    {/* Metadata */}
                    <div className={`flex items-center gap-2 px-2 ${isUser ? 'flex-row-reverse' : 'flex-row'}`}>
                        <span className="text-xs text-gray-500 dark:text-gray-400">
                            {timestamp.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
                        </span>

                        {!isUser && !isStreaming && (
                            <button
                                onClick={handleCopy}
                                className="p-1 hover:bg-gray-100 dark:hover:bg-gray-800 rounded transition-colors"
                                title="Copy message"
                            >
                                {copied ? (
                                    <Check className="w-3 h-3 text-green-600" />
                                ) : (
                                    <Copy className="w-3 h-3 text-gray-400" />
                                )}
                            </button>
                        )}
                    </div>
                </div>
            </div>
        </motion.div>
    );
};
