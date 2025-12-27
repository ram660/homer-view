# Skeleton Loaders - Usage Guide

Comprehensive guide for using skeleton loading states across the application.

---

## 📚 Overview

Skeleton loaders provide visual feedback during async operations, improving perceived performance and user experience. They match the final layout of the content they're replacing.

---

## 🎯 When to Use Skeleton Loaders

✅ **Use skeletons when:**
- Loading data from an API
- Waiting for images to load
- Rendering complex components
- Initial page load
- Infinite scroll pagination

❌ **Don't use skeletons when:**
- Operation takes < 300ms (use nothing or spinner)
- User-initiated actions (use button loading state)
- Background operations (use toast notification)

---

## 🧩 Shared Skeleton Components

### Base Skeleton

```tsx
import { Skeleton } from '../components/shared';

<Skeleton width={200} height={20} />
<Skeleton width="100%" height={40} circle />
<Skeleton count={3} /> // Multiple skeletons
```

### Page Header Skeleton

```tsx
import { PageHeaderSkeleton } from '../components/shared';

function MyPage() {
  if (isLoading) return <PageHeaderSkeleton />;
  return <h1>{title}</h1>;
}
```

### Card Skeleton

```tsx
import { CardSkeleton } from '../components/shared';

function CardList({ isLoading, cards }) {
  if (isLoading) {
    return (
      <div className="grid grid-cols-3 gap-4">
        {[1, 2, 3].map(i => <CardSkeleton key={i} />)}
      </div>
    );
  }
  return cards.map(card => <Card {...card} />);
}
```

### Table Skeleton

```tsx
import { TableSkeleton } from '../components/shared';

<TableSkeleton rows={10} columns={5} />
```

### List Skeleton

```tsx
import { ListSkeleton } from '../components/shared';

<ListSkeleton items={5} showAvatar />
```

### Form Skeleton

```tsx
import { FormSkeleton } from '../components/shared';

<FormSkeleton fields={4} />
```

### Image Grid Skeleton

```tsx
import { ImageGridSkeleton } from '../components/shared';

<ImageGridSkeleton count={9} columns={3} />
```

---

## 🎨 Studio Skeleton Components

### Workflow Selector Skeleton

```tsx
import { WorkflowSelectorSkeleton } from '../components/studio';

function StudioPage() {
  if (isLoadingWorkflows) return <WorkflowSelectorSkeleton />;
  return <WorkflowSelector workflows={workflows} />;
}
```

### Image Upload Zone Skeleton

```tsx
import { ImageUploadZoneSkeleton } from '../components/studio';

<ImageUploadZoneSkeleton />
```

### Results Display Skeleton

```tsx
import { ResultsDisplaySkeleton } from '../components/studio';

function Results({ isProcessing, result }) {
  if (isProcessing) return <ResultsDisplaySkeleton />;
  return <ResultsDisplay result={result} />;
}
```

### Full Studio Page Skeleton

```tsx
import { StudioPageSkeleton } from '../components/studio';

function StudioHomePage() {
  if (isInitializing) return <StudioPageSkeleton />;
  return <div>...</div>;
}
```

---

## 📖 Guide Skeleton Components

### Project Type Selector Skeleton

```tsx
import { ProjectTypeSelectorSkeleton } from '../components/guide';

<ProjectTypeSelectorSkeleton />
```

### Dimensions Display Skeleton

```tsx
import { DimensionsDisplaySkeleton } from '../components/guide';

function DimensionsSection({ isAnalyzing, dimensions }) {
  if (isAnalyzing) return <DimensionsDisplaySkeleton />;
  return <DimensionsDisplay dimensions={dimensions} />;
}
```

### Section Progress Skeleton

```tsx
import { SectionProgressSkeleton } from '../components/guide';

<SectionProgressSkeleton />
```

### Thinking Process Skeleton

```tsx
import { ThinkingProcessSkeleton } from '../components/guide';

<ThinkingProcessSkeleton />
```

### Guide Content Skeleton

```tsx
import { GuideContentSkeleton } from '../components/guide';

function GuideDisplay({ isGenerating, guide }) {
  if (isGenerating) return <GuideContentSkeleton />;
  return <GuideContent guide={guide} />;
}
```

### Full Guide Results Skeleton

```tsx
import { GuideResultsSkeleton } from '../components/guide';

<GuideResultsSkeleton />
```

---

## 🎭 Best Practices

### 1. Match Final Layout
Skeleton should match the final content's layout:
```tsx
// ✅ Good - matches final layout
{isLoading ? (
  <div className="grid grid-cols-3 gap-4">
    <CardSkeleton />
    <CardSkeleton />
    <CardSkeleton />
  </div>
) : (
  <div className="grid grid-cols-3 gap-4">
    {items.map(item => <Card {...item} />)}
  </div>
)}

// ❌ Bad - different layout
{isLoading ? <Spinner /> : <CardGrid items={items} />}
```

### 2. Use Consistent Timing
```tsx
// Show skeleton for at least 300ms to avoid flash
const [showSkeleton, setShowSkeleton] = useState(true);

useEffect(() => {
  const timer = setTimeout(() => {
    if (!isLoading) setShowSkeleton(false);
  }, 300);
  return () => clearTimeout(timer);
}, [isLoading]);
```

### 3. Progressive Loading
```tsx
// Load critical content first, then details
{isLoadingHeader ? <PageHeaderSkeleton /> : <PageHeader />}
{isLoadingContent ? <CardSkeleton /> : <Content />}
```

---

## 🎨 Customization

All skeletons support className prop:
```tsx
<CardSkeleton className="my-custom-class" />
```

---

## ♿ Accessibility

Skeletons include proper ARIA attributes:
- `aria-busy="true"` on loading containers
- `aria-live="polite"` for status updates
- Screen reader announcements when loading completes

---

## 📊 Performance

- Skeletons use CSS animations (GPU-accelerated)
- No JavaScript required for animation
- Minimal DOM nodes
- Optimized for 60fps


