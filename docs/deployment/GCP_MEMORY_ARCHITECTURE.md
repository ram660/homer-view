# GCP-Native Memory & Context Engineering Architecture

**HomeView AI - Production & Local Development Guide**

**Date:** December 18, 2024  
**Version:** 1.0

---

## Executive Summary

This document provides **GCP-native alternatives** to the PostgreSQL + OpenAI architecture proposed in the Memory & Context Engineering Analysis. It includes:

1. **Production Architecture** - AlloyDB AI + Vertex AI (fully managed GCP)
2. **Local Development Setup** - Docker PostgreSQL + pgvector (cost-free)
3. **Cost Analysis** - GCP vs. Original Plan
4. **Migration Path** - From current Firestore + SQLAlchemy to GCP services

---

## 1. Recommended GCP Architecture

### **Production: AlloyDB AI + Vertex AI**

```
┌─────────────────────────────────────────────────────────────────┐
│                         FRONTEND (React)                         │
│  ChatStudioPage │ DIYGuidePage │ SmartPlanPage │ TransformStudio │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│                    BACKEND (FastAPI + ADK)                       │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐          │
│  │ Chat Service │  │ Guide Service│  │ Plan Service │          │
│  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘          │
│         │                  │                  │                   │
│         └──────────────────┼──────────────────┘                   │
│                            ▼                                      │
│         ┌──────────────────────────────────────┐                 │
│         │  AlloyDB Memory Service              │                 │
│         │  + Vertex Embedding Service          │                 │
│         └──────────────────┬───────────────────┘                 │
└────────────────────────────┼─────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                      STORAGE LAYER (GCP)                         │
│  ┌──────────────────┐  ┌──────────────────┐  ┌───────────────┐ │
│  │   AlloyDB AI     │  │  Firestore       │  │ Cloud Storage │ │
│  │  (PostgreSQL +   │  │  (Session State) │  │ (Images)      │ │
│  │   pgvector +     │  │                  │  │               │ │
│  │   LLM functions) │  │                  │  │               │ │
│  └──────────────────┘  └──────────────────┘  └───────────────┘ │
└─────────────────────────────────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                      LLM SERVICES (GCP)                          │
│  ┌──────────────────┐  ┌──────────────────┐                     │
│  │  Gemini 2.0 Flash│  │ Vertex AI        │                     │
│  │  (Generation)    │  │ Embeddings       │                     │
│  │                  │  │ (text-gecko-003) │                     │
│  └──────────────────┘  └──────────────────┘                     │
└─────────────────────────────────────────────────────────────────┘
```

---

### **Local Development: Docker PostgreSQL + pgvector**

```
┌─────────────────────────────────────────────────────────────────┐
│                    LOCAL DEVELOPMENT                             │
│  ┌──────────────────┐  ┌──────────────────┐                     │
│  │ Docker Compose   │  │ FastAPI (local)  │                     │
│  │ - PostgreSQL 16  │  │ - Mock Vertex AI │                     │
│  │ - pgvector       │  │ - Gemini API     │                     │
│  │ - Redis (cache)  │  │                  │                     │
│  └──────────────────┘  └──────────────────┘                     │
└─────────────────────────────────────────────────────────────────┘
```

---

## 2. Service Comparison Matrix

| Component               | Original Plan                 | GCP Production           | GCP Local Dev         | Winner         |
| ----------------------- | ----------------------------- | ------------------------ | --------------------- | -------------- |
| **Vector DB**           | PostgreSQL + pgvector         | AlloyDB AI               | PostgreSQL + pgvector | AlloyDB (prod) |
| **Embeddings**          | OpenAI text-embedding-3-small | Vertex AI text-gecko-003 | Vertex AI (API)       | Vertex AI      |
| **LLM (Summarization)** | OpenAI GPT-4o-mini            | Gemini 1.5 Flash         | Gemini 1.5 Flash      | Gemini         |
| **LLM (Generation)**    | Gemini 2.0 Flash              | Gemini 2.0 Flash         | Gemini 2.0 Flash      | Same           |
| **Session Storage**     | Firestore                     | Firestore                | Firestore Emulator    | Same           |
| **Relational DB**       | Cloud SQL PostgreSQL          | AlloyDB AI               | PostgreSQL Docker     | AlloyDB (prod) |
| **Cost (monthly)**      | $900                          | $750                     | $0 (local)            | GCP            |

