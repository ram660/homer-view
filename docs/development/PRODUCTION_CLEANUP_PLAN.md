# HomeView AI - Production Cleanup Plan

**Date**: December 18, 2024  
**Objective**: Clean and reorganize the entire project for production-ready startup launch

---

## 📋 Executive Summary

Based on comprehensive audit of the HomeView AI codebase, this plan identifies files/folders to remove while preserving all core features for the two-product architecture (Transform Studio + DIY Guide).

---

## 🎯 Core Features to Preserve

### ✅ Transform Studio

- Image analysis and transformation workflows
- 9 workflow types (3 tiers: Foundation, Workflows, Utilities)
- "Get DIY Guide" button and session export
- Results display with before/after comparison
- **Components**: WorkflowSelector, ImageUploadZone, WorkflowParameterPanel, ResultsDisplay
- **Backend**: `studio_router.py`, `transformation_service.py`, `studio_guide_session_manager.py`

### ✅ DIY Guide (Unified Project Plan)

- Project planning with 8 project types
- Step-by-step guides with cost estimation
- Studio data import (97% cost savings)
- Smart Plan functionality
- **Components**: ProjectTypeSelector, PromptEditor, GenerationControls, GuideResultsViewer, StudioImportBanner
- **Backend**: `compat_router.py`, `unified_project_plan.py`, ADK agents

### ✅ Phase 2 Components (36 total)

- **Studio**: 4 main + 5 skeletons
- **Guide**: 5 main + 8 skeletons
- **Shared**: 5 main (Toast, Modal, Breadcrumb, EmptyState, ErrorBoundary) + 8 skeletons
- **Contexts**: ToastContext, ProjectFlowContext, AppContext, AuthContext

### ✅ Additional Features

- **Chat**: AI-powered chat (ChatStudioPage, chat_router.py)
- **Community**: User forums (CommunityPage, community_service.py)
- **Contractors**: Directory (JobsPage, contractor_service.py)
- **Gallery**: Saved transformations (GalleryPage, gallery_router.py)
- **Explore**: Browse inspiration (ExplorePage)

---

## 🗑️ Files/Folders to Remove

### Frontend - Backup Files (2 files)

**Reason**: Phase 2 refactoring backups no longer needed

```
frontend/src/pages/StudioHomePage.tsx.backup
frontend/src/pages/UnifiedProjectPlanPage.tsx.backup
```

**Impact**: None - these are backup copies from Phase 2 refactoring

---

### Frontend - Orphaned/Unused Pages (2 files)

**Reason**: Legacy pages replaced by new implementations

```
frontend/DesignStudioPage.tsx (root level - duplicate)
frontend/src/pages/EnhancedTransformStudioPage.tsx (unused legacy)
```

**Justification**:

- `DesignStudioPage.tsx` exists in both root and `src/pages/` - remove root duplicate
- `EnhancedTransformStudioPage.tsx` - legacy page, replaced by `StudioHomePage.tsx`
- Routes in App.tsx show `DesignStudioPage` is at `/dashboard/studio-legacy` (fallback only)

---

### Frontend - Phase Documentation (Consolidate) (15+ files)

**Reason**: Too many phase-specific docs, consolidate into production docs

**Files to Remove**:

```
frontend/PHASE_1_COMPLETE.md
frontend/PHASE_2_COMPLETE.md
frontend/PHASE_3_COMPLETE.md
frontend/PHASE_3_INTEGRATION_COMPLETE.md
frontend/PHASE_3_POLISH_COMPLETE.md
frontend/PHASE_3_VISUAL_SUMMARY.md
frontend/PHASE4_COMPLETE_SUMMARY.md
frontend/PHASE4_INTEGRATION_COMPLETE.md
frontend/BEFORE_AFTER_COMPARISON.md
frontend/CLEANUP_SUMMARY.md
frontend/PDF_EXPORT_COMPLETE.md
frontend/STORYBOOK_SETUP.md (if Storybook not implemented)
```

