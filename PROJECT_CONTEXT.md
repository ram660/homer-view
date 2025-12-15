# HomeView AI - Complete Project Context

**Comprehensive project overview for developers, stakeholders, and AI assistants.**

---

## 🎯 Project Mission

**HomeView AI helps homeowners and contractors plan renovations with confidence** by combining:
- AI-powered visual transformation concepts
- Accurate cost estimates with material breakdowns
- Building code compliance validation
- Actionable next steps with retailer links and DIY tutorials

---

## 🏗️ System Architecture

### High-Level Overview

```
┌──────────────────────────────────────────────────────────────┐
│                    Frontend (React)                          │
│              Design Studio UI (Port 3000)                    │
└──────────────┬───────────────────────────────────────────────┘
               │ HTTP/SSE
               ▼
┌──────────────────────────────────────────────────────────────┐
│              Backend (FastAPI - Port 8000)                   │
│                                                              │
│  ┌────────────────┐        ┌─────────────────┐            │
│  │ Design Router  │        │  ADK Router     │            │
│  │ /api/v1/design │        │  /api/v1/adk    │            │
│  └────────┬───────┘        └────────┬────────┘            │
│           │                         │                       │
│           ▼                         ▼                       │
│  ┌─────────────────┐      ┌──────────────────┐            │
│  │ Image Generation│      │ ProjectManager   │            │
│  │    Service      │      │     Agent        │            │
│  └─────────────────┘      └────────┬─────────┘            │
│                                    │                       │
│                    ┌───────────────┼────────────┐         │
│                    │               │            │         │
│           ┌────────▼──┐  ┌────────▼──┐  ┌─────▼──────┐  │
│           │ Intake    │  │Compliance │  │  Design    │  │
│           │ Vision    │  │   Loop    │  │  Studio    │  │
│           │ Agent     │  │  Agent    │  │  Agent     │  │
│           └───────────┘  └───────────┘  └─────┬──────┘  │
│                                               │         │
│                                        ┌──────▼──────┐  │
│                                        │  Sourcing   │  │
│                                        │   Agent     │  │
│                                        └─────────────┘  │
└──────────────┬───────────────────────────────────────────┘
               │
       ┌───────┴────────┐
       │                │
       ▼                ▼
┌──────────────┐  ┌──────────────┐  ┌──────────────┐
│   SQLite     │  │ PostgreSQL   │  │  Firestore   │
│    (Dev)     │  │   (Prod)     │  │ (ADK State)  │
└──────────────┘  └──────────────┘  └──────────────┘
       │                │                    │
       ▼                ▼                    ▼
┌──────────────────────────────────────────────────┐
│              External Services                   │
│  • Gemini 2.0 Flash (vision, text)              │
│  • Imagen 3 / Nano Banana (generation)          │
│  • Google Search (building codes)               │
│  • YouTube Data API (tutorials)                 │
│  • Retailer APIs (Home Depot, Lowe's, Amazon)  │
└──────────────────────────────────────────────────┘
```

---

## 📦 Technology Stack

### Frontend
- **Framework**: React 18 with TypeScript
- **Build Tool**: Vite
- **Styling**: TailwindCSS
- **State Management**: React hooks (useState, useEffect)
- **API Client**: Fetch API with SSE support
- **Canvas**: HTML Canvas API for mask drawing
- **Deployment**: Google Cloud Run or Firebase Hosting

### Backend
- **Framework**: FastAPI (Python 3.11+)
- **AI Framework**: Google Agent Development Kit (ADK)
- **ORM**: SQLAlchemy 2.0+
- **Migrations**: Alembic
- **Task Queue**: Async workers with asyncio
- **Deployment**: Google Cloud Run

### Databases
- **Development**: SQLite (file-based, zero-config)
- **Production**: PostgreSQL 15+ (Cloud SQL)
- **ADK Sessions**: Firestore (NoSQL, durable state)

### AI Models
- **Vision Analysis**: Gemini 2.0 Flash
- **Image Generation**: Imagen 3 (high quality), Nano Banana (fast)
- **Text Generation**: Gemini 2.0 Flash
- **Code Execution**: ADK Code Execution
- **Search Grounding**: Google Search API

### DevOps
- **Version Control**: Git + GitHub
- **CI/CD**: GitHub Actions
- **Containerization**: Docker
- **Cloud Platform**: Google Cloud Platform (GCP)
- **Monitoring**: Cloud Logging, Cloud Trace
- **Error Tracking**: Cloud Error Reporting

---

## 🎨 Core Features

### 1. Design Studio (Flagship)
**AI-powered room transformation with spatial analysis**

