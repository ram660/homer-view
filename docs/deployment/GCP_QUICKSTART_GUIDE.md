# GCP Memory Engineering - Quick Start Guide

**Get started with GCP-native memory & context engineering in 30 minutes**

---

## 🚀 Quick Start (Local Development)

### Step 1: Start Local Services (5 minutes)

```bash
# Clone repository
cd ~/Downloads/home-owner

# Start PostgreSQL + Redis + Firestore
docker-compose -f docker-compose.dev.yml up -d

# Verify services are running
docker-compose -f docker-compose.dev.yml ps

# Expected output:
# homeview_postgres_dev    running    0.0.0.0:5432->5432/tcp
# homeview_redis_dev       running    0.0.0.0:6379->6379/tcp
# homeview_firestore_dev   running    0.0.0.0:8080->8080/tcp
```

---

### Step 2: Configure Environment (2 minutes)

```bash
# Copy environment template
cp .env.example .env.development

# Edit .env.development
nano .env.development
```

**Required variables:**
```bash
# Database
DATABASE_URL=postgresql://postgres:dev_password@localhost:5432/homeview_memory

# GCP
GCP_PROJECT_ID=homeview-ai-dev
GCP_REGION=us-central1
GOOGLE_APPLICATION_CREDENTIALS=./credentials/dev-service-account.json

# Vertex AI
VERTEX_AI_LOCATION=us-central1
VERTEX_AI_EMBEDDING_MODEL=text-embedding-gecko@003

# Gemini
GOOGLE_API_KEY=your-gemini-api-key-here

# Firestore Emulator
FIRESTORE_EMULATOR_HOST=localhost:8080

# Feature Flags
ENABLE_MEMORY_SYSTEM=true
USE_ALLOYDB_AI_FUNCTIONS=false  # Set to true in production
```

---

### Step 3: Install Dependencies (3 minutes)

```bash
# Backend dependencies
cd backend
pip install -r requirements.txt

# Install GCP-specific packages
pip install google-cloud-aiplatform google-generativeai asyncpg pgvector

# Frontend dependencies (if needed)
cd ../frontend
npm install
```

---

### Step 4: Initialize Database (2 minutes)

```bash
# Apply schema
psql -h localhost -U postgres -d homeview_memory -f docs/GCP_ALLOYDB_SCHEMA.sql

# Verify pgvector extension
psql -h localhost -U postgres -d homeview_memory -c "SELECT * FROM pg_extension WHERE extname = 'vector';"

# Expected output:
#  extname | extowner | extnamespace | extrelocatable | extversion
# ---------+----------+--------------+----------------+------------
#  vector  |       10 |         2200 | t              | 0.5.1
```

---

### Step 5: Test Services (5 minutes)

```bash
# Test embedding service
cd backend
python services/gcp_embedding_service.py

# Expected output:
# Initialized Vertex AI Embeddings: text-embedding-gecko@003 (768D)
# Embedding dimension: 768
# Generated 3 embeddings
# Similarity: 0.856

# Test AlloyDB memory service
python services/gcp_alloydb_memory_service.py

# Expected output:
# Connected to AlloyDB: homeview_memory
# Saved message: 1
# Found 0 similar messages (empty database)
```

---

### Step 6: Start Backend (2 minutes)

```bash
# Start FastAPI server
cd backend
uvicorn main:app --reload --port 8000

# Expected output:
# INFO:     Uvicorn running on http://127.0.0.1:8000
# INFO:     Application startup complete.
```

---

### Step 7: Test API Endpoints (5 minutes)

```bash
# Test health check
curl http://localhost:8000/health

# Test embedding generation
curl -X POST http://localhost:8000/api/v1/embeddings/generate \
  -H "Content-Type: application/json" \
  -d '{"text": "How do I install kitchen cabinets?"}'

# Test memory save
curl -X POST http://localhost:8000/api/v1/memory/messages \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "test_user",
    "thread_id": "thread_1",
    "role": "user",
    "content": "How do I install kitchen cabinets?"
  }'

# Test semantic search
curl -X GET "http://localhost:8000/api/v1/memory/search?user_id=test_user&query=cabinet%20installation&k=5"
```

---

### Step 8: Start Frontend (3 minutes)

```bash
# Start Vite dev server
cd frontend
npm run dev

# Expected output:
# VITE v5.0.0  ready in 500 ms
# ➜  Local:   http://localhost:5173/
# ➜  Network: use --host to expose
```

---

## ✅ Verification Checklist

- [ ] PostgreSQL running on port 5432
- [ ] Redis running on port 6379
- [ ] Firestore emulator running on port 8080
- [ ] pgvector extension installed
- [ ] Database schema applied
- [ ] Backend running on port 8000
- [ ] Frontend running on port 5173
- [ ] Embedding service working
- [ ] Memory service working
- [ ] API endpoints responding

