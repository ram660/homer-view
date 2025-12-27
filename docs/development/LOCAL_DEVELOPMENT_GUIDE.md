# Local Development Guide

## Quick Start

### Prerequisites

- Python 3.9+ with venv
- Node.js 18+ with npm
- Google Cloud credentials (for Gemini API)

### Environment Setup

1. **Backend Environment**
   ```powershell
   cd backend
   # Create virtual environment (if not exists)
   python -m venv venv
   
   # Activate virtual environment
   .\venv\Scripts\Activate.ps1
   
   # Install dependencies
   pip install -r requirements.txt
   ```

2. **Frontend Environment**
   ```powershell
   cd frontend
   npm install
   ```

3. **Environment Variables**
   
   Create `backend/.env`:
   ```env
   # Google Cloud
   GCP_PROJECT_ID=your-project-id
   GCP_REGION=us-central1
   GEMINI_API_KEY=your-gemini-api-key
   
   # JWT Secret (generate a random string)
   JWT_SECRET_KEY=your-secret-key-here
   
   # Storage Strategy
   IMAGE_STORAGE_STRATEGY=base64  # Use base64 for local dev
   
   # CORS
   FRONTEND_URL=http://localhost:3000
   CORS_ORIGINS=http://localhost:3000,http://localhost:8000
   ```
   
   Create `frontend/.env`:
   ```env
   VITE_API_URL=http://localhost:8000
   ```

### Starting the Application

**Option 1: Using PowerShell Script**
```powershell
.\start_local.ps1
```

**Option 2: Manual Start**

Terminal 1 - Backend:
```powershell
cd backend
.\venv\Scripts\python.exe -m uvicorn api.main:app --reload --host 0.0.0.0 --port 8000
```

Terminal 2 - Frontend:
```powershell
cd frontend
npm run dev
```

### Accessing the Application

- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/health

## Development Workflow

### 1. Making Backend Changes

```powershell
cd backend

# Edit files in:
# - api/ (API endpoints)
# - services/ (business logic)
# - agents/ (AI agents)
# - models/ (data models)

# The server auto-reloads on file changes (--reload flag)
```

### 2. Making Frontend Changes

```powershell
cd frontend

# Edit files in:
# - src/components/ (React components)
# - src/pages/ (page components)
# - src/services/ (API clients)
# - src/hooks/ (custom hooks)

# Vite auto-reloads on file changes
```

### 3. Testing Image Generation

**Test Script**:
```powershell
python test_image_flow.py
```

**Manual Test via API**:
```powershell
# Test health endpoint
curl http://localhost:8000/health

# Test image generation (use Postman or similar)
# POST http://localhost:8000/api/v1/design/images/batch-generate-step-images
# Body: See test_image_flow.py for example payload
```

**Test via UI**:
1. Navigate to http://localhost:3000
2. Click "DIY Guide Generator"
3. Enter a project description (e.g., "Paint kitchen cabinets")
4. Wait for guide generation
5. Verify images appear in steps and gallery

## Debugging

### Backend Debugging

**Check Logs**:
```powershell
# Backend logs appear in the terminal where uvicorn is running
# Look for:
# - 🎨 Image generation messages
# - 💾 Storage strategy messages
# - ❌ Error messages
```

**Common Issues**:

1. **Import Errors**
   ```powershell
   # Reinstall dependencies
   cd backend
   .\venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   ```

2. **API Key Issues**
   ```powershell
   # Verify .env file exists and has correct keys
   cat backend\.env
   ```

3. **Port Already in Use**
   ```powershell
   # Find and kill process on port 8000
   netstat -ano | findstr :8000
   taskkill /PID <PID> /F
   ```

### Frontend Debugging

**Browser Console**:
- Open DevTools (F12)
- Check Console tab for:
  - `🎨 STEP IMAGES STATE UPDATED`
  - `🖼️ RECEIVED STEP IMAGES`
  - `🔄 Normalized step images`
  - `✅ Loaded step X image`

**Network Tab**:
- Monitor API calls to `/api/v1/design/images/batch-generate-step-images`
- Check response payload
- Verify status code 200

**Common Issues**:

1. **Images Not Displaying**
   - Check browser console for errors
   - Verify API response contains `step_images` object
   - Check that keys are being normalized (see IMAGE_FIX_SUMMARY.md)

2. **CORS Errors**
   - Verify `CORS_ORIGINS` in backend/.env includes frontend URL
   - Restart backend server after changing .env

3. **API Connection Failed**
   - Verify backend is running on port 8000
   - Check `VITE_API_URL` in frontend/.env

## File Structure

```
home-owner/
├── backend/
│   ├── api/              # API endpoints
│   │   ├── main.py       # Main FastAPI app
│   │   ├── design_router.py
│   │   └── step_images_router.py
│   ├── services/         # Business logic
│   │   ├── image_generation_service.py
│   │   └── step_image_generator.py
│   ├── agents/           # AI agents
│   ├── models/           # Data models
│   ├── config.py         # Configuration
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/   # React components
│   │   │   └── diy/      # DIY-specific components
│   │   ├── pages/        # Page components
│   │   ├── services/     # API clients
│   │   └── hooks/        # Custom hooks
│   ├── package.json
│   └── vite.config.ts
└── docs/                 # Documentation
```

## Next Steps

After local development is working:

1. ✅ Test all features locally
2. ⏳ Run test suite
3. ⏳ Build for production
4. ⏳ Deploy to Cloud Run

See `DEPLOYMENT_OPTIONS.md` for deployment instructions.