**Keep**:

```
frontend/README.md (update with production info)
frontend/COMPONENT_LIBRARY.md
frontend/MIGRATION_GUIDE.md
frontend/PHASE2_SUMMARY.md (rename to REFACTORING_SUMMARY.md)
frontend/PHASE2_TESTING_CHECKLIST.md (rename to TESTING_CHECKLIST.md)
frontend/E2E_TESTING_CHECKLIST.md
frontend/ARCHITECTURE.md
frontend/APPLICATION_FLOW.md
```

---

### Backend - Test Files (30+ files)

**Reason**: Development test files not needed in production

**Files to Remove**:

```
backend/test_*.py (all test_*.py files in root)
backend/accuracy_dashboard.py
backend/analyze_transformations.py
backend/analyze_workflows.py
backend/check_db.py
backend/check_sessions.py
backend/validate_results.py
backend/verify_prompts_integration.py
backend/view_execution_log.py
backend/view_logs.py
backend/test_generated_image.png
backend/test_transformation_response.json
```

**Keep**:

```
backend/tests/ (organized test suite)
```

---

### Backend - Execution Logs (70+ files)

**Reason**: Development logs not needed in production

**Action**: Clear `backend/execution_logs/` directory
**Note**: Keep the directory structure, add `.gitignore` to exclude `*.jsonl` files

---

### Backend - Generated Images (Development)

**Reason**: Development-generated images

**Action**: Clear `backend/generated_images/` directory (except structure)
**Note**: Keep directory, add `.gitignore`

---

### Backend - Uploads (Development)

**Reason**: Development uploads

**Action**: Clear `backend/uploads/` directory
**Note**: Keep directory, add `.gitignore`

---

### Backend - Database Files (Development)

**Reason**: Development database

**Files**:

```
backend/homerview_ai.db
backend/error_trace.log
```

**Note**: Add to `.gitignore`, will be recreated on startup

---

### Root - Phase Documentation (20+ files)

**Reason**: Consolidate development phase docs

**Files to Remove**:

```
COMPLETE_PHASE_AUDIT.md
PHASE3_PHASE4_TESTING_GUIDE.md
PHASE4_AUDIT_FINDINGS.md
PHASE4_PROGRESS.md
PHASE4_SMART_PLANNER_PROGRESS.md
SCROLLABILITY_FIX_COMPLETE.md
STUDIO_COMPLETE.md
STUDIO_PHASE1_COMPLETE.md
STUDIO_PHASE2_COMPLETE.md
STUDIO_PHASE3_COMPLETE.md
STUDIO_TEST_GUIDE.md
TRANSFORM_STUDIO_IMPROVEMENTS.md
TRANSFORM_STUDIO_POLISH_COMPLETE.md
UI_COMPONENT_REFERENCE.md (duplicate of COMPONENT_LIBRARY.md)
UI_REDESIGN_RESEARCH_PLAN.md
UI_UNIFICATION_COMPLETE.md
```

**Keep & Update**:

```
README.md (main project readme)
QUICKSTART.md (update for production)
ARCHITECTURE.md (update with final architecture)
PRODUCT.md (product vision)
STUDIO_TRANSFORMATION_STRATEGY.md (core strategy doc)
CONTRIBUTING.md
CHANGELOG.md (update with final changes)
```

---

### Docs - Archive Old Docs

**Reason**: Many docs are outdated or redundant

**Action**: Move to `docs/archive/` (already exists):

```
docs/DESIGN_STUDIO.md (legacy)
docs/DESIGN_STUDIO_API.md (legacy)
docs/GEMINI_2.5_VIDEO_DASHBOARD_PLAN.md (not implemented)
docs/VIDEO_ANALYSIS_QUICKSTART.md (not implemented)
docs/VIDEO_INTEGRATION_GUIDE.md (not implemented)
docs/IMPLEMENTATION_PLAN.md (completed)
docs/VALIDATION_PLAN.md (completed)
```

