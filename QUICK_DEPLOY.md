# Quick Deploy Commands - HomeView.AI

## 1️⃣ One-Time GCP Setup

# Run these commands ONCE before first deployment

# Set project

gcloud config set project micro-harbor-482720-q4

# Enable APIs

gcloud services enable run.googleapis.com cloudbuild.googleapis.com secretmanager.googleapis.com storage.googleapis.com artifactregistry.googleapis.com

# Create secrets

echo "AIzaSyCBUs1rnQ10ZeQbJsuee92EM97NOzGF1Dk" | gcloud secrets create gemini-api-key --data-file=-
echo "AIzaSyCiMi6AGQKNWZLwLvFo6x1L0CTq3pfDoi0" | gcloud secrets create youtube-api-key --data-file=-
python -c "import secrets; print(secrets.token_urlsafe(32))" | gcloud secrets create jwt-secret-key --data-file=-

# Grant permissions to Cloud Build

$PROJECT_NUMBER = gcloud projects describe micro-harbor-482720-q4 --format="value(projectNumber)"
gcloud projects add-iam-policy-binding micro-harbor-482720-q4 --member="serviceAccount:$PROJECT_NUMBER@cloudbuild.gserviceaccount.com" --role="roles/secretmanager.secretAccessor"
gcloud projects add-iam-policy-binding micro-harbor-482720-q4 --member="serviceAccount:$PROJECT_NUMBER@cloudbuild.gserviceaccount.com" --role="roles/run.admin"
gcloud projects add-iam-policy-binding micro-harbor-482720-q4 --member="serviceAccount:$PROJECT_NUMBER@cloudbuild.gserviceaccount.com" --role="roles/iam.serviceAccountUser"

## 2️⃣ Deploy (Every Time)

cd c:\Users\ramma\Downloads\home-owner
.\scripts\deploy.ps1

## 3️⃣ Check Status

gcloud run services list --region us-central1
gcloud run services describe homerview-api --region us-central1
gcloud run services describe homerview-ui --region us-central1

## 4️⃣ View Logs

gcloud run services logs read homerview-api --region us-central1 --limit 50
gcloud run services logs read homerview-ui --region us-central1 --limit 50

## 5️⃣ Update Environment Variables (if needed)

gcloud run services update homerview-api \
 --region us-central1 \
 --update-env-vars KEY=VALUE

## 6️⃣ Delete Services (to save costs)

gcloud run services delete homerview-api --region us-central1
gcloud run services delete homerview-ui --region us-central1
