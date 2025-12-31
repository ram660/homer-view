# Google ADK Migration - README

## 🎯 Overview

This directory contains the **Google Agent Development Kit (ADK)** implementation for HomeView AI, migrating from a monolithic agent to a sophisticated **Hub-and-Spoke architecture** with persistent state management and enterprise-grade safety controls.

---

## 📂 Directory Structure

```
backend/
├── adk_agents/               # NEW: ADK agent implementations
│   ├── __init__.py
│   ├── project_manager.py    # Hub: Sequential orchestrator
│   ├── intake_vision_agent.py     # Spoke 1: Multimodal analysis
│   ├── compliance_loop_agent.py   # Spoke 2: Recursive validation
│   ├── design_studio_agent.py     # Spoke 3: Parallel generation
│   └── sourcing_agent.py          # Spoke 4: A2A + HITL
│
├── models/
│   └── project_state.py      # NEW: Pydantic state schemas
│
├── api/
│   └── adk_router.py         # NEW: Streaming SSE endpoints
│
├── adk_config.py             # NEW: Firestore + observability
│
└── tests/
    └── test_adk_agents.py    # NEW: Agent test suite
```

---

## 🏗️ Architecture

### Hub-and-Spoke Pattern

```
ProjectManager (Hub)
    ├─→ IntakeVisionAgent (multimodal analysis)
    ├─→ ComplianceLoopAgent (recursive validation)
    ├─→ DesignStudioAgent (parallel generation)
    └─→ SourcingAgent (A2A + HITL)

State: Firestore (persistent across restarts)
```

### Phase Flow

```
INTAKE → COMPLIANCE → DESIGN → SOURCING → EXECUTION → COMPLETED
```

Each phase must complete before advancing (enforced by validation).

---

## 🚀 Quick Start

### 1. Install Dependencies

```bash
cd backend
pip install google-cloud-firestore google-genai opentelemetry-api opentelemetry-sdk
```

### 2. Set Up Firestore

```bash
# Set environment variable for Firestore project
export GCP_PROJECT_ID="your-project-id"

# For local development, use Firestore emulator
export FIRESTORE_EMULATOR_HOST="localhost:8080"
```

### 3. Run Test Agents

```bash
# Test Intake Agent
python -m adk_agents.intake_vision_agent

# Test Compliance Loop
python -m adk_agents.compliance_loop_agent

# Test Design Studio
python -m adk_agents.design_studio_agent
```

### 4. Run Backend API

```bash
cd backend
uvicorn api.main:app --reload --port 8000
```

### 5. Start Frontend (for HITL UI)

```bash
cd frontend
npm run dev
```

---

## 🔌 API Usage

### Start ADK Workflow (Streaming SSE)

```bash
curl -X POST "http://localhost:8000/api/v1/adk/guide/start" \
  -F "user_id=user123" \
  -F "project_type=kitchen" \
  -F "user_prompt=Modern kitchen remodel" \
  -F "zip_code=V6B1A1" \
  -F "budget_cap_cad=10000" \
  -F "images=@kitchen.jpg"
```

**Response** (SSE stream):

```json
data: {"type":"session_created","session_id":"sess_1702..."}
data: {"type":"phase_start","phase":"INTAKE"}
data: {"type":"phase_complete","phase":"INTAKE","data":{...}}
data: {"type":"hitl_required","order_id":"PO_123","total_cad":604.80}
```

### Get Session State

```bash
curl "http://localhost:8000/api/v1/adk/sessions/sess_1702..."
```

### Approve Purchase (HITL)

```bash
curl -X POST "http://localhost:8000/api/v1/adk/sessions/sess_1702.../confirm" \
  -H "Content-Type: application/json" \
  -d '{
    "action": "approve",
    "order_id": "PO_123",
    "user_signature": "John Doe"
  }'
```

---

## 🧪 Testing

### Run All Tests

```bash
cd backend
pytest tests/test_adk_agents.py -v
```

### Run Specific Test

```bash
pytest tests/test_adk_agents.py::TestIntakeVisionAgent::test_dimension_extraction -v
```

### Test Coverage

```bash
pytest --cov=adk_agents --cov-report=html
```

---

## 🔑 Key Components

### 1. ProjectState (Persistent Schema)

Strict Pydantic models enforcing type safety:

- `ProjectState`: Complete renovation lifecycle
- `RoomDimensions`: Spatial measurements
- `MaterialSpec`: Bill of Materials with auto-calculation
- `ComplianceFinding`: Building code requirements
- `SafetyHazard`: Identified risks
- ` DesignArtifact`: Generated visuals
- `PurchaseOrder`: HITL-approved purchases

