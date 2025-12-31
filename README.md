# HomeView AI

> **Empowering Every Person to Transform Their Home with Complete Confidence**

**AI-Powered Home Improvement** | Gemini 2.0 Flash + Nano Banana Image Generation

---

## 🌟 Our Mission

> _"Turn **complexity into clarity**, **fear into excitement**, and **vision into reality**."_

HomeView AI eliminates the four barriers that block homeowners from confidently tackling home projects:

- ❌ **Knowledge Barrier**: "I don't even know what to Google"
- ❌ **Trust Barrier**: Conflicting advice from YouTube, Reddit, forums
- ❌ **Cost Barrier**: $100-150 contractor diagnosis fees
- ❌ **Time Barrier**: Days waiting for forum responses

**Our Solution**: Instant AI-powered diagnosis, single trusted answers, and complete project clarity—all in 5 minutes instead of 5-10 hours of research.

---

## 🎯 What is HomeView AI?

HomeView AI is an **AI-powered platform** that helps homeowners **see, understand, and transform** their homes with complete confidence.

### The Three Pillars

**1. SEE** - Visualize What's Possible

- 🎨 **Nano Banana Image Generation**: Photorealistic renovation visualizations
- See your project before spending a dime

**2. UNDERSTAND** - Get Intelligent Analysis

- 🧠 **Gemini 2.0 Flash**: Advanced multimodal AI for instant diagnosis
- 📐 **Smart Analysis**: Dimensions, materials, code compliance
- 💰 **Cost Estimation**: Real pricing, precise material lists

**3. TRANSFORM** - Execute with Confidence

- ✅ **8 AI Workflows**: Complete home improvement toolkit
- 🛒 **Smart Sourcing**: Multi-vendor price comparison
- 📊 **DIY Ratings**: Know when to DIY vs. hire a pro

---

## 🛠️ The 8 AI Workflows

Your complete platform for home transformation:

1. **Material Calculator** - Eliminate waste with precise calculations
2. **Design Studio** - AI-generated visualizations (Nano Banana)
3. **Cost Estimator** - Budget with confidence, real pricing
4. **Code Checker** - Stay compliant, avoid costly mistakes
5. **DIY Rater** - Match projects to your skill level
6. **Smart Sourcing** - Find best prices across retailers
7. **Buyer Report** - Evaluate properties with AI insights
8. **Space Filler** - Transform empty spaces

---

## 🏗️ Architecture

Built with **Google Gemini and Nano Banana** with a hub-and-spoke agent pattern:

```
┌─────────────────────────────────────────┐
│     Frontend (React + TypeScript)       │
│         Design Studio UI                │
└──────────────┬──────────────────────────┘
               │ SSE/HTTP
               ▼
┌─────────────────────────────────────────┐
│      FastAPI Backend (:8000)            │
│   /api/v1/design/* | /api/v1/adk/*     │
└──────────────┬──────────────────────────┘
               │
               ▼
┌─────────────────────────────────────────┐
│      ProjectManagerAgent (Hub)          │
└──┬────────┬────────┬────────┬───────────┘
   │        │        │        │
   ▼        ▼        ▼        ▼
┌──────┐┌────────┐┌────────┐┌─────────┐
│Intake││Compli- ││Design  ││Sourcing │
│Vision││ance    ││Studio  ││Agent    │
│Agent ││Loop    ││Agent   ││(A2A)    │
└──────┘└────────┘└────────┘└─────────┘
```

**AI Features**:

- ✅ Multimodal Input (text + images)
- ✅ Google Search Grounding (zero hallucinations)
- ✅ Context Caching (97% cost reduction)
- ✅ Code Execution (accurate calculations)
- ✅ Parallel Agents (50% faster)
- ✅ Agent-to-Agent (A2A vendor network)
- ✅ HITL Confirmations (human approval)
- ✅ Firestore Persistence (durable sessions)

---

## 🚀 Quick Start

### One-Command Setup (Windows)

```powershell
.\scripts\start.ps1
```

This starts both backend (port 8000) and frontend (port 3000).

### Manual Setup

#### Prerequisites