**Tools**:
- **Generate** 🪄: Full room transformation (6 predefined styles)
- **Paint** 🎨: Mask-based inline editing
- **Erase** 🧹: Remove objects with context-aware inpainting
- **Compare** ⇄: Before/after slider view

**Capabilities**:
- Automatic dimension extraction (room width, length, ceiling height)
- Object detection (furniture, fixtures, appliances)
- Material identification (flooring, walls, countertops)
- Cost estimation with Bill of Materials
- Product links to retailers (Home Depot, Lowe's, Amazon)
- DIY tutorial recommendations (YouTube)

**Technical Implementation**:
- Frontend: `frontend/src/pages/DesignStudioPage.tsx`
- Backend Agent: `backend/adk_agents/design_studio_agent.py`
- API Endpoint: `/api/v1/design/transform` (SSE), `/api/v1/design/studio` (JSON)
- Image Generation: Imagen 3, Nano Banana
- Vision Analysis: Gemini 2.0 Flash

**Status**: ✅ Production-ready, fully documented

---

### 2. ADK Agent Workflows
**Hub-and-spoke agent architecture for complete renovation planning**

**Agents**:

#### ProjectManagerAgent (Hub)
- Central orchestrator
- Routes tasks to specialized agents
- Manages workflow state
- Handles errors and retries

#### IntakeVisionAgent (Spoke 1)
- Multimodal image analysis
- Dimension extraction using reference objects
- Hazard detection (asbestos, lead paint, mold)
- Room classification and condition assessment
- **ADK Features**: Context Caching (97% cost reduction)

#### ComplianceLoopAgent (Spoke 2)
- Building code validation
- Recursive checking until compliant
- Real-time code lookup via Google Search
- Citation tracking to official sources
- **ADK Features**: Google Search Grounding (zero hallucinations)

#### DesignStudioAgent (Spoke 3)
- Parallel visual + material generation
- Two sub-agents: Visualizer (images) + Specifier (BOM)
- Code execution for accurate material calculations
- **ADK Features**: Parallel Execution (50% faster), Code Execution

#### SourcingAgent (Spoke 4)
- Multi-vendor price comparison
- A2A protocol for vendor APIs
- HITL confirmations for purchases >$100
- Order placement and tracking
- **ADK Features**: A2A Protocol (in progress), HITL Confirmations

**Status**: ✅ 4 agents active, 1 in progress (SourcingAgent A2A)

---

### 3. Centralized Prompt Management
**Single source of truth for all AI prompts**

**Architecture**:
- File: `backend/config/prompts_config.py`
- Pattern: PromptTemplate dataclass with metadata
- Categories: 9 (IntakeVision, VisualTransformation, Compliance, etc.)
- Total Prompts: 20+

**Benefits**:
- Edit prompts in one place, affect all agents
- Type-safe access with autocomplete
- Version control for prompt changes
- Easy A/B testing
- Metadata tracking (model, temperature, description)

**Status**: ✅ Production-ready, 37 tests passing

---

### 4. Execution Logging & Analytics
**Comprehensive logging for debugging and optimization**

**Tables**:
- `execution_logs`: Agent actions, prompts, responses
- `workflow_metrics`: Workflow performance
- `ai_performance_metrics`: API usage and costs
- `error_logs`: Error tracking

**Use Cases**:
- Debug failed workflows
- Optimize prompt performance
- Track API costs
- Analyze user behavior
- Improve agent accuracy

**Status**: ✅ Production-ready, integrated with all agents

---

## 📊 Database Schema

### Core Tables (8 total)

1. **users** - User accounts (id, email, subscription_tier)
2. **projects** - Renovation projects (title, budget, status)
3. **images** - Uploaded photos (file_path, dimensions, storage_type)
4. **transformations** - Design Studio results (style, metadata, cost_estimate)
5. **execution_logs** - Agent execution trail (session_id, agent_name, action, data)
6. **workflow_metrics** - Performance tracking (duration, success, error_category)
7. **ai_performance_metrics** - Model usage (tokens, cost, execution_time)
8. **error_logs** - Error tracking (error_type, stack_trace, severity)

### Firestore Collections

1. **sessions** - ADK workflow state (project_state, status, timestamps)
2. **approvals** - HITL approval requests (items, total_cost, status)

**See**: [docs/DATABASE_SCHEMA.md](docs/DATABASE_SCHEMA.md) for complete reference

---

## 🔑 Key Design Principles

### 1. Trust Signals
- **Always label estimates as estimates** - Never present guesses as facts
- **Cite sources** - Link to building codes, retailer products, tutorials
- **Show confidence scores** - Spatial analysis includes accuracy confidence
- **Transparent pricing** - Show unit costs, quantities, calculations

### 2. Actionable Outputs
- **Retailer links** - Direct links to buy materials
- **Tutorial links** - YouTube DIY guides for installation
- **Next steps** - Clear action items after each result
- **Cost breakdowns** - Detailed Bill of Materials

### 3. Fast Iteration
- **One-command local dev** - `start.bat` or `start.ps1`
- **Hot reload** - Frontend and backend auto-reload on changes
- **Fast tests** - Unit tests run in <1s each
- **Quick deployments** - Cloud Run deploys in ~3 minutes

### 4. Design Studio First
- **Showcase feature** - Primary user entry point
- **Best UX** - Unified interface with 4 tool modes
- **Most documented** - 50+ page complete guide
- **Highest quality** - Photorealistic transformations

### 5. Pure ADK Architecture
- **No custom orchestration** - Use ADK patterns exclusively
- **Leverage ADK features** - Context caching, code execution, parallel agents
- **Follow ADK best practices** - Session management, error handling
- **Future-proof** - Ready for new ADK features (A2A, HITL)

---

## 📂 Project Structure

```
home-owner/
├── backend/                     # FastAPI backend
│   ├── adk_agents/             # ADK agent implementations
│   │   ├── project_manager.py  # Hub agent
│   │   ├── intake_vision_agent.py
│   │   ├── compliance_loop_agent.py
│   │   ├── design_studio_agent.py
│   │   └── sourcing_agent.py
│   ├── api/                    # FastAPI routers
│   │   ├── main.py            # App entry point
│   │   ├── design_router.py   # Design Studio endpoints
│   │   └── adk_router.py      # ADK workflow endpoints
│   ├── config/                 # Configuration
│   │   └── prompts_config.py  # ⭐ Centralized prompts
│   ├── database/               # Database models & migrations
│   ├── models/                 # SQLAlchemy models
│   ├── services/               # Business logic services
│   ├── tests/                  # Pytest test suite
│   └── requirements.txt        # Python dependencies
│
├── frontend/                   # React frontend
│   ├── src/
│   │   ├── pages/
│   │   │   └── DesignStudioPage.tsx  # ⭐ Design Studio UI
│   │   ├── types/              # TypeScript types
│   │   └── services/           # API client
│   └── package.json            # Node dependencies
│
├── docs/                       # Documentation
│   ├── README.md              # ⭐ Documentation hub
│   ├── DESIGN_STUDIO.md       # Design Studio guide (50 pages)
│   ├── ADK_AGENTS.md          # Agent architecture (40 pages)
│   ├── API_REFERENCE.md       # API docs (35 pages)
│   ├── TESTING.md             # Testing guide (30 pages)
│   ├── DATABASE_SCHEMA.md     # Database reference (60 pages)
│   ├── PROMPT_MANAGEMENT.md   # Prompt system (150 pages)
│   ├── DEPLOYMENT.md          # Deployment guide (40 pages)
│   ├── LOCAL_DEVELOPMENT.md   # Local dev guide (25 pages)
│   └── DOCUMENTATION_INDEX.md # Complete doc index
│
├── scripts/                    # Deployment & utility scripts
├── start.bat                   # ⭐ One-command startup (Windows)
├── start.ps1                   # ⭐ One-command startup (PowerShell)
├── README.md                   # Main project README
├── QUICKSTART.md              # 5-minute setup guide
├── PRODUCT.md                 # Product vision
├── ARCHITECTURE.md            # System architecture
├── CONTRIBUTING.md            # Developer guidelines
├── CHANGELOG.md               # Version history
└── PROJECT_CONTEXT.md         # ⭐ This file
```

---

## 🚀 Quick Start Commands

### Local Development

```powershell
# One-command startup (Windows)
.\start.bat

# PowerShell
.\start.ps1

# Manual (two terminals)
# Terminal 1 - Backend
cd backend
python -m uvicorn api.main:app --reload --port 8000

# Terminal 2 - Frontend
cd frontend
npm run dev
```

### Testing

```powershell
# Backend tests
cd backend
python -m pytest -v

# Specific test file
python -m pytest tests/test_prompts_config.py -v

# Frontend tests
cd frontend
npm test
```

### Database Migrations

```powershell
cd backend

# Create migration
python migrate.py create "Add new feature"

# Run migrations
python migrate.py up

# Rollback
python migrate.py down
```

### Deployment

```bash
# Deploy backend to Cloud Run
gcloud run deploy homeview-backend \
  --source ./backend \
  --region us-central1 \
  --allow-unauthenticated

# Deploy frontend
cd frontend
npm run build
firebase deploy --only hosting
```

---

## 🔗 Important Links

### Production URLs
- Frontend: https://homeview.ai (planned)
- API: https://api.homeview.ai (planned)
- API Docs: https://api.homeview.ai/docs (planned)

### Development URLs
- Frontend: http://localhost:3000
- Backend: http://localhost:8000
- API Docs: http://localhost:8000/docs
- Design Studio: http://localhost:3000/design-studio

### External Services
- Google Cloud Console: https://console.cloud.google.com/
- GitHub Repository: https://github.com/ram660/homer-view
- Gemini API: https://ai.google.dev/
- Firestore Console: https://console.firebase.google.com/

---

## 📈 Project Metrics

### Code Statistics
- **Backend**: ~15,000 lines (Python)
- **Frontend**: ~8,000 lines (TypeScript/React)
- **Documentation**: ~600 pages across 16 core docs
- **Tests**: 37+ test cases (prompts_config), comprehensive coverage
- **Prompts**: 20+ centralized AI prompts

### Performance
- **Transformation Time**: 6-12 seconds (full workflow)
- **API Latency (p95)**: <200ms
- **Image Upload**: Max 10MB, <500ms
- **Database Queries**: <50ms (indexed)
- **Context Caching**: 97% cost reduction

### Costs (Estimated)
- **Gemini API**: $0.05 per transformation (without caching)
- **Gemini API**: $0.001 per transformation (with caching)
- **Imagen 3**: $0.04 per image
- **Nano Banana**: $0.001 per image
- **Cloud Run**: ~$20/month (low traffic)
- **Cloud SQL**: ~$10/month (db-f1-micro)

---

## 🎯 Current Status

### ✅ Production-Ready Features
- Design Studio with 4 tool modes
- Spatial analysis and dimension extraction
- Cost estimation with BOM
- IntakeVisionAgent (multimodal analysis)
- ComplianceLoopAgent (building codes)
- DesignStudioAgent (parallel generation)
- Centralized prompt management (20+ prompts)
- Execution logging and analytics
- Comprehensive documentation (~600 pages)

### 🚧 In Progress
- SourcingAgent A2A integration (multi-vendor pricing)
- HITL workflow (human approval for purchases)
- Multi-room project support

### 📋 Planned
- 3D floor plan generation
- AR preview (mobile app)
- Contractor matching
- Permit application assistance
- Video walkthroughs (360° tours)
- Material swatches (try multiple colors)

**See**: [CHANGELOG.md](CHANGELOG.md) for complete version history

---

## 👥 Team & Roles

### Development Team
- **Backend Developer**: ADK agents, API design, database
- **Frontend Developer**: React UI, Design Studio, user experience
- **DevOps Engineer**: Deployment, monitoring, infrastructure
- **AI/ML Engineer**: Prompt optimization, model selection

### Stakeholders
- **Product Manager**: Vision, roadmap, user stories
- **Designer**: UI/UX, visual design, user research
- **QA Engineer**: Testing, quality assurance

---

## 🆘 Getting Help

### For Developers
1. Check relevant documentation in [docs/](docs/)
2. Review code examples in documentation
3. Search GitHub issues
4. Ask in GitHub Discussions

### For Users
1. Check [QUICKSTART.md](QUICKSTART.md)
2. Review Design Studio guide
3. Open GitHub issue for bugs
4. Contact support (planned)

### For Contributors
1. Read [CONTRIBUTING.md](CONTRIBUTING.md)
2. Review [ARCHITECTURE.md](ARCHITECTURE.md)
3. Check open GitHub issues
4. Join GitHub Discussions

---

## 📝 Documentation

**Complete documentation hub**: [docs/README.md](docs/README.md)

**Essential docs**:
- [QUICKSTART.md](QUICKSTART.md) - 5-minute setup
- [docs/DESIGN_STUDIO.md](docs/DESIGN_STUDIO.md) - Design Studio guide
- [docs/ADK_AGENTS.md](docs/ADK_AGENTS.md) - Agent architecture
- [docs/API_REFERENCE.md](docs/API_REFERENCE.md) - API documentation
- [docs/DATABASE_SCHEMA.md](docs/DATABASE_SCHEMA.md) - Database reference
- [docs/PROMPT_MANAGEMENT.md](docs/PROMPT_MANAGEMENT.md) - Prompt system

---

## 🔐 Security & Privacy

### Security Measures
- Environment variables for all credentials
- SQL injection protection (SQLAlchemy ORM)
- CORS configuration for production
- Firestore security rules
- API rate limiting (planned)
- SSL/TLS for all connections

### Privacy Policy
- User data stored securely in Cloud SQL
- Images stored in GCS with access controls
- Session data encrypted in Firestore
- No third-party data sharing
- GDPR compliance (planned)

---

## 📜 License

**MIT License** - See [LICENSE](LICENSE) for details

---

**Last Updated**: December 14, 2025  
**Project Version**: 2.0.0 (ADK-powered)  
**Documentation Version**: 2.0  
**Maintained by**: HomeView AI Team
