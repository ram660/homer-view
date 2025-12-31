# Quick Start Guide

## 🚀 Starting the Platform

### Option 1: Batch File (Easiest - Windows)

```cmd
start.bat
```

### Option 2: PowerShell

```powershell
.\start.ps1
```

### Option 3: Manual (Two Terminals)

**Terminal 1 - Backend**:

```bash
cd backend
python -m uvicorn api.main:app --reload
```

**Terminal 2 - Frontend**:

```bash
cd frontend
npm run dev
```

## 🌐 Access Points

Once started, open:

- **UI**: http://localhost:3000
- **API Docs**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/health

Note: `homerview-ai-frontend/` exists as a legacy/alternate frontend. The default app used by `start.bat` is `frontend/`.

## 🎯 Try the Features

1. Open http://localhost:3000
2. Click a quick action button:
   - **🚨 Emergency Assessment** → See urgency triage card
   - **🔨 DIY Feasibility** → See difficulty analysis
   - **💰 Validate Quote** → See market comparison
   - **🎨 Design Ideas** → Interactive before/after slider!
3. Or type a message like:
   - "My outlet is sparking"
   - "Can I install this myself?"
   - "Is $3,500 a fair price?"
   - "Show me kitchen designs"

## ⚙️ First Time Setup

Only needed once:

### Backend

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate  # Windows
# or: source .venv/bin/activate  # Mac/Linux
pip install -r requirements.txt
```

### Frontend

```bash
cd frontend
npm install
```

## 🛑 Stopping the Servers

- If using `start.bat` or `start.ps1`: Close the terminal windows
- If running manually: Press `Ctrl+C` in each terminal

## 📝 Features Included

✅ **Emergency Assessment** - Instant safety triage  
✅ **DIY Feasibility** - Difficulty + tools + time estimates  
✅ **Cost Transparency** - Market validation  
✅ **Design Studio** - Interactive transformations  
✅ **AI Chat** - Natural language interface

Enjoy! 🎉
