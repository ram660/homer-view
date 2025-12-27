/**
 * Shared Components - Barrel Export
 * Central export for all reusable shared components
 */

// Toast Notifications
export { Toast, ToastContainer } from './Toast';
export type { ToastProps, ToastType } from './Toast';

// Modal
export { Modal } from './Modal';
export type { ModalProps } from './Modal';

// Breadcrumb
export { Breadcrumb, BreadcrumbSkeleton } from './Breadcrumb';
export type { BreadcrumbProps, BreadcrumbItem } from './Breadcrumb';

// Empty States
export {
  EmptyState,
  NoResultsEmptyState,
  NoDataEmptyState,
  ErrorEmptyState,
  ComingSoonEmptyState,
} from './EmptyState';
export type { EmptyStateProps } from './EmptyState';

// Error Boundary
export { ErrorBoundary, withErrorBoundary } from './ErrorBoundary';

// Skeleton Loaders
export {
  Skeleton,
  ButtonSkeleton,
  CardSkeleton,
  TableSkeleton,
  ListSkeleton,
  FormSkeleton,
  ImageGridSkeleton,
  PageHeaderSkeleton,
} from './Skeletons';

// Existing Components
export { Button } from './Button';
export { FloatingChatButton } from './FloatingChatButton';
export { ImageUpload } from './ImageUpload';
export { LoadingState } from './LoadingState';

