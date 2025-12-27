# Phase 2 Migration Guide

Guide for integrating new components into existing pages.

---

## 🎯 Overview

This guide helps you replace inline code with reusable components from Phase 2.

---

## 🔄 Replacing Inline Toasts

### Before (Inline Toast)
```tsx
const [showToast, setShowToast] = useState(false);
const [toastMessage, setToastMessage] = useState('');

// Show toast
setToastMessage('Success!');
setShowToast(true);
setTimeout(() => setShowToast(false), 3000);

// Render
{showToast && (
  <div className="fixed top-4 right-4 bg-green-500 text-white p-4 rounded">
    {toastMessage}
  </div>
)}
```

### After (Toast Context)
```tsx
import { useToast } from '../contexts/ToastContext';

const { showSuccess, showError, showInfo } = useToast();

// Show toast
showSuccess('Success!');
showError('Error occurred');
showInfo('Processing...');

// No render needed - handled by ToastProvider
```

**Benefits**: Less code, consistent styling, auto-dismiss, stacking support

---

## 🪟 Replacing Inline Modals

### Before (Inline Modal)
```tsx
const [isOpen, setIsOpen] = useState(false);

{isOpen && (
  <div className="fixed inset-0 bg-black/50 flex items-center justify-center">
    <div className="bg-white p-6 rounded-lg">
      <h2>Modal Title</h2>
      <p>Content</p>
      <button onClick={() => setIsOpen(false)}>Close</button>
    </div>
  </div>
)}
```

### After (Modal Component)
```tsx
import { Modal } from '../components/shared';

const [isOpen, setIsOpen] = useState(false);

<Modal
  isOpen={isOpen}
  onClose={() => setIsOpen(false)}
  title="Modal Title"
  size="md"
>
  <p>Content</p>
</Modal>
```

**Benefits**: Backdrop blur, escape key, scroll lock, animations, accessibility

---

## 💀 Adding Skeleton Loaders

### Before (Loading Spinner)
```tsx
{isLoading ? (
  <div className="flex justify-center">
    <Spinner />
  </div>
) : (
  <div className="grid grid-cols-3 gap-4">
    {items.map(item => <Card {...item} />)}
  </div>
)}
```

### After (Skeleton Loader)
```tsx
import { CardSkeleton } from '../components/shared';

{isLoading ? (
  <div className="grid grid-cols-3 gap-4">
    {[1, 2, 3].map(i => <CardSkeleton key={i} />)}
  </div>
) : (
  <div className="grid grid-cols-3 gap-4">
    {items.map(item => <Card {...item} />)}
  </div>
)}
```

**Benefits**: Matches final layout, better perceived performance, no layout shift

---

## 📭 Adding Empty States

### Before (Inline Empty State)
```tsx
{items.length === 0 && (
  <div className="text-center text-gray-500">
    <p>No items found</p>
  </div>
)}
```

### After (EmptyState Component)
```tsx
import { NoDataEmptyState } from '../components/shared';

{items.length === 0 && (
  <NoDataEmptyState
    onAction={() => navigate('/create')}
  />
)}
```

**Benefits**: Consistent styling, icons, actions, better UX

---

## 🛡️ Adding Error Boundaries

### Before (No Error Handling)
```tsx
function MyPage() {
  return <ComplexComponent />;
}
```

### After (With ErrorBoundary)
```tsx
import { ErrorBoundary } from '../components/shared';

function MyPage() {
  return (
    <ErrorBoundary onError={(error) => console.error(error)}>
      <ComplexComponent />
    </ErrorBoundary>
  );
}

// Or with HOC
const SafePage = withErrorBoundary(MyPage);
```

**Benefits**: Graceful error handling, recovery options, better UX

---

## 🍞 Adding Breadcrumbs

### Before (No Breadcrumbs)
```tsx
function ProjectPage() {
  return (
    <div>
      <h1>Project Details</h1>
      {/* content */}
    </div>
  );
}
```

### After (With Breadcrumbs)
```tsx
import { Breadcrumb } from '../components/shared';

function ProjectPage() {
  return (
    <div>
      <Breadcrumb
        items={[
          { label: 'Dashboard', href: '/dashboard' },
          { label: 'Projects', href: '/projects' },
          { label: 'Project Details' }
        ]}
      />
      <h1>Project Details</h1>
      {/* content */}
    </div>
  );
}
```

**Benefits**: Better navigation, context awareness, consistent styling

---

## 🎨 Studio Page Integration

### Replace Workflow Selection
```tsx
// Before: Inline workflow cards
<div className="grid grid-cols-3 gap-4">
  {workflows.map(w => (
    <div key={w.id} onClick={() => setWorkflow(w)}>
      {w.name}
    </div>
  ))}
</div>

// After: WorkflowSelector component
import { WorkflowSelector } from '../components/studio';

<WorkflowSelector
  workflows={workflows}
  selectedWorkflow={selectedWorkflow}
  onSelectWorkflow={setSelectedWorkflow}
/>
```

### Replace Image Upload
```tsx
// Before: Inline file input
<input type="file" onChange={handleUpload} />

// After: ImageUploadZone component
import { ImageUploadZone } from '../components/studio';

<ImageUploadZone
  uploadedImage={image}
  onImageUpload={handleUpload}
  onImageRemove={handleRemove}
/>
```

---

## 📖 Guide Page Integration

### Replace Project Type Selection
```tsx
// Before: Inline buttons
<div className="grid grid-cols-2 gap-3">
  {types.map(t => (
    <button onClick={() => setType(t)}>{t}</button>
  ))}
</div>

// After: ProjectTypeSelector component
import { ProjectTypeSelector } from '../components/guide';

<ProjectTypeSelector
  projectTypes={PROJECT_TYPES}
  selectedType={selectedType}
  onSelectType={setSelectedType}
/>
```

### Replace Guide Results
```tsx
// Before: Inline results display
{guide && (
  <div>
    <h2>Overview</h2>
    <p>{guide.overview}</p>
    {/* more sections */}
  </div>
)}

// After: GuideResultsViewer component
import { GuideResultsViewer } from '../components/guide';

<GuideResultsViewer
  dimensions={dimensions}
  analysis={analysis}
  guideContent={guide}
  isGenerating={isGenerating}
/>
```

---

## ✅ Migration Checklist

For each page you migrate:

- [ ] Replace inline toasts with `useToast()` hook
- [ ] Replace inline modals with `Modal` component
- [ ] Replace loading spinners with skeleton loaders
- [ ] Add empty states for no-data scenarios
- [ ] Wrap complex components in `ErrorBoundary`
- [ ] Add breadcrumbs for navigation context
- [ ] Test all functionality still works
- [ ] Verify no console errors
- [ ] Check responsive layout
- [ ] Test accessibility (keyboard navigation)

---

## 🚀 Quick Wins

### 1. Add Toast Notifications (5 minutes)
Replace all `alert()` calls with `showSuccess()` or `showError()`

### 2. Add Skeleton Loaders (10 minutes)
Replace all loading spinners with matching skeleton components

### 3. Add Empty States (10 minutes)
Replace all "No data" text with `EmptyState` components

### 4. Add Error Boundaries (5 minutes)
Wrap main page components in `ErrorBoundary`

---

## 📚 Resources

- **Component Library**: See `COMPONENT_LIBRARY.md`
- **Usage Examples**: See `USAGE_EXAMPLES.md`
- **Skeleton Guide**: See `SKELETON_USAGE.md`
- **Testing Checklist**: See `PHASE2_TESTING_CHECKLIST.md`