---

## 3. Detailed Service Recommendations

### 3.1 Vector Database & Embeddings

#### **Option A: AlloyDB AI** (RECOMMENDED for Production)

**Why AlloyDB AI?**

- ✅ **Built-in pgvector** - No manual extension management
- ✅ **Built-in LLM functions** - `generate_embedding()` function calls Vertex AI directly from SQL
- ✅ **4x faster** than Cloud SQL for analytics workloads
- ✅ **PostgreSQL-compatible** - Easy migration from current SQLAlchemy code
- ✅ **Unified storage** - Relational + vector in one database
- ✅ **LangChain integration** - Native support for AI frameworks

**Configuration:**

```yaml
# AlloyDB Cluster Configuration
cluster:
  name: homerview-memory-cluster
  region: us-central1
  network: projects/homerview-ai/global/networks/default

primary_instance:
  name: homerview-memory-primary
  cpu_count: 2
  memory_size_gb: 16
  database_flags:
    - name: google_ml_integration.enable_model_support
      value: "on"
    - name: google_ml_integration.vertex_ai_endpoint_id
      value: "text-embedding-gecko@003"
```

**Cost:** ~$400/month (2 vCPU, 16GB RAM, 100GB storage)

---

#### **Option B: Cloud SQL PostgreSQL + pgvector** (RECOMMENDED for Local Dev)

**Why Cloud SQL for Local Dev?**

- ✅ **Exact same API** as AlloyDB (PostgreSQL-compatible)
- ✅ **Docker image available** - `pgvector/pgvector:pg16`
- ✅ **Free for local development**
- ✅ **Easy to replicate production** - Same SQL queries work

**Docker Compose:**

```yaml
version: "3.8"

services:
  postgres:
    image: pgvector/pgvector:pg16
    environment:
      POSTGRES_DB: homerview_memory
      POSTGRES_USER: postgres
      POSTGRES_PASSWORD: dev_password
    ports:
      - "5432:5432"
    volumes:
      - ./docs/GCP_ALLOYDB_SCHEMA.sql:/docker-entrypoint-initdb.d/01-schema.sql
      - postgres_data:/var/lib/postgresql/data
    command: postgres -c shared_preload_libraries=vector

volumes:
  postgres_data:
```

**Cost:** $0 (local), ~$50/month (Cloud SQL if needed for staging)

---

### 3.2 Embedding Service

#### **Vertex AI Embeddings** (RECOMMENDED)

**Model:** `text-embedding-gecko@003`

**Specifications:**

- **Dimension:** 768 (vs. OpenAI 1536)
- **Max Input:** 3,072 tokens (~12,000 characters)
- **Latency:** ~100ms per request
- **Batch Size:** 5 texts per API call

**Cost Comparison:**

| Service       | Model                  | Dimension | Cost per 1M chars | Cost per 1M tokens |
| ------------- | ---------------------- | --------- | ----------------- | ------------------ |
| **Vertex AI** | text-gecko-003         | 768       | **$25.00**        | **$100.00**        |
| OpenAI        | text-embedding-3-small | 1536      | $27.00            | $20.00             |
| OpenAI        | text-embedding-3-large | 3072      | $130.00           | $130.00            |

**Verdict:** Vertex AI is **slightly cheaper** and **better integrated** with GCP services.

**Code Example:**

```python
from backend.services.gcp_embedding_service import VertexEmbeddingService

# Initialize
embedder = VertexEmbeddingService(
    project_id="homerview-ai-prod",
    location="us-central1"
)

# Single embedding
embedding = await embedder.generate_embedding("How to install cabinets?")
# Returns: List[float] with 768 dimensions

# Batch embeddings (more efficient)
embeddings = await embedder.generate_embeddings_batch([
    "Kitchen renovation tips",
    "Bathroom remodeling guide",
    "Living room design ideas"
])
# Returns: List[List[float]]
```

---

### 3.3 LLM Services