**Keep & Update**:

```
docs/README.md
docs/API_REFERENCE.md
docs/API_EXAMPLES.md
docs/DATABASE_SCHEMA.md
docs/DEPLOYMENT.md
docs/DEPLOYMENT_GUIDE.md
docs/LOCAL_DEVELOPMENT_GUIDE.md
docs/SETUP_API_KEYS.md
docs/TESTING.md
docs/ADK_AGENTS.md
docs/ADK_SESSION_MANAGEMENT.md
docs/STUDIO_API_QUICK_REFERENCE.md
docs/DOCUMENTATION_INDEX.md (update)
```

---

## 📁 Recommended New Structure

### Production Documentation

```
/
├── README.md (main project overview)
├── QUICKSTART.md (getting started guide)
├── ARCHITECTURE.md (system architecture)
├── CHANGELOG.md (version history)
├── CONTRIBUTING.md (contribution guidelines)
├── PRODUCT.md (product vision)
└── PRODUCTION_CLEANUP_PLAN.md (this file)
```

### Frontend Documentation

```
frontend/
├── README.md (frontend-specific)
├── ARCHITECTURE.md (frontend architecture)
├── COMPONENT_LIBRARY.md (component reference)
├── MIGRATION_GUIDE.md (integration guide)
├── REFACTORING_SUMMARY.md (Phase 2 summary)
├── TESTING_CHECKLIST.md (testing guide)
└── E2E_TESTING_CHECKLIST.md (E2E tests)
```

### Backend Documentation

```
backend/
├── DATABASE.md (database schema)
└── TEST_COMPREHENSIVE_ENDPOINT.md (API testing)
```

### Docs Directory

```
docs/
├── README.md (docs index)
├── API_REFERENCE.md
├── DEPLOYMENT_GUIDE.md
├── LOCAL_DEVELOPMENT_GUIDE.md
├── SETUP_API_KEYS.md
└── archive/ (old/deprecated docs)
```

---

## 📊 Cleanup Summary

### Files to Remove: ~70 files

- Frontend backups: 2
- Frontend unused pages: 2
- Frontend phase docs: 15
- Backend test files: 30
- Root phase docs: 20
- Docs to archive: 6

### Directories to Clear (keep structure):

- `backend/execution_logs/` (~70 .jsonl files)
- `backend/generated_images/` (development images)
- `backend/uploads/` (development uploads)

### Files to Rename:

- `frontend/PHASE2_SUMMARY.md` → `frontend/REFACTORING_SUMMARY.md`
- `frontend/PHASE2_TESTING_CHECKLIST.md` → `frontend/TESTING_CHECKLIST.md`

### Total Space Saved: ~50-100 MB (mostly logs and images)

---

## ✅ Verification Checklist

After cleanup, verify:

- [ ] All routes in `App.tsx` still work
- [ ] TypeScript compiles with no errors (`npx tsc --noEmit`)
- [ ] Production build succeeds (`npm run build`)
- [ ] All API endpoints functional
- [ ] Studio → Guide flow works
- [ ] Chat, Community, Contractors pages load
- [ ] No broken imports
- [ ] Documentation is up-to-date

---

## � Component Audit Results

### Frontend Components - All KEEP (Production-Ready)

**Studio Components** (`frontend/src/components/studio/`):

- ✅ WorkflowSelector.tsx - KEEP (core feature)
- ✅ ImageUploadZone.tsx - KEEP (core feature)
- ✅ WorkflowParameterPanel.tsx - KEEP (core feature)
- ✅ ResultsDisplay.tsx - KEEP (core feature)
- ✅ StudioSkeletons.tsx - KEEP (Phase 2 component)
- ✅ index.ts - KEEP (barrel export)

**Guide Components** (`frontend/src/components/guide/`):

