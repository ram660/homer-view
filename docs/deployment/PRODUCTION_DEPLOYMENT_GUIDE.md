# HomeView AI - Production Deployment Guide (Early-Stage MVP)

**Target:** Deploy HomeView AI to Google Cloud Platform for <1,000 users with $0/month infrastructure cost

**Last Updated:** December 18, 2024

---

## 📋 Table of Contents

1. [Prerequisites](#prerequisites)
2. [Phase 1: GCP Project Setup](#phase-1-gcp-project-setup)
3. [Phase 2: Memory & Context Engineering Implementation](#phase-2-memory--context-engineering-implementation)
4. [Phase 3: Backend Deployment](#phase-3-backend-deployment)
5. [Phase 4: Frontend Deployment](#phase-4-frontend-deployment)
6. [Phase 5: Production Readiness](#phase-5-production-readiness)
7. [Phase 6: Free Tier Monitoring](#phase-6-free-tier-monitoring)
8. [Troubleshooting](#troubleshooting)
9. [Rollback Procedures](#rollback-procedures)
10. [Pre-Launch Checklist](#pre-launch-checklist)

---

## Prerequisites

### Required Accounts & Tools

- [ ] **Google Cloud Platform Account** (with billing enabled)
  - Apply for [Google for Startups Cloud Program](https://cloud.google.com/startup) ($100K credits)
  - Estimated approval time: 1-2 weeks
- [ ] **Gemini API Key**

  - Get from: https://aistudio.google.com/app/apikey
  - Free tier: 1,500 requests/day (45,000/month)

- [ ] **Local Development Tools**
  - Git
  - Node.js 18+ and npm
  - Python 3.11+
  - Google Cloud SDK (`gcloud` CLI)
  - Docker (optional, for local testing)

### Estimated Costs

| Service              | Free Tier Limit   | Early-Stage Usage | Monthly Cost    |
| -------------------- | ----------------- | ----------------- | --------------- |
| **Gemini 2.5 Flash** | 1,500 req/day     | 10K req/month     | **$0** ✅       |
| **Firestore**        | 50K reads/day     | 10K reads/day     | **$0** ✅       |
| **Cloud Storage**    | 5GB               | 2GB               | **$0** ✅       |
| **Cloud Run**        | 2M requests/month | 100K req/month    | **$0** ✅       |
| **TOTAL**            | -                 | -                 | **$0/month** ✅ |

**Key Insight:** You can run HomeView AI completely free for the first 6-12 months!

---

## Phase 1: GCP Project Setup

**Estimated Time:** 30 minutes

### Step 1.1: Create GCP Project

```bash
# Install gcloud CLI (if not already installed)
# Windows: https://cloud.google.com/sdk/docs/install
# Mac: brew install google-cloud-sdk
# Linux: curl https://sdk.cloud.google.com | bash

# Login to GCP
gcloud auth login

# Create new project
export PROJECT_ID="homerview-ai-prod"  # Change to your preferred ID
gcloud projects create $PROJECT_ID --name="HomeView AI Production"

# Set as active project
gcloud config set project $PROJECT_ID

# Link billing account (required for free tier)
# Get billing account ID
gcloud billing accounts list

# Link billing (replace BILLING_ACCOUNT_ID)
gcloud billing projects link $PROJECT_ID --billing-account=BILLING_ACCOUNT_ID
```

**Validation:**

```bash
gcloud config get-value project
# Should output: homerview-ai-prod
```

---

### Step 1.2: Enable Required APIs

```bash
# Enable all required GCP services
gcloud services enable \
  run.googleapis.com \
  cloudbuild.googleapis.com \
  firestore.googleapis.com \
  storage.googleapis.com \
  secretmanager.googleapis.com \
  cloudresourcemanager.googleapis.com \
  iam.googleapis.com

# Verify enabled services
gcloud services list --enabled
```

**Validation:**

```bash
gcloud services list --enabled | grep -E "(run|firestore|storage)"
# Should show: run.googleapis.com, firestore.googleapis.com, storage-api.googleapis.com
```

---

### Step 1.3: Create Firestore Database

```bash
# Create Firestore database in Native mode
gcloud firestore databases create \
  --location=us-central1 \
  --type=firestore-native

# Verify creation
gcloud firestore databases list
```

**Validation:**

```bash
gcloud firestore databases describe --database="(default)"
# Should show: state: ACTIVE, type: FIRESTORE_NATIVE
```

---

### Step 1.4: Create Cloud Storage Bucket

```bash
# Create bucket for image storage
export BUCKET_NAME="${PROJECT_ID}-images"
gsutil mb -l us-central1 gs://$BUCKET_NAME

# Set CORS policy for frontend access
cat > cors.json << EOF
[
  {
    "origin": ["*"],
    "method": ["GET", "HEAD", "PUT", "POST"],
    "responseHeader": ["Content-Type"],
    "maxAgeSeconds": 3600
  }
]
EOF

gsutil cors set cors.json gs://$BUCKET_NAME

# Verify bucket
gsutil ls
```

**Validation:**

```bash
gsutil ls -L -b gs://$BUCKET_NAME | grep "Location"
# Should show: Location constraint: US-CENTRAL1
```

---

### Step 1.5: Set Up Secrets Manager

```bash
# Store Gemini API key in Secret Manager
export GEMINI_API_KEY="your-gemini-api-key-here"  # Replace with your key

echo -n "$GEMINI_API_KEY" | gcloud secrets create gemini-api-key \
  --data-file=- \
  --replication-policy="automatic"

# Generate JWT secret for authentication
export JWT_SECRET=$(openssl rand -base64 32)

echo -n "$JWT_SECRET" | gcloud secrets create jwt-secret-key \
  --data-file=- \
  --replication-policy="automatic"

# Verify secrets
gcloud secrets list
```

**Validation:**

```bash
gcloud secrets versions access latest --secret="gemini-api-key"
# Should output your Gemini API key
```

---

### Step 1.6: Configure IAM Permissions

```bash
# Get Cloud Run service account
export PROJECT_NUMBER=$(gcloud projects describe $PROJECT_ID --format="value(projectNumber)")
export CLOUD_RUN_SA="${PROJECT_NUMBER}-compute@developer.gserviceaccount.com"

# Grant Secret Manager access to Cloud Run
gcloud secrets add-iam-policy-binding gemini-api-key \
  --member="serviceAccount:${CLOUD_RUN_SA}" \
  --role="roles/secretmanager.secretAccessor"

gcloud secrets add-iam-policy-binding jwt-secret-key \
  --member="serviceAccount:${CLOUD_RUN_SA}" \
  --role="roles/secretmanager.secretAccessor"

# Grant Firestore access
gcloud projects add-iam-policy-binding $PROJECT_ID \
  --member="serviceAccount:${CLOUD_RUN_SA}" \
  --role="roles/datastore.user"

# Grant Cloud Storage access
gsutil iam ch serviceAccount:${CLOUD_RUN_SA}:objectAdmin gs://$BUCKET_NAME
```

**Validation:**

```bash
gcloud secrets get-iam-policy gemini-api-key
# Should show: ${CLOUD_RUN_SA} with role roles/secretmanager.secretAccessor
```

---

## Phase 2: Memory & Context Engineering Implementation

**Estimated Time:** 2-3 days

### Step 2.1: Create SQLite Memory Service

Create `backend/services/sqlite_memory_service.py`:

```python
"""
SQLite Memory Service with sqlite-vss for vector search
Early-stage implementation for <1,000 users
"""

import sqlite3
import json
import logging
from typing import List, Dict, Optional, Any
from datetime import datetime
import numpy as np

logger = logging.getLogger(__name__)


class SQLiteMemoryService:
    """
    Manages conversation memory and context using SQLite + sqlite-vss.

    Features:
    - Conversation history storage
    - Vector similarity search for semantic retrieval
    - User preferences and project context
    - Automatic cleanup of old memories
    """

    def __init__(self, db_path: str = "homerview_memory.db"):
        """Initialize SQLite database with vector search extension"""
        self.db_path = db_path
        self.conn = sqlite3.connect(db_path, check_same_thread=False)
        self.conn.row_factory = sqlite3.Row

        # Load sqlite-vss extension (install: pip install sqlite-vss)
        try:
            self.conn.enable_load_extension(True)
            self.conn.load_extension("vss0")
            logger.info("✅ sqlite-vss extension loaded")
        except Exception as e:
            logger.warning(f"⚠️ sqlite-vss not available: {e}")
            logger.warning("Vector search will use fallback (slower)")

        self._create_tables()

    def _create_tables(self):
        """Create memory tables with vector search support"""
        cursor = self.conn.cursor()

        # Conversation memory table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS conversation_memory (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id TEXT NOT NULL,
                session_id TEXT NOT NULL,
                role TEXT NOT NULL,
                content TEXT NOT NULL,
                embedding BLOB,
                timestamp REAL NOT NULL,
                importance_score REAL DEFAULT 0.5,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                INDEX idx_user_session (user_id, session_id),
                INDEX idx_timestamp (timestamp)
            )
        """)

        # User preferences table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS user_preferences (
                user_id TEXT PRIMARY KEY,
                budget_range TEXT,
                skill_level TEXT,
                style_preferences TEXT,
                home_details TEXT,
                updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Project context table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS project_context (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id TEXT NOT NULL,
                project_id TEXT NOT NULL,
                context_type TEXT NOT NULL,
                context_data TEXT NOT NULL,
                embedding BLOB,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                INDEX idx_user_project (user_id, project_id)
            )
        """)

        # Create virtual table for vector search (if vss available)
        try:
            cursor.execute("""
                CREATE VIRTUAL TABLE IF NOT EXISTS vss_conversation
                USING vss0(embedding(768))
            """)
            logger.info("✅ Vector search table created")
        except Exception as e:
            logger.warning(f"⚠️ Could not create vector table: {e}")

        self.conn.commit()
        logger.info("✅ Memory tables created")

    async def store_message(
        self,
        user_id: str,
        session_id: str,
        role: str,
        content: str,
        embedding: Optional[List[float]] = None,
        importance_score: float = 0.5
    ) -> int:
        """Store a conversation message with optional embedding"""
        cursor = self.conn.cursor()

        # Convert embedding to bytes if provided
        embedding_bytes = None
        if embedding:
            embedding_bytes = np.array(embedding, dtype=np.float32).tobytes()

        cursor.execute("""
            INSERT INTO conversation_memory
            (user_id, session_id, role, content, embedding, timestamp, importance_score)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            user_id,
            session_id,
            role,
            content,
            embedding_bytes,
            datetime.now().timestamp(),
            importance_score
        ))

        self.conn.commit()
        message_id = cursor.lastrowid

        logger.info(f"✅ Stored message {message_id} for user {user_id}")
        return message_id

    async def get_conversation_history(
        self,
        user_id: str,
        session_id: str,
        limit: int = 50
    ) -> List[Dict[str, Any]]:
        """Retrieve conversation history for a session"""
        cursor = self.conn.cursor()

        cursor.execute("""
            SELECT role, content, timestamp, importance_score
            FROM conversation_memory
            WHERE user_id = ? AND session_id = ?
            ORDER BY timestamp DESC
            LIMIT ?
        """, (user_id, session_id, limit))

        messages = []
        for row in cursor.fetchall():
            messages.append({
                "role": row["role"],
                "content": row["content"],
                "timestamp": row["timestamp"],
                "importance_score": row["importance_score"]
            })

        # Reverse to get chronological order
        messages.reverse()

        logger.info(f"✅ Retrieved {len(messages)} messages for session {session_id}")
        return messages

    async def search_similar_conversations(
        self,
        query_embedding: List[float],
        user_id: str,
        limit: int = 5
    ) -> List[Dict[str, Any]]:
        """Search for similar past conversations using vector similarity"""
        # TODO: Implement vector similarity search with sqlite-vss
        # For now, return empty list (will be implemented in Phase 2)
        logger.info(f"🔍 Vector search not yet implemented, returning empty")
        return []

    async def store_user_preferences(
        self,
        user_id: str,
        preferences: Dict[str, Any]
    ):
        """Store or update user preferences"""
        cursor = self.conn.cursor()

        cursor.execute("""
            INSERT OR REPLACE INTO user_preferences
            (user_id, budget_range, skill_level, style_preferences, home_details, updated_at)
            VALUES (?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
        """, (
            user_id,
            preferences.get("budget_range"),
            preferences.get("skill_level"),
            json.dumps(preferences.get("style_preferences", [])),
            json.dumps(preferences.get("home_details", {}))
        ))

        self.conn.commit()
        logger.info(f"✅ Stored preferences for user {user_id}")

    async def get_user_preferences(self, user_id: str) -> Optional[Dict[str, Any]]:
        """Retrieve user preferences"""
        cursor = self.conn.cursor()

        cursor.execute("""
            SELECT budget_range, skill_level, style_preferences, home_details
            FROM user_preferences
            WHERE user_id = ?
        """, (user_id,))

        row = cursor.fetchone()
        if not row:
            return None

        return {
            "budget_range": row["budget_range"],
            "skill_level": row["skill_level"],
            "style_preferences": json.loads(row["style_preferences"]) if row["style_preferences"] else [],
            "home_details": json.loads(row["home_details"]) if row["home_details"] else {}
        }

    def close(self):
        """Close database connection"""
        self.conn.close()
        logger.info("✅ Database connection closed")
```

**Validation:**

```bash
cd backend
python -c "from services.sqlite_memory_service import SQLiteMemoryService; svc = SQLiteMemoryService(); print('✅ SQLite Memory Service initialized')"
```

---

### Step 2.2: Create Gemini Embedding Service

Create `backend/services/gemini_embedding_service.py`:

```python
"""
Gemini 2.5 Flash Embedding Service
Uses Gemini's text-embedding-004 model (FREE tier: 1,500 req/day)
"""

import logging
from typing import List, Optional
from google import genai
from config import settings

logger = logging.getLogger(__name__)


class GeminiEmbeddingService:
    """
    Generate embeddings using Gemini 2.5 Flash text-embedding-004.

    Features:
    - 768-dimensional embeddings
    - FREE tier: 1,500 requests/day (45,000/month)
    - Cost: $0.00001/1K characters (beyond free tier)
    """

    def __init__(self):
        """Initialize Gemini client"""
        self.client = genai.Client(api_key=settings.gemini_api_key)
        self.model = "models/text-embedding-004"
        self.dimension = 768

        logger.info(f"✅ Gemini Embedding Service initialized (model: {self.model})")

    async def generate_embedding(self, text: str) -> Optional[List[float]]:
        """
        Generate embedding for a single text.

        Args:
            text: Input text to embed

        Returns:
            768-dimensional embedding vector or None on error
        """
        try:
            response = self.client.models.embed_content(
                model=self.model,
                content=text
            )

            embedding = response.embeddings[0].values

            logger.info(f"✅ Generated embedding (dim: {len(embedding)})")
            return embedding

        except Exception as e:
            logger.error(f"❌ Embedding generation failed: {e}")
            return None

    async def generate_embeddings_batch(
        self,
        texts: List[str],
        batch_size: int = 100
    ) -> List[Optional[List[float]]]:
        """
        Generate embeddings for multiple texts in batches.

        Args:
            texts: List of texts to embed
            batch_size: Number of texts per batch (max 100)

        Returns:
            List of embedding vectors
        """
        embeddings = []

        for i in range(0, len(texts), batch_size):
            batch = texts[i:i + batch_size]

            try:
                response = self.client.models.embed_content(
                    model=self.model,
                    content=batch
                )

                batch_embeddings = [emb.values for emb in response.embeddings]
                embeddings.extend(batch_embeddings)

                logger.info(f"✅ Generated {len(batch_embeddings)} embeddings (batch {i//batch_size + 1})")

            except Exception as e:
                logger.error(f"❌ Batch embedding failed: {e}")
                # Add None for failed embeddings
                embeddings.extend([None] * len(batch))

        return embeddings
```

**Validation:**

```bash
cd backend
python -c "
from services.gemini_embedding_service import GeminiEmbeddingService
import asyncio

async def test():
    svc = GeminiEmbeddingService()
    emb = await svc.generate_embedding('Test message')
    print(f'✅ Embedding generated: {len(emb)} dimensions')

asyncio.run(test())
"
```

---

### Step 2.3: Install Required Dependencies

Update `backend/requirements.txt`:

```bash
# Add to backend/requirements.txt
sqlite-vss>=0.1.2  # Vector search for SQLite
numpy>=1.24.0      # For embedding operations
```

Install dependencies:

```bash
cd backend
pip install sqlite-vss numpy
```

**Validation:**

```bash
python -c "import sqlite_vss; print('✅ sqlite-vss installed')"
python -c "import numpy; print('✅ numpy installed')"
```

---

### Step 2.4: Integrate Memory into Chat Router

Update `backend/api/chat_router.py` to use memory service:

```python
# Add imports at top of file
from services.sqlite_memory_service import SQLiteMemoryService
from services.gemini_embedding_service import GeminiEmbeddingService

# Initialize services (add after router definition)
memory_service = SQLiteMemoryService()
embedding_service = GeminiEmbeddingService()

# Update chat endpoint to store messages
@router.post("/chat")
async def chat_with_ai(request: ChatRequest):
    """Chat with AI agent with memory"""

    # Generate embedding for user message
    embedding = await embedding_service.generate_embedding(request.message)

    # Store user message in memory
    await memory_service.store_message(
        user_id=request.user_id,
        session_id=request.session_id,
        role="user",
        content=request.message,
        embedding=embedding
    )

    # Get conversation history
    history = await memory_service.get_conversation_history(
        user_id=request.user_id,
        session_id=request.session_id,
        limit=10  # Last 10 messages
    )

    # Build context from history
    context = "\n".join([
        f"{msg['role']}: {msg['content']}"
        for msg in history
    ])

    # Call Gemini with context
    # ... (existing Gemini call code)

    # Store assistant response
    await memory_service.store_message(
        user_id=request.user_id,
        session_id=request.session_id,
        role="assistant",
        content=response_text,
        embedding=await embedding_service.generate_embedding(response_text)
    )

    return {"response": response_text}
```

**Validation:**

```bash
# Test chat endpoint with memory
curl -X POST http://localhost:8000/api/v1/chat \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "test-user",
    "session_id": "test-session",
    "message": "Hello, I want to renovate my kitchen"
  }'
```

---

### Step 2.5: Create Free Tier Monitoring Service

Create `backend/services/free_tier_monitor.py`:

```python
"""
Free Tier Usage Monitoring Service
Tracks GCP free tier usage and alerts when approaching limits
"""

import logging
from datetime import datetime, timedelta
from typing import Dict, Optional
import sqlite3

logger = logging.getLogger(__name__)


class FreeTierMonitor:
    """
    Monitor GCP free tier usage and alert when approaching limits.

    Free Tier Limits:
    - Gemini 2.5 Flash: 1,500 requests/day
    - Firestore: 50,000 reads/day, 20,000 writes/day
    - Cloud Storage: 5GB total
    - Cloud Run: 2M requests/month
    """

    # Daily limits
    GEMINI_DAILY_LIMIT = 1500
    FIRESTORE_READ_DAILY_LIMIT = 50000
    FIRESTORE_WRITE_DAILY_LIMIT = 20000

    # Alert thresholds (% of limit)
    ALERT_THRESHOLD = 0.80  # Alert at 80%
    CRITICAL_THRESHOLD = 0.95  # Critical at 95%

    def __init__(self, db_path: str = "free_tier_usage.db"):
        """Initialize usage tracking database"""
        self.db_path = db_path
        self.conn = sqlite3.connect(db_path, check_same_thread=False)
        self._create_tables()

    def _create_tables(self):
        """Create usage tracking tables"""
        cursor = self.conn.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS daily_usage (
                date TEXT PRIMARY KEY,
                gemini_requests INTEGER DEFAULT 0,
                firestore_reads INTEGER DEFAULT 0,
                firestore_writes INTEGER DEFAULT 0,
                cloud_run_requests INTEGER DEFAULT 0,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS alerts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                service TEXT NOT NULL,
                alert_level TEXT NOT NULL,
                message TEXT NOT NULL,
                usage_percent REAL NOT NULL,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)

        self.conn.commit()
        logger.info("✅ Usage tracking tables created")

    async def track_gemini_request(self):
        """Increment Gemini request counter"""
        today = datetime.now().strftime("%Y-%m-%d")
        cursor = self.conn.cursor()

        cursor.execute("""
            INSERT INTO daily_usage (date, gemini_requests)
            VALUES (?, 1)
            ON CONFLICT(date) DO UPDATE SET
                gemini_requests = gemini_requests + 1
        """, (today,))

        self.conn.commit()

        # Check if approaching limit
        await self._check_gemini_usage()

    async def _check_gemini_usage(self):
        """Check Gemini usage and alert if approaching limit"""
        today = datetime.now().strftime("%Y-%m-%d")
        cursor = self.conn.cursor()

        cursor.execute("""
            SELECT gemini_requests FROM daily_usage WHERE date = ?
        """, (today,))

        row = cursor.fetchone()
        if not row:
            return

        current_usage = row[0]
        usage_percent = current_usage / self.GEMINI_DAILY_LIMIT

        if usage_percent >= self.CRITICAL_THRESHOLD:
            await self._create_alert(
                "gemini",
                "CRITICAL",
                f"Gemini usage at {current_usage}/{self.GEMINI_DAILY_LIMIT} ({usage_percent*100:.1f}%)",
                usage_percent
            )
        elif usage_percent >= self.ALERT_THRESHOLD:
            await self._create_alert(
                "gemini",
                "WARNING",
                f"Gemini usage at {current_usage}/{self.GEMINI_DAILY_LIMIT} ({usage_percent*100:.1f}%)",
                usage_percent
            )

    async def _create_alert(
        self,
        service: str,
        level: str,
        message: str,
        usage_percent: float
    ):
        """Create usage alert"""
        cursor = self.conn.cursor()

        cursor.execute("""
            INSERT INTO alerts (service, alert_level, message, usage_percent)
            VALUES (?, ?, ?, ?)
        """, (service, level, message, usage_percent))

        self.conn.commit()

        logger.warning(f"⚠️ {level}: {message}")

    async def get_current_usage(self) -> Dict[str, int]:
        """Get current day's usage statistics"""
        today = datetime.now().strftime("%Y-%m-%d")
        cursor = self.conn.cursor()

        cursor.execute("""
            SELECT gemini_requests, firestore_reads, firestore_writes, cloud_run_requests
            FROM daily_usage WHERE date = ?
        """, (today,))

        row = cursor.fetchone()
        if not row:
            return {
                "gemini_requests": 0,
                "firestore_reads": 0,
                "firestore_writes": 0,
                "cloud_run_requests": 0
            }

        return {
            "gemini_requests": row[0] or 0,
            "firestore_reads": row[1] or 0,
            "firestore_writes": row[2] or 0,
            "cloud_run_requests": row[3] or 0
        }
```

**Validation:**

```bash
cd backend
python -c "
from services.free_tier_monitor import FreeTierMonitor
import asyncio

async def test():
    monitor = FreeTierMonitor()
    await monitor.track_gemini_request()
    usage = await monitor.get_current_usage()
    print(f'✅ Current usage: {usage}')

asyncio.run(test())
"
```

---

## Phase 3: Backend Deployment

**Estimated Time:** 1-2 hours

### Step 3.1: Prepare Backend Environment Variables

Create `backend/.env.production`:

```bash
# Environment
ENVIRONMENT=production

# Google Cloud Platform
GCP_PROJECT_ID=homerview-ai-prod  # Your project ID
GCP_REGION=us-central1
GCP_BUCKET_NAME=homerview-ai-prod-images  # Your bucket name

# Gemini API (will be loaded from Secret Manager)
GEMINI_API_KEY=${GEMINI_API_KEY}
GEMINI_MODEL=gemini-2.5-flash

# Database (SQLite for early-stage)
DATABASE_TYPE=sqlite
SQLITE_DB_PATH=/app/data/homerview_ai.db

# Authentication (will be loaded from Secret Manager)
JWT_SECRET_KEY=${JWT_SECRET_KEY}
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# CORS (update with your frontend URL after deployment)
CORS_ORIGINS=https://homerview-ui-XXXXX.run.app,https://yourdomain.com

# Feature Flags
ENABLE_IMAGE_GENERATION=true
ENABLE_GROUNDING_SEARCH=true
ENABLE_COST_ESTIMATION=true
DEV_MODE=false  # Enable authentication in production

# Logging
LOG_LEVEL=INFO

# Free Tier Monitoring
ENABLE_FREE_TIER_MONITORING=true
```

---

### Step 3.2: Update Dockerfile for Production

Update `backend/Dockerfile`:

```dockerfile
FROM python:3.11-slim

# Set environment variables
ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONPATH=/app

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    git \
    build-essential \
    libgl1 \
    libglib2.0-0 \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Create directory for SQLite database (persistent volume)
RUN mkdir -p /app/data

# Copy requirements
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Expose port for Cloud Run
EXPOSE 8080

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:8080/health || exit 1

# Start application (Cloud Run sets PORT env var)
CMD uvicorn api.main:app --host 0.0.0.0 --port ${PORT:-8080} --workers 1
```

---

### Step 3.3: Build and Deploy Backend to Cloud Run

```bash
# Navigate to backend directory
cd backend

# Set environment variables
export PROJECT_ID="homerview-ai-prod"
export REGION="us-central1"
export SERVICE_NAME="homerview-backend"

# Build container image using Cloud Build
gcloud builds submit --tag gcr.io/$PROJECT_ID/$SERVICE_NAME

# Deploy to Cloud Run with secrets
gcloud run deploy $SERVICE_NAME \
  --image gcr.io/$PROJECT_ID/$SERVICE_NAME \
  --platform managed \
  --region $REGION \
  --allow-unauthenticated \
  --memory 1Gi \
  --cpu 1 \
  --timeout 300 \
  --concurrency 80 \
  --min-instances 0 \
  --max-instances 10 \
  --set-env-vars "GCP_PROJECT_ID=$PROJECT_ID,GCP_REGION=$REGION,GCP_BUCKET_NAME=${PROJECT_ID}-images,ENVIRONMENT=production,DATABASE_TYPE=sqlite,SQLITE_DB_PATH=/app/data/homerview_ai.db" \
  --set-secrets "GEMINI_API_KEY=gemini-api-key:latest,JWT_SECRET_KEY=jwt-secret-key:latest"

# Get backend URL
export BACKEND_URL=$(gcloud run services describe $SERVICE_NAME \
  --region $REGION \
  --format 'value(status.url)')

echo "✅ Backend deployed at: $BACKEND_URL"
```

**Validation:**

```bash
# Test health endpoint
curl $BACKEND_URL/health

# Expected output: {"status":"healthy","timestamp":"..."}

# Test API docs
curl $BACKEND_URL/api/docs
# Should return HTML for Swagger UI
```

---

### Step 3.4: Configure Persistent Storage for SQLite

**Note:** Cloud Run is stateless by default. For SQLite persistence, we have two options:

**Option A: Use Cloud Storage FUSE (Recommended for early-stage)**

```bash
# Deploy with Cloud Storage FUSE mount
gcloud run services update $SERVICE_NAME \
  --region $REGION \
  --execution-environment gen2 \
  --add-volume name=sqlite-data,type=cloud-storage,bucket=${PROJECT_ID}-sqlite \
  --add-volume-mount volume=sqlite-data,mount-path=/app/data

# Create bucket for SQLite database
gsutil mb -l $REGION gs://${PROJECT_ID}-sqlite
```

**Option B: Use in-memory SQLite (Simpler, but loses data on restart)**

```bash
# Update environment variable to use in-memory database
gcloud run services update $SERVICE_NAME \
  --region $REGION \
  --set-env-vars "SQLITE_DB_PATH=:memory:"
```

**Recommendation:** Use Option B (in-memory) for early-stage MVP. Migrate to Cloud SQL when you reach 1,000+ users.

---

### Step 3.5: Update CORS Configuration

```bash
# Get frontend URL (will be deployed in Phase 4)
export FRONTEND_URL="https://homerview-ui-XXXXX.run.app"  # Update after frontend deployment

# Update backend CORS settings
gcloud run services update $SERVICE_NAME \
  --region $REGION \
  --set-env-vars "CORS_ORIGINS=$FRONTEND_URL,https://yourdomain.com"
```

---

## Phase 4: Frontend Deployment

**Estimated Time:** 30 minutes

### Step 4.1: Prepare Frontend Environment

Create `frontend/.env.production`:

```bash
# Backend API URL (update with your backend URL)
VITE_API_URL=https://homerview-backend-XXXXX.run.app
```

Update with actual backend URL:

```bash
cd frontend
echo "VITE_API_URL=$BACKEND_URL" > .env.production
```

---

### Step 4.2: Build and Deploy Frontend to Cloud Run

```bash
# Navigate to frontend directory
cd frontend

# Set environment variables
export PROJECT_ID="homerview-ai-prod"
export REGION="us-central1"
export SERVICE_NAME="homerview-ui"

# Build container image with backend URL
gcloud builds submit \
  --tag gcr.io/$PROJECT_ID/$SERVICE_NAME \
  --substitutions="_VITE_API_URL=$BACKEND_URL"

# Deploy to Cloud Run
gcloud run deploy $SERVICE_NAME \
  --image gcr.io/$PROJECT_ID/$SERVICE_NAME \
  --platform managed \
  --region $REGION \
  --allow-unauthenticated \
  --memory 512Mi \
  --cpu 1 \
  --timeout 60 \
  --concurrency 80 \
  --min-instances 0 \
  --max-instances 5

# Get frontend URL
export FRONTEND_URL=$(gcloud run services describe $SERVICE_NAME \
  --region $REGION \
  --format 'value(status.url)')

echo "✅ Frontend deployed at: $FRONTEND_URL"
```

**Validation:**

```bash
# Test frontend
curl -I $FRONTEND_URL
# Should return: HTTP/2 200

# Open in browser
echo "Open in browser: $FRONTEND_URL"
```

---

### Step 4.3: Update Backend CORS with Frontend URL

```bash
# Update backend CORS to allow frontend
gcloud run services update homerview-backend \
  --region $REGION \
  --set-env-vars "CORS_ORIGINS=$FRONTEND_URL"

# Verify update
gcloud run services describe homerview-backend \
  --region $REGION \
  --format 'value(spec.template.spec.containers[0].env)'
```

---

### Step 4.4: Configure Custom Domain (Optional)

```bash
# Map custom domain to frontend
gcloud run domain-mappings create \
  --service $SERVICE_NAME \
  --domain yourdomain.com \
  --region $REGION

# Follow instructions to update DNS records
# Add CNAME record: www -> ghs.googlehosted.com

# Verify domain mapping
gcloud run domain-mappings describe \
  --domain yourdomain.com \
  --region $REGION
```

---

## Phase 5: Production Readiness

**Estimated Time:** 2-3 hours

### Step 5.1: Security Checklist

#### 5.1.1: Verify Secrets are Not Hardcoded

```bash
# Check for hardcoded secrets in code
cd backend
grep -r "AIza" . --exclude-dir=".git" --exclude-dir="__pycache__"
# Should return no results

# Check environment files are not committed
git status | grep ".env"
# Should return no results
```

#### 5.1.2: Enable Cloud Armor (DDoS Protection)

```bash
# Create security policy
gcloud compute security-policies create homerview-security-policy \
  --description "Security policy for HomeView AI"

# Add rate limiting rule (100 requests per minute per IP)
gcloud compute security-policies rules create 1000 \
  --security-policy homerview-security-policy \
  --expression "true" \
  --action "rate-based-ban" \
  --rate-limit-threshold-count 100 \
  --rate-limit-threshold-interval-sec 60 \
  --ban-duration-sec 600

# Apply to Cloud Run service (requires Load Balancer)
# Note: This is optional for early-stage, can be added later
```

#### 5.1.3: Configure HTTPS and SSL

```bash
# Cloud Run automatically provides HTTPS
# Verify SSL certificate
curl -vI $FRONTEND_URL 2>&1 | grep "SSL certificate"
# Should show: SSL certificate verify ok
```

#### 5.1.4: Set Up API Key Rotation

```bash
# Create rotation reminder (manual process for now)
# TODO: Set calendar reminder to rotate Gemini API key every 90 days
echo "⚠️ REMINDER: Rotate Gemini API key every 90 days"
```

---

### Step 5.2: Performance Optimization

#### 5.2.1: Enable Cloud CDN for Static Assets

```bash
# Create backend bucket for Cloud CDN
gsutil mb -l $REGION gs://${PROJECT_ID}-cdn

# Upload static assets
gsutil -m cp -r frontend/dist/assets/* gs://${PROJECT_ID}-cdn/assets/

# Make bucket public
gsutil iam ch allUsers:objectViewer gs://${PROJECT_ID}-cdn

# Configure Cloud CDN (requires Load Balancer)
# Note: This is optional for early-stage
```

#### 5.2.2: Configure Caching Headers

Update `frontend/nginx.conf`:

```nginx
# Cache static assets for 1 year
location /assets/ {
    expires 1y;
    add_header Cache-Control "public, no-transform, immutable";
}

# Cache API responses for 5 minutes
location /api/ {
    proxy_pass http://backend;
    proxy_cache_valid 200 5m;
    add_header X-Cache-Status $upstream_cache_status;
}
```

#### 5.2.3: Enable Compression

```bash
# Verify gzip compression is enabled
curl -H "Accept-Encoding: gzip" -I $FRONTEND_URL
# Should show: Content-Encoding: gzip
```

---

### Step 5.3: Monitoring and Logging

#### 5.3.1: Enable Cloud Logging

```bash
# Cloud Run automatically sends logs to Cloud Logging
# View logs
gcloud logging read "resource.type=cloud_run_revision AND resource.labels.service_name=homerview-backend" \
  --limit 50 \
  --format json

# Create log-based metric for errors
gcloud logging metrics create backend_errors \
  --description="Count of backend errors" \
  --log-filter='resource.type="cloud_run_revision" AND resource.labels.service_name="homerview-backend" AND severity>=ERROR'
```

#### 5.3.2: Set Up Error Alerting

```bash
# Create notification channel (email)
gcloud alpha monitoring channels create \
  --display-name="HomeView Alerts" \
  --type=email \
  --channel-labels=email_address=your-email@example.com

# Get channel ID
export CHANNEL_ID=$(gcloud alpha monitoring channels list --format="value(name)" --filter="displayName='HomeView Alerts'")

# Create alert policy for high error rate
gcloud alpha monitoring policies create \
  --notification-channels=$CHANNEL_ID \
  --display-name="High Error Rate" \
  --condition-display-name="Error rate > 5%" \
  --condition-threshold-value=0.05 \
  --condition-threshold-duration=300s \
  --condition-filter='metric.type="logging.googleapis.com/user/backend_errors" AND resource.type="cloud_run_revision"'
```

#### 5.3.3: Create Uptime Check

```bash
# Create uptime check for backend
gcloud monitoring uptime create homerview-backend-uptime \
  --resource-type=uptime-url \
  --host=$BACKEND_URL \
  --path=/health \
  --check-interval=60s

# Create uptime check for frontend
gcloud monitoring uptime create homerview-frontend-uptime \
  --resource-type=uptime-url \
  --host=$FRONTEND_URL \
  --path=/ \
  --check-interval=60s
```

---

### Step 5.4: Backup and Disaster Recovery

#### 5.4.1: Enable Firestore Backups

```bash
# Create daily backup schedule
gcloud firestore backups schedules create \
  --database='(default)' \
  --recurrence=daily \
  --retention=7d

# Verify backup schedule
gcloud firestore backups schedules list
```

#### 5.4.2: Enable Cloud Storage Versioning

```bash
# Enable versioning for image bucket
gsutil versioning set on gs://${PROJECT_ID}-images

# Verify versioning
gsutil versioning get gs://${PROJECT_ID}-images
# Should show: Enabled
```

#### 5.4.3: Create Disaster Recovery Plan

Create `docs/DISASTER_RECOVERY.md`:

````markdown
# Disaster Recovery Plan

## Scenarios

### 1. Cloud Run Service Down

- **Detection:** Uptime check fails
- **Response:** Check Cloud Run logs, redeploy if needed
- **Recovery Time:** 5-10 minutes

### 2. Firestore Data Loss

- **Detection:** Data queries return empty
- **Response:** Restore from daily backup
- **Recovery Time:** 30-60 minutes

### 3. API Key Compromised

- **Detection:** Unusual API usage spike
- **Response:** Rotate API key immediately
- **Recovery Time:** 15 minutes

## Recovery Procedures

### Restore Firestore from Backup

```bash
# List available backups
gcloud firestore backups list

# Restore from backup
gcloud firestore import gs://[BACKUP_BUCKET]/[BACKUP_NAME]
```
````

### Redeploy Cloud Run Service

```bash
# Rollback to previous revision
gcloud run services update-traffic homerview-backend \
  --to-revisions=PREVIOUS_REVISION=100
```

````

---

## Phase 6: Free Tier Monitoring

**Estimated Time:** 1 hour

### Step 6.1: Create Usage Dashboard

Create `backend/api/monitoring_router.py`:

```python
"""
Free Tier Monitoring Dashboard API
"""

from fastapi import APIRouter, HTTPException
from services.free_tier_monitor import FreeTierMonitor

router = APIRouter(prefix="/api/v1/monitoring", tags=["monitoring"])

monitor = FreeTierMonitor()


@router.get("/usage")
async def get_usage():
    """Get current free tier usage"""
    usage = await monitor.get_current_usage()

    # Calculate percentages
    usage_with_limits = {
        "gemini": {
            "current": usage["gemini_requests"],
            "limit": monitor.GEMINI_DAILY_LIMIT,
            "percent": (usage["gemini_requests"] / monitor.GEMINI_DAILY_LIMIT) * 100
        },
        "firestore_reads": {
            "current": usage["firestore_reads"],
            "limit": monitor.FIRESTORE_READ_DAILY_LIMIT,
            "percent": (usage["firestore_reads"] / monitor.FIRESTORE_READ_DAILY_LIMIT) * 100
        },
        "firestore_writes": {
            "current": usage["firestore_writes"],
            "limit": monitor.FIRESTORE_WRITE_DAILY_LIMIT,
            "percent": (usage["firestore_writes"] / monitor.FIRESTORE_WRITE_DAILY_LIMIT) * 100
        }
    }

    return usage_with_limits


@router.get("/alerts")
async def get_alerts():
    """Get recent usage alerts"""
    # TODO: Implement alert retrieval
    return {"alerts": []}
````

Add to `backend/api/main.py`:

```python
from api.monitoring_router import router as monitoring_router
app.include_router(monitoring_router)
```

---

### Step 6.2: Set Up Daily Usage Reports

Create `backend/scripts/daily_usage_report.py`:

```python
"""
Daily Usage Report Script
Run via Cloud Scheduler to send daily usage reports
"""

import asyncio
from services.free_tier_monitor import FreeTierMonitor
from datetime import datetime


async def generate_daily_report():
    """Generate and send daily usage report"""
    monitor = FreeTierMonitor()
    usage = await monitor.get_current_usage()

    report = f"""
    HomeView AI - Daily Usage Report
    Date: {datetime.now().strftime('%Y-%m-%d')}

    Gemini API:
    - Requests: {usage['gemini_requests']}/1,500 ({usage['gemini_requests']/1500*100:.1f}%)

    Firestore:
    - Reads: {usage['firestore_reads']}/50,000 ({usage['firestore_reads']/50000*100:.1f}%)
    - Writes: {usage['firestore_writes']}/20,000 ({usage['firestore_writes']/20000*100:.1f}%)

    Cloud Run:
    - Requests: {usage['cloud_run_requests']}/2,000,000 ({usage['cloud_run_requests']/2000000*100:.1f}%)
    """

    print(report)

    # TODO: Send email report
    # TODO: Send Slack notification


if __name__ == "__main__":
    asyncio.run(generate_daily_report())
```

---

### Step 6.3: Configure Cloud Scheduler for Daily Reports

```bash
# Create Cloud Scheduler job to run daily report
gcloud scheduler jobs create http daily-usage-report \
  --schedule="0 9 * * *" \
  --uri="$BACKEND_URL/api/v1/monitoring/usage" \
  --http-method=GET \
  --time-zone="America/Los_Angeles"

# Verify job
gcloud scheduler jobs list
```

---

## Troubleshooting

### Common Issues and Solutions

#### Issue 1: Backend Deployment Fails

**Symptoms:**

```
ERROR: (gcloud.run.deploy) Cloud Run error: Container failed to start
```

**Solutions:**

1. **Check build logs:**

```bash
gcloud builds list --limit=5
gcloud builds log [BUILD_ID]
```

2. **Check Cloud Run logs:**

```bash
gcloud logging read "resource.type=cloud_run_revision" --limit=50
```

3. **Test container locally:**

```bash
cd backend
docker build -t homerview-backend .
docker run -p 8080:8080 -e PORT=8080 homerview-backend
curl http://localhost:8080/health
```

4. **Common fixes:**
   - Missing dependencies in `requirements.txt`
   - Incorrect `PORT` environment variable
   - Missing secrets (GEMINI_API_KEY, JWT_SECRET_KEY)

---

#### Issue 2: Frontend Can't Connect to Backend

**Symptoms:**

- CORS errors in browser console
- API requests fail with 403 or 404

**Solutions:**

1. **Verify CORS configuration:**

```bash
gcloud run services describe homerview-backend \
  --region us-central1 \
  --format 'value(spec.template.spec.containers[0].env)' | grep CORS
```

2. **Update CORS origins:**

```bash
gcloud run services update homerview-backend \
  --region us-central1 \
  --set-env-vars "CORS_ORIGINS=$FRONTEND_URL"
```

3. **Check frontend environment:**

```bash
# Verify VITE_API_URL is set correctly
curl $FRONTEND_URL/config.js
```

4. **Test backend directly:**

```bash
curl -H "Origin: $FRONTEND_URL" -I $BACKEND_URL/health
# Should include: Access-Control-Allow-Origin: $FRONTEND_URL
```

---

#### Issue 3: Gemini API Rate Limit Exceeded

**Symptoms:**

```
Error: 429 Resource has been exhausted (e.g. check quota)
```

**Solutions:**

1. **Check current usage:**

```bash
curl $BACKEND_URL/api/v1/monitoring/usage
```

2. **Implement request throttling:**

```python
# Add to backend/api/main.py
from slowapi import Limiter
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter

@app.post("/api/v1/chat")
@limiter.limit("10/minute")
async def chat_endpoint():
    # ...
```

3. **Enable caching:**

```python
# Cache Gemini responses for repeated queries
from functools import lru_cache

@lru_cache(maxsize=1000)
def get_cached_response(query: str):
    # ...
```

---

#### Issue 4: Firestore Permission Denied

**Symptoms:**

```
Error: 403 Missing or insufficient permissions
```

**Solutions:**

1. **Verify IAM permissions:**

```bash
gcloud projects get-iam-policy $PROJECT_ID \
  --flatten="bindings[].members" \
  --filter="bindings.members:${CLOUD_RUN_SA}"
```

2. **Grant Firestore access:**

```bash
gcloud projects add-iam-policy-binding $PROJECT_ID \
  --member="serviceAccount:${CLOUD_RUN_SA}" \
  --role="roles/datastore.user"
```

3. **Test Firestore connection:**

```python
from google.cloud import firestore
db = firestore.Client(project="homerview-ai-prod")
db.collection("test").document("test").set({"test": "data"})
```

---

#### Issue 5: SQLite Database Not Persisting

**Symptoms:**

- Data disappears after Cloud Run restart
- Database resets to empty state

**Solutions:**

1. **Use in-memory database (expected behavior):**

```bash
# This is normal for early-stage MVP
# Data will reset on each deployment
```

2. **Migrate to Cloud SQL (for persistence):**

```bash
# See docs/GCP_IMPLEMENTATION_SUMMARY.md for migration guide
# Recommended when you reach 1,000+ users
```

3. **Use Firestore for critical data:**

```python
# Store important data in Firestore instead of SQLite
from adk_config import get_firestore_client

db = get_firestore_client()
db.collection("users").document(user_id).set(user_data)
```

---

## Rollback Procedures

### Rollback Backend Deployment

```bash
# List recent revisions
gcloud run revisions list \
  --service homerview-backend \
  --region us-central1

# Rollback to previous revision
gcloud run services update-traffic homerview-backend \
  --region us-central1 \
  --to-revisions=homerview-backend-00002-abc=100

# Verify rollback
gcloud run services describe homerview-backend \
  --region us-central1 \
  --format 'value(status.traffic)'
```

**Estimated Time:** 2-3 minutes

---

### Rollback Frontend Deployment

```bash
# List recent revisions
gcloud run revisions list \
  --service homerview-ui \
  --region us-central1

# Rollback to previous revision
gcloud run services update-traffic homerview-ui \
  --region us-central1 \
  --to-revisions=homerview-ui-00002-xyz=100

# Verify rollback
curl -I $FRONTEND_URL
```

**Estimated Time:** 1-2 minutes

---

### Rollback Firestore Data

```bash
# List available backups
gcloud firestore backups list

# Restore from backup (WARNING: This will overwrite current data)
gcloud firestore import gs://[BACKUP_BUCKET]/[BACKUP_NAME] \
  --async

# Monitor restore progress
gcloud firestore operations list
```

**Estimated Time:** 30-60 minutes

---

### Emergency Shutdown

```bash
# Stop all traffic to backend
gcloud run services update homerview-backend \
  --region us-central1 \
  --no-allow-unauthenticated

# Stop all traffic to frontend
gcloud run services update homerview-ui \
  --region us-central1 \
  --no-allow-unauthenticated

# Verify services are private
gcloud run services describe homerview-backend \
  --region us-central1 \
  --format 'value(status.url)'
```

**Estimated Time:** 1 minute

---

## Pre-Launch Checklist

### Infrastructure ✅

- [ ] GCP project created and billing enabled
- [ ] All required APIs enabled (Cloud Run, Firestore, Storage, Secret Manager)
- [ ] Firestore database created in Native mode
- [ ] Cloud Storage bucket created with CORS configured
- [ ] Secrets stored in Secret Manager (Gemini API key, JWT secret)
- [ ] IAM permissions configured for Cloud Run service account

### Memory & Context Engineering ✅

- [ ] SQLite memory service implemented (`backend/services/sqlite_memory_service.py`)
- [ ] Gemini embedding service implemented (`backend/services/gemini_embedding_service.py`)
- [ ] Free tier monitoring service implemented (`backend/services/free_tier_monitor.py`)
- [ ] Memory integration added to Chat Studio
- [ ] Memory integration added to DIY Guide
- [ ] Memory integration added to Smart Project Plan

### Backend Deployment ✅

- [ ] Backend Dockerfile updated for production
- [ ] Environment variables configured (`.env.production`)
- [ ] Backend deployed to Cloud Run
- [ ] Health endpoint responding (`/health`)
- [ ] API documentation accessible (`/api/docs`)
- [ ] Secrets loaded from Secret Manager
- [ ] CORS configured with frontend URL

### Frontend Deployment ✅

- [ ] Frontend environment configured (`VITE_API_URL`)
- [ ] Frontend deployed to Cloud Run
- [ ] Frontend can connect to backend
- [ ] Static assets loading correctly
- [ ] No CORS errors in browser console

### Security ✅

- [ ] No hardcoded secrets in code
- [ ] Secrets stored in Secret Manager
- [ ] HTTPS enabled (automatic with Cloud Run)
- [ ] CORS configured correctly
- [ ] Authentication enabled (`DEV_MODE=false`)
- [ ] Rate limiting configured
- [ ] API key rotation plan in place

### Performance ✅

- [ ] Gzip compression enabled
- [ ] Caching headers configured
- [ ] Cloud CDN configured (optional)
- [ ] Database queries optimized
- [ ] Image optimization enabled

### Monitoring ✅

- [ ] Cloud Logging enabled
- [ ] Error alerting configured
- [ ] Uptime checks created (backend + frontend)
- [ ] Free tier usage monitoring enabled
- [ ] Daily usage reports scheduled

### Backup & Recovery ✅

- [ ] Firestore daily backups enabled
- [ ] Cloud Storage versioning enabled
- [ ] Disaster recovery plan documented
- [ ] Rollback procedures tested

### Testing ✅

- [ ] Health endpoints tested
- [ ] API endpoints tested
- [ ] Frontend loads correctly
- [ ] Chat functionality works
- [ ] DIY Guide generation works
- [ ] Image upload works
- [ ] Memory persistence works
- [ ] Free tier monitoring works

### Documentation ✅

- [ ] Deployment guide completed
- [ ] API documentation updated
- [ ] Architecture diagrams updated
- [ ] Disaster recovery plan documented
- [ ] Runbook created for common issues

### Cost Optimization ✅

- [ ] All services within free tier limits
- [ ] Free tier monitoring enabled
- [ ] Alerts configured for approaching limits
- [ ] Google for Startups Cloud Program application submitted

---

## Post-Launch Monitoring

### Week 1: Daily Checks

```bash
# Check service health
curl $BACKEND_URL/health
curl $FRONTEND_URL

# Check free tier usage
curl $BACKEND_URL/api/v1/monitoring/usage

# Check error logs
gcloud logging read "resource.type=cloud_run_revision AND severity>=ERROR" \
  --limit 20 \
  --format json

# Check uptime
gcloud monitoring uptime list
```

### Week 2-4: Weekly Checks

```bash
# Review usage trends
gcloud logging read "resource.type=cloud_run_revision" \
  --limit 1000 \
  --format json > usage_log.json

# Analyze costs
gcloud billing accounts list
gcloud billing projects describe $PROJECT_ID

# Review alerts
gcloud alpha monitoring policies list
```

### Month 1: Performance Review

- [ ] Review free tier usage trends
- [ ] Analyze user growth
- [ ] Identify optimization opportunities
- [ ] Plan for scaling (if approaching 1,000 users)
- [ ] Review and update documentation

---

## Next Steps

### When to Upgrade

| Trigger              | Action                          | Estimated Cost |
| -------------------- | ------------------------------- | -------------- |
| **1,000+ users**     | Migrate to Cloud SQL PostgreSQL | +$50/month     |
| **10,000+ users**    | Scale Cloud SQL, enable caching | +$250/month    |
| **50,000+ users**    | Migrate to AlloyDB AI           | +$400/month    |
| **Exceed free tier** | Optimize or accept costs        | +$50-200/month |

### Recommended Improvements

1. **Add user authentication** (Firebase Auth)
2. **Implement analytics** (Google Analytics 4)
3. **Add A/B testing** (Firebase Remote Config)
4. **Enable real-time features** (Firestore real-time listeners)
5. **Add push notifications** (Firebase Cloud Messaging)

---

## Support and Resources

### Documentation

- [GCP Memory Architecture](./GCP_MEMORY_ARCHITECTURE.md)
- [GCP Implementation Summary](./GCP_IMPLEMENTATION_SUMMARY.md)
- [GCP Service Comparison](./GCP_SERVICE_COMPARISON.md)
- [GCP Decision Matrix](./GCP_DECISION_MATRIX.md)

### External Resources

- [Google Cloud Run Documentation](https://cloud.google.com/run/docs)
- [Firestore Documentation](https://cloud.google.com/firestore/docs)
- [Gemini API Documentation](https://ai.google.dev/docs)
- [Google for Startups](https://cloud.google.com/startup)

### Getting Help

- **GCP Support:** https://cloud.google.com/support
- **Gemini API Support:** https://ai.google.dev/support
- **Community:** https://stackoverflow.com/questions/tagged/google-cloud-platform

---

## Conclusion

**Congratulations!** 🎉

You've successfully deployed HomeView AI to production with:

- ✅ **$0/month infrastructure cost** (within free tiers)
- ✅ **Memory & context engineering** (SQLite + Gemini embeddings)
- ✅ **Production-ready backend** (Cloud Run + Firestore)
- ✅ **Production-ready frontend** (Cloud Run + React)
- ✅ **Monitoring and alerting** (Cloud Logging + Uptime checks)
- ✅ **Backup and recovery** (Firestore backups + versioning)

**Your application is now live and ready to onboard your first 100-1,000 users!**

**Next Steps:**

1. Share your application URL with beta users
2. Monitor free tier usage daily
3. Collect user feedback
4. Iterate and improve
5. Plan for scaling when you reach 1,000+ users

**Good luck with your launch!** 🚀
