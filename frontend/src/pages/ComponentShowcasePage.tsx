/**
 * Component Showcase Page
 * Demo page for all shared UI components
 * For development/testing purposes only
 */

import React, { useState } from 'react';
import { AppShell } from '../components/layout/AppShell';
import { useToast } from '../contexts/ToastContext';
import {
  Modal,
  Breadcrumb,
  EmptyState,
  NoResultsEmptyState,
  NoDataEmptyState,
  ErrorEmptyState,
  ComingSoonEmptyState,
  CardSkeleton,
  TableSkeleton,
  ListSkeleton,
  FormSkeleton,
  ImageGridSkeleton,
  PageHeaderSkeleton,
} from '../components/shared';
import {
  WorkflowSelectorSkeleton,
  ImageUploadZoneSkeleton,
  ResultsDisplaySkeleton,
} from '../components/studio';
import {
  ProjectTypeSelectorSkeleton,
  GuideResultsSkeleton,
} from '../components/guide';
import { FileText, Sparkles, Home } from 'lucide-react';

export default function ComponentShowcasePage() {
  const { showSuccess, showError, showInfo, showWarning } = useToast();
  const [isModalOpen, setIsModalOpen] = useState(false);
  const [isConfirmModalOpen, setIsConfirmModalOpen] = useState(false);

  const breadcrumbItems = [
    { label: 'Dashboard', href: '/dashboard' },
    { label: 'Components', href: '/components' },
    { label: 'Showcase' },
  ];

  return (
    <AppShell>
      <div className="max-w-7xl mx-auto px-6 py-8 space-y-12">
        {/* Header */}
        <div>
          <Breadcrumb items={breadcrumbItems} />
          <h1 className="text-3xl font-bold text-slate-900 mt-4">Component Showcase</h1>
          <p className="text-slate-600 mt-2">
            Demo page for all shared UI components (Development only)
          </p>
        </div>

        {/* Toast Notifications */}
        <section className="bg-white border border-slate-200 rounded-xl p-6">
          <h2 className="text-xl font-semibold text-slate-900 mb-4">🍞 Toast Notifications</h2>
          <div className="flex flex-wrap gap-3">
            <button
              onClick={() => showSuccess('Operation completed successfully!')}
              className="px-4 py-2 bg-green-500 text-white rounded-lg hover:bg-green-600"
            >
              Success Toast
            </button>
            <button
              onClick={() => showError('An error occurred. Please try again.')}
              className="px-4 py-2 bg-red-500 text-white rounded-lg hover:bg-red-600"
            >
              Error Toast
            </button>
            <button
              onClick={() => showInfo('Here is some helpful information.')}
              className="px-4 py-2 bg-blue-500 text-white rounded-lg hover:bg-blue-600"
            >
              Info Toast
            </button>
            <button
              onClick={() => showWarning('Warning: This action requires attention.')}
              className="px-4 py-2 bg-amber-500 text-white rounded-lg hover:bg-amber-600"
            >
              Warning Toast
            </button>
          </div>
        </section>

        {/* Modals */}
        <section className="bg-white border border-slate-200 rounded-xl p-6">
          <h2 className="text-xl font-semibold text-slate-900 mb-4">🪟 Modals</h2>
          <div className="flex gap-3">
            <button
              onClick={() => setIsModalOpen(true)}
              className="px-4 py-2 bg-primary-600 text-white rounded-lg hover:bg-primary-700"
            >
              Open Basic Modal
            </button>
            <button
              onClick={() => setIsConfirmModalOpen(true)}
              className="px-4 py-2 bg-slate-600 text-white rounded-lg hover:bg-slate-700"
            >
              Open Confirm Modal
            </button>
          </div>

          <Modal
            isOpen={isModalOpen}
            onClose={() => setIsModalOpen(false)}
            title="Example Modal"
            description="This is a reusable modal component"
            size="md"
          >
            <p className="text-slate-700">
              This modal can contain any content. It supports different sizes, custom footers,
              and various configuration options.
            </p>
          </Modal>

          <Modal
            isOpen={isConfirmModalOpen}
            onClose={() => setIsConfirmModalOpen(false)}
            title="Confirm Action"
            description="Are you sure you want to proceed?"
            size="sm"
            footer={
              <div className="flex justify-end gap-3">
                <button
                  onClick={() => setIsConfirmModalOpen(false)}
                  className="px-4 py-2 bg-slate-100 text-slate-700 rounded-lg hover:bg-slate-200"
                >
                  Cancel
                </button>
                <button
                  onClick={() => {
                    showSuccess('Action confirmed!');
                    setIsConfirmModalOpen(false);
                  }}
                  className="px-4 py-2 bg-primary-600 text-white rounded-lg hover:bg-primary-700"
                >
                  Confirm
                </button>
              </div>
            }
          >
            <p className="text-slate-700">This action cannot be undone.</p>
          </Modal>
        </section>

        {/* Empty States */}
        <section className="bg-white border border-slate-200 rounded-xl p-6">
          <h2 className="text-xl font-semibold text-slate-900 mb-4">📭 Empty States</h2>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            <div className="border border-slate-200 rounded-lg p-4">
              <EmptyState
                icon={FileText}
                title="Custom Empty State"
                description="This is a custom empty state with an icon and action button."
                action={{
                  label: 'Take Action',
                  onClick: () => showInfo('Action clicked!'),
                  variant: 'primary',
                }}
              />
            </div>
            <div className="border border-slate-200 rounded-lg p-4">
              <NoResultsEmptyState onAction={() => showInfo('Filters cleared!')} />
            </div>
            <div className="border border-slate-200 rounded-lg p-4">
              <NoDataEmptyState onAction={() => showInfo('Create new clicked!')} />
            </div>
            <div className="border border-slate-200 rounded-lg p-4">
              <ErrorEmptyState
                onRetry={() => showInfo('Retrying...')}
                onAction={() => showInfo('Going back...')}
              />
            </div>
          </div>
        </section>

        {/* Skeleton Loaders */}
        <section className="bg-white border border-slate-200 rounded-xl p-6">
          <h2 className="text-xl font-semibold text-slate-900 mb-4">💀 Skeleton Loaders</h2>

          {/* Shared Skeletons */}
          <div className="mb-6">
            <h3 className="text-lg font-semibold text-slate-900 mb-3">Shared Components</h3>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              <div>
                <p className="text-sm text-slate-600 mb-2">Page Header</p>
                <PageHeaderSkeleton />
              </div>
              <div>
                <p className="text-sm text-slate-600 mb-2">Card</p>
                <CardSkeleton />
              </div>
              <div>
                <p className="text-sm text-slate-600 mb-2">List</p>
                <ListSkeleton items={3} showAvatar />
              </div>
              <div>
                <p className="text-sm text-slate-600 mb-2">Form</p>
                <FormSkeleton fields={3} />
              </div>
            </div>
          </div>

          {/* Studio Skeletons */}
          <div className="mb-6">
            <h3 className="text-lg font-semibold text-slate-900 mb-3">Studio Components</h3>
            <div className="space-y-4">
              <div>
                <p className="text-sm text-slate-600 mb-2">Image Upload Zone</p>
                <ImageUploadZoneSkeleton />
              </div>
              <div>
                <p className="text-sm text-slate-600 mb-2">Results Display</p>
                <ResultsDisplaySkeleton />
              </div>
            </div>
          </div>

          {/* Guide Skeletons */}
          <div>
            <h3 className="text-lg font-semibold text-slate-900 mb-3">Guide Components</h3>
            <div className="space-y-4">
              <div>
                <p className="text-sm text-slate-600 mb-2">Project Type Selector</p>
                <ProjectTypeSelectorSkeleton />
              </div>
            </div>
          </div>
        </section>
      </div>
    </AppShell>
  );
}