- ✅ ProjectTypeSelector.tsx - KEEP (core feature)
- ✅ PromptEditor.tsx - KEEP (core feature)
- ✅ GenerationControls.tsx - KEEP (core feature)
- ✅ GuideResultsViewer.tsx - KEEP (core feature)
- ✅ StudioImportBanner.tsx - KEEP (core feature)
- ✅ GuideSkeletons.tsx - KEEP (Phase 2 component)
- ✅ index.ts - KEEP (barrel export)

**Shared Components** (`frontend/src/components/shared/`):

- ✅ Toast.tsx - KEEP (Phase 2 component)
- ✅ Modal.tsx - KEEP (Phase 2 component)
- ✅ Breadcrumb.tsx - KEEP (Phase 2 component)
- ✅ EmptyState.tsx - KEEP (Phase 2 component)
- ✅ ErrorBoundary.tsx - KEEP (Phase 2 component)
- ✅ Skeletons.tsx - KEEP (Phase 2 component)
- ✅ Button.tsx - KEEP (shared UI)
- ✅ ImageUpload.tsx - KEEP (shared UI)
- ✅ LoadingState.tsx - KEEP (shared UI)
- ✅ FloatingChatButton.tsx - KEEP (shared UI)
- ✅ USAGE_EXAMPLES.md - KEEP (documentation)
- ✅ SKELETON_USAGE.md - KEEP (documentation)
- ✅ index.ts - KEEP (barrel export)

**Other Component Directories** - All KEEP:

- ✅ `components/adk/` - KEEP (ADK integration)
- ✅ `components/analysis/` - KEEP (analysis features)
- ✅ `components/auth/` - KEEP (authentication)
- ✅ `components/chat/` - KEEP (chat feature)
- ✅ `components/contractors/` - KEEP (contractors feature)
- ✅ `components/design-studio/` - KEEP (legacy studio, fallback)
- ✅ `components/diy/` - KEEP (DIY guide components)
- ✅ `components/layout/` - KEEP (app layout)
- ✅ `components/modals/` - KEEP (modal components)
- ✅ `components/plan/` - KEEP (project planning)
- ✅ `components/products/` - KEEP (product features)
- ✅ `components/sidebar/` - KEEP (sidebar components)
- ✅ `components/transform/` - KEEP (transformation features)
- ✅ `components/transformation/` - KEEP (transformation features)
- ✅ `components/ui/` - KEEP (UI components)
- ✅ `components/widgets/` - KEEP (widget components)

**Pages** - Review:

- ✅ ChatStudioPage.tsx - KEEP (primary chat route)
- ✅ CommunityPage.tsx - KEEP (community feature)
- ✅ ComponentShowcasePage.tsx - KEEP (component demo)
- ✅ DashboardPage.tsx - KEEP (legacy chat fallback)
- ✅ DesignStudioPage.tsx - KEEP (legacy studio fallback)
- ❌ EnhancedTransformStudioPage.tsx - REMOVE (unused)
- ✅ ExplorePage.tsx - KEEP (explore feature)
- ✅ GalleryPage.tsx - KEEP (gallery feature)
- ✅ JobsPage.tsx - KEEP (contractors feature)
- ✅ StudioHomePage.tsx - KEEP (primary studio route)
- ✅ UnifiedProjectPlanPage.tsx - KEEP (DIY guide route)

---

### Backend API Routers - All KEEP

**Core Routers**:

