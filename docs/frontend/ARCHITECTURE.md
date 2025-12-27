# HomeView AI - Frontend Architecture

## 📋 Overview

This document describes the unified frontend architecture for HomeView AI, a comprehensive home renovation planning platform powered by AI.

## 🏗️ Application Structure

### Core Technologies
- **Framework**: React 18 with TypeScript
- **Routing**: React Router v6
- **State Management**: React Context API + Custom Hooks
- **Styling**: TailwindCSS
- **Icons**: Lucide React
- **Build Tool**: Vite

## 📁 Directory Structure

```
frontend/src/
├── App.tsx                 # Main router with all application routes
├── main.tsx                # Entry point with context providers
├── index.css               # Global styles and Tailwind directives
├── components/             # Reusable UI components
│   ├── layout/            # Layout components (MainLayout, TopNavigation)
│   ├── chat/              # Chat interface components
│   ├── design-studio/     # Design studio specific components
│   ├── diy/               # DIY guide components
│   ├── analysis/          # Analysis display components
│   └── shared/            # Shared UI components
├── contexts/              # React Context providers
│   ├── AppContext.tsx     # Global app state (project, settings, navigation)
│   └── AuthContext.tsx    # Authentication state
├── hooks/                 # Custom React hooks
│   ├── useChatStream.ts   # Chat streaming functionality
│   ├── useDIYStreaming.ts # DIY guide streaming
│   └── useTransformation.ts # Design studio transformations
├── pages/                 # Route pages (see below)
├── services/              # API service layer
├── types/                 # TypeScript type definitions
└── utils/                 # Utility functions
```

## 🎯 Active Pages

### 1. **DashboardPage** (`/dashboard/chat`)
- **Purpose**: AI-powered chat interface for renovation advice
- **Features**:
  - Real-time streaming chat with AI assistant
  - Image upload support
  - Urgency assessment cards
  - Damage analysis display
  - Quick action suggestions
- **Layout**: MainLayout with both sidebars
- **State**: useChatStream hook

### 2. **DesignStudioPage** (`/dashboard/studio`)
- **Purpose**: Professional image transformation and visualization
- **Features**:
  - Multi-tool interface (Generate, Paint, Erase, Compare)
  - Real-time image transformation
  - Spatial analysis and object detection
  - Cost estimation with material breakdown
  - Product recommendations and tutorial links
  - Before/after comparison slider
- **Layout**: Custom layout with TopNavigation
- **State**: useTransformation hook

### 3. **UnifiedProjectPlanPage** (`/dashboard/unified-plan`)
- **Purpose**: Smart DIY guide generator with comprehensive analysis
- **Features**:
  - Multi-image upload (up to 10 images)
  - Project type selection (8 categories)
  - AI streaming guide generation
  - 500+ field spatial analysis
  - Step-by-step instructions with risk assessment
  - Material lists with cost estimates
  - YouTube tutorial recommendations
  - Optional advanced options (skill level, budget, tools)
- **Layout**: Custom layout with TopNavigation
- **State**: useDIYStreaming hook

### 4. **GalleryPage** (`/dashboard/gallery`)
- **Purpose**: Browse and manage saved transformations
- **Features**:
  - Grid view of all transformations
  - Filter and search capabilities
  - Transformation details modal
  - Delete and export functions
- **Layout**: Custom layout with TopNavigation
- **State**: Local state + API calls

### 5. **ExplorePage** (`/dashboard/explore`)
- **Purpose**: Browse inspiration and design ideas
- **Features**:
  - Curated design galleries
  - Style category filters
  - Inspiration boards
- **Layout**: MainLayout with project sidebar
- **State**: Local state

### 6. **CommunityPage** (`/dashboard/community`)
- **Purpose**: Connect with other homeowners
- **Features**:
  - Community forums
  - Project showcases
  - Discussion threads
- **Layout**: MainLayout with project sidebar
- **State**: Local state

### 7. **JobsPage** (`/dashboard/jobs`)
- **Purpose**: Find and hire contractors
- **Features**:
  - Contractor listings
  - Job posting functionality
  - Reviews and ratings
- **Layout**: MainLayout without sidebars
- **State**: Local state

## 🔄 State Management

### Context Providers

#### AppContext (`contexts/AppContext.tsx`)
**Purpose**: Global application state management

**State**:
- `currentProject`: Active project data
- `settings`: User preferences (theme, notifications, auto-save)
- `currentPage`: Active page identifier
- `isLoading`: Global loading state

**Methods**:
- `setCurrentProject(project)`: Set active project
- `updateProject(updates)`: Partial project updates
- `clearProject()`: Clear current project
- `updateSettings(updates)`: Update app settings
- `setCurrentPage(page)`: Update active page
- `setIsLoading(loading)`: Toggle loading state

**Persistence**: Automatically saves to localStorage

**Usage**:
```tsx
import { useApp } from '../contexts/AppContext';

function MyComponent() {
  const { currentProject, updateProject } = useApp();
  
  const handleUpdate = () => {
    updateProject({ budget: 5000 });
  };
}
```

#### AuthContext (`contexts/AuthContext.tsx`)
**Purpose**: Authentication state management

**State**:
- `user`: Current user data
- `isAuthenticated`: Authentication status
- `loading`: Auth loading state

**Methods**:
- `logout()`: Clear user session
- `refreshUser()`: Reload user data

## 🎣 Custom Hooks

### useChatStream
**File**: `hooks/useChatStream.ts`
**Purpose**: Handle streaming chat responses from backend

