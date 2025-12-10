# Deployment Guide - HomeView AI

This guide covers deploying the HomeView AI platform to Google Cloud Run with Cloud SQL.

## Architecture Overview

- **Frontend**: React/Vite app (static hosting or Cloud Run)
- **Backend**: FastAPI on Cloud Run
- **Database**: Cloud SQL (Postgres)
- **Storage**: Google Cloud Storage (for images)
- **AI**: Gemini 2.0 Flash via Vertex AI

---

## Prerequisites

1. **Google Cloud Project** with billing enabled
2. **gcloud CLI** installed and authenticated
3. **Docker** installed locally
4. **Python 3.11+** for running migrations

---

## Part 1: Database Setup (Cloud SQL)

### 1.1 Create Cloud SQL Instance

```bash
# Set your project ID
export PROJECT_ID="your-project-id"
export REGION="us-central1"
export INSTANCE_NAME="homerview-db"

gcloud config set project $PROJECT_ID

# Create Postgres instance
gcloud sql instances create $INSTANCE_NAME \
    --database-version=POSTGRES_15 \
    --tier=db-f1-micro \
    --region=$REGION \
    --root-password="CHANGE_ME_SECURE_PASSWORD"

# Create database
gcloud sql databases create homerview_ai \
    --instance=$INSTANCE_NAME

# Create user
gcloud sql users create homerview \
    --instance=$INSTANCE_NAME \
    --password="CHANGE_ME_SECURE_PASSWORD"
```

### 1.2 Get Connection Details

```bash
# Get instance connection name
gcloud sql instances describe $INSTANCE_NAME \
    --format="value(connectionName)"

# Output: project-id:region:instance-name
# Save this for later!
```

### 1.3 Run Migrations

**Option A: Using Cloud SQL Proxy (recommended for first-time setup)**

```bash
# Download Cloud SQL Proxy
wget https://dl.google.com/cloudsql/cloud_sql_proxy.linux.amd64 -O cloud_sql_proxy
chmod +x cloud_sql_proxy

# Start proxy in background
./cloud_sql_proxy -instances=PROJECT:REGION:INSTANCE=tcp:5432 &

# Set DATABASE_URL for local connection to Cloud SQL
export DATABASE_URL="postgresql+psycopg2://homerview:PASSWORD@localhost:5432/homerview_ai"

# Run migrations
cd backend
python migrate.py upgrade

# Stop proxy
killall cloud_sql_proxy
```

**Option B: From Cloud Shell (simpler)**

```bash
# Cloud Shell has built-in Cloud SQL access
cd backend
export DATABASE_URL="postgresql+psycopg2://homerview:PASSWORD@/homerview_ai?host=/cloudsql/PROJECT:REGION:INSTANCE"
python migrate.py upgrade
```

---

## Part 2: Backend Deployment (Cloud Run)

### 2.1 Build and Push Container

```bash
cd backend

# Build production image
docker build -f Dockerfile.prod -t gcr.io/$PROJECT_ID/homerview-backend:latest .

# Push to Container Registry
docker push gcr.io/$PROJECT_ID/homerview-backend:latest
```

### 2.2 Deploy to Cloud Run

```bash
# Get Cloud SQL connection name
export INSTANCE_CONNECTION_NAME=$(gcloud sql instances describe $INSTANCE_NAME --format="value(connectionName)")

# Deploy
gcloud run deploy homerview-backend \
    --image gcr.io/$PROJECT_ID/homerview-backend:latest \
    --platform managed \
    --region $REGION \
    --allow-unauthenticated \
    --add-cloudsql-instances $INSTANCE_CONNECTION_NAME \
    --set-env-vars "DATABASE_URL=postgresql+pg8000://homerview:PASSWORD@/homerview_ai?host=/cloudsql/$INSTANCE_CONNECTION_NAME" \
    --set-env-vars "USE_MIGRATIONS=true" \
    --set-env-vars "GEMINI_API_KEY=your-api-key" \
    --set-env-vars "GCP_PROJECT_ID=$PROJECT_ID" \
    --set-env-vars "GCP_REGION=$REGION" \
    --memory 2Gi \
    --cpu 2 \
    --timeout 300 \
    --max-instances 10
```

### 2.3 Set Additional Environment Variables

```bash
# Get the service URL
export BACKEND_URL=$(gcloud run services describe homerview-backend --region=$REGION --format="value(status.url)")

# Update with all required env vars
gcloud run services update homerview-backend \
    --region $REGION \
    --update-env-vars "
DATABASE_URL=postgresql+pg8000://homerview:PASSWORD@/homerview_ai?host=/cloudsql/$INSTANCE_CONNECTION_NAME,
USE_MIGRATIONS=true,
GEMINI_API_KEY=your-gemini-api-key,
GCP_PROJECT_ID=$PROJECT_ID,
GCP_REGION=$REGION,
ENABLE_GOOGLE_SEARCH_GROUNDING=true,
REDIS_URL=redis://your-redis-host:6379/0,
IMAGE_STORAGE_STRATEGY=gcs,
GCS_BUCKET_NAME=homerview-images-$PROJECT_ID
"
```

