# HomeView AI Component Library

Complete reference for all reusable components created in Phase 2.

---

## 📚 Table of Contents

1. [Studio Components](#studio-components)
2. [Guide Components](#guide-components)
3. [Shared Components](#shared-components)
4. [Skeleton Loaders](#skeleton-loaders)
5. [Context Providers](#context-providers)

---

## 🎨 Studio Components

Location: `frontend/src/components/studio/`

### WorkflowSelector
**Purpose**: Three-tier workflow selection grid  
**File**: `WorkflowSelector.tsx` (145 lines)  
**Props**:
```typescript
interface WorkflowSelectorProps {
  workflows: StudioWorkflow[];
  selectedWorkflow: StudioWorkflow | null;
  onSelectWorkflow: (workflow: StudioWorkflow) => void;
  disabled?: boolean;
}
```
**Usage**:
```tsx
<WorkflowSelector
  workflows={WORKFLOWS}
  selectedWorkflow={selectedWorkflow}
  onSelectWorkflow={setSelectedWorkflow}
/>
```

### ImageUploadZone
**Purpose**: Drag-and-drop image upload with preview  
**File**: `ImageUploadZone.tsx` (155 lines)  
**Props**:
```typescript
interface ImageUploadZoneProps {
  uploadedImage: string | null;
  onImageUpload: (file: File) => void;
  onImageRemove: () => void;
  disabled?: boolean;
}
```

### WorkflowParameterPanel
**Purpose**: Dynamic parameter inputs based on workflow  
**File**: `WorkflowParameterPanel.tsx` (150 lines)  
**Props**:
```typescript
interface WorkflowParameterPanelProps {
  workflow: StudioWorkflow;
  parameters: Record<string, any>;
  onParameterChange: (key: string, value: any) => void;
  disabled?: boolean;
}
```

### ResultsDisplay
**Purpose**: Results viewer with "Get DIY Guide" button  
**File**: `ResultsDisplay.tsx` (145 lines)  
**Props**:
```typescript
interface ResultsDisplayProps {
  beforeImage: string;
  afterImage: string;
  onGetDIYGuide: () => void;
  onDownload: () => void;
  disabled?: boolean;
}
```

---

## 📖 Guide Components

Location: `frontend/src/components/guide/`

### ProjectTypeSelector
**Purpose**: Project type selection grid (8 types)  
**File**: `ProjectTypeSelector.tsx` (60 lines)  
**Props**:
```typescript
interface ProjectTypeSelectorProps {
  projectTypes: readonly ProjectType[];
  selectedType: string;
  onSelectType: (type: string) => void;
  disabled?: boolean;
}
```

### PromptEditor
**Purpose**: Transformation prompt textarea  
**File**: `PromptEditor.tsx` (60 lines)  
**Props**:
```typescript
interface PromptEditorProps {
  value: string;
  onChange: (value: string) => void;
  disabled?: boolean;
  maxLength?: number;
}
```

### GenerationControls
**Purpose**: Generate/Cancel buttons with loading states  
**File**: `GenerationControls.tsx` (60 lines)  
**Props**:
```typescript
interface GenerationControlsProps {
  onGenerate: () => void;
  onCancel?: () => void;
  isGenerating: boolean;
  disabled?: boolean;
}
```

### GuideResultsViewer
**Purpose**: DIY guide display with progress tracking  
**File**: `GuideResultsViewer.tsx` (180 lines)  
**Props**:
```typescript
interface GuideResultsViewerProps {
  dimensions: any;
  analysis: any;
  sectionProgress: any;
  thinkingProcess: any[];
  error: string | null;
  guideContent: any;
  isGenerating: boolean;
}
```

### StudioImportBanner
**Purpose**: Banner showing Studio import status  
**File**: `StudioImportBanner.tsx` (105 lines)  
**Props**:
```typescript
interface StudioImportBannerProps {
  status: 'loading' | 'success' | 'error';
  data?: any;
  error?: string;
  onDismiss?: () => void;
}
```

---

## 🔧 Shared Components

Location: `frontend/src/components/shared/`

### Toast Notifications
**Files**: `Toast.tsx` (165 lines), `ToastContext.tsx` (85 lines)  
**Types**: success, error, info, warning  
**Usage**:
```tsx
import { useToast } from '../contexts/ToastContext';

const { showSuccess, showError } = useToast();
showSuccess('Operation completed!');
showError('Something went wrong');
```

### Modal
**File**: `Modal.tsx` (155 lines)  
**Sizes**: sm, md, lg, xl, full  
**Usage**:
```tsx
<Modal
  isOpen={isOpen}
  onClose={() => setIsOpen(false)}
  title="Confirm Action"
>
  <p>Are you sure?</p>
</Modal>
```

### Breadcrumb
**File**: `Breadcrumb.tsx` (85 lines)  
**Usage**:
```tsx
<Breadcrumb
  items={[
    { label: 'Dashboard', href: '/dashboard' },
    { label: 'Projects', href: '/projects' },
    { label: 'Current Project' }
  ]}
/>
```

### EmptyState
**File**: `EmptyState.tsx` (145 lines)  
**Presets**: NoResultsEmptyState, NoDataEmptyState, ErrorEmptyState, ComingSoonEmptyState  
**Usage**:
```tsx
<EmptyState
  icon={FileText}
  title="No results found"
  description="Try adjusting your filters"
  action={{ label: 'Clear Filters', onClick: clearFilters }}
/>
```

### ErrorBoundary
**File**: `ErrorBoundary.tsx` (155 lines)  
**Usage**:
```tsx
<ErrorBoundary onError={(error) => console.error(error)}>
  <MyComponent />
</ErrorBoundary>

// Or with HOC
const SafeComponent = withErrorBoundary(MyComponent);
```

---

## 💀 Skeleton Loaders

### Shared Skeletons
**File**: `Skeletons.tsx` (150 lines)  
**Components**: Skeleton, ButtonSkeleton, CardSkeleton, TableSkeleton, ListSkeleton, FormSkeleton, ImageGridSkeleton, PageHeaderSkeleton

### Studio Skeletons
**File**: `StudioSkeletons.tsx` (150 lines)  
**Components**: WorkflowSelectorSkeleton, ImageUploadZoneSkeleton, WorkflowParameterPanelSkeleton, ResultsDisplaySkeleton, StudioPageSkeleton

### Guide Skeletons
**File**: `GuideSkeletons.tsx` (165 lines)  
**Components**: ProjectTypeSelectorSkeleton, PromptEditorSkeleton, GenerationControlsSkeleton, DimensionsDisplaySkeleton, SectionProgressSkeleton, ThinkingProcessSkeleton, GuideContentSkeleton, GuideResultsSkeleton

**Usage**: See `SKELETON_USAGE.md` for detailed examples

---

## 🌐 Context Providers

### ToastContext
**File**: `ToastContext.tsx` (85 lines)  
**Methods**: showToast, showSuccess, showError, showInfo, showWarning  
**Setup**:
```tsx
<ToastProvider position="bottom-right" maxToasts={3}>
  <App />
</ToastProvider>
```

### ProjectFlowContext
**File**: `ProjectFlowContext.tsx` (165 lines)  
**Purpose**: Manages Studio → Guide flow state  
**Methods**: startStudioSession, exportToGuide, importFromStudio

---

## 📊 Component Statistics

### Total Components Created: **26**
- Studio: 4 components + 5 skeletons = 9
- Guide: 5 components + 8 skeletons = 13
- Shared: 5 components + 8 skeletons = 13
- Contexts: 1 (ToastContext)

### Total Lines of Code: **~2,500 lines**
- Studio: ~750 lines
- Guide: ~800 lines
- Shared: ~950 lines

### Code Reduction:
- StudioHomePage: 807 → 234 lines (-66%)
- UnifiedProjectPlanPage: 810 → 646 lines (-20%)
- **Total Reduction**: ~737 lines removed

---

## 🎯 Import Patterns

### Studio Components
```tsx
import {
  WorkflowSelector,
  ImageUploadZone,
  WorkflowParameterPanel,
  ResultsDisplay,
  WorkflowSelectorSkeleton,
} from '../components/studio';
```

### Guide Components
```tsx
import {
  ProjectTypeSelector,
  PromptEditor,
  GenerationControls,
  GuideResultsViewer,
  StudioImportBanner,
} from '../components/guide';
```

### Shared Components
```tsx
import {
  Modal,
  Toast,
  Breadcrumb,
  EmptyState,
  ErrorBoundary,
  CardSkeleton,
} from '../components/shared';
```

---

## 📖 Documentation Files

1. **USAGE_EXAMPLES.md** - Shared component examples
2. **SKELETON_USAGE.md** - Skeleton loader guide
3. **COMPONENT_LIBRARY.md** - This file
4. **PHASE2_TESTING_CHECKLIST.md** - Testing checklist


