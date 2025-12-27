# AI Component Integration Testing Checklist

## Overview

This checklist covers **manual testing** of all integrated AI components in **ChatStudioPage** and **UnifiedProjectPlanPage**.

---

## 🧪 Testing Environment Setup

### Prerequisites

1. **Start Backend Server**
   ```bash
   cd backend
   python -m uvicorn main:app --reload
   ```

2. **Start Frontend Dev Server**
   ```bash
   cd frontend
   npm run dev
   ```

3. **Open Browser**
   - Navigate to: `http://localhost:5173`
   - Open DevTools (F12)
   - Enable screen reader (optional, for accessibility testing)

---

## 📋 Test Suite 1: ChatStudioPage

### Navigation
- [ ] Navigate to Chat Studio page
- [ ] Verify page loads without errors
- [ ] Check console for warnings/errors

### Visual Components

#### AIBadge
- [ ] **Verify badge appears** next to "AI Chat Studio" title
- [ ] **Check variant**: Should be `subtle` (minimal styling)
- [ ] **Verify text**: Should say "AI Generated"
- [ ] **Check icon**: Sparkles icon should be visible
- [ ] **Test dark mode**: Badge should be visible in dark mode

#### AIStreamingIndicator
- [ ] **Start a chat**: Send a message with an image
- [ ] **Verify indicator appears** in header during streaming
- [ ] **Check animation**: Pulsing dots should animate smoothly
- [ ] **Verify message**: Should say "AI is thinking..."
- [ ] **Check disappearance**: Indicator should disappear when streaming ends
- [ ] **Test dark mode**: Indicator should be visible in dark mode

#### AIKeyboardShortcutsHelp
- [ ] **Press `Shift+?`**: Help modal should open
- [ ] **Verify shortcuts listed**:
   - `Shift+?` - Show keyboard shortcuts
   - `Ctrl+N` - Clear input
- [ ] **Test close button**: Modal should close
- [ ] **Test ESC key**: Modal should close
- [ ] **Test backdrop click**: Modal should close
- [ ] **Test dark mode**: Modal should be readable in dark mode

### Keyboard Shortcuts

#### Shift+? (Show Help)
- [ ] **Press `Shift+?`**: Help modal opens
- [ ] **Verify focus**: Modal should receive focus
- [ ] **Test multiple times**: Should work consistently

#### Ctrl+N (Clear Input)
- [ ] **Type a message** in the input field
- [ ] **Upload an image**
- [ ] **Press `Ctrl+N`**: Input should clear
- [ ] **Verify images cleared**: Uploaded images should be removed
- [ ] **Test multiple times**: Should work consistently

### Accessibility

#### Screen Reader Announcements
- [ ] **Enable screen reader** (NVDA, JAWS, or VoiceOver)
- [ ] **Start streaming**: Send a message
- [ ] **Verify announcement**: "AI is generating a response"
- [ ] **Wait for completion**: "AI response complete"
- [ ] **Test multiple times**: Announcements should be consistent

#### AILiveRegion
- [ ] **Inspect DOM**: Find element with `role="status"` and `aria-live="polite"`
- [ ] **Verify hidden**: Should have `sr-only` class (visually hidden)
- [ ] **Check message updates**: Message should update during streaming

### Dark Mode
- [ ] **Toggle dark mode**: Use system settings or app toggle
- [ ] **Verify all components** are visible and readable
- [ ] **Check contrast**: Text should be readable
- [ ] **Test animations**: Should work in dark mode

---

## 📋 Test Suite 2: UnifiedProjectPlanPage

### Navigation
- [ ] Navigate to Project Plan page
- [ ] Verify page loads without errors
- [ ] Check console for warnings/errors

### Visual Components

#### AIBadge
- [ ] **Verify badge appears** next to "Project Plan" title
- [ ] **Check variant**: Should be `subtle`
- [ ] **Verify text**: Should say "AI Generated"
- [ ] **Test dark mode**: Badge should be visible in dark mode

#### AIPhaseProgress
- [ ] **Start plan generation**: Upload images and click "Generate Smart Plan"
- [ ] **Verify phases appear**:
   - Initializing
   - Analyzing Images
   - Material Intelligence
   - Optimizing Steps
   - Cost Prediction
   - Finalizing Plan
- [ ] **Check status indicators**:
   - Pending phases: Gray
   - Active phase: Blue with animation
   - Completed phases: Green with checkmark
- [ ] **Verify phase transitions**: Phases should update as generation progresses
- [ ] **Test dark mode**: Phases should be visible in dark mode