- ✅ `api/main.py` - KEEP (FastAPI app)
- ✅ `api/adk_router.py` - KEEP (ADK endpoints)
- ✅ `api/studio_router.py` - KEEP (Studio API)
- ✅ `api/compat_router.py` - KEEP (Guide API with Studio import)
- ✅ `api/unified_project_plan.py` - KEEP (Unified Intelligence)
- ✅ `api/chat_router.py` - KEEP (Chat API)
- ✅ `api/gallery_router.py` - KEEP (Gallery API)
- ✅ `api/design_router.py` - KEEP (Design & Community)
- ✅ `api/project_router.py` - KEEP (Project management)
- ✅ `api/upload_router.py` - KEEP (File uploads)
- ✅ `api/image_router.py` - KEEP (Image generation)
- ✅ `api/plumbing_router.py` - KEEP (Plumbing diagnostic)
- ✅ `api/materials_router.py` - KEEP (Materials)
- ✅ `api/sourcing_router.py` - KEEP (Product sourcing)
- ✅ `api/pdf_router.py` - KEEP (PDF generation)
- ✅ `api/step_images_router.py` - KEEP (Step images)
- ✅ `api/session_router.py` - KEEP (Session management)
- ✅ `api/auth_router.py` - KEEP (Authentication)
- ✅ `api/health.py` - KEEP (Health check)
- ✅ `api/streaming_utils.py` - KEEP (SSE streaming)

**Services** - All KEEP (core business logic)

**ADK Agents** - All KEEP (AI agents)

**Models** - All KEEP (data models)

---

### Environment & Config Files - All KEEP

**Frontend**:

- ✅ package.json
- ✅ vite.config.ts
- ✅ tailwind.config.cjs
- ✅ tsconfig.json
- ✅ index.html
- ✅ Dockerfile
- ✅ nginx.conf
- ✅ cloudbuild.yaml

**Backend**:

- ✅ requirements.txt
- ✅ requirements.prod.txt
- ✅ config.py
- ✅ adk_config.py
- ✅ db_config.py
- ✅ Dockerfile
- ✅ Dockerfile.prod
- ✅ alembic.ini

**Root**:

- ✅ docker-compose.yml
- ✅ docker-compose.local.yml
- ✅ start.bat
- ✅ start.ps1

---

## �🚀 Next Steps

1. **Review this plan** - Confirm all files to remove
2. **Create backup** - Git commit before cleanup: `git add . && git commit -m "Pre-cleanup backup"`
3. **Execute cleanup** - Remove files systematically (see execution plan below)
4. **Update docs** - Consolidate and update remaining docs
5. **Verify functionality** - Run full test suite
6. **Update README** - Production-ready documentation
7. **Deploy** - Ready for production launch

---

## 🔧 Cleanup Execution Plan

### Step 1: Create Backup

```bash
git add .
git commit -m "Pre-production cleanup backup - $(date)"
git tag pre-cleanup-backup
```

### Step 2: Remove Frontend Files

```bash
# Backup files
rm frontend/src/pages/StudioHomePage.tsx.backup
rm frontend/src/pages/UnifiedProjectPlanPage.tsx.backup

# Unused pages
rm frontend/DesignStudioPage.tsx
rm frontend/src/pages/EnhancedTransformStudioPage.tsx

# Phase documentation
rm frontend/PHASE_1_COMPLETE.md
rm frontend/PHASE_2_COMPLETE.md
rm frontend/PHASE_3_COMPLETE.md
rm frontend/PHASE_3_INTEGRATION_COMPLETE.md
rm frontend/PHASE_3_POLISH_COMPLETE.md
rm frontend/PHASE_3_VISUAL_SUMMARY.md
rm frontend/PHASE4_COMPLETE_SUMMARY.md
rm frontend/PHASE4_INTEGRATION_COMPLETE.md
rm frontend/BEFORE_AFTER_COMPARISON.md
rm frontend/CLEANUP_SUMMARY.md
rm frontend/PDF_EXPORT_COMPLETE.md

# Rename files
mv frontend/PHASE2_SUMMARY.md frontend/REFACTORING_SUMMARY.md
mv frontend/PHASE2_TESTING_CHECKLIST.md frontend/TESTING_CHECKLIST.md
```

### Step 3: Remove Backend Test Files