### 2. FirestoreSessionService

Durable state persistence:

```python
from adk_config import get_firestore_service

firestore = get_firestore_service()

# Save state
await firestore.save_session(session_id, project_state.dict())

# Load state
state_dict = await firestore.load_session(session_id)
project = ProjectState(**state_dict)
```

### 3. HITL Confirmation

Safety control for sensitive actions:

```python
# Backend: Check if approval needed
if order.total_cad > 100.0:
    order.requires_hitl_approval = True
    # Agent suspends until user approves

# Frontend: User approves via modal
await ADKService.confirmHITL(sessionId, 'approve', orderId, signature)
```

---

## 📊 ADK Patterns Used

| Pattern              | Agent          | Purpose                                     |
| -------------------- | -------------- | ------------------------------------------- |
| **SequentialAgent**  | ProjectManager | Enforce linear phase flow                   |
| **LoopAgent**        | ComplianceLoop | Recursive validation until confident        |
| **ParallelAgent**    | DesignStudio   | Concurrent visual + material generation     |
| **A2A Protocol**     | Sourcing       | Query vendor APIs for real-time pricing     |
| **HITL**             | Sourcing       | Require human approval for purchases > $100 |
| **Persistent State** | Firestore      | Durable state across server restarts        |

---

## 🔧 Configuration

### Environment Variables

```bash
# Required
GEMINI_API_KEY="your-api-key"
GCP_PROJECT_ID="your-project-id"

# Optional
FIRESTORE_EMULATOR_HOST="localhost:8080"  # For local dev
OTEL_EXPORTER_OTLP_ENDPOINT="https://..."  # For tracing
```

### Model Configuration

Edit `backend/adk_config.py`:

```python
MODEL_CONFIGS = {
    "default": {
        "model": "gemini-2.5-flash",
        "temperature": 0.7,
        "max_output_tokens": 8192,
    },
    "creative": {
        "temperature": 0.9,  # Higher for design
    },
    "precise": {
        "temperature": 0.1,  # Lower for compliance
    }
}
```

---

## 🚀 Deployment

### Local Development

```bash
# Terminal 1: Firestore emulator
gcloud emulators firestore start

# Terminal 2: Backend
cd backend
uvicorn api.main:app --reload

# Terminal 3: Frontend
cd frontend
npm run dev
```

### Production (Google Cloud)

```bash
# Deploy to Cloud Run
gcloud run deploy homerview-adk \
  --source . \
  --region us-central1 \
  --allow-unauthenticated

# Configure Firestore
gcloud firestore databases create --region=us-central1

# Set environment variables
gcloud run services update homerview-adk \
  --set-env-vars GCP_PROJECT_ID=your-project
```

---

## 📈 Performance

**Estimated Timings**:

- Intake: 2-3 seconds
- Compliance: 5-15 seconds (depends on loop iterations)
- Design: 3-5 seconds (parallel execution)
- Sourcing: 1-2 seconds
- **Total**: ~15-30 seconds end-to-end

**Optimizations**:

- Parallel execution in Design Studio
- Context caching for repeated images
- Firestore caching (5ms cache hit vs 30ms read)

---

## 🐛 Troubleshooting

### "Firestore client failed to initialize"

```bash
# Check if emulator is running
netstat -an | findstr :8080

# Start emulator
gcloud emulators firestore start
```

### "Module 'adk_agents' not found"

```bash
# Add backend to PYTHONPATH
export PYTHONPATH="${PYTHONPATH}:$(pwd)/backend"
```

### "SSE stream disconnecting"

```bash
# Check CORS settings in backend/api/main.py
allow_origins=["http://localhost:5173"]  # Vite default port
```

---

## 📚 Resources

- [Google ADK Documentation](https://cloud.google.com/vertex-ai/docs/agent-engine)
- [ADK Samples Repository](https://github.com/google/adk-samples)
- [Firestore Python Client](https://cloud.google.com/firestore/docs/client/get-started-python)
- [OpenTelemetry Tracing](https://opentelemetry.io/docs/instrumentation/python/)

---

## 🤝 Contributing

When adding new agents:

1. Create in `backend/adk_agents/your_agent.py`
2. Add to `ProjectManager` routing
3. Write tests in `tests/test_adk_agents.py`
4. Update this README

---

**Status**: ✅ Core implementation complete (~2,500 lines)  
**Next Steps**: Frontend integration, load testing, production deployment

_Last Updated: 2025-12-09_
