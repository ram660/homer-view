/**
 * EmptyState Component
 * Consistent empty states with icon, title, description, and action
 * Pattern: Similar to Linear, Notion empty states
 */

import React from 'react';
import { LucideIcon } from 'lucide-react';

export interface EmptyStateProps {
  icon?: React.ReactNode | LucideIcon;
  emoji?: string;
  title: string;
  description?: string;
  action?: {
    label: string;
    onClick: () => void;
    variant?: 'primary' | 'secondary';
  };
  secondaryAction?: {
    label: string;
    onClick: () => void;
  };
  className?: string;
}

export const EmptyState: React.FC<EmptyStateProps> = ({
  icon,
  emoji,
  title,
  description,
  action,
  secondaryAction,
  className = '',
}) => {
  const Icon = icon as LucideIcon;

  return (
    <div className={`flex flex-col items-center justify-center text-center p-8 ${className}`}>
      {/* Icon or Emoji */}
      {emoji ? (
        <div className="text-6xl mb-4">{emoji}</div>
      ) : icon ? (
        <div className="w-16 h-16 rounded-full bg-slate-100 flex items-center justify-center mb-4">
          {typeof icon === 'function' ? (
            <Icon className="w-8 h-8 text-slate-400" />
          ) : (
            icon
          )}
        </div>
      ) : null}

      {/* Title */}
      <h3 className="text-lg font-semibold text-slate-900 mb-2">{title}</h3>

      {/* Description */}
      {description && (
        <p className="text-sm text-slate-600 max-w-md mb-6">{description}</p>
      )}

      {/* Actions */}
      {(action || secondaryAction) && (
        <div className="flex items-center gap-3">
          {action && (
            <button
              onClick={action.onClick}
              className={`
                px-4 py-2 rounded-lg font-medium text-sm transition-colors
                ${
                  action.variant === 'secondary'
                    ? 'bg-slate-100 text-slate-700 hover:bg-slate-200'
                    : 'bg-primary-600 text-white hover:bg-primary-700'
                }
              `}
            >
              {action.label}
            </button>
          )}
          {secondaryAction && (
            <button
              onClick={secondaryAction.onClick}
              className="px-4 py-2 rounded-lg font-medium text-sm text-slate-600 hover:text-slate-900 hover:bg-slate-100 transition-colors"
            >
              {secondaryAction.label}
            </button>
          )}
        </div>
      )}
    </div>
  );
};

/**
 * Preset EmptyState Components
 */

interface PresetEmptyStateProps {
  onAction?: () => void;
  className?: string;
}

export const NoResultsEmptyState: React.FC<PresetEmptyStateProps> = ({ onAction, className }) => (
  <EmptyState
    emoji="🔍"
    title="No results found"
    description="Try adjusting your search or filters to find what you're looking for."
    action={onAction ? { label: 'Clear filters', onClick: onAction } : undefined}
    className={className}
  />
);

export const NoDataEmptyState: React.FC<PresetEmptyStateProps> = ({ onAction, className }) => (
  <EmptyState
    emoji="📋"
    title="No data yet"
    description="Get started by creating your first item."
    action={onAction ? { label: 'Create new', onClick: onAction, variant: 'primary' } : undefined}
    className={className}
  />
);

export const ErrorEmptyState: React.FC<PresetEmptyStateProps & { onRetry?: () => void }> = ({
  onAction,
  onRetry,
  className,
}) => (
  <EmptyState
    emoji="⚠️"
    title="Something went wrong"
    description="We couldn't load this content. Please try again."
    action={onRetry ? { label: 'Retry', onClick: onRetry, variant: 'primary' } : undefined}
    secondaryAction={onAction ? { label: 'Go back', onClick: onAction } : undefined}
    className={className}
  />
);

export const ComingSoonEmptyState: React.FC<{ className?: string }> = ({ className }) => (
  <EmptyState
    emoji="🚀"
    title="Coming soon"
    description="This feature is currently under development. Stay tuned!"
    className={className}
  />
);