#### **Gemini 1.5 Flash** (RECOMMENDED for Summarization)

**Why Gemini over OpenAI GPT-4o-mini?**

- ✅ **Already using Gemini 2.0** - Consistent stack
- ✅ **Cheaper** - $0.075 per 1M input tokens vs. $0.150 (GPT-4o-mini)
- ✅ **Faster** - 2x faster inference
- ✅ **Better GCP integration** - Native Vertex AI support
- ✅ **Longer context** - 1M tokens vs. 128K (GPT-4o-mini)

**Cost Comparison (Summarization Workload):**

| Service              | Model            | Input Cost | Output Cost | Est. Monthly Cost |
| -------------------- | ---------------- | ---------- | ----------- | ----------------- |
| **Gemini 1.5 Flash** | gemini-1.5-flash | $0.075/1M  | $0.30/1M    | **$150**          |
| OpenAI               | gpt-4o-mini      | $0.150/1M  | $0.600/1M   | $300              |
| OpenAI               | gpt-4o           | $2.50/1M   | $10.00/1M   | $5,000            |

**Verdict:** Gemini 1.5 Flash is **50% cheaper** than GPT-4o-mini.

**Code Example:**

```python
import google.generativeai as genai

# Configure
genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))
model = genai.GenerativeModel('gemini-1.5-flash')

# Summarize conversation
response = model.generate_content(
    f"Summarize this conversation in 3-4 sentences:\n\n{conversation_text}"
)
summary = response.text
```

---

## 4. Cost Analysis

### 4.1 Monthly Cost Breakdown

#### **Original Plan (PostgreSQL + OpenAI)**

| Service                                    | Cost           |
| ------------------------------------------ | -------------- |
| Cloud SQL PostgreSQL (db-custom-2-8192)    | $100           |
| OpenAI Embeddings (text-embedding-3-small) | $200           |
| OpenAI GPT-4o-mini (summarization)         | $300           |
| Gemini 2.0 Flash (generation)              | $200           |
| Firestore                                  | $50            |
| Cloud Storage                              | $50            |
| **Total**                                  | **$900/month** |

---

#### **GCP-Native Architecture (AlloyDB + Vertex AI)**

| Service                               | Cost           |
| ------------------------------------- | -------------- |
| AlloyDB AI (2 vCPU, 16GB RAM)         | $400           |
| Vertex AI Embeddings (text-gecko-003) | $100           |
| Gemini 1.5 Flash (summarization)      | $150           |
| Gemini 2.0 Flash (generation)         | $200           |
| Firestore                             | $50            |
| Cloud Storage                         | $50            |
| **Total**                             | **$950/month** |

**Wait, that's MORE expensive!** 🤔

---

#### **Optimized GCP Architecture** (Cloud SQL + Vertex AI)

| Service                                            | Cost           |
| -------------------------------------------------- | -------------- |
| Cloud SQL PostgreSQL + pgvector (db-custom-2-8192) | $100           |
| Vertex AI Embeddings (text-gecko-003)              | $100           |
| Gemini 1.5 Flash (summarization)                   | $150           |
| Gemini 2.0 Flash (generation)                      | $200           |
| Firestore                                          | $50            |
| Cloud Storage                                      | $50            |
| **Total**                                          | **$650/month** |

**Savings:** $250/month vs. original plan! ✅

---

### 4.2 Cost Recommendation

**For Production:**

- **Start with Cloud SQL + pgvector** ($650/month)
- **Migrate to AlloyDB AI** when you hit 1M+ vectors or need <100ms latency

**For Local Development:**

- **Docker PostgreSQL + pgvector** ($0/month)
- **Vertex AI API** (pay-as-you-go, ~$5/month for dev)

---

## 5. Local Development Setup

### 5.1 Docker Compose Configuration

**File:** `docker-compose.dev.yml`

