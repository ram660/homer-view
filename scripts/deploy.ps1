# Deployment Script for HomeView AI on Google Cloud Run
# PowerShell Version

$ErrorActionPreference = "Stop"

# Load configuration
$ConfigFile = ".gcp-config"

if (-not (Test-Path $ConfigFile)) {
    Write-Host "❌ Error: $ConfigFile not found!" -ForegroundColor Red
    Write-Host "Please copy .gcp-config.example to .gcp-config and edit with your project details."
    exit 1
}

# Parse configuration
$config = @{}
Get-Content $ConfigFile | ForEach-Object {
    if ($_ -match '^\s*([^=]+)\s*=\s*(.+)\s*$') {
        $config[$matches[1].Trim()] = $matches[2].Trim()
    }
}

$PROJECT_ID = $config['PROJECT_ID']
$REGION = $config['REGION']
$BUCKET_NAME = $config['BUCKET_NAME']

# Validate configuration
if ([string]::IsNullOrWhiteSpace($PROJECT_ID) -or $PROJECT_ID -eq "your-project-id-here") {
    Write-Host "❌ Error: Please edit .gcp-config with your actual project ID" -ForegroundColor Red
    exit 1
}

Write-Host ""
Write-Host "🚀 Starting Deployment to Google Cloud Run" -ForegroundColor Cyan
Write-Host "============================================="
Write-Host "🆔 Project ID: $PROJECT_ID"
Write-Host "🌍 Region:     $REGION"
Write-Host "🪣 Bucket:     $BUCKET_NAME"
Write-Host "============================================="
Write-Host "============================================="
Write-Host ""

# Using GCP Secrets for sensitive keys
Write-Host "ℹ️  Using secrets from GCP Secret Manager (GEMINI_API_KEY, JWT_SECRET_KEY)" -ForegroundColor Cyan

# Verify authentication
Write-Host "🔐 Verifying authentication..." -ForegroundColor Yellow
$activeAccount = gcloud config get-value account 2>$null
if ([string]::IsNullOrWhiteSpace($activeAccount)) {
    Write-Host "❌ Error: No active account found." -ForegroundColor Red
    Write-Host ""
    Write-Host "Please run: gcloud auth login"
    exit 1
}
Write-Host "✅ Active account: $activeAccount" -ForegroundColor Green

# Set active project
Write-Host "⚙️  Setting active project..." -ForegroundColor Yellow
gcloud config set project $PROJECT_ID --quiet
if ($LASTEXITCODE -ne 0) {
    Write-Host "❌ Failed to set project" -ForegroundColor Red
    exit 1
}

# Service names
$BACKEND_SERVICE = "homerview-api"
$FRONTEND_SERVICE = "homerview-ui"

# ============================================
# 1. Enable APIs
# ============================================
Write-Host ""
Write-Host "🔌 Enabling required APIs..." -ForegroundColor Yellow
gcloud services enable `
    run.googleapis.com `
    cloudbuild.googleapis.com `
    secretmanager.googleapis.com `
    artifactregistry.googleapis.com `
    storage.googleapis.com `
    --quiet

if ($LASTEXITCODE -ne 0) {
    Write-Host "❌ Failed to enable APIs" -ForegroundColor Red
    exit 1
}

# ============================================
# 2. Storage Setup
# ============================================
Write-Host ""
Write-Host "🪣 Setting up Cloud Storage..." -ForegroundColor Yellow
$oldErrorPref = $ErrorActionPreference
$ErrorActionPreference = "SilentlyContinue"
gcloud storage buckets describe "gs://$BUCKET_NAME" 2>$null | Out-Null
$bucketExists = ($LASTEXITCODE -eq 0)
$ErrorActionPreference = $oldErrorPref

