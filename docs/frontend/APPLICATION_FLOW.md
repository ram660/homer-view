# HomeView AI - Application Flow

## 🌊 User Journey Flow

```
┌─────────────────────────────────────────────────────────────┐
│                     User Opens App                          │
│                   http://localhost:3000                     │
└───────────────────────┬─────────────────────────────────────┘
                        │
                        ↓
┌───────────────────────────────────────────────────────────┐
│                  main.tsx Initializes                      │
│  ┌──────────────────────────────────────────────────┐    │
│  │  <BrowserRouter>                                   │    │
│  │    <AuthProvider> ← Load user session             │    │
│  │      <AppProvider> ← Load project & settings      │    │
│  │        <App />                                     │    │
│  │      </AppProvider>                                │    │
│  │    </AuthProvider>                                 │    │
│  │  </BrowserRouter>                                  │    │
│  └──────────────────────────────────────────────────┘    │
└───────────────────────┬───────────────────────────────────┘
                        │
                        ↓
┌───────────────────────────────────────────────────────────┐
│              App.tsx Routes to Page                        │
│  / → Redirect to /dashboard/chat                          │
└───────────────────────┬───────────────────────────────────┘
                        │
        ┌───────────────┼───────────────┐
        │               │               │
        ↓               ↓               ↓
┌──────────────┐ ┌──────────────┐ ┌──────────────┐
│ Chat         │ │ Studio       │ │ Unified Plan │
│ DashboardPage│ │ DesignStudio │ │ DIYGuidePage │
└──────────────┘ └──────────────┘ └──────────────┘
        │               │               │
        ↓               ↓               ↓
┌──────────────┐ ┌──────────────┐ ┌──────────────┐
│ Gallery      │ │ Explore      │ │ Community    │
│ GalleryPage  │ │ ExplorePage  │ │ CommunityPg  │
└──────────────┘ └──────────────┘ └──────────────┘
        │
        ↓
┌──────────────┐
│ Jobs         │
│ JobsPage     │
└──────────────┘
```

## 🏗️ Component Architecture

```
App.tsx
│
├─ DashboardPage (/dashboard/chat)
│  │
│  ├─ MainLayout
│  │  ├─ TopNavigation ← Global nav bar
│  │  ├─ ProjectSidebar ← Left: Recent projects
│  │  ├─ Main Content
│  │  │  ├─ Chat Messages
│  │  │  ├─ Message Input
│  │  │  ├─ Urgency Cards (when detected)
│  │  │  └─ Suggestion Cards
│  │  └─ ContextSidebar ← Right: Budget, tasks
│  │
│  └─ State: useChatStream()
│
├─ DesignStudioPage (/dashboard/studio)
│  │
│  ├─ TopNavigation
│  ├─ Left Panel: Tools & Controls
│  │  ├─ Tool Selector (Generate/Paint/Erase/Compare)
│  │  ├─ Style Selector
│  │  ├─ Creativity Slider
│  │  └─ Reference Images
│  ├─ Center: Canvas + Image
│  │  ├─ Toolbar
│  │  ├─ Image Display
│  │  └─ Transformation Progress
│  ├─ Right Panel: Analysis
│  │  ├─ Spatial Analysis
│  │  ├─ Cost Breakdown
│  │  └─ Product Links
│  └─ Bottom: History Timeline
│  │
│  └─ State: useTransformation()
│
├─ UnifiedProjectPlanPage (/dashboard/unified-plan)
│  │
│  ├─ TopNavigation
│  ├─ Header: "Smart DIY Guide"
│  ├─ Image Upload (Multi-image, max 10)
│  ├─ Project Type Selector (8 types)
│  ├─ Prompt Input
│  ├─ Advanced Options (collapsible)
│  │  ├─ Skill Level
│  │  ├─ Budget
│  │  └─ Available Tools
│  ├─ Generate Button
│  │
│  └─ Results (when generated)
│     ├─ Section Progress Tracker
│     ├─ Thinking Process Display
│     ├─ Image Analysis (500+ fields)
│     ├─ Enhanced Analysis Cards
│     ├─ Step-by-Step Instructions
│     ├─ Material Lists
│     ├─ Cost Estimates
│     └─ YouTube Tutorials
│  │
│  └─ State: useDIYStreaming()
│
├─ GalleryPage (/dashboard/gallery)
│  │
│  ├─ TopNavigation
│  ├─ Gallery Grid
│  └─ Filter Controls
│  │
│  └─ State: Local state + API
│
├─ ExplorePage (/dashboard/explore)
│  │
│  ├─ MainLayout
│  │  ├─ TopNavigation
│  │  ├─ ProjectSidebar
│  │  └─ Inspiration Gallery
│  │
│  └─ State: Local state
│
├─ CommunityPage (/dashboard/community)
│  │
│  ├─ MainLayout
│  │  ├─ TopNavigation
│  │  ├─ ProjectSidebar
│  │  └─ Community Feed
│  │
│  └─ State: Local state
│
└─ JobsPage (/dashboard/jobs)
   │
   ├─ MainLayout (no sidebars)
   │  ├─ TopNavigation
   │  └─ Job Listings
   │
   └─ State: Local state
```