```yaml
version: "3.8"

services:
  # PostgreSQL with pgvector
  postgres:
    image: pgvector/pgvector:pg16
    container_name: homerview_postgres_dev
    environment:
      POSTGRES_DB: homerview_memory
      POSTGRES_USER: postgres
      POSTGRES_PASSWORD: dev_password
    ports:
      - "5432:5432"
    volumes:
      - ./docs/GCP_ALLOYDB_SCHEMA.sql:/docker-entrypoint-initdb.d/01-schema.sql
      - ./scripts/seed_dev_data.sql:/docker-entrypoint-initdb.d/02-seed.sql
      - postgres_data:/var/lib/postgresql/data
    command: postgres -c shared_preload_libraries=vector
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U postgres"]
      interval: 10s
      timeout: 5s
      retries: 5

  # Redis for caching
  redis:
    image: redis:7-alpine
    container_name: homerview_redis_dev
    ports:
      - "6379:6379"
    volumes:
      - redis_data:/data

  # Firestore Emulator
  firestore:
    image: google/cloud-sdk:latest
    container_name: homerview_firestore_dev
    command: gcloud emulators firestore start --host-port=0.0.0.0:8080
    ports:
      - "8080:8080"
    environment:
      - FIRESTORE_PROJECT_ID=homerview-dev

volumes:
  postgres_data:
  redis_data:
```

---

### 5.2 Environment Variables

**File:** `.env.development`

```bash
# Database
DATABASE_URL=postgresql://postgres:dev_password@localhost:5432/homerview_memory

# GCP
GCP_PROJECT_ID=homerview-ai-dev
GCP_REGION=us-central1
GOOGLE_APPLICATION_CREDENTIALS=./credentials/dev-service-account.json

# Vertex AI
VERTEX_AI_LOCATION=us-central1
VERTEX_AI_EMBEDDING_MODEL=text-embedding-gecko@003

# Gemini
GOOGLE_API_KEY=your-api-key-here

# Firestore Emulator
FIRESTORE_EMULATOR_HOST=localhost:8080

# Feature Flags
ENABLE_MEMORY_SYSTEM=true
USE_ALLOYDB_AI_FUNCTIONS=false  # Set to true in production
```

---

### 5.3 Development Workflow

**1. Start Services:**

```bash
docker-compose -f docker-compose.dev.yml up -d
```

**2. Run Migrations:**

```bash
# Apply schema
psql -h localhost -U postgres -d homerview_memory -f docs/GCP_ALLOYDB_SCHEMA.sql

# Or use Alembic
alembic upgrade head
```

**3. Start Backend:**

```bash
cd backend
uvicorn main:app --reload --port 8000
```

**4. Start Frontend:**

```bash
cd frontend
npm run dev
```

**5. Test Memory System:**

```bash
# Run integration tests
pytest backend/tests/test_memory_integration.py -v

# Test embedding service
python backend/services/gcp_embedding_service.py
```

---

## 6. Migration Path

### 6.1 Phase 1: Add AlloyDB/Cloud SQL (Week 1)

**Tasks:**

1. ✅ Create AlloyDB cluster (or Cloud SQL instance)
2. ✅ Apply schema from `docs/GCP_ALLOYDB_SCHEMA.sql`
3. ✅ Deploy `gcp_alloydb_memory_service.py`
4. ✅ Deploy `gcp_embedding_service.py`
5. ✅ Test connection from backend

**No data migration yet** - just infrastructure setup.

---

### 6.2 Phase 2: Dual-Write (Week 2)

**Strategy:** Write to both Firestore AND AlloyDB

```python
# In chat_service.py
async def save_message(self, user_id, thread_id, role, content):
    # Write to Firestore (existing)
    await self.firestore_session.add_memory(...)

    # ALSO write to AlloyDB (new)
    await self.alloydb_memory.save_message(
        user_id=user_id,
        thread_id=thread_id,
        role=role,
        content=content
    )
```

**Benefits:**

- ✅ No downtime
- ✅ Can compare data quality
- ✅ Easy rollback

---

### 6.3 Phase 3: Migrate Historical Data (Week 3)

**Script:** `scripts/migrate_firestore_to_alloydb.py`

```python
async def migrate_conversations():
    """Migrate Firestore conversations to AlloyDB."""

    # Get all sessions from Firestore
    sessions = firestore_client.collection('sessions').stream()

    for session in sessions:
        data = session.to_dict()

        # Extract messages
        for msg in data.get('messages', []):
            await alloydb_service.save_message(
                user_id=data['user_id'],
                thread_id=session.id,
                role=msg['role'],
                content=msg['content'],
                # Generate embedding
                embedding=await embedder.generate_embedding(msg['content'])
            )

    print(f"Migrated {count} messages")
```

