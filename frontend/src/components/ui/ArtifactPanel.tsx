/**
 * ArtifactPanel Component
 * Side drawer for images, code, data artifacts
 * Pattern: Claude Artifacts + v0.dev code panel
 */

import React, { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { X, Copy, Download, Check, Code2, Image as ImageIcon, FileText } from 'lucide-react';
import { slideInFromRight, backdropFade } from '../../styles/animations';

export type ArtifactType = 'image' | 'code' | 'data' | 'text';

export interface Artifact {
    id: string;
    type: ArtifactType;
    title: string;
    content: string | object;
    language?: string; // for code artifacts
    timestamp?: string;
    metadata?: Record<string, any>;
}

export interface ArtifactPanelProps {
    artifact: Artifact | null;
    isOpen: boolean;
    onClose: () => void;
    className?: string;
}

export const ArtifactPanel: React.FC<ArtifactPanelProps> = ({
    artifact,
    isOpen,
    onClose,
    className = '',
}) => {
    const [copied, setCopied] = useState(false);

    const handleCopy = () => {
        if (!artifact) return;

        const content = typeof artifact.content === 'string'
            ? artifact.content
            : JSON.stringify(artifact.content, null, 2);

        navigator.clipboard.writeText(content);
        setCopied(true);
        setTimeout(() => setCopied(false), 2000);
    };

    const handleDownload = () => {
        if (!artifact) return;

        const content = typeof artifact.content === 'string'
            ? artifact.content
            : JSON.stringify(artifact.content, null, 2);

        const blob = new Blob([content], { type: 'text/plain' });
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `${artifact.title.replace(/\s+/g, '-')}.txt`;
        a.click();
        URL.revokeObjectURL(url);
    };

    const getIcon = (type: ArtifactType) => {
        switch (type) {
            case 'image':
                return <ImageIcon className="w-5 h-5" />;
            case 'code':
                return <Code2 className="w-5 h-5" />;
            case 'data':
            case 'text':
                return <FileText className="w-5 h-5" />;
        }
    };

    return (
        <AnimatePresence>
            {isOpen && artifact && (
                <>
                    {/* Backdrop */}
                    <motion.div
                        variants={backdropFade}
                        initial="hidden"
                        animate="visible"
                        exit="exit"
                        onClick={onClose}
                        className="fixed inset-0 bg-black/50 z-40"
                    />

                    {/* Panel */}
                    <motion.div
                        variants={slideInFromRight}
                        initial="hidden"
                        animate="visible"
                        exit="exit"
                        className={`fixed right-0 top-0 bottom-0 w-full md:w-[500px] lg:w-[600px] 
                       bg-white dark:bg-gray-900 shadow-2xl z-50 flex flex-col ${className}`}
                    >
                        {/* Header */}
                        <div className="flex items-center justify-between p-4 border-b border-gray-200 dark:border-gray-700">
                            <div className="flex items-center gap-3">
                                <div className="p-2 bg-blue-100 dark:bg-blue-900/30 rounded-lg text-blue-600 dark:text-blue-400">
                                    {getIcon(artifact.type)}
                                </div>
                                <div>
                                    <h3 className="font-semibold text-gray-900 dark:text-gray-100">
                                        {artifact.title}
                                    </h3>
                                    <p className="text-xs text-gray-500 dark:text-gray-400">
                                        {artifact.type.charAt(0).toUpperCase() + artifact.type.slice(1)}
                                        {artifact.timestamp && ` • ${new Date(artifact.timestamp).toLocaleTimeString()}`}
                                    </p>
                                </div>
                            </div>

                            <button
                                onClick={onClose}
                                className="p-2 hover:bg-gray-100 dark:hover:bg-gray-800 rounded-lg transition-colors"
                            >
                                <X className="w-5 h-5 text-gray-600 dark:text-gray-400" />
                            </button>
                        </div>

                        {/* Actions */}
                        <div className="flex gap-2 p-4 border-b border-gray-200 dark:border-gray-700">
                            <button
                                onClick={handleCopy}
                                className="flex items-center gap-2 px-3 py-2 bg-gray-100 dark:bg-gray-800 
                         hover:bg-gray-200 dark:hover:bg-gray-700 rounded-lg text-sm 
                         transition-colors"
                            >
                                {copied ? (
                                    <>
                                        <Check className="w-4 h-4 text-green-600" />
                                        <span className="text-green-600">Copied!</span>
                                    </>
                                ) : (
                                    <>
                                        <Copy className="w-4 h-4" />
                                        <span>Copy</span>
                                    </>
                                )}
                            </button>

                            <button
                                onClick={handleDownload}
                                className="flex items-center gap-2 px-3 py-2 bg-gray-100 dark:bg-gray-800 
                         hover:bg-gray-200 dark:hover:bg-gray-700 rounded-lg text-sm 
                         transition-colors"
                            >
                                <Download className="w-4 h-4" />
                                <span>Download</span>
                            </button>
                        </div>

                        {/* Content */}
                        <div className="flex-1 overflow-auto p-4">
                            {artifact.type === 'image' ? (
                                <img
                                    src={artifact.content as string}
                                    alt={artifact.title}
                                    className="w-full h-auto rounded-lg"
                                />
                            ) : artifact.type === 'code' ? (
                                <pre className="bg-gray-900 text-gray-100 p-4 rounded-lg overflow-x-auto text-sm">
                                    <code className={`language-${artifact.language || 'text'}`}>
                                        {artifact.content as string}
                                    </code>
                                </pre>
                            ) : artifact.type === 'data' ? (
                                <pre className="bg-gray-50 dark:bg-gray-800 p-4 rounded-lg overflow-x-auto text-sm">
                                    {JSON.stringify(artifact.content, null, 2)}
                                </pre>
                            ) : (
                                <div className="prose dark:prose-invert max-w-none">
                                    <p className="whitespace-pre-wrap">{artifact.content as string}</p>
                                </div>
                            )}
                        </div>

                        {/* Metadata (if available) */}
                        {artifact.metadata && Object.keys(artifact.metadata).length > 0 && (
                            <div className="border-t border-gray-200 dark:border-gray-700 p-4">
                                <h4 className="text-sm font-semibold text-gray-700 dark:text-gray-300 mb-2">
                                    Metadata
                                </h4>
                                <dl className="grid grid-cols-2 gap-2 text-xs">
                                    {Object.entries(artifact.metadata).map(([key, value]) => (
                                        <React.Fragment key={key}>
                                            <dt className="text-gray-500 dark:text-gray-400 font-medium">
                                                {key}:
                                            </dt>
                                            <dd className="text-gray-700 dark:text-gray-300">
                                                {typeof value === 'object' ? JSON.stringify(value) : String(value)}
                                            </dd>
                                        </React.Fragment>
                                    ))}
                                </dl>
                            </div>
                        )}
                    </motion.div>
                </>
            )}
        </AnimatePresence>
    );
};
