# AI Component Integration Guide

## Overview

This guide shows **real-world examples** of how to integrate Phase 2 AI components into your pages, based on actual implementations in **ChatStudioPage** and **UnifiedProjectPlanPage**.

---

## 📦 Quick Start

### 1. Import Components

```typescript
import {
  AIBadge,
  AIPhaseProgress,
  AIProgressBar,
  AIErrorAlert,
  AILiveRegion,
  type AIPhase
} from '../components/ui';

import {
  useAIStreamingAccessibility,
  useAIKeyboardShortcuts,
  type AIKeyboardShortcut
} from '../hooks/useAIAccessibility';
```

### 2. Add State for Announcements

```typescript
const [announcementMessage, setAnnouncementMessage] = useState('');
```

### 3. Use Accessibility Hook

```typescript
useAIStreamingAccessibility(isStreaming, {
  onStreamStart: () => setAnnouncementMessage('AI is generating content'),
  onStreamEnd: () => setAnnouncementMessage('Generation complete'),
});
```

### 4. Add Live Region to JSX

```typescript
<AILiveRegion message={announcementMessage} priority="polite" />
```

---

## 🎯 Example 1: Adding AI Badge to Header

**Use Case**: Show users they're interacting with AI

**Implementation** (from ChatStudioPage):

```typescript
<div className="flex items-center gap-2">
  <h1 className="text-xl font-bold">AI Chat Studio</h1>
  <AIBadge variant="subtle" />
</div>
```

**Variants**:
- `default` - Standard badge with border
- `subtle` - Minimal, non-intrusive (recommended for headers)
- `prominent` - Bold, eye-catching

---

## 🎯 Example 2: Multi-Phase Progress Tracking

**Use Case**: Show detailed progress for multi-step AI operations

**Implementation** (from UnifiedProjectPlanPage):

```typescript
// 1. Define phases
const planPhases: AIPhase[] = useMemo(() => {
  const phases: AIPhase[] = [
    { id: 'init', name: 'Initializing', status: 'pending' },
    { id: 'analysis', name: 'Analyzing Images', status: 'pending' },
    { id: 'materials', name: 'Material Intelligence', status: 'pending' },
    { id: 'steps', name: 'Optimizing Steps', status: 'pending' },
    { id: 'costs', name: 'Cost Prediction', status: 'pending' },
    { id: 'finalize', name: 'Finalizing Plan', status: 'pending' },
  ];

  if (!isGenerating) {
    if (isComplete) {
      return phases.map(p => ({ ...p, status: 'complete' as const }));
    }
    return phases;
  }

  // Map current phase to phase index
  const phaseMap: Record<string, number> = {
    'Initializing': 0,
    'Analyzing': 1,
    'Material': 2,
    'Optimizing': 3,
    'Predicting': 4,
    'Finalizing': 5,
  };

  let currentIndex = 0;
  for (const [key, index] of Object.entries(phaseMap)) {
    if (currentPhase?.includes(key)) {
      currentIndex = index;
      break;
    }
  }

  return phases.map((p, idx) => ({
    ...p,
    status: idx < currentIndex ? 'complete' : idx === currentIndex ? 'active' : 'pending',
  }));
}, [isGenerating, isComplete, currentPhase]);

// 2. Render progress
{isGenerating && (
  <div className="bg-white border border-slate-200 rounded-xl p-6 space-y-4">
    <AIPhaseProgress
      phases={planPhases}
      currentPhaseId={planPhases.find(p => p.status === 'active')?.id || 'init'}
    />
    <AIProgressBar
      progress={progress}
      label={currentPhase || 'Generating...'}
      showPercentage
    />
  </div>
)}
```

**Phase Status Values**:
- `pending` - Gray, not started
- `active` - Blue, animated, currently running
- `complete` - Green, checkmark icon
- `error` - Red, error icon

---

## 🎯 Example 3: User-Friendly Error Handling

**Use Case**: Replace basic error messages with actionable, user-friendly alerts

**Before** (basic error):
```typescript
{error && (
  <div className="bg-red-100 p-4 rounded">
    <div className="text-red-700">Error: {error}</div>
    <button onClick={retry}>Try Again</button>
  </div>
)}
```

**After** (with AIErrorAlert):
```typescript
{error && (
  <AIErrorAlert
    error={{
      type: 'server',
      message: 'Failed to generate project plan',
      details: error,
      suggestedAction: 'Please try again or check your inputs',
      retryable: true,
    }}
    onRetry={handleRetry}
    showDetails={import.meta.env.DEV}
  />
)}
```

