#!/bin/bash

# Deployment Script for HomeView AI on Google Cloud Run

set -e  # Exit on error

# Load configuration
CONFIG_FILE=".gcp-config"

if [ ! -f "$CONFIG_FILE" ]; then
    echo "❌ Error: $CONFIG_FILE not found!"
    echo "Please copy .gcp-config.example to .gcp-config and edit with your project details."
    exit 1
fi

# Source configuration and strip carriage returns (Windows compatibility)
source <(sed 's/\r$//' "$CONFIG_FILE")

# Strip any remaining whitespace/newlines from variables
PROJECT_ID=$(echo "$PROJECT_ID" | tr -d '[:space:]')
REGION=$(echo "$REGION" | tr -d '[:space:]')
BUCKET_NAME=$(echo "$BUCKET_NAME" | tr -d '[:space:]')

# Validate configuration
if [ "$PROJECT_ID" == "your-project-id-here" ] || [ -z "$PROJECT_ID" ]; then
    echo "❌ Error: Please edit .gcp-config with your actual project ID"
    exit 1
fi

echo "🚀 Starting Deployment to Google Cloud Run"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "🆔 Project ID: $PROJECT_ID"
echo "🌍 Region:     $REGION"
echo "🪣 Bucket:     $BUCKET_NAME"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

# Ensure an account is active
echo "🔐 Verifying authentication..."
ACTIVE_ACCOUNT=$(gcloud auth list --format="value(account)" 2>/dev/null | head -n1)
if [ -z "$ACTIVE_ACCOUNT" ]; then
    echo "❌ Error: No authenticated accounts found."
    echo ""
    echo "Please run the following command in PowerShell (not bash):"
    echo "  gcloud auth login"
    echo ""
    echo "Then run this script again."
    exit 1
fi

gcloud config set account "$ACTIVE_ACCOUNT" --quiet
echo "✅ Active account: $ACTIVE_ACCOUNT"

# Set active project
echo "⚙️  Setting active project..."
gcloud config set project "$PROJECT_ID" --quiet

# Service names
BACKEND_SERVICE="homerview-backend"
FRONTEND_SERVICE="homerview-frontend"

# ============================================
# 1. Enable APIs
# ============================================
echo ""
echo "🔌 Enabling required APIs..."
gcloud services enable \
    run.googleapis.com \
    cloudbuild.googleapis.com \
    secretmanager.googleapis.com \
    artifactregistry.googleapis.com \
    storage.googleapis.com \
    --quiet

# ============================================
# 2. Storage Setup
# ============================================
echo ""
echo "🪣 Setting up Cloud Storage..."
if ! gcloud storage buckets describe gs://$BUCKET_NAME > /dev/null 2>&1; then
    echo "   Creating bucket: $BUCKET_NAME"
    gcloud storage buckets create gs://$BUCKET_NAME \
        --location=$REGION \
        --uniform-bucket-level-access
    
    echo "   Configuring bucket permissions..."
    gcloud storage buckets add-iam-policy-binding gs://$BUCKET_NAME \
        --member=allUsers \
        --role=roles/storage.objectViewer \
        --quiet || echo "   ⚠️  Could not make bucket public (continuing...)"
else
    echo "   ✅ Bucket already exists: $BUCKET_NAME"
fi

# ============================================
# 3. Check Secrets
# ============================================
echo ""
echo "🔐 Checking secrets..."
SECRETS_MISSING=false

for secret in gemini-api-key jwt-secret-key; do
    if ! gcloud secrets describe $secret > /dev/null 2>&1; then
        echo "   ⚠️  Secret '$secret' not found!"
        SECRETS_MISSING=true
    else
        echo "   ✅ Secret '$secret' exists"
    fi
done

if [ "$SECRETS_MISSING" = true ]; then
    echo ""
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    echo "⚠️  MISSING SECRETS DETECTED"
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    echo ""
    echo "Please create the missing secrets:"
    echo ""
    echo "  # Gemini API Key"
    echo '  echo -n "YOUR_GEMINI_API_KEY" | gcloud secrets create gemini-api-key --data-file=-'
    echo ""
    echo "  # JWT Secret"
    echo '  echo -n "$(openssl rand -base64 32)" | gcloud secrets create jwt-secret-key --data-file=-'
    echo ""
    read -p "Create secrets now? (y/N) " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        echo ""
        read -p "Enter your Gemini API Key: " GEMINI_KEY
        echo -n "$GEMINI_KEY" | gcloud secrets create gemini-api-key --data-file=-
        
        JWT_SECRET=$(openssl rand -base64 32)
        echo -n "$JWT_SECRET" | gcloud secrets create jwt-secret-key --data-file=-
        
        echo "✅ Secrets created!"
    else
        echo "❌ Cannot continue without secrets. Exiting."
        exit 1
    fi
fi

# ============================================
# 4. Deploy Backend
# ============================================
echo ""
echo "🏗️  Building and deploying backend..."
gcloud builds submit backend \
  --tag gcr.io/$PROJECT_ID/$BACKEND_SERVICE \
  --quiet

echo "🚀 Deploying backend to Cloud Run..."
gcloud run deploy $BACKEND_SERVICE \
  --image gcr.io/$PROJECT_ID/$BACKEND_SERVICE \
  --platform managed \
  --region $REGION \
  --allow-unauthenticated \
  --set-env-vars GCP_PROJECT_ID=$PROJECT_ID,GCP_BUCKET_NAME=$BUCKET_NAME,GCP_REGION=$REGION \
  --set-secrets GEMINI_API_KEY=gemini-api-key:latest,JWT_SECRET_KEY=jwt-secret-key:latest \
  --memory 1Gi \
  --cpu 1 \
  --min-instances 0 \
  --max-instances 10 \
  --timeout 300 \
  --quiet

BACKEND_URL=$(gcloud run services describe $BACKEND_SERVICE --region $REGION --format="value(status.url)")
echo "✅ Backend deployed: $BACKEND_URL"

# ============================================
# 5. Deploy Frontend
# ============================================
echo ""
echo "🏗️  Building and deploying frontend..."

# Create temporary .env.production for build
echo "VITE_API_URL=$BACKEND_URL" > frontend/.env.production

gcloud builds submit frontend \
  --tag gcr.io/$PROJECT_ID/$FRONTEND_SERVICE \
  --quiet

echo "🚀 Deploying frontend to Cloud Run..."
gcloud run deploy $FRONTEND_SERVICE \
  --image gcr.io/$PROJECT_ID/$FRONTEND_SERVICE \
  --platform managed \
  --region $REGION \
  --allow-unauthenticated \
  --memory 256Mi \
  --cpu 1 \
  --min-instances 0 \
  --max-instances 5 \
  --quiet

FRONTEND_URL=$(gcloud run services describe $FRONTEND_SERVICE --region $REGION --format="value(status.url)")

# ============================================
# 6. Summary
# ============================================
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "🎉 DEPLOYMENT COMPLETE!"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "🌐 Frontend:  $FRONTEND_URL"
echo "🔧 Backend:   $BACKEND_URL"
echo "🪣 Storage:   gs://$BUCKET_NAME"
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
