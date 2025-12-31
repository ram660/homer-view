#!/bin/bash

# Cloud Run Deployment Script for HomeView AI

echo "🚀 Starting Deployment Process..."

# Check for gcloud CLI
if ! command -v gcloud &> /dev/null; then
    echo "❌ gcloud CLI is not installed. Please install Google Cloud SDK first."
    exit 1
fi

# Project Configuration
PROJECT_ID="gen-lang-client-0603801464"
REGION="us-central1"

echo "Project ID: $PROJECT_ID"
echo "Region: $REGION"

# Set Project
gcloud config set project $PROJECT_ID

# Enable Services
echo "Using artifacts from gcr.io/$PROJECT_ID"
echo "Enabling necessary APIs..."
gcloud services enable run.googleapis.com artifactregistry.googleapis.com cloudbuild.googleapis.com python.googleapis.com

# Backend Deployment
echo "📦 Building and Deploying Backend..."
cd backend
gcloud builds submit --tag gcr.io/$PROJECT_ID/homerview-api
gcloud run deploy homerview-api \
    --image gcr.io/$PROJECT_ID/homerview-api \
    --platform managed \
    --region $REGION \
    --allow-unauthenticated \
    --port 8080 \
    --set-env-vars GEMINI_API_KEY="YOUR_API_KEY_HERE"

# Get Backend URL
BACKEND_URL=$(gcloud run services describe homerview-api --platform managed --region $REGION --format 'value(status.url)')
echo "✅ Backend deployed at: $BACKEND_URL"

# Frontend Deployment
echo "📦 Building and Deploying Frontend..."
cd ../frontend
# Build locally or via Cloud Build (passing required ARG)
# For simplicity/speed using Cloud Build with build-arg
gcloud builds submit --tag gcr.io/$PROJECT_ID/homerview-ui \
    --substitutions=_VITE_API_URL=$BACKEND_URL

gcloud run deploy homerview-ui \
    --image gcr.io/$PROJECT_ID/homerview-ui \
    --platform managed \
    --region $REGION \
    --allow-unauthenticated \
    --port 8080

FRONTEND_URL=$(gcloud run services describe homerview-ui --platform managed --region $REGION --format 'value(status.url)')

echo "🎉 Deployment Complete!"
echo "Frontend: $FRONTEND_URL"
echo "Backend:  $BACKEND_URL"
echo ""
echo "⚠️  IMPORTANT: Go to Cloud Console and update GEMINI_API_KEY environment variable for the backend service!"
