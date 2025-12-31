# HomeView AI - Production Deployment Guide (Gemini-Native MVP)

**Target:** Deploy HomeView AI to Google Cloud Platform for <1,000 users with $0/month infrastructure cost

**Architecture:** Gemini-Native (no custom memory engineering)

**Last Updated:** December 19, 2024

---

## 📋 Table of Contents

1. [Prerequisites](#prerequisites)
2. [Phase 1: GCP Project Setup](#phase-1-gcp-project-setup)
3. [Phase 2: Gemini Native Features Configuration](#phase-2-gemini-native-features-configuration)
4. [Phase 3: Backend Deployment](#phase-3-backend-deployment)
5. [Phase 4: Frontend Deployment](#phase-4-frontend-deployment)
6. [Phase 5: Production Readiness](#phase-5-production-readiness)
7. [Phase 6: Free Tier Monitoring](#phase-6-free-tier-monitoring)
8. [Troubleshooting](#troubleshooting)
9. [Pre-Launch Checklist](#pre-launch-checklist)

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

### Estimated Costs (Gemini-Native Architecture)

| Service                     | Free Tier Limit   | Early-Stage Usage | Monthly Cost    |
| --------------------------- | ----------------- | ----------------- | --------------- |
| **Gemini 2.5 Flash**        | 1,500 req/day     | 333 req/day       | **$0** ✅       |
| **Context Caching**         | Implicit (free)   | Automatic         | **$0** ✅       |
| **Google Search Grounding** | 500 RPD           | 100 RPD           | **$0** ✅       |
| **Code Execution**          | Free              | As needed         | **$0** ✅       |
| **Firestore**               | 50K reads/day     | 10K reads/day     | **$0** ✅       |
| **Cloud Storage**           | 5GB               | 2GB               | **$0** ✅       |
| **Cloud Run**               | 2M requests/month | 100K req/month    | **$0** ✅       |
| **TOTAL**                   | -                 | -                 | **$0/month** ✅ |

**Key Changes from Original Plan:**

- ❌ **REMOVED:** SQLite + sqlite-vss (not needed)
- ❌ **REMOVED:** Custom embedding service (not needed)
- ❌ **REMOVED:** Custom vector search (not needed)
- ✅ **ADDED:** Gemini context caching (automatic)
- ✅ **ADDED:** Google Search grounding (real-time data)
- ✅ **ADDED:** Code execution (accurate calculations)

**Result:** Simpler architecture, faster deployment, $0/month cost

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

## Phase 2: Gemini Native Features Configuration

**Estimated Time:** 1 day (vs 2-3 days for custom memory engineering)

**What Changed:** Instead of building custom SQLite memory services, we're activating Gemini's built-in features.

### Step 2.1: Fix Context Caching Service

**File:** `backend/services/context_cache_service.py`

Replace the existing in-memory cache implementation with Google's actual Caching API:

```python
from google import genai
from google.genai import types
import logging

logger = logging.getLogger(__name__)

class ContextCacheService:
    """Context Caching Service using Google's Caching API (97% cost reduction)."""

    def __init__(self, client: genai.Client):
        self.client = client
        self.cache_registry = {}

    def create_cache(
        self,
        cache_name: str,
        system_instruction: str,
        contents: list[str],
        ttl_seconds: int = 3600,
        model: str = "gemini-2.5-flash"
    ) -> str:
        """Create a cached content for repeated use."""
        try:
            cache = self.client.caches.create(
                model=model,
                config=types.CreateCachedContentConfig(
                    system_instruction=system_instruction,
                    contents=contents,
                    ttl=f"{ttl_seconds}s"
                )
            )

            self.cache_registry[cache_name] = cache.name
            logger.info(f"✅ Created cache: {cache_name} (TTL: {ttl_seconds}s)")
            return cache.name

        except Exception as e:
            logger.error(f"❌ Failed to create cache {cache_name}: {str(e)}")
            raise

    def generate_with_cache(
        self,
        cache_name: str,
        prompt: str,
        temperature: float = 0.7,
        max_output_tokens: int = 2048
    ):
        """Generate content using cached context (97% cost reduction)."""
        if cache_name not in self.cache_registry:
            raise ValueError(f"Cache {cache_name} not found. Create it first.")

        try:
            response = self.client.models.generate_content(
                model="gemini-2.5-flash",
                contents=prompt,
                config=types.GenerateContentConfig(
                    cached_content=self.cache_registry[cache_name],
                    temperature=temperature,
                    max_output_tokens=max_output_tokens
                )
            )

            logger.info(f"✅ Generated with cache: {cache_name}")
            return response

        except Exception as e:
            logger.error(f"❌ Failed to generate with cache {cache_name}: {str(e)}")
            raise
```

**Test:**

```bash
cd backend
python -m pytest tests/test_context_caching.py -v
```

---

### Step 2.2: Fix Google Search Grounding Service

**File:** `backend/services/search_grounding_service.py`

Replace mock data with real Gemini grounding API:

```python
from google import genai
from google.genai import types
import logging

logger = logging.getLogger(__name__)

class SearchGroundingService:
    """Google Search Grounding Service for real-time web data."""

    def __init__(self, client: genai.Client):
        self.client = client
        self.grounding_tool = types.Tool(
            google_search=types.GoogleSearch()
        )

    def verify_building_code(
        self,
        location: str,
        project_type: str
    ) -> dict:
        """Verify building code using real-time Google Search."""
        prompt = f"""
        What are the current building code requirements for {project_type}
        in {location}?

        Include:
        1. Electrical code requirements
        2. Plumbing code requirements
        3. Structural requirements
        4. Permit requirements

        Provide official code citations and sources.
        """

        response = self.client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt,
            config=types.GenerateContentConfig(
                tools=[self.grounding_tool],
                temperature=0.1
            )
        )

        grounding_metadata = response.candidates[0].grounding_metadata

        return {
            "answer": response.text,
            "search_queries": grounding_metadata.web_search_queries if grounding_metadata else [],
            "sources": [
                {
                    "title": chunk.web.title,
                    "url": chunk.web.uri
                }
                for chunk in (grounding_metadata.grounding_chunks if grounding_metadata else [])
            ]
        }

    def get_product_pricing(
        self,
        product_name: str,
        location: str = "Vancouver, BC"
    ) -> dict:
        """Get real-time product pricing from Home Depot, Lowe's."""
        prompt = f"""
        What is the current price for {product_name} at Home Depot or Lowe's
        in {location}?

        Include:
        1. Product name and SKU
        2. Current price (CAD)
        3. Store availability
        4. Product link
        """

        response = self.client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt,
            config=types.GenerateContentConfig(
                tools=[self.grounding_tool],
                temperature=0.1
            )
        )

        grounding_metadata = response.candidates[0].grounding_metadata

        return {
            "answer": response.text,
            "sources": [
                {
                    "title": chunk.web.title,
                    "url": chunk.web.uri
                }
                for chunk in (grounding_metadata.grounding_chunks if grounding_metadata else [])
            ]
        }
```

**Test:**

```bash
cd backend
python -m pytest tests/test_search_grounding.py -v
```

---

### Step 2.3: Enable Code Execution in Design Studio Agent

**File:** `backend/adk_agents/design_studio_agent.py`

Change `enable_code_exec` default from `False` to `True`:

```python
from google.genai import types
import logging

logger = logging.getLogger(__name__)

class DesignStudioAgent:
    """Design Studio Agent with Code Execution enabled."""

    def __init__(self, client: genai.Client, enable_code_exec: bool = True):  # Changed to True
        self.client = client
        self.enable_code_exec = enable_code_exec

        if self.enable_code_exec:
            self.code_exec_tool = types.Tool(
                code_execution=types.ToolCodeExecution()
            )
            logger.info("✅ Code execution enabled")
        else:
            self.code_exec_tool = None
            logger.warning("⚠️ Code execution disabled")

    def calculate_material_quantities(
        self,
        room_length_m: float,
        room_width_m: float,
        ceiling_height_m: float,
        material_type: str
    ) -> dict:
        """Calculate material quantities with code execution (accurate)."""
        prompt = f"""
        Calculate the exact quantity of {material_type} needed for a room:
        - Length: {room_length_m} meters
        - Width: {room_width_m} meters
        - Ceiling height: {ceiling_height_m} meters

        For flooring:
        - Add 10% waste factor
        - Account for standard doorway (0.9m × 0.05m)

        For paint:
        - 2 coats
        - Coverage: 10 m²/liter
        - Account for windows and doors (subtract 15% of wall area)

        Write Python code to calculate the exact quantities.
        Show all calculations step-by-step.
        """

        tools = [self.code_exec_tool] if self.enable_code_exec else []

        response = self.client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt,
            config=types.GenerateContentConfig(
                tools=tools,
                temperature=0.1
            )
        )

        # Extract code and results
        code_executed = None
        code_result = None

        for part in response.candidates[0].content.parts:
            if part.executable_code:
                code_executed = part.executable_code.code
            if part.code_execution_result:
                code_result = part.code_execution_result.output

        return {
            "answer": response.text,
            "code": code_executed,
            "result": code_result,
            "calculation_method": "code_execution" if code_executed else "llm_estimation",
            "accuracy": "high" if code_executed else "medium"
        }
```

**Test:**

```bash
cd backend
python -m pytest tests/test_code_execution.py -v
```

---

### Step 2.4: Update Cost Estimation Tool with Real Pricing

**File:** `backend/adk_agents/tools.py`

Update `cost_estimation_tool` to use real Google Search grounding:

```python
from services.search_grounding_service import SearchGroundingService

def cost_estimation_tool(
    project_description: str,
    materials: List[Dict[str, Any]],
    location: str = "Vancouver, BC"
) -> Dict[str, Any]:
    """Estimate costs using real-time pricing from Google Search."""
    try:
        logger.info(f"💰 Cost Estimation Tool: {project_description}")

        from adk_config import get_gemini_client
        client = get_gemini_client()
        grounding_service = SearchGroundingService(client)

        material_costs = []
        for material in materials:
            pricing = grounding_service.get_product_pricing(
                product_name=material.get('name', material.get('material', 'Unknown')),
                location=location
            )
            material_costs.append({
                "material": material.get('name'),
                "pricing_info": pricing["answer"],
                "sources": pricing["sources"]
            })

        return {
            "status": "success",
            "materials": material_costs,
            "location": location
        }

    except Exception as e:
        logger.error(f"❌ Cost estimation failed: {str(e)}")
        return {"status": "error", "error_message": str(e)}
```

**Test:**

```bash
cd backend
python -m pytest tests/test_tools.py::test_cost_estimation_tool -v
```

---

### Step 2.5: Validation

Run all tests to ensure Gemini native features are working:

```bash
cd backend

# Test context caching
python -m pytest tests/test_context_caching.py -v

# Test Google Search grounding
python -m pytest tests/test_search_grounding.py -v

# Test code execution
python -m pytest tests/test_code_execution.py -v

# Test cost estimation with real pricing
python -m pytest tests/test_tools.py::test_cost_estimation_tool -v

# Run all tests
python -m pytest tests/ -v
```

**Expected Results:**

- ✅ All tests pass
- ✅ Context caching reduces costs by 97%
- ✅ Google Search grounding returns real building codes and pricing
- ✅ Code execution provides accurate material calculations
- ✅ Cost estimation uses real-time product pricing

---

## Phase 3: Backend Deployment

**Estimated Time:** 1-2 hours

### Step 3.1: Update Backend Configuration

**File:** `backend/config.py`

Ensure Gemini native features are enabled:

```python
# Gemini Configuration
gemini_api_key = os.getenv("GEMINI_API_KEY")
gemini_model = "gemini-2.5-flash"

# Feature Flags (all enabled for Gemini-native MVP)
enable_context_caching = True  # 97% cost reduction
enable_google_search_grounding = True  # Real-time data
enable_code_execution = True  # Accurate calculations
enable_cost_estimation = True  # Real pricing

# Thinking Mode (Gemini 2.5+)
thinking_budget_tokens = 8000
thinking_level = "medium"
include_thought_summaries = True
```

---

### Step 3.2: Create Dockerfile

**File:** `backend/Dockerfile`

```dockerfile
FROM python:3.11-slim

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Expose port
EXPOSE 8080

# Run application
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8080"]
```

---

### Step 3.3: Deploy to Cloud Run

```bash
cd backend

# Build and deploy
gcloud run deploy homerview-backend \
  --source . \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated \
  --set-env-vars="ENVIRONMENT=production" \
  --set-secrets="GEMINI_API_KEY=gemini-api-key:latest,JWT_SECRET_KEY=jwt-secret-key:latest" \
  --memory 512Mi \
  --cpu 1 \
  --min-instances 0 \
  --max-instances 10 \
  --timeout 300

# Get backend URL
export BACKEND_URL=$(gcloud run services describe homerview-backend \
  --region us-central1 \
  --format="value(status.url)")

echo "Backend deployed to: $BACKEND_URL"
```

**Validation:**

```bash
# Test health endpoint
curl $BACKEND_URL/health

# Should return: {"status": "healthy", "version": "1.0.0"}
```

---

## Phase 4: Frontend Deployment

**Estimated Time:** 1 hour

### Step 4.1: Update Frontend Configuration

**File:** `frontend/.env.production`

```bash
VITE_API_BASE_URL=<BACKEND_URL>  # Replace with your backend URL
VITE_ENVIRONMENT=production
```

---

### Step 4.2: Build Frontend

```bash
cd frontend

# Install dependencies
npm install

# Build for production
npm run build
```

---

### Step 4.3: Deploy to Cloud Storage + Cloud Run

```bash
# Create bucket for frontend
export FRONTEND_BUCKET="${PROJECT_ID}-frontend"
gsutil mb -l us-central1 gs://$FRONTEND_BUCKET

# Upload build files
gsutil -m cp -r dist/* gs://$FRONTEND_BUCKET/

# Make bucket public
gsutil iam ch allUsers:objectViewer gs://$FRONTEND_BUCKET

# Set up load balancer (optional, for custom domain)
# Or use Cloud Run for frontend hosting
```

**Alternative: Deploy Frontend to Cloud Run**

```bash
cd frontend

# Create Dockerfile
cat > Dockerfile << EOF
FROM nginx:alpine
COPY dist /usr/share/nginx/html
EXPOSE 8080
CMD ["nginx", "-g", "daemon off;"]
EOF

# Deploy
gcloud run deploy homerview-frontend \
  --source . \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated \
  --memory 256Mi \
  --cpu 1 \
  --min-instances 0 \
  --max-instances 5

# Get frontend URL
export FRONTEND_URL=$(gcloud run services describe homerview-frontend \
  --region us-central1 \
  --format="value(status.url)")

echo "Frontend deployed to: $FRONTEND_URL"
```

---

## Phase 5: Production Readiness

**Estimated Time:** 2-3 hours

### Step 5.1: Set Up Monitoring

```bash
# Enable Cloud Monitoring
gcloud services enable monitoring.googleapis.com

# Create uptime check for backend
gcloud monitoring uptime create homerview-backend-uptime \
  --resource-type=uptime-url \
  --host=$BACKEND_URL \
  --path=/health \
  --period=60

# Create alert policy for errors
gcloud alpha monitoring policies create \
  --notification-channels=<CHANNEL_ID> \
  --display-name="HomeView Backend Errors" \
  --condition-display-name="Error rate > 5%" \
  --condition-threshold-value=0.05 \
  --condition-threshold-duration=60s
```

---

### Step 5.2: Set Up Logging

```bash
# View logs
gcloud logging read "resource.type=cloud_run_revision AND resource.labels.service_name=homerview-backend" \
  --limit 50 \
  --format json

# Create log-based metric for cost monitoring
gcloud logging metrics create gemini_api_calls \
  --description="Count of Gemini API calls" \
  --log-filter='resource.type="cloud_run_revision" AND "Gemini API call"'
```

---

### Step 5.3: Configure Firestore Security Rules

```bash
# Create firestore.rules
cat > firestore.rules << EOF
rules_version = '2';
service cloud.firestore {
  match /databases/{database}/documents {
    // Session data (read/write by authenticated users)
    match /sessions/{sessionId} {
      allow read, write: if request.auth != null;
    }

    // User data (read/write by owner only)
    match /users/{userId} {
      allow read, write: if request.auth.uid == userId;
    }
  }
}
EOF

# Deploy rules
gcloud firestore deploy --rules=firestore.rules
```

---

## Phase 6: Free Tier Monitoring

**Estimated Time:** 30 minutes

### Step 6.1: Set Up Budget Alerts

```bash
# Create budget alert
gcloud billing budgets create \
  --billing-account=<BILLING_ACCOUNT_ID> \
  --display-name="HomeView AI Free Tier Monitor" \
  --budget-amount=10 \
  --threshold-rule=percent=50 \
  --threshold-rule=percent=90 \
  --threshold-rule=percent=100
```

---

### Step 6.2: Monitor Gemini API Usage

Create `backend/utils/cost_monitor.py`:

```python
import logging

logger = logging.getLogger(__name__)

class CostMonitor:
    """Monitor Gemini API usage and costs."""

    def __init__(self):
        self.request_count = 0
        self.grounded_request_count = 0
        self.cached_request_count = 0

    def log_request(self, request_type: str):
        """Log API request for cost monitoring."""
        self.request_count += 1

        if request_type == "grounded":
            self.grounded_request_count += 1
        elif request_type == "cached":
            self.cached_request_count += 1

        logger.info(f"📊 Total: {self.request_count}, "
                   f"Grounded: {self.grounded_request_count}, "
                   f"Cached: {self.cached_request_count}")

        # Alert if approaching free tier limits
        if self.request_count > 1200:  # 80% of 1,500 RPD
            logger.warning(f"⚠️ Approaching free tier limit: {self.request_count}/1500 RPD")

    def get_daily_summary(self) -> dict:
        """Get daily usage summary."""
        return {
            "total_requests": self.request_count,
            "grounded_requests": self.grounded_request_count,
            "cached_requests": self.cached_request_count,
            "within_free_tier": self.request_count < 1500
        }
```

---

## Troubleshooting

### Issue: "Cache not found"

**Solution:** Ensure cache is created before use. Check `cache_registry`.

### Issue: "Grounding not working"

**Solution:** Verify `tools=[Tool(google_search=GoogleSearch())]` is set correctly.

### Issue: "Code execution disabled"

**Solution:** Set `enable_code_exec=True` in agent initialization.

### Issue: "Rate limit exceeded"

**Solution:** Implement exponential backoff or upgrade to paid tier.

### Issue: "Deployment failed"

**Solution:** Check Cloud Run logs: `gcloud run services logs read homerview-backend --limit=50`

---

## Pre-Launch Checklist

### Backend

- [ ] Context caching working (test with repeated requests)
- [ ] Google Search grounding returning real data
- [ ] Code execution enabled and accurate
- [ ] Cost estimation using real pricing
- [ ] Health endpoint responding
- [ ] Firestore connected
- [ ] Cloud Storage connected
- [ ] Secrets configured correctly

### Frontend

- [ ] API connection working
- [ ] Image upload working
- [ ] Transform Studio displaying results
- [ ] DIY Guide page working
- [ ] Citations displayed inline
- [ ] Error handling working

### Monitoring

- [ ] Uptime checks configured
- [ ] Error alerts configured
- [ ] Budget alerts configured
- [ ] Cost monitoring dashboard
- [ ] Logs accessible

### Security

- [ ] Firestore security rules deployed
- [ ] Secrets in Secret Manager (not hardcoded)
- [ ] CORS configured correctly
- [ ] Authentication working

### Performance

- [ ] Backend response time < 2s
- [ ] Frontend load time < 3s
- [ ] Image upload < 5s
- [ ] Transform generation < 10s

---

## Success Metrics

**Week 1:**

- [ ] 0 errors in production
- [ ] <1,500 RPD (within free tier)
- [ ] <500 grounded requests/day (within free tier)
- [ ] $0/month cost

**Month 1:**

- [ ] 10-100 users
- [ ] <10,000 requests/month
- [ ] $0/month cost
- [ ] 95%+ uptime

**Month 6:**

- [ ] 100-1,000 users
- [ ] <100,000 requests/month
- [ ] $0/month cost (still within free tier)
- [ ] 99%+ uptime

---

## Next Steps After Launch

1. **Gather user feedback** (validate product-market fit)
2. **Monitor costs** (ensure free tier compliance)
3. **Optimize performance** (reduce latency)
4. **Add features** (based on user requests)
5. **Scale if needed** (add custom memory in Phase 2)

**Migration Path (If Needed Later):**

- **Phase 1 (MVP):** Gemini-native (1 week) ✅
- **Phase 2 (Growth):** Add SQLite for templates (1 week)
- **Phase 3 (Scale):** Add custom embeddings (1 week)
- **Phase 4 (Enterprise):** Multi-LLM support (2 weeks)

**Total Time:** 5 weeks (vs 3-4 weeks upfront)

**Benefit:** Validate product-market fit before investing in custom infrastructure
