# 🚀 HomeView AI - Quick Start

## Start Local Development

```powershell
.\start-local-simple.ps1
```

This will open two terminal windows:
- **Backend** (FastAPI): http://localhost:8000
- **Frontend** (React): http://localhost:3000

## Access Points

- **Frontend App**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/health

## Stop Services

Close the terminal windows that were opened by the script.

## Verify Setup

```powershell
cd backend
python tests/verify_gemini_models.py
```

Expected output:
```
✅ All models are using Gemini 2.5 Flash or newer!
```

## Test End-to-End

1. Open http://localhost:3000
2. Upload a room image
3. Verify image analysis appears
4. Click "Get DIY Guide"
5. Check all features:
   - ✅ Image transformation
   - ✅ Material calculations (with Python code)
   - ✅ Building code compliance (with real sources)
   - ✅ Product pricing (with real web results)

## Troubleshooting

### Port Already in Use

```powershell
# Find and kill process on port 8000
netstat -ano | findstr :8000
taskkill /PID <PID> /F

# Find and kill process on port 3000
netstat -ano | findstr :3000
taskkill /PID <PID> /F
```

### Missing Dependencies

```powershell
# Backend
cd backend
pip install -r requirements.txt

# Frontend
cd frontend
npm install
```

### Environment Variables

Make sure `backend/.env` exists with:
```
GEMINI_API_KEY=your-key-here
GCP_PROJECT_ID=your-project-id
```

## Next Steps

See `LOCAL_TESTING.md` for comprehensive testing guide.