if (-not $bucketExists) {
    Write-Host "   Creating bucket: $BUCKET_NAME"
    gcloud storage buckets create "gs://$BUCKET_NAME" `
        --location=$REGION `
        --uniform-bucket-level-access
    
    Write-Host "   Configuring bucket permissions..."
    $ErrorActionPreference = "SilentlyContinue"
    gcloud storage buckets add-iam-policy-binding "gs://$BUCKET_NAME" `
        --member=allUsers `
        --role=roles/storage.objectViewer `
        --quiet 2>$null
    if ($LASTEXITCODE -ne 0) {
        Write-Host "   ⚠️  Could not make bucket public (continuing...)" -ForegroundColor Yellow
    }
    $ErrorActionPreference = "Stop"
}

# ============================================
# 3. Secret Setup (Simplified)
# ============================================
Write-Host ""
Write-Host "🔐 Checking secrets..." -ForegroundColor Yellow
# We'll skip strict secret enforcement for now to allow easier initial deployment
# and just warn the user to set them later variables or secrets.

# ============================================
# 4. Deploy Backend
# ============================================
Write-Host ""
Write-Host "🏗️  Building and deploying backend..." -ForegroundColor Yellow
gcloud builds submit backend `
    --tag "us-central1-docker.pkg.dev/$PROJECT_ID/homerview/$BACKEND_SERVICE" `
    --quiet

if ($LASTEXITCODE -ne 0) {
    Write-Host "❌ Backend build failed" -ForegroundColor Red
    exit 1
}

Write-Host "🚀 Deploying backend to Cloud Run..." -ForegroundColor Yellow
gcloud run deploy $BACKEND_SERVICE `
    --image "us-central1-docker.pkg.dev/$PROJECT_ID/homerview/$BACKEND_SERVICE" `
    --platform managed `
    --region $REGION `
    --allow-unauthenticated `
    --set-env-vars "GCP_PROJECT_ID=$PROJECT_ID,PROJECT_ID=$PROJECT_ID,GOOGLE_CLOUD_PROJECT=$PROJECT_ID,BUCKET_NAME=$BUCKET_NAME" `
    --set-secrets "GEMINI_API_KEY=gemini-api-key:latest,JWT_SECRET_KEY=jwt-secret-key:latest" `
    --memory 1Gi `
    --cpu 1 `
    --min-instances 0 `
    --timeout 300 `
    --quiet

# Note: Secrets removed from command to prevent failure if they don't exist yet.
# User instructed to add them manually.

if ($LASTEXITCODE -ne 0) {
    Write-Host "❌ Backend deployment failed" -ForegroundColor Red
    exit 1
}

$BACKEND_URL = gcloud run services describe $BACKEND_SERVICE --region $REGION --format="value(status.url)"
Write-Host "✅ Backend deployed: $BACKEND_URL" -ForegroundColor Green

# ============================================
# 5. Deploy Frontend
# ============================================
Write-Host ""
Write-Host "🏗️  Building and deploying frontend..." -ForegroundColor Yellow

# Build using Cloud Build with explict config to support substitutions
gcloud builds submit frontend `
    --config frontend/cloudbuild.yaml `
    --substitutions="_VITE_API_URL=$BACKEND_URL,_IMAGE_NAME=us-central1-docker.pkg.dev/$PROJECT_ID/homerview/$FRONTEND_SERVICE" `
    --quiet

if ($LASTEXITCODE -ne 0) {
    Write-Host "❌ Frontend build failed" -ForegroundColor Red
    exit 1
}

Write-Host "🚀 Deploying frontend to Cloud Run..." -ForegroundColor Yellow
gcloud run deploy $FRONTEND_SERVICE `
    --image "us-central1-docker.pkg.dev/$PROJECT_ID/homerview/$FRONTEND_SERVICE" `
    --platform managed `
    --region $REGION `
    --allow-unauthenticated `
    --memory 512Mi `
    --cpu 1 `
    --min-instances 0 `
    --quiet

if ($LASTEXITCODE -ne 0) {
    Write-Host "❌ Frontend deployment failed" -ForegroundColor Red
    exit 1
}

$FRONTEND_URL = gcloud run services describe $FRONTEND_SERVICE --region $REGION --format="value(status.url)"

# ============================================
# 6. Summary
# ============================================
Write-Host ""
Write-Host "=============================================" -ForegroundColor Green
Write-Host "🎉 DEPLOYMENT COMPLETE!" -ForegroundColor Green
Write-Host "=============================================" -ForegroundColor Green
Write-Host ""
Write-Host "🌐 Frontend:  $FRONTEND_URL" -ForegroundColor Cyan
Write-Host "🔧 Backend:   $BACKEND_URL" -ForegroundColor Cyan
Write-Host "🪣 Storage:   gs://$BUCKET_NAME" -ForegroundColor Cyan
Write-Host ""
Write-Host "⚠️  IMPORTANT: Please go to the Cloud Console for '$BACKEND_SERVICE' and add your GEMINI_API_KEY as an environment variable or secret!" -ForegroundColor Yellow
Write-Host "=============================================" -ForegroundColor Green

