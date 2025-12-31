# Unified Intelligence System - Deployment Guide

Complete guide for deploying the Unified Intelligence System to production.

---

## 📋 Table of Contents

1. [Prerequisites](#prerequisites)
2. [Local Development](#local-development)
3. [Docker Deployment](#docker-deployment)
4. [Google Cloud Run](#google-cloud-run)
5. [Environment Configuration](#environment-configuration)
6. [Performance Tuning](#performance-tuning)
7. [Monitoring & Logging](#monitoring--logging)
8. [Troubleshooting](#troubleshooting)

---

## Prerequisites

### Required

- Python 3.11 or higher
- Node.js 18+ and npm
- Google Cloud account (for Gemini API)
- GEMINI_API_KEY (required for VideoAnalysisService)

### Optional

- Docker (for containerized deployment)
- Google Cloud SDK (`gcloud` CLI)
- YouTube Data API key (falls back to mock data)
- PostgreSQL (for production database)
- Redis (for caching - future enhancement)

---

## Local Development

### Backend Setup

```powershell
# Navigate to backend directory
cd backend

# Create virtual environment
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# Install dependencies
pip install -r requirements.txt

# Create .env file
cp .env.example .env

# Edit .env and add required keys
# GEMINI_API_KEY=your_key_here
# GCP_PROJECT_ID=your_project_id

# Run backend server
python -m uvicorn api.main:app --reload --host 127.0.0.1 --port 8000
```

**Verify Backend**:

- Health check: http://localhost:8000/health
- API docs: http://localhost:8000/docs
- Test endpoint: http://localhost:8000/api/v1/unified/smart-project-plan

### Frontend Setup

```powershell
cd frontend

# Install dependencies
npm install

# Create .env.local file
echo "VITE_API_URL=http://localhost:8000" > .env.local

# Run frontend dev server
npm run dev
```

**Verify Frontend**:

- App: http://localhost:3000
- Unified Planner: http://localhost:3000/unified-plan

---

## Docker Deployment

### Using Docker Compose (Recommended)

```bash
# Create .env file in project root
cat > .env << EOF
GEMINI_API_KEY=your_gemini_key
GCP_PROJECT_ID=your_project_id
YOUTUBE_API_KEY=your_youtube_key_optional
REGION=Toronto, ON
IMAGE_PROVIDER=nano_banana
EOF

# Build and start services
docker-compose -f docker-compose.unified.yml up -d

# View logs
docker-compose -f docker-compose.unified.yml logs -f

# Stop services
docker-compose -f docker-compose.unified.yml down
```

**Services**:

- Backend: http://localhost:8000
- Frontend: http://localhost:3000

### Manual Docker Build

**Backend**:

```bash
cd backend

# Build image
docker build -f Dockerfile.unified -t homerview-unified-backend:latest .

# Run container
docker run -d \
  --name homerview-backend \
  -p 8000:8000 \
  -e GEMINI_API_KEY=$GEMINI_API_KEY \
  -e GCP_PROJECT_ID=$GCP_PROJECT_ID \
  homerview-unified-backend:latest

# Check logs
docker logs -f homerview-backend
```

**Frontend**:

```bash
cd frontend

# Build image
docker build -t homerview-unified-frontend:latest .

# Run container
docker run -d \
  --name homerview-frontend \
  -p 3000:3000 \
  -e VITE_API_URL=http://localhost:8000 \
  homerview-unified-frontend:latest

# Check logs
docker logs -f homerview-frontend
```

---

## Google Cloud Run

### Setup

```bash
# Authenticate
gcloud auth login

# Set project
gcloud config set project your-project-id

# Enable required APIs
gcloud services enable run.googleapis.com
gcloud services enable cloudbuild.googleapis.com
```

### Deploy Backend

```bash
cd backend

# Deploy to Cloud Run
gcloud run deploy homerview-unified-backend \
  --source . \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated \
  --memory 2Gi \
  --cpu 2 \
  --timeout 300 \
  --max-instances 10 \
  --set-env-vars "GEMINI_API_KEY=$GEMINI_API_KEY" \
  --set-env-vars "GCP_PROJECT_ID=$GCP_PROJECT_ID" \
  --set-env-vars "REGION=Toronto, ON"

# Get backend URL
BACKEND_URL=$(gcloud run services describe homerview-unified-backend \
  --region us-central1 \
  --format 'value(status.url)')

echo "Backend deployed to: $BACKEND_URL"
```

### Deploy Frontend

```bash
cd frontend

# Set backend URL in build
echo "VITE_API_URL=$BACKEND_URL" > .env.production

# Build frontend
npm run build

# Deploy to Cloud Run
gcloud run deploy homerview-unified-frontend \
  --source . \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated \
  --memory 512Mi \
  --cpu 1

# Get frontend URL
FRONTEND_URL=$(gcloud run services describe homerview-unified-frontend \
  --region us-central1 \
  --format 'value(status.url)')

echo "Frontend deployed to: $FRONTEND_URL"
```

### Configure Custom Domain (Optional)

```bash
# Map domain to backend
gcloud run domain-mappings create \
  --service homerview-unified-backend \
  --domain api.yourdomain.com \
  --region us-central1

# Map domain to frontend
gcloud run domain-mappings create \
  --service homerview-unified-frontend \
  --domain yourdomain.com \
  --region us-central1
```

---

## Environment Configuration

### Required Environment Variables

```bash
# Google Gemini API (required)
GEMINI_API_KEY=AIza...

# GCP Project ID (required)
GCP_PROJECT_ID=your-project-id

# Region for cost predictions (optional, default: Toronto, ON)
REGION=Toronto, ON

# Image generation provider (optional, default: nano_banana)
IMAGE_PROVIDER=nano_banana  # or 'imagen', 'gemini'

# YouTube API key (optional - uses mock data if not set)
YOUTUBE_API_KEY=AIza...
```

### Development vs Production

**Development** (`.env`):

```bash
GEMINI_API_KEY=your_dev_key
GCP_PROJECT_ID=dev-project-id
DEBUG=true
LOG_LEVEL=DEBUG
```

**Production** (Cloud Run environment variables):

```bash
GEMINI_API_KEY=your_prod_key
GCP_PROJECT_ID=prod-project-id
DEBUG=false
LOG_LEVEL=INFO
```

### Secrets Management (Production)

Use Google Secret Manager for sensitive values:

```bash
# Create secret
gcloud secrets create gemini-api-key \
  --data-file=- <<< "$GEMINI_API_KEY"

# Deploy with secret
gcloud run deploy homerview-unified-backend \
  --set-secrets "GEMINI_API_KEY=gemini-api-key:latest"
```

---

## Performance Tuning

### Backend Optimization

**Uvicorn Configuration**:

```bash
# Production settings
uvicorn api.main:app \
  --host 0.0.0.0 \
  --port 8000 \
  --workers 4 \
  --limit-concurrency 100 \
  --timeout-keep-alive 60
```

**Cloud Run Settings**:

- **Memory**: 2Gi (recommended for AI workloads)
- **CPU**: 2 vCPU (handles parallel video analysis)
- **Max Instances**: 10 (prevents runaway costs)
- **Timeout**: 300s (AI analysis can be slow)
- **Concurrency**: 80 (default, adjust based on load)

### Caching Strategy (Future Enhancement)

```python
# Redis caching for video analyses
import redis

redis_client = redis.Redis(
    host='localhost',
    port=6379,
    decode_responses=True
)

# Cache video analysis for 1 hour
def cache_video_analysis(video_id: str, analysis: dict):
    redis_client.setex(
        f"video:{video_id}",
        3600,  # 1 hour TTL
        json.dumps(analysis)
    )
```

### Database Optimization (Future)

Use PostgreSQL with connection pooling:

```python
from sqlalchemy import create_engine
from sqlalchemy.pool import QueuePool

engine = create_engine(
    DATABASE_URL,
    poolclass=QueuePool,
    pool_size=10,
    max_overflow=20,
    pool_timeout=30
)
```

---

## Monitoring & Logging

### Health Check Endpoint

```bash
# Backend health
curl http://localhost:8000/health

# Expected response:
# {"status": "healthy", "service": "HomeView AI API"}
```

### Cloud Run Logs

```bash
# View backend logs
gcloud logging read \
  "resource.type=cloud_run_revision AND resource.labels.service_name=homerview-unified-backend" \
  --limit 50 \
  --format json

# Stream logs
gcloud logging tail \
  "resource.type=cloud_run_revision AND resource.labels.service_name=homerview-unified-backend"
```

### Metrics

**Key Metrics to Monitor**:

- Request latency (p50, p95, p99)
- Error rate (4xx, 5xx)
- API cost (Gemini API usage)
- Instance count (autoscaling)
- Memory usage

**Cloud Monitoring Dashboard**:

```bash
# Create dashboard
gcloud monitoring dashboards create --config-from-file=dashboard.json
```

### Error Tracking

Set up Sentry for error tracking:

```python
import sentry_sdk
from sentry_sdk.integrations.fastapi import FastApiIntegration

sentry_sdk.init(
    dsn="your-sentry-dsn",
    integrations=[FastApiIntegration()],
    traces_sample_rate=0.1
)
```

---

## Troubleshooting

### Issue: "GEMINI_API_KEY not set"

**Symptoms**:

```
ValueError: GEMINI_API_KEY environment variable not set
```

**Solution**:

1. Check `.env` file contains `GEMINI_API_KEY=...`
2. Verify environment variable is loaded: `echo $GEMINI_API_KEY`
3. For Cloud Run, check environment variables: `gcloud run services describe ...`

---

### Issue: Frontend can't connect to backend

**Symptoms**:

```
Failed to fetch: NetworkError
CORS policy blocked
```

**Solution**:

1. Check backend is running: `curl http://localhost:8000/health`
2. Verify CORS configuration in `api/main.py`:
   ```python
   app.add_middleware(
       CORSMiddleware,
       allow_origins=["http://localhost:3000", "https://yourdomain.com"],
       allow_credentials=True,
       allow_methods=["*"],
       allow_headers=["*"],
   )
   ```
3. Update `VITE_API_URL` in frontend `.env.local`

---

### Issue: Timeout on video analysis

**Symptoms**:

```
TimeoutError: Request timed out after 60s
```

**Solution**:

1. Increase timeout in Cloud Run: `--timeout 300`
2. Reduce number of videos analyzed in parallel (default: 5)
3. Enable video analysis caching (future enhancement)

---

### Issue: High memory usage

**Symptoms**:

```
Cloud Run instance out of memory
```

**Solution**:

1. Increase memory allocation: `--memory 4Gi`
2. Reduce concurrency: `--max-instances 5`
3. Implement video analysis caching

---

### Issue: Integration tests fail

**Symptoms**:

```
AttributeError: 'IntelligentTutorialMatcher' object has no attribute 'find_best_match'
```

**Solution**:
Use simplified integration tests that don't require API key:

```bash
python backend/tests/test_integration_simple.py
```

Method signature should be `find_best_tutorials`, not `find_best_match`.

---

## Security Checklist

- [ ] Never commit `.env` files (excluded in `.gitignore`)
- [ ] Use Secret Manager for production secrets
- [ ] Enable HTTPS for all endpoints
- [ ] Implement rate limiting (Cloud Armor)
- [ ] Set up authentication (Firebase Auth, Auth0)
- [ ] Validate all user inputs
- [ ] Enable CORS only for trusted domains
- [ ] Rotate API keys regularly
- [ ] Enable Cloud Audit Logs
- [ ] Set up VPC connector for private resources

---

## Cost Optimization

### Gemini API Costs

**Current Usage** (per request):

- Video analysis (1 video): ~$0.02
- Video analysis (5 videos, parallel): ~$0.10
- Material intelligence: ~$0.01
- Risk assessment: ~$0.01
- **Total per request**: ~$0.12

**Optimization Strategies**:

1. **Context Caching** (future): 97% cost reduction on repeated queries
2. **Video Analysis Caching**: Cache results for 1 hour (Redis)
3. **Batch Requests**: Analyze multiple rooms in single API call
4. **Fallback to Mock Data**: Use mock data when API key unavailable

### Cloud Run Costs

**Estimated Monthly Cost** (1,000 requests):

- Compute (2 vCPU, 2Gi): ~$25/month
- Request charges: ~$0.40
- **Total**: ~$25.40/month

**Optimization**:

- Set `--max-instances 10` to prevent runaway costs
- Use `--concurrency 80` to maximize instance utilization
- Enable request-based autoscaling

---

## Backup & Recovery

### Database Backup (Future)

```bash
# Backup PostgreSQL
pg_dump -U homerview_user -F c -b -v \
  -f backup_$(date +%Y%m%d).dump homerview_ai

# Restore
pg_restore -U homerview_user -d homerview_ai -v backup.dump
```

### Code Backup

All code is version controlled in git. To backup:

```bash
# Clone repository
git clone https://github.com/yourusername/homerview-ai.git

# Create release tag
git tag -a v1.0.0 -m "Production release"
git push origin v1.0.0
```

---

## Rollback Procedure

If deployment fails, rollback to previous version:

```bash
# Cloud Run rollback
gcloud run services update-traffic homerview-unified-backend \
  --to-revisions PREVIOUS_REVISION=100 \
  --region us-central1

# Docker rollback
docker pull homerview-unified-backend:previous
docker stop homerview-backend
docker run -d --name homerview-backend homerview-unified-backend:previous
```

---

## Production Checklist

Before deploying to production:

- [ ] All tests passing (`pytest -v`)
- [ ] Integration tests work (`test_integration_simple.py`)
- [ ] Environment variables configured
- [ ] Secrets stored in Secret Manager
- [ ] CORS configured for production domain
- [ ] Health check endpoint responds
- [ ] Monitoring dashboard created
- [ ] Error tracking enabled (Sentry)
- [ ] Rate limiting configured
- [ ] Authentication enabled (if required)
- [ ] SSL/TLS certificates configured
- [ ] Backup strategy in place
- [ ] Rollback procedure tested
- [ ] Documentation updated

---

## Support

- **Documentation**: `UNIFIED_SYSTEM_README.md`
- **API Reference**: http://localhost:8000/docs
- **Issues**: GitHub Issues
- **Email**: support@homerview.ai

---

**Last Updated**: December 15, 2025  
**Version**: 1.0.0
