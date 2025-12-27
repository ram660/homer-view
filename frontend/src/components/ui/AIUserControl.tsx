/**
 * AI User Control Components
 * Give users control over AI-generated content
 */

import React, { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { ThumbsUp, ThumbsDown, RefreshCw, Edit2, Copy, Check, X, Save } from 'lucide-react';
import { Button } from './Button';

// ============================================================================
// AI Feedback Buttons
// ============================================================================

export type FeedbackType = 'positive' | 'negative' | null;

export interface AIFeedbackProps {
  onFeedback: (type: FeedbackType, comment?: string) => void;
  initialFeedback?: FeedbackType;
  showComment?: boolean;
  disabled?: boolean;
  className?: string;
}

export const AIFeedback: React.FC<AIFeedbackProps> = ({
  onFeedback,
  initialFeedback = null,
  showComment = true,
  disabled = false,
  className = '',
}) => {
  const [feedback, setFeedback] = useState<FeedbackType>(initialFeedback);
  const [showCommentBox, setShowCommentBox] = useState(false);
  const [comment, setComment] = useState('');

  const handleFeedback = (type: FeedbackType) => {
    if (disabled) return;

    const newFeedback = feedback === type ? null : type;
    setFeedback(newFeedback);

    if (newFeedback === 'negative' && showComment) {
      setShowCommentBox(true);
    } else {
      setShowCommentBox(false);
      onFeedback(newFeedback);
    }
  };

  const handleSubmitComment = () => {
    onFeedback(feedback, comment);
    setShowCommentBox(false);
    setComment('');
  };

  return (
    <div className={className}>
      <div className="flex items-center gap-2">
        {/* Thumbs Up */}
        <button
          onClick={() => handleFeedback('positive')}
          disabled={disabled}
          className={`p-2 rounded-lg transition-all ${feedback === 'positive'
              ? 'bg-green-100 text-green-600 dark:bg-green-900/30 dark:text-green-400'
              : 'text-gray-400 hover:text-green-600 hover:bg-green-50 dark:hover:bg-green-900/20'
            } ${disabled ? 'opacity-50 cursor-not-allowed' : 'cursor-pointer'}`}
          aria-label="Good response"
        >
          <ThumbsUp className="w-4 h-4" />
        </button>

        {/* Thumbs Down */}
        <button
          onClick={() => handleFeedback('negative')}
          disabled={disabled}
          className={`p-2 rounded-lg transition-all ${feedback === 'negative'
              ? 'bg-red-100 text-red-600 dark:bg-red-900/30 dark:text-red-400'
              : 'text-gray-400 hover:text-red-600 hover:bg-red-50 dark:hover:bg-red-900/20'
            } ${disabled ? 'opacity-50 cursor-not-allowed' : 'cursor-pointer'}`}
          aria-label="Bad response"
        >
          <ThumbsDown className="w-4 h-4" />
        </button>
      </div>

      {/* Comment Box */}
      <AnimatePresence>
        {showCommentBox && (
          <motion.div
            initial={{ opacity: 0, height: 0 }}
            animate={{ opacity: 1, height: 'auto' }}
            exit={{ opacity: 0, height: 0 }}
            className="mt-3"
          >
            <textarea
              value={comment}
              onChange={(e) => setComment(e.target.value)}
              placeholder="What went wrong? (optional)"
              className="w-full px-3 py-2 text-sm border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-800 text-gray-900 dark:text-white placeholder-gray-400 focus:outline-none focus:ring-2 focus:ring-blue-500"
              rows={3}
            />
            <div className="flex gap-2 mt-2">
              <Button onClick={handleSubmitComment} size="sm" variant="primary">
                Submit
              </Button>
              <Button
                onClick={() => {
                  setShowCommentBox(false);
                  setFeedback(null);
                }}
                size="sm"
                variant="secondary"
              >
                Cancel
              </Button>
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
};

// ============================================================================
// AI Regenerate Button
// ============================================================================

export interface AIRegenerateProps {
  onRegenerate: () => void;
  isRegenerating?: boolean;
  disabled?: boolean;
  label?: string;
  showIcon?: boolean;
  variant?: 'primary' | 'secondary' | 'ghost';
  size?: 'sm' | 'md' | 'lg';
  className?: string;
}

export const AIRegenerate: React.FC<AIRegenerateProps> = ({
  onRegenerate,
  isRegenerating = false,
  disabled = false,
  label = 'Regenerate',
  showIcon = true,
  variant = 'secondary',
  size = 'sm',
  className = '',
}) => {
  return (
    <Button
      onClick={onRegenerate}
      disabled={disabled || isRegenerating}
      variant={variant}
      size={size}
      className={`flex items-center gap-2 ${className}`}
    >
      {showIcon && (
        <motion.div
          animate={isRegenerating ? { rotate: 360 } : {}}
          transition={{ duration: 1, repeat: isRegenerating ? Infinity : 0, ease: 'linear' }}
        >
          <RefreshCw className="w-4 h-4" />
        </motion.div>
      )}
      {label}
    </Button>
  );
};

// ============================================================================
// AI Copy Button
// ============================================================================

export interface AICopyButtonProps {
  content: string;
  onCopy?: () => void;
  label?: string;
  copiedLabel?: string;
  showIcon?: boolean;
  variant?: 'primary' | 'secondary' | 'ghost';
  size?: 'sm' | 'md' | 'lg';
  className?: string;
}

export const AICopyButton: React.FC<AICopyButtonProps> = ({
  content,
  onCopy,
  label = 'Copy',
  copiedLabel = 'Copied!',
  showIcon = true,
  variant = 'ghost',
  size = 'sm',
  className = '',
}) => {
  const [isCopied, setIsCopied] = useState(false);

  const handleCopy = async () => {
    try {
      await navigator.clipboard.writeText(content);
      setIsCopied(true);
      onCopy?.();

      setTimeout(() => {
        setIsCopied(false);
      }, 2000);
    } catch (err) {
      console.error('Failed to copy:', err);
    }
  };

  return (
    <Button
      onClick={handleCopy}
      variant={variant}
      size={size}
      className={`flex items-center gap-2 ${className}`}
    >
      {showIcon && (
        <AnimatePresence mode="wait">
          {isCopied ? (
            <motion.div
              key="check"
              initial={{ scale: 0 }}
              animate={{ scale: 1 }}
              exit={{ scale: 0 }}
            >
              <Check className="w-4 h-4 text-green-600" />
            </motion.div>
          ) : (
            <motion.div
              key="copy"
              initial={{ scale: 0 }}
              animate={{ scale: 1 }}
              exit={{ scale: 0 }}
            >
              <Copy className="w-4 h-4" />
            </motion.div>
          )}
        </AnimatePresence>
      )}
      {isCopied ? copiedLabel : label}
    </Button>
  );
};

// ============================================================================
// AI Edit Mode
// ============================================================================

export interface AIEditModeProps {
  initialContent: string;
  onSave: (content: string) => void;
  onCancel?: () => void;
  placeholder?: string;
  rows?: number;
  className?: string;
}

export const AIEditMode: React.FC<AIEditModeProps> = ({
  initialContent,
  onSave,
  onCancel,
  placeholder = 'Edit content...',
  rows = 5,
  className = '',
}) => {
  const [content, setContent] = useState(initialContent);
  const [isSaving, setIsSaving] = useState(false);

  const handleSave = async () => {
    setIsSaving(true);
    await onSave(content);
    setIsSaving(false);
  };

  const handleCancel = () => {
    setContent(initialContent);
    onCancel?.();
  };

  return (
    <div className={className}>
      <textarea
        value={content}
        onChange={(e) => setContent(e.target.value)}
        placeholder={placeholder}
        rows={rows}
        className="w-full px-3 py-2 text-sm border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-800 text-gray-900 dark:text-white placeholder-gray-400 focus:outline-none focus:ring-2 focus:ring-blue-500"
      />

      <div className="flex gap-2 mt-3">
        <Button
          onClick={handleSave}
          disabled={isSaving || content === initialContent}
          variant="primary"
          size="sm"
          className="flex items-center gap-2"
        >
          <Save className="w-4 h-4" />
          {isSaving ? 'Saving...' : 'Save Changes'}
        </Button>

        <Button onClick={handleCancel} variant="secondary" size="sm" className="flex items-center gap-2">
          <X className="w-4 h-4" />
          Cancel
        </Button>
      </div>
    </div>
  );
};

// ============================================================================
// AI Action Menu
// ============================================================================

export interface AIAction {
  id: string;
  label: string;
  icon?: React.ReactNode;
  onClick: () => void;
  disabled?: boolean;
  variant?: 'default' | 'danger';
}

export interface AIActionMenuProps {
  actions: AIAction[];
  className?: string;
}

export const AIActionMenu: React.FC<AIActionMenuProps> = ({ actions, className = '' }) => {
  return (
    <div className={`flex flex-wrap gap-2 ${className}`}>
      {actions.map((action) => (
        <button
          key={action.id}
          onClick={action.onClick}
          disabled={action.disabled}
          className={`flex items-center gap-2 px-3 py-1.5 text-sm rounded-lg transition-all ${action.variant === 'danger'
              ? 'text-red-600 hover:bg-red-50 dark:text-red-400 dark:hover:bg-red-900/20'
              : 'text-gray-700 hover:bg-gray-100 dark:text-gray-300 dark:hover:bg-gray-800'
            } ${action.disabled ? 'opacity-50 cursor-not-allowed' : 'cursor-pointer'}`}
        >
          {action.icon}
          {action.label}
        </button>
      ))}
    </div>
  );
};