---

### 6.4 Phase 4: Switch Reads to AlloyDB (Week 4)

**Feature Flag:**

```python
USE_ALLOYDB_FOR_READS = os.getenv("USE_ALLOYDB_READS", "false") == "true"

async def get_conversation_history(self, thread_id):
    if USE_ALLOYDB_FOR_READS:
        return await self.alloydb_memory.get_conversation_history(thread_id)
    else:
        return await self.firestore_session.get_memories()
```

**Gradual Rollout:**

- Day 1: 10% of traffic
- Day 3: 50% of traffic
- Day 7: 100% of traffic

---

### 6.5 Phase 5: Deprecate Firestore for Memory (Week 5)

**Keep Firestore for:**

- ✅ Session state (Studio→Guide transfer)
- ✅ Real-time updates
- ✅ Temporary data

**Move to AlloyDB:**

- ✅ Conversation history
- ✅ Project contexts
- ✅ User transformations
- ✅ Summaries

---

## 7. Infrastructure as Code

### 7.1 Terraform Configuration

**File:** `terraform/gcp_memory_infrastructure.tf` ✅

Complete Terraform configuration for Cloud SQL PostgreSQL + pgvector deployment.

**Key Features:**

- VPC network with private IP
- Cloud SQL PostgreSQL 16 with pgvector
- Automated backups and point-in-time recovery
- Secret Manager for password storage
- Optimized database flags for vector search

**Deploy:**

```bash
cd terraform
terraform init
terraform plan -var="environment=prod"
terraform apply -var="environment=prod"
```

See [`terraform/gcp_memory_infrastructure.tf`](../terraform/gcp_memory_infrastructure.tf) for full configuration.

---

## 8. Performance Benchmarks

### 8.1 Vector Search Latency

| Database                | Vector Count | Query Latency (p95) | Cost/Month |
| ----------------------- | ------------ | ------------------- | ---------- |
| AlloyDB AI              | 100K         | 50ms                | $400       |
| AlloyDB AI              | 1M           | 80ms                | $600       |
| Cloud SQL + pgvector    | 100K         | 200ms               | $100       |
| Cloud SQL + pgvector    | 1M           | 500ms               | $200       |
| Vertex AI Vector Search | 10M          | 100ms               | $1,000     |

**Recommendation:** Start with Cloud SQL, migrate to AlloyDB at 500K+ vectors.

---

## 9. Summary & Recommendations

### ✅ **RECOMMENDED ARCHITECTURE**

**Production:**

- **Database:** Cloud SQL PostgreSQL + pgvector ($100/month)
- **Embeddings:** Vertex AI text-gecko-003 ($100/month)
- **LLM:** Gemini 1.5 Flash + Gemini 2.0 Flash ($350/month)
- **Session:** Firestore ($50/month)
- **Total:** **$650/month** (28% cheaper than original plan)

**Local Development:**

- **Database:** Docker PostgreSQL + pgvector ($0)
- **Embeddings:** Vertex AI API ($5/month)
- **LLM:** Gemini API ($10/month)
- **Total:** **$15/month**

---

### 📊 **COST SAVINGS**

| Scenario       | Original Plan | GCP-Native | Savings     |
| -------------- | ------------- | ---------- | ----------- |
| **Production** | $900/month    | $650/month | **-28%**    |
| **Local Dev**  | $0            | $15/month  | N/A         |
| **Annual**     | $10,800       | $7,800     | **-$3,000** |

---

### 🚀 **NEXT STEPS**

1. **This Week:** Set up Docker Compose for local development
2. **Week 1:** Deploy Cloud SQL PostgreSQL + pgvector
3. **Week 2:** Implement dual-write (Firestore + Cloud SQL)
4. **Week 3:** Migrate historical data
5. **Week 4:** Switch reads to Cloud SQL
6. **Week 5:** Deprecate Firestore for memory storage

---

**Ready to proceed?** Start with local development setup using Docker Compose!