**Returns**:
- `messages`: Chat message history
- `isStreaming`: Streaming status
- `sendMessage(text, images?)`: Send message function
- `urgencyAssessment`: Urgency analysis results
- `damageItems`: Damage detection results

### useDIYStreaming
**File**: `hooks/useDIYStreaming.ts`
**Purpose**: Stream DIY guide generation with progress tracking

**Returns**:
- `isGenerating`: Generation status
- `progress`: Progress message
- `generatedGuide`: Complete guide data
- `generateGuide(images, type, prompt, options)`: Generate function

### useTransformation
**File**: `hooks/useTransformation.ts`
**Purpose**: Handle design studio transformations

**Returns**:
- `isGenerating`: Generation status
- `progress`: Progress message
- `transform(image, options)`: Transform function
- `progressSteps`: Step-by-step progress
- `currentStepId`: Active progress step

## 🎨 Layout Components

### MainLayout
**File**: `components/layout/MainLayout.tsx`

**Props**:
- `children`: Page content
- `showProjectSidebar?`: Toggle project sidebar (default: true)
- `showContextSidebar?`: Toggle context sidebar (default: false)

**Structure**:
```
TopNavigation
├── ProjectSidebar (left, optional)
├── Main Content (center)
└── ContextSidebar (right, optional)
```

### TopNavigation
**File**: `components/layout/TopNavigation.tsx`

**Features**:
- Logo and branding
- Navigation links (Chat, Studio, Unified Plan, Gallery, Explore, Community, Jobs)
- Active route highlighting
- Responsive design

## 🛣️ Routing Structure

**Main Router**: `App.tsx`

```tsx
/ → /dashboard/chat (redirect)
/dashboard/chat → DashboardPage
/dashboard/studio → DesignStudioPage
/dashboard/unified-plan → UnifiedProjectPlanPage
/dashboard/gallery → GalleryPage
/dashboard/explore → ExplorePage
/dashboard/community → CommunityPage
/dashboard/jobs → JobsPage
* → /dashboard/chat (fallback)
```

## 🧹 Cleanup Summary

### Removed Files
The following redundant pages were removed during cleanup:
- ❌ `AnalysisPage.tsx` (functionality merged into chat)
- ❌ `AssessmentPage.tsx` (functionality merged into chat)
- ❌ `ChatPage.tsx` (replaced by DashboardPage)
- ❌ `ComprehensiveAnalysisDemo.tsx` (demo page, not needed)
- ❌ `DIYGuidePage.tsx` (replaced by UnifiedProjectPlanPage)
- ❌ `PathSelectionPage.tsx` (not used)
- ❌ `PlumbingChatPage.tsx` (specialized chat merged into main)
- ❌ `TransformationPage.tsx` (replaced by DesignStudioPage)
- ❌ `HomePage.tsx` (not used, direct to dashboard)

### Why These Pages Were Removed
1. **Redundancy**: Multiple pages served similar purposes
2. **Consolidation**: Features merged into unified pages for better UX
3. **Simplification**: Reduced navigation complexity
4. **Maintenance**: Fewer files to maintain and update

## 📊 Data Flow

```
User Action
    ↓
React Component
    ↓
Custom Hook (useChatStream, useDIYStreaming, useTransformation)
    ↓
API Service Layer (services/)
    ↓
Backend API (FastAPI)
    ↓
Response → Update State → Re-render UI
```

## 🔐 Authentication Flow

```
App Load
    ↓
AuthProvider checks localStorage
    ↓
If token exists → fetchCurrentUser()
    ↓
Set user state → Allow access
```

## 📝 Best Practices

### Component Structure
1. Use TypeScript for all components
2. Define prop interfaces
3. Extract complex logic into custom hooks
4. Use semantic HTML and accessibility features

### State Management
1. Use AppContext for global state
2. Use local state for UI-only state
3. Persist important data to localStorage
4. Clear state on logout

### Styling
1. Use Tailwind utility classes
2. Follow consistent spacing (4px grid)
3. Use design system colors
4. Implement responsive breakpoints

### API Integration
1. All API calls go through services layer
2. Handle loading and error states
3. Use streaming for long-running operations
4. Implement proper error boundaries

## 🚀 Getting Started

### Installation
```bash
cd frontend
npm install
```

### Development
```bash
npm run dev
```

### Build
```bash
npm run build
```

### Type Check
```bash
npm run type-check
```

## 📦 Key Dependencies

```json
{
  "react": "^18.x",
  "react-router-dom": "^6.x",
  "lucide-react": "^0.x",
  "tailwindcss": "^3.x",
  "typescript": "^5.x",
  "vite": "^5.x"
}
```

## 🐛 Debugging Tips

### Common Issues

**Issue**: Page not rendering
- Check if route exists in App.tsx
- Verify component export (default vs named)

**Issue**: Context undefined error
- Ensure component is wrapped in provider
- Check provider order in main.tsx

**Issue**: State not persisting
- Verify localStorage is available
- Check AppContext persistence logic

## 🎯 Future Enhancements

### Planned Features
1. Real-time collaboration on projects
2. Advanced project timeline visualization
3. 3D room modeling integration
4. AR preview capabilities
5. Multi-language support

### Performance Optimizations
1. Implement React.lazy for code splitting
2. Add service worker for offline support
3. Optimize image loading with WebP
4. Implement virtual scrolling for galleries

## 📚 Related Documentation

- [Backend API Reference](../../backend/README.md)
- [Design System](./DESIGN_SYSTEM.md) (to be created)
- [Component Library](./COMPONENTS.md) (to be created)
- [Testing Guide](./TESTING.md) (to be created)

---

**Last Updated**: December 16, 2025  
**Version**: 2.0 (Unified Architecture)