#### AIProgressBar
- [ ] **Verify progress bar appears** below phase progress
- [ ] **Check percentage**: Should show 0-100%
- [ ] **Verify label**: Should show current phase name
- [ ] **Check animation**: Progress should animate smoothly
- [ ] **Test dark mode**: Progress bar should be visible in dark mode

#### AIErrorAlert
- [ ] **Trigger an error**: (e.g., disconnect network, invalid input)
- [ ] **Verify error alert appears**
- [ ] **Check error message**: Should be user-friendly
- [ ] **Verify retry button**: Should be present
- [ ] **Click retry**: Should attempt to regenerate
- [ ] **Check technical details**: Should only show in dev mode
- [ ] **Test dark mode**: Error should be readable in dark mode

### Accessibility

#### Screen Reader Announcements
- [ ] **Enable screen reader**
- [ ] **Start DIY Guide generation**: "AI is generating your DIY guide"
- [ ] **Wait for completion**: "DIY guide generation complete"
- [ ] **Start Smart Plan generation**: "AI is generating your project plan"
- [ ] **Wait for completion**: "Project plan generation complete"

#### AILiveRegion
- [ ] **Inspect DOM**: Find element with `role="status"` and `aria-live="polite"`
- [ ] **Verify hidden**: Should have `sr-only` class
- [ ] **Check message updates**: Message should update for both modes

### Mode Switching
- [ ] **Switch to DIY Guide mode**: Click "DIY Guide" button
- [ ] **Verify announcements**: Should announce DIY guide status
- [ ] **Switch to Smart Plan mode**: Click "Smart Plan" button
- [ ] **Verify announcements**: Should announce smart plan status

### Dark Mode
- [ ] **Toggle dark mode**
- [ ] **Verify all components** are visible
- [ ] **Check phase progress**: Should be readable
- [ ] **Check error alerts**: Should be readable
- [ ] **Test animations**: Should work in dark mode

---

## 📋 Cross-Browser Testing

### Chrome
- [ ] Test all ChatStudioPage features
- [ ] Test all UnifiedProjectPlanPage features
- [ ] Verify animations work smoothly
- [ ] Check console for errors

### Firefox
- [ ] Test all ChatStudioPage features
- [ ] Test all UnifiedProjectPlanPage features
- [ ] Verify animations work smoothly
- [ ] Check console for errors

### Safari (if available)
- [ ] Test all ChatStudioPage features
- [ ] Test all UnifiedProjectPlanPage features
- [ ] Verify animations work smoothly
- [ ] Check console for errors

### Edge
- [ ] Test all ChatStudioPage features
- [ ] Test all UnifiedProjectPlanPage features
- [ ] Verify animations work smoothly
- [ ] Check console for errors

---

## 📋 Mobile Responsiveness Testing

### Mobile View (DevTools)
- [ ] **Resize to mobile**: Use DevTools device emulation
- [ ] **Test ChatStudioPage**:
   - Badge should be visible
   - Streaming indicator should fit
   - Keyboard shortcuts help should be responsive
- [ ] **Test UnifiedProjectPlanPage**:
   - Badge should be visible
   - Phase progress should stack vertically
   - Progress bar should fit
   - Error alerts should be readable

### Tablet View
- [ ] **Resize to tablet**: Use DevTools device emulation
- [ ] **Test both pages**: All components should be responsive

---

## 📋 Performance Testing

### Load Time
- [ ] **Measure initial load**: Should be < 3 seconds
- [ ] **Check bundle size**: Run `npm run build` and check output
- [ ] **Verify code splitting**: AI components should be tree-shakeable

### Animation Performance
- [ ] **Monitor FPS**: Animations should be 60fps
- [ ] **Check CPU usage**: Should not spike during animations
- [ ] **Test on slower devices**: Animations should still be smooth

---

## 📋 Regression Testing

### Existing Features
- [ ] **Chat functionality**: Should work as before
- [ ] **Image upload**: Should work as before
- [ ] **DIY Guide generation**: Should work as before
- [ ] **Smart Plan generation**: Should work as before
- [ ] **PDF export**: Should work as before
- [ ] **Navigation**: Should work as before

---

## ✅ Sign-Off

### Tester Information
- **Tester Name**: _______________
- **Date**: _______________
- **Browser**: _______________
- **OS**: _______________

### Results
- **Total Tests**: _______________
- **Passed**: _______________
- **Failed**: _______________
- **Blocked**: _______________

### Issues Found
1. _______________
2. _______________
3. _______________

### Notes
_______________
_______________
_______________

---

**Testing Complete! 🎉**