- Python 3.11+
- Node.js 18+
- Google Cloud account with Gemini API access

#### Backend

```powershell
cd backend

# Create virtual environment
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env: Add GEMINI_API_KEY, GCP_PROJECT_ID

# Run server
python -m uvicorn api.main:app --reload --host 127.0.0.1 --port 8000
```

#### Frontend

```powershell
cd frontend

# Install dependencies
npm install

# Run dev server
npm run dev
```

**Access**:

- Frontend: http://localhost:3000
- API Docs: http://localhost:8000/docs
- Design Studio: http://localhost:3000/design-studio
- Comprehensive Analysis: http://localhost:3000/analysis

---

## ⭐ NEW: Comprehensive Room Analysis

### 500+ Fields Per Image

Upload room photos and get detailed AI analysis:

- **Dimensions** (50+ fields): Room measurements, ceiling height, floor area
- **Objects** (30-50 detected): Furniture, fixtures, appliances with condition & value
- **Materials** (10-20 cataloged): Surfaces with Benjamin Moore/Sherwin-Williams paint matches
- **Colors** (7 dominant): Hex codes, RGB values, paint brand matches
- **Hazards** (100+ categories): Safety issues by severity (CRITICAL/HIGH/MODERATE/LOW)
- **Opportunities**: Renovation projects with ROI, cost, time estimates
- **Storage**: Auto-saves 89+ rows to database per analysis

### Frontend Integration (Complete) ✅

```typescript
// 1. Use the hook
import { useComprehensiveAnalysis } from "./hooks/useComprehensiveAnalysis";

const { analyze, analysis, isLoading } = useComprehensiveAnalysis();

// 2. Call API
await analyze(images, { room_type: "kitchen" });

// 3. Display results
<ComprehensiveAnalysisView analysis={analysis} />;
```

**Features**:

- Type-safe TypeScript integration
- React hook with loading states
- Beautiful UI components
- Context caching (97% cost reduction)
- Database persistence (89+ rows per analysis)

---

## 📖 Documentation

**📚 [Complete Documentation Hub](docs/README.md)** - Master index of all documentation

### Quick Start

| Document                                                                 | Description                          |
| ------------------------------------------------------------------------ | ------------------------------------ |
| **[START_HERE.md](START_HERE.md)**                                       | **Start here - your entry point**    |
| **[docs/gemini/QUICK_START_GUIDE.md](docs/gemini/QUICK_START_GUIDE.md)** | 5-minute setup guide                 |

### Product & Vision

| Document                                                                       | Description                                  |
| ------------------------------------------------------------------------------ | -------------------------------------------- |
| **[PRODUCT_VISION_REALITY.md](PRODUCT_VISION_REALITY.md)**                     | Product vision, current state, and roadmap   |
| **[TECHNICAL_ARCHITECTURE_REALITY.md](TECHNICAL_ARCHITECTURE_REALITY.md)**     | Technical architecture and migration path    |
| **[MESSAGING_QUICK_REFERENCE.md](MESSAGING_QUICK_REFERENCE.md)**               | Approved messaging and brand voice           |
| **[docs/development/PRODUCT.md](docs/development/PRODUCT.md)**                 | Product principles and strategy              |

### Architecture & Development

| Document                                                                       | Description                                  |
| ------------------------------------------------------------------------------ | -------------------------------------------- |
| **[docs/architecture/UNIFIED_SYSTEM_README.md](docs/architecture/UNIFIED_SYSTEM_README.md)** | Complete unified system documentation |
| **[docs/architecture/ADK_AGENTS.md](docs/architecture/ADK_AGENTS.md)**         | Agent architecture and workflows             |
| **[docs/architecture/DESIGN_STUDIO.md](docs/architecture/DESIGN_STUDIO.md)**   | Complete Design Studio guide                 |
| **[docs/architecture/ARCHITECTURE.md](docs/architecture/ARCHITECTURE.md)**     | System architecture overview                 |
| **[docs/development/LOCAL_DEVELOPMENT_GUIDE.md](docs/development/LOCAL_DEVELOPMENT_GUIDE.md)** | Local dev setup and tips      |
| **[docs/development/CONTRIBUTING.md](docs/development/CONTRIBUTING.md)**       | Developer guidelines                         |
| **[docs/development/CHANGELOG.md](docs/development/CHANGELOG.md)**             | Version history                              |

