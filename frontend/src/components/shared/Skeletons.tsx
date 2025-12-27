/**
 * Shared Skeleton Components
 * Reusable loading states for common UI patterns
 */

import React from 'react';

/**
 * Base Skeleton Component
 * Building block for all skeleton loaders
 */
interface SkeletonProps {
  className?: string;
  width?: string | number;
  height?: string | number;
  circle?: boolean;
  count?: number;
}

export const Skeleton: React.FC<SkeletonProps> = ({
  className = '',
  width,
  height,
  circle = false,
  count = 1,
}) => {
  const baseClasses = 'bg-slate-200 animate-pulse';
  const shapeClasses = circle ? 'rounded-full' : 'rounded';

  const style: React.CSSProperties = {
    width: typeof width === 'number' ? `${width}px` : width,
    height: typeof height === 'number' ? `${height}px` : height,
  };

  const element = (
    <div className={`${baseClasses} ${shapeClasses} ${className}`} style={style} />
  );

  if (count === 1) return element;

  return (
    <div className="space-y-2">
      {Array.from({ length: count }).map((_, i) => (
        <div key={i} className={`${baseClasses} ${shapeClasses} ${className}`} style={style} />
      ))}
    </div>
  );
};

/**
 * Button Skeleton
 * Loading state for buttons
 */
export const ButtonSkeleton: React.FC<{ className?: string; fullWidth?: boolean }> = ({
  className = '',
  fullWidth = false,
}) => {
  return (
    <Skeleton
      className={className}
      width={fullWidth ? '100%' : 120}
      height={40}
    />
  );
};

/**
 * Card Skeleton
 * Loading state for card components
 */
export const CardSkeleton: React.FC<{ className?: string }> = ({ className = '' }) => {
  return (
    <div className={`bg-white border border-slate-200 rounded-xl p-6 ${className}`}>
      <Skeleton width="60%" height={24} className="mb-4" />
      <Skeleton width="100%" height={16} count={3} />
    </div>
  );
};

/**
 * Table Skeleton
 * Loading state for tables
 */
export const TableSkeleton: React.FC<{ rows?: number; columns?: number }> = ({
  rows = 5,
  columns = 4,
}) => {
  return (
    <div className="bg-white border border-slate-200 rounded-xl overflow-hidden">
      {/* Header */}
      <div className="border-b border-slate-200 p-4">
        <div className="grid gap-4" style={{ gridTemplateColumns: `repeat(${columns}, 1fr)` }}>
          {Array.from({ length: columns }).map((_, i) => (
            <Skeleton key={i} width="80%" height={16} />
          ))}
        </div>
      </div>

      {/* Rows */}
      {Array.from({ length: rows }).map((_, rowIndex) => (
        <div key={rowIndex} className="border-b border-slate-200 p-4 last:border-b-0">
          <div className="grid gap-4" style={{ gridTemplateColumns: `repeat(${columns}, 1fr)` }}>
            {Array.from({ length: columns }).map((_, colIndex) => (
              <Skeleton key={colIndex} width="90%" height={16} />
            ))}
          </div>
        </div>
      ))}
    </div>
  );
};

/**
 * List Skeleton
 * Loading state for lists
 */
export const ListSkeleton: React.FC<{ items?: number; showAvatar?: boolean }> = ({
  items = 5,
  showAvatar = false,
}) => {
  return (
    <div className="space-y-3">
      {Array.from({ length: items }).map((_, i) => (
        <div key={i} className="flex items-center gap-3 p-3 bg-white border border-slate-200 rounded-lg">
          {showAvatar && <Skeleton width={40} height={40} circle />}
          <div className="flex-1 space-y-2">
            <Skeleton width="60%" height={16} />
            <Skeleton width="40%" height={12} />
          </div>
        </div>
      ))}
    </div>
  );
};

/**
 * Form Skeleton
 * Loading state for forms
 */
export const FormSkeleton: React.FC<{ fields?: number }> = ({ fields = 4 }) => {
  return (
    <div className="bg-white border border-slate-200 rounded-xl p-6 space-y-4">
      {Array.from({ length: fields }).map((_, i) => (
        <div key={i}>
          <Skeleton width="30%" height={16} className="mb-2" />
          <Skeleton width="100%" height={40} />
        </div>
      ))}
      <div className="flex gap-3 pt-4">
        <ButtonSkeleton />
        <ButtonSkeleton />
      </div>
    </div>
  );
};

/**
 * Image Grid Skeleton
 * Loading state for image galleries
 */
export const ImageGridSkeleton: React.FC<{ count?: number; columns?: number }> = ({
  count = 6,
  columns = 3,
}) => {
  return (
    <div
      className="grid gap-4"
      style={{ gridTemplateColumns: `repeat(${columns}, 1fr)` }}
    >
      {Array.from({ length: count }).map((_, i) => (
        <div key={i} className="aspect-square bg-slate-200 rounded-lg animate-pulse" />
      ))}
    </div>
  );
};

/**
 * Page Header Skeleton
 * Loading state for page headers
 */
export const PageHeaderSkeleton: React.FC = () => {
  return (
    <div className="space-y-3">
      <Skeleton width="40%" height={32} />
      <Skeleton width="60%" height={16} />
    </div>
  );
};