## 🔄 State Management Flow

```
┌─────────────────────────────────────────────────────┐
│                  Global State                        │
│                                                       │
│  ┌──────────────────────────────────────────────┐  │
│  │  AuthContext                                  │  │
│  │  • user: User | null                          │  │
│  │  • isAuthenticated: boolean                   │  │
│  │  • logout(), refreshUser()                    │  │
│  └──────────────────────────────────────────────┘  │
│                                                       │
│  ┌──────────────────────────────────────────────┐  │
│  │  AppContext ← NEW!                            │  │
│  │  • currentProject: ProjectData                │  │
│  │  • settings: AppSettings                      │  │
│  │  • currentPage: string                        │  │
│  │  • isLoading: boolean                         │  │
│  │                                                │  │
│  │  Methods:                                      │  │
│  │  • setCurrentProject()                        │  │
│  │  • updateProject()                            │  │
│  │  • clearProject()                             │  │
│  │  • updateSettings()                           │  │
│  │  • setCurrentPage()                           │  │
│  │  • setIsLoading()                             │  │
│  │                                                │  │
│  │  Persistence: localStorage                    │  │
│  └──────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────┘
                        │
        ┌───────────────┼───────────────┐
        │               │               │
        ↓               ↓               ↓
┌──────────────┐ ┌──────────────┐ ┌──────────────┐
│ Chat         │ │ Studio       │ │ DIY Guide    │
│              │ │              │ │              │
│ Local State: │ │ Local State: │ │ Local State: │
│ useChatStream│ │ useTransform │ │ useDIYStream │
└──────────────┘ └──────────────┘ └──────────────┘
```

## 📡 Data Flow (Example: Chat Feature)

```
1. User types message in DashboardPage
          ↓
2. Component calls sendMessage() from useChatStream hook
          ↓
3. Hook sends request to backend API via services/api.ts
          ↓
4. Backend streams SSE response chunks
          ↓
5. Hook receives chunks and updates messages state
          ↓
6. Component re-renders with new messages
          ↓
7. If urgency detected → Display urgency card
   If damage detected → Display damage analysis
```

## 🎣 Custom Hooks Ecosystem

```
┌────────────────────────────────────────────────┐
│              Custom Hooks                       │
│                                                  │
│  useChatStream()                                │
│  ├─ Manages chat messages                      │
│  ├─ Handles SSE streaming                      │
│  ├─ Detects urgency/damage                     │
│  └─ Used by: DashboardPage                     │
│                                                  │
│  useDIYStreaming()                              │
│  ├─ Generates DIY guides                       │
│  ├─ Streams progress updates                   │
│  ├─ Handles 500+ field analysis               │
│  └─ Used by: UnifiedProjectPlanPage            │
│                                                  │
│  useTransformation()                            │
│  ├─ Image transformations                      │
│  ├─ Progress tracking                          │
│  ├─ Spatial analysis                           │
│  └─ Used by: DesignStudioPage                  │
│                                                  │
│  useApp() ← NEW!                                │
│  ├─ Access global app state                   │
│  ├─ Project management                         │
│  ├─ Settings management                        │
│  └─ Used by: All pages (potential)             │
└────────────────────────────────────────────────┘
```

## 🎨 Layout Patterns

### Pattern 1: Full MainLayout (Chat, Explore, Community)
```
┌─────────────────────────────────────────────────────────┐
│                   TopNavigation                          │
├─────────┬──────────────────────────────────┬────────────┤
│ Project │                                  │  Context   │
│ Sidebar │        Main Content              │  Sidebar   │
│         │                                  │            │
│ (250px) │         (flex-1)                 │  (320px)   │
└─────────┴──────────────────────────────────┴────────────┘
```

### Pattern 2: Custom Full-Width (Studio, Gallery, DIY)
```
┌─────────────────────────────────────────────────────────┐
│                   TopNavigation                          │
├─────────────────────────────────────────────────────────┤
│                                                          │
│              Full-Width Custom Layout                    │
│         (Component has complete control)                 │
│                                                          │
└─────────────────────────────────────────────────────────┘
```

## 🚀 Deployment Flow

```
Development
    ↓
npm run dev (Vite dev server on :3000)
    ↓
npm run build (Creates dist/ folder)
    ↓
Preview: npm run preview
    ↓
Production: Deploy dist/ to hosting
    ↓
Users access via domain
```

## 🔐 Authentication Flow

```
User visits app
    ↓
AuthProvider checks localStorage for token
    ↓
Token exists? ──No──> Show as guest (all features available)
    │
   Yes
    ↓
Fetch user data from API
    ↓
Set user state
    ↓
User logged in
```

## 📊 Performance Optimization

```
Current
├─ 7 route components (down from 15)
├─ Code splitting at route level
├─ React Context for state (no Redux overhead)
├─ LocalStorage persistence (fast reads)
└─ Streaming APIs for real-time updates

Future Optimizations
├─ React.lazy() for code splitting
├─ Service worker for offline
├─ WebP images
├─ Virtual scrolling for galleries
└─ CDN for static assets
```

---

**Visual Guide Created**: December 16, 2025