### API & Backend

| Document                                                                 | Description                          |
| ------------------------------------------------------------------------ | ------------------------------------ |
| **[docs/backend/API_REFERENCE.md](docs/backend/API_REFERENCE.md)**       | All API endpoints with examples      |
| **[docs/backend/API_EXAMPLES.md](docs/backend/API_EXAMPLES.md)**         | Real-world usage examples            |
| **[docs/backend/DATABASE_SCHEMA.md](docs/backend/DATABASE_SCHEMA.md)**   | Complete database schema reference   |
| **[docs/backend/DATABASE.md](docs/backend/DATABASE.md)**                 | Database setup and migrations        |
| **[docs/backend/PROMPT_MANAGEMENT.md](docs/backend/PROMPT_MANAGEMENT.md)** | Centralized prompt system          |

### Deployment

| Document                                                                 | Description                          |
| ------------------------------------------------------------------------ | ------------------------------------ |
| **[docs/deployment/DEPLOYMENT_GUIDE.md](docs/deployment/DEPLOYMENT_GUIDE.md)** | Local, Docker, Google Cloud Run deployment |
| **[docs/deployment/DEPLOYMENT.md](docs/deployment/DEPLOYMENT.md)**       | Production deployment guide          |

### Testing

| Document                                                                 | Description                          |
| ------------------------------------------------------------------------ | ------------------------------------ |
| **[docs/development/TESTING.md](docs/development/TESTING.md)**           | Testing strategy and commands        |

---

## 🎨 Design Studio

The flagship feature for visual renovation planning.

### Tools

- **Generate** 🪄: Full room transformation with 6 predefined styles
- **Paint** 🎨: Mask-based inline editing for specific areas
- **Erase** 🧹: Remove objects while maintaining spatial coherence
- **Compare** ⇄: Before/after slider view

### Capabilities