**Error Types**:
- `timeout` - Request took too long (yellow, retryable)
- `rate_limit` - Too many requests (yellow, retryable)
- `model_overload` - AI service busy (yellow, retryable)
- `invalid_input` - User input error (orange, user action needed)
- `content_filter` - Content policy violation (orange)
- `network` - Network connectivity issue (red, retryable)
- `server` - Server error (red, retryable)
- `unknown` - Unknown error (red)

---

## 🎯 Example 4: Keyboard Shortcuts

**Use Case**: Add keyboard shortcuts for power users

**Implementation** (from ChatStudioPage):

```typescript
// 1. Define shortcuts
const shortcuts: AIKeyboardShortcut[] = [
  {
    key: '?',
    shiftKey: true,
    action: () => setShowShortcutsHelp(true),
    description: 'Show keyboard shortcuts',
  },
  {
    key: 'n',
    ctrlKey: true,
    action: () => {
      setInputMessage('');
      setSelectedImages([]);
    },
    description: 'Clear input',
  },
];

// 2. Register shortcuts
useAIKeyboardShortcuts(shortcuts);

// 3. Add help modal
<AIKeyboardShortcutsHelp
  shortcuts={shortcuts}
  isOpen={showShortcutsHelp}
  onClose={() => setShowShortcutsHelp(false)}
/>
```

**Modifier Keys**:
- `ctrlKey` - Ctrl (Windows/Linux) or Cmd (Mac)
- `shiftKey` - Shift
- `altKey` - Alt
- `metaKey` - Meta (Windows key / Cmd)

---

## 🎯 Example 5: Streaming Indicator

**Use Case**: Show real-time feedback during AI generation

**Implementation** (from ChatStudioPage):

```typescript
{isStreaming && (
  <AIStreamingIndicator variant="pulse" message="AI is thinking..." />
)}
```

**Variants**:
- `dots` - Three animated dots (...)
- `pulse` - Pulsing circle
- `wave` - Wave animation

---

## 📋 Complete Integration Checklist

### For Any AI-Powered Page:

- [ ] **Add AIBadge** to header for transparency
- [ ] **Add AILiveRegion** for screen reader support
- [ ] **Use useAIStreamingAccessibility** hook
- [ ] **Replace basic errors** with AIErrorAlert
- [ ] **Add progress indicators** (AIPhaseProgress or AIProgressBar)
- [ ] **Add streaming indicator** during generation
- [ ] **Consider keyboard shortcuts** for power users
- [ ] **Test dark mode** compatibility
- [ ] **Test accessibility** with screen reader
- [ ] **Verify TypeScript** compilation passes

---

## 🎨 Best Practices

### 1. **Always Use Subtle Badges in Headers**
```typescript
<AIBadge variant="subtle" /> // ✅ Good - non-intrusive
<AIBadge variant="prominent" /> // ❌ Too loud for headers
```

### 2. **Show Technical Details Only in Dev Mode**
```typescript
showDetails={import.meta.env.DEV} // ✅ Good
showDetails={true} // ❌ Exposes internals to users
```

### 3. **Use Polite Priority for Announcements**
```typescript
<AILiveRegion message={msg} priority="polite" /> // ✅ Good - non-intrusive
<AILiveRegion message={msg} priority="assertive" /> // ❌ Too aggressive
```

### 4. **Map Backend Phases to Frontend Phases**
```typescript
// ✅ Good - dynamic mapping
const phaseMap: Record<string, number> = {
  'Analyzing': 1,
  'Material': 2,
  // ...
};

// ❌ Bad - hardcoded
if (currentPhase === 'Analyzing Images') currentIndex = 1;
```

### 5. **Always Provide Retry for Retryable Errors**
```typescript
// ✅ Good
<AIErrorAlert error={{ type: 'timeout', retryable: true }} onRetry={retry} />

// ❌ Bad - no retry button
<AIErrorAlert error={{ type: 'timeout', retryable: true }} />
```

---

## 🚀 Next Steps

1. **Review** the actual implementations in:
   - `frontend/src/pages/ChatStudioPage.tsx`
   - `frontend/src/pages/UnifiedProjectPlanPage.tsx`

2. **Test** the integrated components:
   - Start dev server: `npm run dev`
   - Navigate to Chat Studio and Project Plan pages
   - Test all AI features

3. **Customize** for your use case:
   - Adjust phase names and counts
   - Customize error messages
   - Add your own keyboard shortcuts

4. **Extend** with more AI components:
   - AIFeedback (thumbs up/down)
   - AIRegenerate (regenerate button)
   - AIConfidence (confidence scores)
   - AISourceCitation (source citations)

---

**Happy Integrating! 🎉**