---

## 🔧 Troubleshooting

### PostgreSQL Connection Error

```bash
# Error: could not connect to server
# Solution: Check if PostgreSQL is running
docker-compose -f docker-compose.dev.yml ps postgres

# Restart if needed
docker-compose -f docker-compose.dev.yml restart postgres
```

### pgvector Extension Not Found

```bash
# Error: extension "vector" is not available
# Solution: Use pgvector Docker image
docker-compose -f docker-compose.dev.yml down
docker-compose -f docker-compose.dev.yml up -d postgres
```

### Vertex AI Authentication Error

```bash
# Error: Could not automatically determine credentials
# Solution: Set up service account
gcloud auth application-default login

# Or use service account key
export GOOGLE_APPLICATION_CREDENTIALS="./credentials/dev-service-account.json"
```

### Firestore Emulator Not Starting

```bash
# Error: Address already in use
# Solution: Kill process on port 8080
lsof -ti:8080 | xargs kill -9

# Restart emulator
docker-compose -f docker-compose.dev.yml restart firestore
```

---

## 📊 Next Steps

### 1. Integrate with Chat Studio

```python
# In backend/services/chat_service.py
from services.gcp_alloydb_memory_service import AlloyDBMemoryService
from services.gcp_embedding_service import VertexEmbeddingService

class ChatService:
    def __init__(self):
        self.memory = AlloyDBMemoryService(...)
        self.embedder = VertexEmbeddingService(...)
    
    async def handle_message(self, user_id, thread_id, message):
        # Save message with embedding
        await self.memory.save_message(
            user_id=user_id,
            thread_id=thread_id,
            role="user",
            content=message
        )
        
        # Search for relevant context
        context = await self.memory.search_similar_messages(
            user_id=user_id,
            query_text=message,
            k=5
        )
        
        # Generate response with context
        response = await self.generate_response(message, context)
        
        # Save response
        await self.memory.save_message(
            user_id=user_id,
            thread_id=thread_id,
            role="assistant",
            content=response
        )
        
        return response
```

### 2. Add Context Summarization

```python
# In backend/services/context_summarizer.py
from services.gcp_embedding_service import VertexEmbeddingService
import google.generativeai as genai

class ContextSummarizer:
    def __init__(self):
        self.model = genai.GenerativeModel('gemini-1.5-flash')
    
    async def summarize_if_needed(self, thread_id, messages):
        # Calculate token usage
        total_tokens = sum(len(msg['content']) // 4 for msg in messages)
        usage_percent = (total_tokens / 128000) * 100
        
        if usage_percent < 80:
            return messages, None
        
        # Summarize oldest 50%
        split_point = len(messages) // 2
        to_summarize = messages[:split_point]
        to_keep = messages[split_point:]
        
        # Generate summary
        summary_text = "\n".join([f"{m['role']}: {m['content']}" for m in to_summarize])
        response = self.model.generate_content(
            f"Summarize this conversation in 3-4 sentences:\n\n{summary_text[:3000]}"
        )
        
        summary_id = str(uuid.uuid4())[:8]
        
        # Save summary
        await self.memory.save_summary(
            summary_id=summary_id,
            thread_id=thread_id,
            summary_text=response.text,
            original_message_ids=[m['id'] for m in to_summarize],
            original_tokens=total_tokens,
            summary_tokens=len(response.text) // 4
        )
        
        # Return compressed history
        summary_message = {
            "role": "system",
            "content": f"[Summary {summary_id}]\n{response.text}"
        }
        
        return [summary_message] + to_keep, summary_id
```

### 3. Deploy to GCP

See [`docs/GCP_DEPLOYMENT_GUIDE.md`](./GCP_DEPLOYMENT_GUIDE.md) for production deployment instructions.

---

## 📚 Additional Resources

- **Full Architecture:** [`docs/GCP_MEMORY_ARCHITECTURE.md`](./GCP_MEMORY_ARCHITECTURE.md)
- **Service Comparison:** [`docs/GCP_SERVICE_COMPARISON.md`](./GCP_SERVICE_COMPARISON.md)
- **Database Schema:** [`docs/GCP_ALLOYDB_SCHEMA.sql`](./GCP_ALLOYDB_SCHEMA.sql)
- **Original Analysis:** [`docs/MEMORY_CONTEXT_ENGINEERING_ANALYSIS.md`](./MEMORY_CONTEXT_ENGINEERING_ANALYSIS.md)

---

## 🎉 Success!

You now have a fully functional local development environment with:
- ✅ PostgreSQL + pgvector for vector search
- ✅ Vertex AI embeddings for semantic search
- ✅ Gemini for summarization
- ✅ Firestore for session state
- ✅ Redis for caching

**Total setup time:** ~30 minutes  
**Monthly cost (local dev):** $0 (Docker) + ~$15 (GCP APIs)