1. **Spatial Analysis**: Auto-extract room dimensions, detect room type
2. **Object Detection**: Identify furniture, fixtures, and materials
3. **Cost Estimation**: Generate Bill of Materials with pricing
4. **Product Links**: Direct links to retailers (Home Depot, Lowe's, Amazon)
5. **Tutorial Links**: Curated YouTube DIY guides

### API Endpoints

```bash
# Simple transformation (SSE stream)
POST /api/v1/design/transform
  - image: File
  - style: "modern" | "rustic" | "coastal" | "industrial" | "traditional" | "scandinavian"
  - user_prompt: string (optional)

# Advanced studio (JSON)
POST /api/v1/design/studio
  - prompt: string
  - original_image: File (optional)
  - mask: File (optional)
  - reference_0, reference_1: File (optional)
  - creativity: 0.0-1.0
```

See **[docs/DESIGN_STUDIO.md](docs/DESIGN_STUDIO.md)** for complete guide.

---

## 🤖 ADK Agents

### Project Manager (Hub)

Central orchestrator that routes tasks to specialized agents.

**Workflow**:

1. User submits renovation request
2. Routes to IntakeVisionAgent → ComplianceLoopAgent → DesignStudioAgent → SourcingAgent
3. Aggregates results into complete project plan
4. Returns to user with cost estimate and timeline

### Spoke Agents

#### 1. Intake Vision Agent

- **Purpose**: Multimodal image analysis
- **Input**: Room photos + user prompt
- **Output**: Dimensions, hazards, room type, condition
- **ADK Features**: Context Caching (97% cost savings)

#### 2. Compliance Loop Agent

- **Purpose**: Building code validation
- **Input**: Project dimensions + location
- **Output**: Compliance checklist with citations
- **ADK Features**: Google Search Grounding (zero hallucinations)

#### 3. Design Studio Agent

- **Purpose**: Visual + material generation
- **Sub-Agents**: Visualizer (images) + Specifier (BOM)
- **Output**: Design artifacts + Bill of Materials
- **ADK Features**: Parallel Execution (50% faster), Code Execution (accurate math)

#### 4. Sourcing Agent

- **Purpose**: Multi-vendor price comparison
- **Input**: Bill of Materials
- **Output**: Best prices + purchase links
- **ADK Features**: A2A Protocol (vendor APIs), HITL Confirmations (purchases >$100)

See **[docs/ADK_AGENTS.md](docs/ADK_AGENTS.md)** for architecture details.

---

## 🧪 Testing

```powershell
# Backend tests
cd backend
python -m pytest -v

# Frontend tests
cd frontend
npm test

# Coverage reports
python -m pytest --cov=. --cov-report=html
npm run test:coverage
```

See **[docs/TESTING.md](docs/TESTING.md)** for comprehensive testing guide.

---

## 🚢 Deployment

### Local Development

```powershell
.\scripts\start.ps1  # Starts backend + frontend
```

### Production (Google Cloud Run)

```bash
# Deploy backend
gcloud run deploy homerview-backend \
  --source ./backend \
  --region us-central1 \
  --allow-unauthenticated \
  --set-env-vars GEMINI_API_KEY=$GEMINI_API_KEY

# Deploy frontend
gcloud run deploy homerview-frontend \
  --source ./frontend \
  --region us-central1 \
  --allow-unauthenticated
```

See **[docs/DEPLOYMENT.md](docs/DEPLOYMENT.md)** for detailed production setup.

---

## 💰 Cost Optimization

### With ADK Context Caching

Traditional approach (no caching):

- Room analysis per session: $0.05
- At 10,000 sessions/year: **$500**

With ADK Context Caching:

- First analysis: $0.05
- Cached analyses (1 hour TTL): $0.0005
- At 10,000 sessions/year: **~$15** (97% savings)

### Multi-Vendor Pricing (A2A)

- Average savings: 10-15% on materials
- Example: Save $150 on a $1,000 kitchen renovation
- Customers get best prices automatically

---

## 🤝 Contributing

We welcome contributions! Please follow these guidelines:

1. **Read**: [CONTRIBUTING.md](CONTRIBUTING.md) and [ARCHITECTURE.md](ARCHITECTURE.md)
2. **Setup**: Follow [docs/LOCAL_DEVELOPMENT.md](docs/LOCAL_DEVELOPMENT.md)
3. **Test**: Run full test suite before submitting PR
4. **Document**: Update relevant docs if adding features

### Development Principles

- Pure ADK architecture (no custom orchestration)
- Design Studio first (showcase feature)
- Trust signals (label estimates, cite sources)
- Fast iteration (one-command local dev)

---

## 📊 Project Status

**Current Version**: 2.0.0 (ADK-powered)

**Completed**:

- ✅ Design Studio with 4 tool modes
- ✅ Spatial analysis and cost estimation
- ✅ ADK agent architecture (hub-and-spoke)
- ✅ SQLite + PostgreSQL + Firestore persistence
- ✅ SSE streaming for real-time updates
- ✅ Comprehensive documentation

**In Progress**:

- 🚧 A2A vendor integration (Home Depot, Lowe's)
- 🚧 HITL approval workflow
- 🚧 Multi-room project support

**Planned**:

- 📋 3D floor plan generation
- 📋 AR preview (mobile app)
- 📋 Contractor matching
- 📋 Permit application assistance

---

## 📄 License

MIT License - see [LICENSE](LICENSE) for details.

---

## 🙏 Acknowledgments

Built with:

- [Google Agent Development Kit (ADK)](https://github.com/google/agent-development-kit)
- [Gemini API](https://ai.google.dev/)
- [FastAPI](https://fastapi.tiangolo.com/)
- [React](https://react.dev/)
- [Firestore](https://firebase.google.com/docs/firestore)

---

## 📞 Support

- **Documentation**: Start with [docs/README.md](docs/README.md)
- **Issues**: Open a [GitHub Issue](https://github.com/ram660/homer-view/issues)
- **Discussions**: [GitHub Discussions](https://github.com/ram660/homer-view/discussions)

---

**Last Updated**: December 31, 2024
**Version**: 2.0.0
