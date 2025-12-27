# 🏠 HomeView AI - Local Testing Guide

This guide will help you run HomeView AI locally for testing before deploying to Cloud Run.

---

## 📋 Prerequisites

### 1. Environment Setup

Make sure you have `backend/.env` file with required variables:

```bash
# Required
GEMINI_API_KEY=your-gemini-api-key-here
GCP_PROJECT_ID=your-gcp-project-id

# Optional (for local development)
ENVIRONMENT=local
```

### 2. Dependencies Installed

**Backend:**
```bash
cd backend
pip install -r requirements.txt
```

**Frontend:**
```bash
cd frontend
npm install
```

---

## 🚀 Quick Start

### Option 1: Simple Startup (Recommended)

Run the simple startup script that opens separate terminal windows:

```powershell
.\start-local-simple.ps1
```

This will:
- ✅ Open a new terminal for the backend (FastAPI)
- ✅ Open a new terminal for the frontend (React + Vite)
- ✅ Keep terminals open so you can see logs

**Access Points:**
- Frontend: http://localhost:3000
- Backend: http://localhost:8000
- API Docs: http://localhost:8000/docs

**To Stop:** Close the terminal windows

---

### Option 2: Advanced Startup (Single Terminal)

Run the advanced startup script that monitors both services in one terminal:

```powershell
.\start-local.ps1
```

This will:
- ✅ Start both services as background jobs
- ✅ Monitor logs in a single terminal
- ✅ Show combined output with color coding

**To Stop:** Press `Ctrl+C`

---

### Option 3: Manual Startup

**Terminal 1 - Backend:**
```powershell
cd backend
python -m uvicorn api.main:app --reload --host 0.0.0.0 --port 8000
```

**Terminal 2 - Frontend:**
```powershell
cd frontend
npm run dev
```

---

## ✅ Verify Gemini Models

Before testing, verify all models are using Gemini 2.5 Flash or newer:

```powershell
cd backend
python tests/verify_gemini_models.py
```

**Expected Output:**
```
✅ All models are using Gemini 2.5 Flash or newer!

📝 Model Usage:
   • Text Generation: gemini-2.5-flash
   • Image Generation (Fast): gemini-2.5-flash-image
   • Image Generation (Pro): gemini-3-pro-image-preview

🎉 Ready for Gemini-Native MVP!
```

---

## 🧪 Testing Checklist

### 1. Backend Health Check
```bash
curl http://localhost:8000/health
```

Expected: `{"status": "healthy"}`

### 2. API Documentation
Open: http://localhost:8000/docs

Verify all endpoints are listed.

### 3. Frontend Loading
Open: http://localhost:3000

Verify the app loads without errors.

### 4. End-to-End Flow

**Test Transform Studio:**
1. Upload a room image
2. Verify image analysis appears (dimensions, materials, spatial analysis)
3. Click "Get DIY Guide" button
4. Verify routing to Guide page with transformation data

**Test DIY Guide:**
1. Verify final transformed image displays
2. Check step-by-step instructions
3. Verify material calculations (should show code execution)
4. Check building code compliance (should show real sources)
5. Verify product pricing (should show real web search results)

---

## 🔍 Gemini Features to Test

### ✅ Day 1-2: Context Caching
- **What to test:** Large prompts should use implicit caching
- **How to verify:** Check backend logs for cache usage messages
- **Expected:** "Generated with cache!" or "implicit caching may apply automatically"

### ✅ Day 3-4: Google Search Grounding
- **What to test:** Building code verification and product pricing
- **How to verify:** Check API responses for `sources` array with URLs
- **Expected:** Real web sources (11-19 sources per query)

### ✅ Day 5-6: Code Execution
- **What to test:** Material calculations (flooring, paint)
- **How to verify:** Check MaterialSpec objects for `calculation_code` field
- **Expected:** Python code with detailed calculations, high accuracy

---

## 🐛 Troubleshooting

### Port Already in Use

**Error:** `Address already in use`

**Solution:**
```powershell
# Find process using port 8000 (backend)
netstat -ano | findstr :8000

# Kill the process (replace PID with actual process ID)
taskkill /PID <PID> /F

# Same for port 3000 (frontend)
netstat -ano | findstr :3000
taskkill /PID <PID> /F
```

### Backend Won't Start

**Error:** `ModuleNotFoundError` or import errors

**Solution:**
```powershell
cd backend
pip install -r requirements.txt --upgrade
```

### Frontend Won't Start

**Error:** `Module not found` or dependency errors

**Solution:**
```powershell
cd frontend
rm -rf node_modules package-lock.json
npm install
```

### Gemini API Errors

**Error:** `401 Unauthorized` or `API key not valid`

**Solution:**
1. Check `backend/.env` has correct `GEMINI_API_KEY`
2. Verify API key at: https://aistudio.google.com/apikey
3. Restart backend after updating `.env`

---

## 📊 Next Steps

After successful local testing:

1. ✅ Run all backend tests: `cd backend && pytest`
2. ✅ Verify all Gemini features working
3. ✅ Deploy to Cloud Run (see deployment guide)
4. 🎉 Launch production!

**Target Launch Date:** December 27, 2024