```bash
cd backend
rm test_*.py
rm accuracy_dashboard.py
rm analyze_transformations.py
rm analyze_workflows.py
rm check_db.py
rm check_sessions.py
rm validate_results.py
rm verify_prompts_integration.py
rm view_execution_log.py
rm view_logs.py
rm test_generated_image.png
rm test_transformation_response.json
```

### Step 4: Clear Development Data

```bash
# Clear logs (keep directory)
rm backend/execution_logs/*.jsonl

# Clear generated images (keep directory)
rm -rf backend/generated_images/*
mkdir -p backend/generated_images/diy_guides

# Clear uploads (keep directory)
rm backend/uploads/*

# Remove development database
rm backend/homerview_ai.db
rm backend/error_trace.log
```

### Step 5: Remove Root Documentation

```bash
rm COMPLETE_PHASE_AUDIT.md
rm PHASE3_PHASE4_TESTING_GUIDE.md
rm PHASE4_AUDIT_FINDINGS.md
rm PHASE4_PROGRESS.md
rm PHASE4_SMART_PLANNER_PROGRESS.md
rm SCROLLABILITY_FIX_COMPLETE.md
rm STUDIO_COMPLETE.md
rm STUDIO_PHASE1_COMPLETE.md
rm STUDIO_PHASE2_COMPLETE.md
rm STUDIO_PHASE3_COMPLETE.md
rm STUDIO_TEST_GUIDE.md
rm TRANSFORM_STUDIO_IMPROVEMENTS.md
rm TRANSFORM_STUDIO_POLISH_COMPLETE.md
rm UI_COMPONENT_REFERENCE.md
rm UI_REDESIGN_RESEARCH_PLAN.md
rm UI_UNIFICATION_COMPLETE.md
```

### Step 6: Archive Old Docs

```bash
# Move to archive
mv docs/DESIGN_STUDIO.md docs/archive/
mv docs/DESIGN_STUDIO_API.md docs/archive/
mv docs/GEMINI_2.5_VIDEO_DASHBOARD_PLAN.md docs/archive/
mv docs/VIDEO_ANALYSIS_QUICKSTART.md docs/archive/
mv docs/VIDEO_INTEGRATION_GUIDE.md docs/archive/
mv docs/IMPLEMENTATION_PLAN.md docs/archive/
mv docs/VALIDATION_PLAN.md docs/archive/
```

### Step 7: Update .gitignore

```bash
# Add to backend/.gitignore
echo "*.db" >> backend/.gitignore
echo "*.log" >> backend/.gitignore
echo "execution_logs/*.jsonl" >> backend/.gitignore
echo "generated_images/*" >> backend/.gitignore
echo "!generated_images/.gitkeep" >> backend/.gitignore
echo "uploads/*" >> backend/.gitignore
echo "!uploads/.gitkeep" >> backend/.gitignore
echo "__pycache__/" >> backend/.gitignore
echo "venv/" >> backend/.gitignore

# Create .gitkeep files
touch backend/execution_logs/.gitkeep
touch backend/generated_images/.gitkeep
touch backend/uploads/.gitkeep
```

### Step 8: Verify

```bash
# Frontend
cd frontend
npx tsc --noEmit
npm run build

# Backend
cd ../backend
python -m pytest tests/

# Full verification
cd ..
docker-compose up --build
```

---

## 📈 Expected Results

### Before Cleanup:

- **Total Files**: ~500+ files
- **Documentation**: 35+ markdown files
- **Test Files**: 30+ test files
- **Logs**: 70+ execution logs
- **Repository Size**: ~200-300 MB

### After Cleanup:

- **Total Files**: ~430 files
- **Documentation**: 15 essential docs
- **Test Files**: Organized in `tests/` only
- **Logs**: Empty (will regenerate)
- **Repository Size**: ~50-100 MB

### Benefits:

- ✅ Cleaner repository structure
- ✅ Easier onboarding for new developers
- ✅ Faster CI/CD builds
- ✅ Production-ready codebase
- ✅ Clear documentation hierarchy
- ✅ No development artifacts in production
