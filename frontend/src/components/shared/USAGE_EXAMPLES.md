# Shared UI Components - Usage Examples

This document provides comprehensive examples for all shared UI components.

---

## 🍞 Toast Notifications

### Basic Usage with Context

```tsx
import { useToast } from '../../contexts/ToastContext';

function MyComponent() {
  const { showSuccess, showError, showInfo, showWarning } = useToast();

  const handleSave = async () => {
    try {
      await saveData();
      showSuccess('Data saved successfully!');
    } catch (error) {
      showError('Failed to save data. Please try again.');
    }
  };

  return (
    <button onClick={handleSave}>Save</button>
  );
}
```

### Custom Toast

```tsx
import { Toast } from '../shared';

function CustomToastExample() {
  const [isVisible, setIsVisible] = useState(false);

  return (
    <>
      <button onClick={() => setIsVisible(true)}>Show Toast</button>
      {isVisible && (
        <Toast
          message="Custom toast message"
          type="success"
          onClose={() => setIsVisible(false)}
          duration={5000}
          position="top-center"
        />
      )}
    </>
  );
}
```

---

## 🪟 Modal

### Basic Modal

```tsx
import { Modal } from '../shared';

function ModalExample() {
  const [isOpen, setIsOpen] = useState(false);

  return (
    <>
      <button onClick={() => setIsOpen(true)}>Open Modal</button>
      <Modal
        isOpen={isOpen}
        onClose={() => setIsOpen(false)}
        title="Confirm Action"
        description="Are you sure you want to proceed?"
        size="md"
      >
        <p>This action cannot be undone.</p>
      </Modal>
    </>
  );
}
```

### Modal with Footer

```tsx
<Modal
  isOpen={isOpen}
  onClose={() => setIsOpen(false)}
  title="Delete Project"
  footer={
    <div className="flex justify-end gap-3">
      <button
        onClick={() => setIsOpen(false)}
        className="px-4 py-2 bg-slate-100 rounded-lg"
      >
        Cancel
      </button>
      <button
        onClick={handleDelete}
        className="px-4 py-2 bg-red-600 text-white rounded-lg"
      >
        Delete
      </button>
    </div>
  }
>
  <p>This will permanently delete your project.</p>
</Modal>
```

---

## 🍞 Breadcrumb

### Basic Breadcrumb

```tsx
import { Breadcrumb } from '../shared';

function PageWithBreadcrumb() {
  const items = [
    { label: 'Projects', href: '/dashboard/projects' },
    { label: 'Kitchen Remodel', href: '/dashboard/projects/123' },
    { label: 'DIY Guide' },
  ];

  return (
    <div>
      <Breadcrumb items={items} />
      <h1>DIY Guide</h1>
    </div>
  );
}
```

### Breadcrumb with Custom Icons

```tsx
import { Folder, FileText } from 'lucide-react';

const items = [
  { label: 'Projects', href: '/projects', icon: <Folder className="w-4 h-4" /> },
  { label: 'Guide', icon: <FileText className="w-4 h-4" /> },
];

<Breadcrumb items={items} showHome={true} />
```

---

## 📭 Empty State

### Basic Empty State

```tsx
import { EmptyState } from '../shared';
import { FileText } from 'lucide-react';

function NoProjects() {
  return (
    <EmptyState
      icon={FileText}
      title="No projects yet"
      description="Create your first project to get started with DIY guides."
      action={{
        label: 'Create Project',
        onClick: () => navigate('/create'),
        variant: 'primary',
      }}
    />
  );
}
```

### Preset Empty States

```tsx
import { NoResultsEmptyState, NoDataEmptyState, ErrorEmptyState } from '../shared';

// No search results
<NoResultsEmptyState onAction={() => clearFilters()} />

// No data
<NoDataEmptyState onAction={() => navigate('/create')} />

// Error state
<ErrorEmptyState onRetry={() => refetch()} onAction={() => navigate('/dashboard')} />
```

---

## 🛡️ Error Boundary

### Wrap Components

```tsx
import { ErrorBoundary } from '../shared';

function App() {
  return (
    <ErrorBoundary
      showDetails={import.meta.env.DEV}
      onError={(error, errorInfo) => {
        // Log to error tracking service
        console.error('Error caught:', error, errorInfo);
      }}
    >
      <MyApp />
    </ErrorBoundary>
  );
}
```

### HOC Pattern

```tsx
import { withErrorBoundary } from '../shared';

const MyComponent = () => {
  // Component that might throw errors
  return <div>Content</div>;
};

export default withErrorBoundary(MyComponent, {
  showDetails: import.meta.env.DEV,
});
```

---

## 🎨 Styling Tips

All components use TailwindCSS and respect your design system:
- Primary color: `primary-600`
- Danger color: `red-600`
- Success color: `green-500`
- Slate grays for neutral UI

---

## ♿ Accessibility

All components follow WCAG 2.1 AA standards:
- ✅ Keyboard navigation
- ✅ ARIA labels
- ✅ Focus management
- ✅ Screen reader support

