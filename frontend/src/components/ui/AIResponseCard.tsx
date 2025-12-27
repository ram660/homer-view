/**
 * AI Response Card
 * Comprehensive component combining all AI user control features
 */

import React, { useState } from 'react';
import { motion } from 'framer-motion';
import { Edit2, MoreHorizontal } from 'lucide-react';
import { AIBadge } from './AIIndicators';
import { AIConfidence } from './AIIndicators';
import { AIFeedback, AIRegenerate, AICopyButton, AIEditMode, AIActionMenu, type AIAction, type FeedbackType } from './AIUserControl';

// ============================================================================
// AI Response Card
// ============================================================================

export interface AIResponseCardProps {
  content: string;
  confidence?: number;
  onFeedback?: (type: FeedbackType, comment?: string) => void;
  onRegenerate?: () => void;
  onEdit?: (newContent: string) => void;
  onCopy?: () => void;
  customActions?: AIAction[];
  showBadge?: boolean;
  showConfidence?: boolean;
  showFeedback?: boolean;
  showRegenerate?: boolean;
  showCopy?: boolean;
  showEdit?: boolean;
  isRegenerating?: boolean;
  className?: string;
}

export const AIResponseCard: React.FC<AIResponseCardProps> = ({
  content,
  confidence,
  onFeedback,
  onRegenerate,
  onEdit,
  onCopy,
  customActions = [],
  showBadge = true,
  showConfidence = true,
  showFeedback = true,
  showRegenerate = true,
  showCopy = true,
  showEdit = true,
  isRegenerating = false,
  className = '',
}) => {
  const [isEditing, setIsEditing] = useState(false);
  const [showActions, setShowActions] = useState(false);

  const handleEdit = async (newContent: string) => {
    await onEdit?.(newContent);
    setIsEditing(false);
  };

  const defaultActions: AIAction[] = [
    ...(showEdit && onEdit
      ? [
          {
            id: 'edit',
            label: 'Edit',
            icon: <Edit2 className="w-4 h-4" />,
            onClick: () => setIsEditing(true),
          },
        ]
      : []),
    ...customActions,
  ];

  return (
    <motion.div
      initial={{ opacity: 0, y: 10 }}
      animate={{ opacity: 1, y: 0 }}
      className={`bg-white dark:bg-gray-800 border border-gray-200 dark:border-gray-700 rounded-lg p-4 ${className}`}
    >
      {/* Header */}
      <div className="flex items-center justify-between mb-3">
        <div className="flex items-center gap-2">
          {showBadge && <AIBadge variant="subtle" />}
          {showConfidence && confidence !== undefined && (
            <AIConfidence confidence={confidence} size="sm" />
          )}
        </div>

        {/* Actions Menu Toggle */}
        {defaultActions.length > 0 && (
          <button
            onClick={() => setShowActions(!showActions)}
            className="p-1.5 text-gray-400 hover:text-gray-600 dark:hover:text-gray-300 rounded-lg hover:bg-gray-100 dark:hover:bg-gray-700 transition-colors"
            aria-label="More actions"
          >
            <MoreHorizontal className="w-4 h-4" />
          </button>
        )}
      </div>

      {/* Actions Menu */}
      {showActions && defaultActions.length > 0 && (
        <motion.div
          initial={{ opacity: 0, height: 0 }}
          animate={{ opacity: 1, height: 'auto' }}
          exit={{ opacity: 0, height: 0 }}
          className="mb-3"
        >
          <AIActionMenu actions={defaultActions} />
        </motion.div>
      )}

      {/* Content or Edit Mode */}
      {isEditing && onEdit ? (
        <AIEditMode
          initialContent={content}
          onSave={handleEdit}
          onCancel={() => setIsEditing(false)}
          className="mb-4"
        />
      ) : (
        <div className="prose dark:prose-invert max-w-none mb-4">
          <p className="text-gray-900 dark:text-white whitespace-pre-wrap">{content}</p>
        </div>
      )}

      {/* Footer Actions */}
      {!isEditing && (
        <div className="flex items-center justify-between pt-3 border-t border-gray-200 dark:border-gray-700">
          {/* Left: Feedback */}
          <div className="flex items-center gap-3">
            {showFeedback && onFeedback && <AIFeedback onFeedback={onFeedback} />}
          </div>

          {/* Right: Action Buttons */}
          <div className="flex items-center gap-2">
            {showCopy && (
              <AICopyButton content={content} onCopy={onCopy} variant="ghost" size="sm" />
            )}

            {showRegenerate && onRegenerate && (
              <AIRegenerate
                onRegenerate={onRegenerate}
                isRegenerating={isRegenerating}
                variant="secondary"
                size="sm"
              />
            )}
          </div>
        </div>
      )}
    </motion.div>
  );
};

