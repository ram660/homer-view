# HomeView AI - Technical Architecture (Current & Future)

**Date**: December 28, 2024  
**Status**: Validation Phase - Simple Stack, Big Vision

---

## 🏗️ Current Architecture (What's Running Today)

### Backend
```
FastAPI (Python)
├── API Routes
│   ├── /api/auth (JWT authentication)
│   ├── /api/chat (Gemini 2.5 Flash integration)
│   ├── /api/workflows (8 AI workflows)
│   └── /api/images (Nano Banana generation)
├── Services
│   ├── gemini_service.py (AI chat & analysis)
│   ├── image_service.py (Nano Banana)
│   ├── search_service.py (Google Search grounding)
│   └── auth_service.py (User management)
├── Models
│   ├── user.py (User profiles with name, email, phone)
│   ├── conversation.py (Chat history)
│   └── project.py (User projects)
└── Database
    └── SQLite (local) / PostgreSQL (production)
```

### Frontend
```
React + TypeScript + Vite
├── Pages
│   ├── HomePage (marketing)
│   ├── SignUpPage (new user registration)
│   ├── LoginPage (authentication)
│   └── Dashboard
│       ├── ChatStudioPage (AI chat)
│       ├── DesignStudioPage (visualizations)
│       ├── WorkflowsPage (8 workflows)
│       └── GalleryPage (saved projects)
├── Components
│   ├── ui/ (Button, Card, Badge, etc.)
│   └── workflows/ (Workflow-specific components)
└── Styling
    └── Tailwind CSS (Orange + Slate color system)
```

### AI Models (Current)
- **Gemini 2.5 Flash** - Direct API calls (no Vertex AI)
- **Nano Banana** - Image generation API
- **Google Search** - Grounding for real-time data

### Infrastructure (Current)
- **Local Development** - No cloud dependency
- **Simple Deployment** - Docker containers
- **No GCP Services** - Keeping it simple for validation

---

## 🔮 Future Architecture (The Vision)

### Phase 2: Enhanced AI Models

```
AI Model Layer
├── Gemini 2.5 Flash (chat & reasoning)
├── Nano Banana (image generation)
├── SAM2 (Meta) - Object segmentation
│   └── Use case: Identify walls, furniture, fixtures in photos
├── Depth Anything - 3D depth estimation
│   └── Use case: Understand spatial relationships from 2D images
└── Custom Floor Plan Models
    └── Use case: Parse architectural drawings, understand layouts
```

### Phase 3: Digital Twin Architecture

```
Digital Twin System
├── Home Model Service
│   ├── Floor plan parser
│   ├── 3D reconstruction
│   ├── Object catalog (furniture, fixtures, materials)
│   └── Spatial relationship graph
├── Transformation Engine
│   ├── Design variations
│   ├── Material swaps
│   ├── Layout changes
│   └── Cost impact analysis
└── Visualization Service
    ├── 2D renders
    ├── 3D walkthroughs
    └── AR preview (future)
```

### Phase 4: Agentic Microservices on GCP

```
GCP Microservices Architecture
├── API Gateway (Cloud Run)
├── Auth Service (Cloud Run + Firebase Auth)
├── AI Orchestration Service (Cloud Run)
│   ├── Model router (which AI for which task)
│   ├── Multi-model coordination
│   └── Result aggregation
├── Specialized AI Agents
│   ├── Floor Plan Agent (SAM2 + custom models)
│   ├── Design Agent (Gemini + Nano Banana)
│   ├── Cost Agent (Gemini + Search + database)
│   ├── Material Agent (calculations + product search)
│   └── Code Agent (building codes + regulations)
├── Data Services
│   ├── Cloud SQL (PostgreSQL)
│   ├── Cloud Storage (images, floor plans)
│   └── Firestore (real-time data)
├── AI/ML Services
│   ├── Vertex AI (model hosting)
│   ├── Custom model endpoints
│   └── Model monitoring
└── Integration Layer
    ├── Design platform APIs
    ├── Product databases
    └── Building code databases
```

---

## 🧪 What We're Testing (Experimental)

### SAM2 (Segment Anything Model 2)
**Purpose**: Object segmentation in home photos  
**Use Cases**:
- Identify walls, doors, windows in photos
- Segment furniture and fixtures
- Understand room boundaries
- Enable "click to select" interactions

**Status**: 🔬 Testing locally, not in production

### Depth Anything
**Purpose**: 3D depth estimation from 2D images  
**Use Cases**:
- Estimate room dimensions from photos
- Understand spatial relationships
- Generate 3D models from 2D images
- Improve design accuracy

**Status**: 🔬 Testing locally, not in production

### Custom Floor Plan Models
**Purpose**: Understanding architectural drawings  
**Use Cases**:
- Parse PDF floor plans
- Extract room dimensions
- Identify structural elements
- Enable floor plan transformations

**Status**: 🔬 Research phase

---

## 🔄 Migration Path (Simple → Complex)

### Current (Phase 1)
```
User → Frontend → FastAPI → Gemini API → Response
                           → Nano Banana API → Image
```

### Near Future (Phase 2)
```
User → Frontend → FastAPI → Model Router → Gemini
                                         → Nano Banana
                                         → SAM2
                                         → Depth Anything
```

### Long Term (Phase 3-4)
```
User → Frontend → API Gateway → AI Orchestrator → Agent 1 (Floor Plan)
                                                 → Agent 2 (Design)
                                                 → Agent 3 (Cost)
                                                 → Agent 4 (Materials)
                                                 → Agent 5 (Code)
                                ↓
                            Digital Twin DB
                                ↓
                            Aggregated Response
```

---

## 📊 Design Platform Integrations (Future)

### Target Platforms
- **SketchUp** - 3D modeling
- **AutoCAD** - Floor plans
- **Revit** - BIM (Building Information Modeling)
- **Chief Architect** - Home design
- **Sweet Home 3D** - Interior design
- **Planner 5D** - Room planning

### Integration Approach
- Import floor plans from these platforms
- Export designs to these platforms
- Two-way sync (future)
- API-based where available
- File format support where not

---

## 🛡️ Security & Privacy (Current & Future)

### Current
- ✅ JWT authentication
- ✅ Bcrypt password hashing
- ✅ HTTPS in production
- ✅ No data selling

### Future
- 🔮 OAuth2 with major providers
- 🔮 Two-factor authentication
- 🔮 End-to-end encryption for sensitive data
- 🔮 GDPR compliance tools
- 🔮 Data export/deletion on request

---

## 📈 Scalability Plan

### Current Limits
- Single server deployment
- SQLite database (local)
- Direct API calls to AI services
- No caching layer

### Future Improvements
- Horizontal scaling with Cloud Run
- Cloud SQL with read replicas
- Redis caching layer
- CDN for static assets
- Load balancing
- Auto-scaling based on demand

---

**Status**: ✅ Current architecture is simple and working  
**Vision**: 🔮 Future architecture is ambitious but achievable  
**Approach**: 📈 Incremental migration as we validate and grow

