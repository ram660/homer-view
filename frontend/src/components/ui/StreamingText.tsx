/**
 * StreamingText Component
 * Typewriter effect for streaming AI responses
 * Pattern: ChatGPT/Claude streaming text with cursor
 */

import React, { useState, useEffect } from 'react';
import { motion } from 'framer-motion';

export interface StreamingTextProps {
    text: string;
    speed?: number;
    isComplete?: boolean;
    className?: string;
    onComplete?: () => void;
}

export const StreamingText: React.FC<StreamingTextProps> = ({
    text,
    speed = 20, // characters per second
    isComplete = false,
    className = '',
    onComplete,
}) => {
    const [displayedText, setDisplayedText] = useState('');
    const [currentIndex, setCurrentIndex] = useState(0);

    useEffect(() => {
        if (isComplete) {
            setDisplayedText(text);
            setCurrentIndex(text.length);
            onComplete?.();
            return;
        }

        if (currentIndex < text.length) {
            const timeout = setTimeout(() => {
                setDisplayedText(text.slice(0, currentIndex + 1));
                setCurrentIndex(currentIndex + 1);
            }, 1000 / speed);

            return () => clearTimeout(timeout);
        } else if (currentIndex === text.length && text.length > 0) {
            onComplete?.();
        }
    }, [text, currentIndex, isComplete, speed, onComplete]);

    return (
        <span className={className}>
            {displayedText}
            {!isComplete && currentIndex < text.length && (
                <motion.span
                    className="inline-block w-0.5 h-4 bg-blue-500 ml-0.5"
                    animate={{ opacity: [1, 0] }}
                    transition={{ duration: 0.8, repeat: Infinity }}
                />
            )}
        </span>
    );
};

export interface StreamingMarkdownProps {
    markdown: string;
    speed?: number;
    isComplete?: boolean;
    className?: string;
}

export const StreamingMarkdown: React.FC<StreamingMarkdownProps> = ({
    markdown,
    speed = 20,
    isComplete = false,
    className = '',
}) => {
    // Simple markdown-like rendering for bold, italic, code
    const renderMarkdown = (text: string) => {
        // Split by code blocks
        const parts = text.split(/(`[^`]+`)/g);

        return parts.map((part, i) => {
            // Code
            if (part.startsWith('`') && part.endsWith('`')) {
                return (
                    <code
                        key={i}
                        className="bg-gray-100 dark:bg-gray-800 px-1 py-0.5 rounded text-sm font-mono"
                    >
                        {part.slice(1, -1)}
                    </code>
                );
            }

            // Bold
            if (part.includes('**')) {
                const boldParts = part.split(/(\*\*[^*]+\*\*)/g);
                return boldParts.map((bp, j) => {
                    if (bp.startsWith('**') && bp.endsWith('**')) {
                        return <strong key={`${i}-${j}`}>{bp.slice(2, -2)}</strong>;
                    }
                    return bp;
                });
            }

            return part;
        });
    };

    return (
        <div className={className}>
            <StreamingText text={markdown} speed={speed} isComplete={isComplete} />
        </div>
    );
};