---

## Part 3: Frontend Deployment

### 3.1 Build Frontend

```bash
cd frontend

# Set backend URL
echo "VITE_API_URL=$BACKEND_URL" > .env.production

# Build
npm run build
```

### 3.2 Deploy to Cloud Run (Option A)

```bash
# Create Dockerfile for frontend
cat > Dockerfile <<EOF
FROM nginx:alpine
COPY dist /usr/share/nginx/html
COPY nginx.conf /etc/nginx/conf.d/default.conf
EXPOSE 8080
CMD ["nginx", "-g", "daemon off;"]
EOF

# Build and deploy
docker build -t gcr.io/$PROJECT_ID/homerview-frontend:latest .
docker push gcr.io/$PROJECT_ID/homerview-frontend:latest

gcloud run deploy homerview-frontend \
    --image gcr.io/$PROJECT_ID/homerview-frontend:latest \
    --platform managed \
    --region $REGION \
    --allow-unauthenticated \
    --port 8080
```

### 3.3 Deploy to Firebase Hosting (Option B - Recommended)

```bash
# Install Firebase CLI
npm install -g firebase-tools

# Login and init
firebase login
firebase init hosting

# Deploy
firebase deploy --only hosting
```

---

## Part 4: Post-Deployment

### 4.1 Verify Database Connection

```bash
# Check logs
gcloud run services logs read homerview-backend --region=$REGION --limit=50

# Look for:
# ✅ "Database initialized"
# ✅ "Using Alembic migrations (production mode)"
```

### 4.2 Test API

```bash
curl $BACKEND_URL/health

# Expected: {"status":"healthy","service":"HomeView AI API"}
```

### 4.3 Monitor

```bash
# View logs
gcloud run services logs tail homerview-backend --region=$REGION

# View metrics in Cloud Console
open "https://console.cloud.google.com/run/detail/$REGION/homerview-backend/metrics?project=$PROJECT_ID"
```

---

## Part 5: Database Migrations in Production

### 5.1 Creating New Migrations

```bash
# 1. Make model changes locally
# 2. Generate migration
cd backend
python migrate.py create "add new feature"

# 3. Review generated file in database/migrations/versions/

# 4. Test locally
python migrate.py upgrade
python migrate.py downgrade  # test rollback
python migrate.py upgrade    # re-apply

# 5. Commit migration file
git add database/migrations/versions/*.py
git commit -m "Add migration for new feature"
```

### 5.2 Applying Migrations to Production

**Before deploying new code:**

```bash
# Connect to Cloud SQL via proxy
./cloud_sql_proxy -instances=$INSTANCE_CONNECTION_NAME=tcp:5432 &

# Set DATABASE_URL
export DATABASE_URL="postgresql+psycopg2://homerview:PASSWORD@localhost:5432/homerview_ai"

# Apply migrations
cd backend
python migrate.py upgrade

# Verify
python migrate.py current

# Stop proxy
killall cloud_sql_proxy

# Now deploy new code
gcloud run deploy homerview-backend --image gcr.io/$PROJECT_ID/homerview-backend:latest ...
```

---

## Environment Variables Reference

### Required

- `DATABASE_URL`: Cloud SQL connection string
- `USE_MIGRATIONS`: Set to `true` in production
- `GEMINI_API_KEY`: Your Gemini API key
- `GCP_PROJECT_ID`: Your GCP project ID
- `GCP_REGION`: Deployment region

### Optional

- `ENABLE_GOOGLE_SEARCH_GROUNDING`: Enable web search (default: false)
- `REDIS_URL`: Redis connection for caching
- `IMAGE_STORAGE_STRATEGY`: `gcs` or `base64`
- `GCS_BUCKET_NAME`: GCS bucket for images

---

## Troubleshooting

### "Could not connect to Cloud SQL"

- Verify `--add-cloudsql-instances` is set correctly
- Check DATABASE_URL uses `pg8000` driver (not `psycopg2`)
- Ensure Cloud SQL instance is in same region as Cloud Run

### "Table does not exist"

- Run migrations: `python migrate.py upgrade`
- Check `USE_MIGRATIONS=true` is set
- Verify migrations ran successfully in logs

### "Out of memory"

- Increase `--memory` flag (try 4Gi)
- Check for memory leaks in logs
- Consider using Redis for session storage

---

## Cost Optimization

1. **Cloud SQL**: Use `db-f1-micro` for development, scale up for production
2. **Cloud Run**: Set `--max-instances` to limit costs
3. **Gemini API**: Monitor usage in Cloud Console
4. **Images**: Use GCS lifecycle policies to delete old images

---

## Security Checklist

- [ ] Change default passwords
- [ ] Enable Cloud SQL SSL
- [ ] Set up VPC connector for private IP
- [ ] Enable Cloud Armor for DDoS protection
- [ ] Set up Secret Manager for sensitive env vars
- [ ] Enable Cloud Audit Logs
- [ ] Set up IAM roles (principle of least privilege)
- [ ] Enable CORS only for your frontend domain
