# 🏠 HomeView AI - AI-Powered Home Improvement Platform

**Transform your home with AI-powered design and DIY guidance.**

---

## 🎯 Two Powerful Products

### 1️⃣ Transform Studio

AI-powered room design and transformation

- 🎨 Photorealistic room transformations
- 🔍 Material detection and analysis
- 📊 Before/after comparisons
- ✨ Multiple design variations

### 2️⃣ DIY Guide Generator

Comprehensive AI-powered DIY guides

- 📝 Step-by-step instructions with images
- 🛒 Material lists with supplier links
- 🔧 Tool recommendations with rental options
- 📋 Building code compliance (BC, Canada)
- 🎬 YouTube video tutorials
- 💰 Cost breakdowns (DIY vs Professional)

---

## 🚀 Quick Start

### Prerequisites

- **Node.js** 18+
- **Python** 3.11+
- **Google Gemini API Key**
- **Database**: SQLite (auto) or Postgres (optional)

### 1. Environment Setup

**Backend** - Create `backend/.env`:

```env
GOOGLE_API_KEY=your_gemini_api_key_here
GOOGLE_CLOUD_PROJECT=your_project_id
ENVIRONMENT=local
DATABASE_URL=sqlite:///./homerview_ai.db
```

**Frontend** - Create `frontend/.env`:

```env
VITE_API_URL=http://localhost:8000
```

### 2. Database Setup (First Time)

```bash
cd backend
python migrate.py upgrade
python test_migrations.py  # Verify setup
```

See [`backend/DATABASE_SETUP.md`](backend/DATABASE_SETUP.md) for details.

### 3. Start Development

**Option A: Automated (Windows)**

```powershell
.\start_local.ps1
```

**Option B: Manual**

Backend:

```bash
cd backend
python -m venv venv
.\venv\Scripts\activate  # Windows
pip install -r requirements.txt
uvicorn api.main:app --reload --port 8000
```

Frontend:

```bash
cd frontend
npm install
npm run dev
```

### 3. Access

- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs

---

## 📁 Project Structure

```
home-owner/
├── frontend/                    # React + TypeScript + Vite
│   ├── src/
│   │   ├── components/         # UI components
│   │   ├── pages/              # Main pages
│   │   └── App.tsx             # Main app
│   └── package.json
│
├── backend/                     # Python + FastAPI
│   ├── agents/                 # AI agents
│   ├── api/                    # API routes
│   ├── models/                 # Data models
│   ├── services/               # Business logic
│   │   └── prompt_engine/     # Advanced prompt system
│   └── requirements.txt
│
├── ALL_AI_PROMPTS_REFERENCE.md    # AI prompts documentation
├── PROMPTS_VISUAL_SUMMARY.md      # Visual architecture
├── LOCAL_DEVELOPMENT_GUIDE.md     # Setup guide
└── README.md                       # This file
```

---

## 🛠️ Tech Stack

**Frontend**: React 18, TypeScript, Vite, TailwindCSS  
**Backend**: Python 3.11, FastAPI, Uvicorn  
**AI Models**: Gemini 2.5 Flash, Gemini 3 Pro Image  
**Database**: SQLite (local), PostgreSQL (production)

---

## ✨ Key Features

- **4 Specialized Prompt Modes**: DIY Assembly, Renovation, Technical Repair, Landscaping
- **Multi-image Processing**: Up to 14 reference images
- **Google Search Grounding**: Real-world verification
- **BC Building Code Compliance**: Automatic code verification
- **Cost Estimation**: Real-time pricing
- **YouTube Integration**: Step-specific tutorials
- **Safety-First Design**: Mandatory warnings

---

## 📚 Documentation

### General

- `ALL_AI_PROMPTS_REFERENCE.md` - Complete AI prompts
- `PROMPTS_VISUAL_SUMMARY.md` - Visual architecture
- `LOCAL_DEVELOPMENT_GUIDE.md` - Detailed setup

### Database & Migrations ⭐ NEW

- [`DATABASE_MIGRATION_SUMMARY.md`](DATABASE_MIGRATION_SUMMARY.md) - Overview and benefits
- [`backend/DATABASE_SETUP.md`](backend/DATABASE_SETUP.md) - Complete setup guide
- [`backend/database/README.md`](backend/database/README.md) - Migration commands
- [`backend/MIGRATION_CHECKLIST.md`](backend/MIGRATION_CHECKLIST.md) - Step-by-step checklists
- [`backend/DATABASE_FILES.md`](backend/DATABASE_FILES.md) - File structure reference

### Deployment

- [`DEPLOYMENT.md`](DEPLOYMENT.md) - Cloud Run + Cloud SQL deployment

---

## 🚢 Deployment

**Local**: `.\start_local.ps1` (Windows) or `./start.sh` (Linux/Mac)
**Production**: See [`DEPLOYMENT.md`](DEPLOYMENT.md) for Cloud Run deployment

---

## 📄 License

**Proprietary** - All rights reserved

---

**Built with ❤️ using Google Gemini AI**
