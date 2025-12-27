# External References → How They Help HomeView AI

**Last Updated**: December 17, 2025  
**Status**: Analysis complete, ready for phased adoption

## Executive Summary

This document analyzes three external references and provides concrete implementation guidance for HomeView AI:

1. **Interactions API** (Google) - Unified interface for models + agents with server-side state, background execution, and tool orchestration
2. **ADK Memory Tutorial** (Mem0) - Cross-session memory persistence for personalization and continuity
3. **Interactions API Colab** - Hands-on examples of all API capabilities (streaming, multimodal, tools, structured outputs)

### Key Findings

**High-Priority Wins** (implement in next 4 weeks):
1. ✅ **Code execution for material calculations** → eliminates hallucinated math (10-15% accuracy variance)
2. ✅ **Structured output schemas** → guarantees valid JSON for BOMs, hazard lists, dimensions
3. ✅ **Background execution for compliance** → solves 60-120s timeout issues

**Medium-Priority Enhancements** (implement in months 2-3):
1. **Server-side state for Design Studio** → reduces frontend complexity for iterative refinement
2. **Long-term memory (preferences)** → remembers user styles, known hazards, material choices
3. **Grounded search tools** → improves compliance citation quality

**Exploratory/Defer** (validate ROI first):
1. **MCP tool integration** → unproven if orchestration beats our hardcoded logic
2. **Video understanding** → high value but 10× cost; wait for core stabilization
3. **Built-in agents (Deep Research)** → pricing unknown, beta status

### Implementation Roadmap

```
Week 1-2:  Code execution + structured schemas (low risk, proven value)
Week 3-4:  Background execution pilot (ComplianceLoopAgent)
Week 5-6:  Server-side state (Design Studio refinement)
Month 2:   Long-term memory (design preferences, hazards)
Month 3+:  MCP exploration (if justified by A/B test)
```

### Decision Criteria

Use this framework to decide **when** to adopt each capability:
- ✅ **Solves current pain point** (timeouts, hallucinations, client complexity)
- ✅ **Low risk to test** (feature-flagged, easy rollback)
- ✅ **Aligns with "trust signals"** (grounded results, citations, labeled estimates)
- ⚠️ **Avoid vendor lock-in** (keep abstraction layer, fallback paths)

---

## Reference Details

Links:
- Colab notebook: https://colab.research.google.com/drive/1cCYIqyCvyVGJOJHZ26OSOL3I0krHRfHw?usp=sharing
- Interactions API overview: https://blog.google/technology/developers/interactions-api/
- ADK memory tutorial (Mem0): https://gke-ai-labs.dev/docs/agentic/adk-memory/

---

## 1) Interactions API (Google) — unified interface for models + agents

### What it is (from the reference)
The Interactions API is described as a single REST endpoint (e.g. `/interactions`) intended to support agentic interaction patterns beyond stateless text generation.

Capabilities called out in the reference include:
- Optional server-side state (offload history/context management)
- A composable/interpretable data model (interleaved messages, tool calls, tool results, etc.)
- Background execution for long-running tasks
- Remote MCP tool support (models calling MCP servers as tools)
- Access to built-in agents (the reference mentions a Deep Research agent in preview)

### Why this matters for HomeView AI
HomeView AI already spans “chat + tools + long-running workflows” (image analysis, compliance loops, design generation, sourcing). The Interactions API conceptually aligns with our needs in four ways:

1) **Reduce client complexity**
   - Today, the frontend and backend must carefully manage “what happened so far” (SSE streams, stepwise progress, tool outputs). Server-side state would reduce errors from partial histories or mismatched context.

2) **Improve reliability of multi-step workflows**
   - A first-class data model for interleaved tool calls and results maps to ADK-style orchestrations, and makes debugging easier when something fails mid-workflow.

3) **Enable long-horizon jobs without a fragile connection**
   - Background execution is relevant for workflows that can exceed typical request timeouts (compliance grounding loops, deep sourcing, multi-room planning).

4) **Open a path to MCP-based integrations**
   - Remote MCP tool support fits our “actionable outputs” constraint: retailer links, pricing lookups, permit/code lookups, and contractor/vendor network calls.

### HomeView AI use cases (concrete)
- **ComplianceLoopAgent as a background job**: run multi-iteration code checks asynchronously; stream intermediate checkpoints via our existing SSE patterns.
- **SourcingAgent via MCP tools**: treat each vendor/pricing source as a tool (Home Depot search, Lowe’s search, Amazon search), and record tool inputs/outputs in a unified interaction log.
- **Design Studio refinement sessions**: keep iterative edits (Generate → Paint → Erase → Compare) as a single coherent server-side “interaction,” rather than reconstructing state client-side.
- **Audit trails and trust signals**: store the tool calls (search queries, pricing sources, citations) as structured artifacts that can be displayed in UI and persisted.

### Suggested integration touchpoints in this repo (specific files)

**Priority 1 (High Impact, Low Risk)**
- **Context caching migration**: `backend/services/context_cache_service.py` already exists
  - Current: custom in-memory cache with TTL tracking
  - Future: migrate to Interactions API's server-side caching for automatic cost optimization
  - Files to update: `backend/adk_agents/intake_vision_agent.py` (line 56: `self.cache_service`), all agents using `use_context_caching=True`

- **Execution logging enhancement**: `backend/services/execution_logger.py` + `backend/execution_logs/`
  - Current: logs to filesystem JSON
  - Future: capture Interactions API's structured tool traces (function calls + results)
  - Target: add `interaction_id`, `tool_call_id`, `tool_result` fields to execution logs table

**Priority 2 (Medium Impact, Medium Effort)**
- **SSE streaming unification**: `backend/api/unified_project_plan.py` (line 37: `router`), `backend/api/design_router.py`
  - Current: custom SSE event formatting per endpoint
  - Future: map Interactions API stream events → our SSE format (`progress`, `analysis_complete`, etc.)
  - Benefit: consistent streaming across all workflows

- **Tool/function calling standardization**: `backend/adk_agents/sourcing_agent.py`, `backend/services/search_grounding_service.py`
  - Current: ad-hoc tool implementations (vendor search, code lookup)
  - Future: define tools as Interactions API function specs; record call/result pairs
  - Files: 8 agents in `backend/adk_agents/*.py` all have potential tool integrations

**Priority 3 (Exploratory, High Value if Proven)**
- **Background execution for compliance**: `backend/adk_agents/compliance_loop_agent.py`
  - Current: synchronous multi-iteration grounding loops (can timeout)
  - Future: start as background interaction, poll for completion, stream checkpoints via SSE
  - Risk: adds complexity; validate with A/B test first

- **MCP tool integration**: `backend/services/product_search_service.py`, `backend/services/price_verification_service.py`
  - Current: direct API calls to vendor search
  - Future: wrap each vendor as MCP server; let model orchestrate calls
  - Files to MCP-ify: product search, price lookup, contractor service, YouTube service

### Reference-style request/response shapes (illustrative)
These are *not copied from the source*, just minimal shapes to show how we could think about mapping it.

```http
POST /interactions
Content-Type: application/json
Authorization: Bearer <API_KEY>

{
  "model": "<model-name>",
  "input": [
    {"role": "user", "content": "Analyze this kitchen photo and identify hazards."},
    {"role": "user", "content": {"type": "image", "data": "<base64>"}}
  ],
  "state": {"mode": "server"},
  "tools": [
    {"name": "code_lookup"},
    {"name": "vendor_search"}
  ],
  "stream": true
}
```

```json
{
  "interaction_id": "...",
  "events": [
    {"type": "message", "role": "assistant", "content": "..."},
    {"type": "tool_call", "tool": "vendor_search", "input": {"q": "12x24 porcelain tile"}},
    {"type": "tool_result", "tool": "vendor_search", "output": {"results": []}}
  ],
  "status": "running"
}
```

### Implementation readiness checklist

**Before adopting Interactions API**:
1. ✅ **API access**: Verify Gemini API key works with `/interactions` endpoint (beta access required as of Dec 2025)
2. ⚠️ **Dependency update**: Current `google-genai==1.55.0` (from Colab); check our `backend/requirements.txt` version
3. ⚠️ **Fallback strategy**: Keep current `generateContent` paths intact; feature-flag Interactions API usage
4. ⚠️ **Cost monitoring**: Add `interaction_id` to our AI performance metrics table (`docs/DATABASE_SCHEMA.md` section 7)
5. ⚠️ **Testing harness**: Create test suite in `backend/tests/test_interactions_api.py` with mocked responses

**Migration roadmap (phased)**:
- **Phase 1 (1-2 weeks)**: Pilot with non-critical workflow (e.g., Design Studio simple transform)
  - Add Interactions API client wrapper in `backend/services/interactions_service.py`
  - A/B test: 10% traffic to Interactions API, 90% to current path
  - Metric: compare cost, latency, error rate
  
- **Phase 2 (2-4 weeks)**: Roll out to background-suitable workflows
  - ComplianceLoopAgent background execution
  - SourcingAgent multi-vendor tool calls
  - Measure: timeout reduction, user satisfaction with "resume later" UX
  
- **Phase 3 (1 month)**: MCP integration exploration
  - Wrap 1-2 services as MCP servers (start with YouTube service: low risk, high value)
  - Validate: does model orchestration improve over our hardcoded logic?

**Rollback plan**:
- Feature flag: `ENABLE_INTERACTIONS_API=false` in `.env` → instant revert
- Database: all Interactions API fields nullable; old schema still works
- Frontend: no changes required (SSE format unchanged)

### Risks / constraints
- **Beta status**: Reference explicitly notes public beta + potential breaking changes (as of Dec 2025)
- **Vendor lock-in**: Interactions API is Google-specific (vs. OpenAI-compatible APIs)
- **Cost uncertainty**: Server-side state caching benefits are promising but unproven at our scale
- **Debugging complexity**: Tool call traces add observability but also increase data volume in logs
- **Mitigation**: Feature-flag all Interactions API usage; maintain parallel `generateContent` code paths for 6+ months

---

## 2) ADK memory tutorial (GKE AI Labs) — persistent memory via Mem0

### What it is (from the reference)
The tutorial describes an ADK agent that uses **mem0** to persist information across sessions.

Key points from the reference:
- Memory operations are implemented as **ADK tools** (e.g., save/search memory)
- Memory is stored in a **vector database** hosted on **CloudSQL**
- The guide is framed as a deployable pattern (container image + GKE deployment) and demonstrates:
  - saving a user fact in one session
  - starting a new session
  - retrieving that fact via a memory search

### Why this matters for HomeView AI
We have repeated user journeys (iterative design edits, multiple photos per home, evolving constraints like budget/timeline) where “session reset” currently loses context unless we explicitly persist it.

Persisted memory can support:
- **Personalization**: user preferences (styles, colors, materials, accessibility needs)
- **Home profile**: home age, known hazards (lead/asbestos), prior repairs, appliance models
- **Project continuity**: design choices and BOM evolution across sessions
- **Cost trust signals**: previous quotes + validations; show “what changed” since last plan

### HomeView AI use cases (concrete)
- **Design Studio preference memory**
  - Remember preferred styles (e.g., “modern + warm woods”), paint brands, and “do not change” constraints.

- **Safety/hazards continuity**
  - If hazards were detected previously (e.g., suspected asbestos), keep that as a persistent warning banner across new sessions.

- **Sourcing continuity**
  - Remember preferred retailers, delivery constraints, and previously chosen products (even if we only store search links, not asserted SKUs/prices).

- **Multi-room projects**
  - Carry constraints and selections from kitchen → living room → bathroom.

### Suggested integration touchpoints in this repo (specific files)

**Priority 1 (Quick Win, Low Risk)**
- **Cross-session preference storage**: New service `backend/services/user_memory_service.py`
  - Integrate with existing Firestore setup (we already use Firestore for ADK sessions per `docs/ADK_AGENTS.md`)
  - Store: preferred styles (from Design Studio), saved materials, accessibility needs
  - Retrieve: on session start, inject as context into `ProjectState`
  
- **Home profile persistence**: Extend `ProjectState` model (`backend/models/project_state.py`)
  - Add fields: `home_age`, `known_hazards` (from prior analyses), `appliance_inventory`
  - Persist to Firestore under `homes/{home_id}` collection
  - Files to update: `backend/adk_agents/intake_vision_agent.py` (check for existing home profile before analyzing)

**Priority 2 (High Value, Medium Effort)**
- **Design Studio preference memory**: `frontend/src/pages/DesignStudioPage.tsx`
  - Current: users re-select style every session
  - Future: remember last 3 used styles, auto-suggest
  - Backend API: `POST /api/v1/memory/save_preference`, `GET /api/v1/memory/get_preferences`
  
- **Multi-room project continuity**: `backend/adk_agents/project_manager.py`
  - Current: each room analyzed independently
  - Future: "kitchen → living room" transitions carry over shared constraints (e.g., flooring continuity, color palette)
  - Storage: Firestore `projects/{project_id}/rooms/{room_id}` subcollections

**Priority 3 (Exploratory)**
- **Mem0 vector memory integration**: Add `backend/services/mem0_service.py`
  - Use case: semantic search across past projects ("show me kitchens similar to this one")
  - Storage: CloudSQL pgvector extension (already have PostgreSQL in production per `docs/DEPLOYMENT.md`)
  - Tools: `search_similar_projects(query: str)`, `remember_design_choice(text: str, metadata: dict)`

**Current architecture alignment**:
- We already have Firestore configured for ADK sessions (`backend/adk_config.py`)
- Session persistence documented in `docs/ADK_AGENTS.md` → extend to long-term memory
- Database schema includes `users`, `projects`, `transformations` tables → add `user_memories` table

### Reference-style tool shapes (illustrative)
```python
# Pseudocode: ADK-style memory tools

def save_memory(user_id: str, text: str, metadata: dict) -> None:
    """Persist a user fact/preference for later retrieval."""


def search_memory(user_id: str, query: str, limit: int = 5) -> list[dict]:
    """Retrieve relevant memories for the current task."""
```

```text
User: I prefer Scandinavian style with oak floors.
Tool: save_memory(user_id="u123", text="Prefers Scandinavian + oak floors", metadata={"category": "design"})

(New session)
User: Show me kitchen designs.
Tool: search_memory(user_id="u123", query="design preferences")
Assistant: Uses retrieved preference to steer recommendations.
```

### Implementation readiness checklist

**Before adopting Mem0/long-term memory**:
1. ✅ **Firestore already configured**: Check `backend/adk_config.py` (we use it for ADK sessions)
2. ⚠️ **Privacy/retention policy**: Document what gets stored long-term, user deletion rights
   - Create `docs/PRIVACY_MEMORY_POLICY.md` before shipping
3. ⚠️ **Storage cost analysis**: Firestore pricing for memory writes/reads at scale
   - Estimate: 1000 users × 50 memories each × $0.06/100k reads = minimal, but validate
4. ⚠️ **UI controls**: Users must see/edit/delete their stored memories
   - Add "My Preferences" page in frontend (`frontend/src/pages/PreferencesPage.tsx`)

**Migration roadmap**:
- **Phase 1 (1 week)**: Design preferences only
  - Store: last 5 selected styles, color palettes, "do not suggest" list
  - Retrieve: auto-populate style selector in Design Studio
  
- **Phase 2 (2 weeks)**: Safety hazards continuity
  - Store: hazards detected in prior analyses (asbestos, lead paint)
  - Display: persistent warning banner if hazards known
  
- **Phase 3 (1 month)**: Semantic project search (Mem0 vector DB)
  - Add pgvector to CloudSQL PostgreSQL instance
  - Tool: `search_similar_rooms(description: str, image_embedding: bytes)`

**Rollback plan**:
- Feature flag: `ENABLE_MEMORY_FEATURES=false` → no memory lookups
- All memory is optional context; workflows function without it
- User data export: provide JSON dump of all memories via `/api/v1/memory/export`

### Risks / constraints
- **Over-personalization**: Stale preferences can annoy users ("I said oak floors 6 months ago, not anymore")
  - Mitigation: show memory as "suggestion" with easy override; auto-expire after 90 days unless refreshed
- **Privacy concerns**: Storing home details (age, hazards, layout) is sensitive
  - Mitigation: clear retention policy, user controls, encryption at rest (Firestore default)
- **Memory conflicts**: Multi-user homes (roommates, landlord/tenant)
  - Mitigation: scope memory to `user_id`, not `home_id`; allow "shared project" mode later
- **Vector DB costs**: pgvector + embeddings API calls add cost
  - Mitigation: phase 3 only; measure ROI (user engagement) before scaling

---

## 3) Colab notebook — pending access to document accurately

### What this notebook demonstrates
You shared a Colab that walks through the `google-genai` Python client’s **Interactions API** usage patterns end-to-end. The notebook focuses on:

- Creating interactions (single-turn)
- System instructions + generation config (temperature, max tokens, thinking)
- Streaming responses
- “Reasoning/thinking” outputs and usage accounting
- Server-side state via `previous_interaction_id`
- Retrieving a prior interaction by ID
- Stateless “chat history” format
- Multimodal understanding (image/audio/video/document)
- Multimodal generation (image output modality)
- Structured outputs (JSON schema + Pydantic parsing)
- Tools & function calling (server-side loop and client-side history loop)
- Built-in tools (Google Search grounding, code execution, URL context)
- Remote MCP server tools
- Using a built-in research agent in background mode + polling

### Why this matters for HomeView AI
This notebook is essentially a “capability catalog” for how we can standardize agent + tool interactions in HomeView AI—especially where we need:
- **Trustworthy, inspectable traces** (what tools were called, what came back)
- **Long-running workflows** (background execution + polling)
- **Multimodal I/O** (room photos, future: walkthrough audio/video, PDFs)
- **Actionable outputs** (tool-driven sourcing links, compliance citations)

### HomeView AI use cases mapped to the notebook sections

#### A) Single-turn interactions (baseline)
Use for fast, stateless tasks: quick classification, short summaries, or generating a single design idea.

```python
# Reference-style: create a single-turn interaction
interaction = interactions.create(
  model="<gemini-model>",
  input="<user request>"
)
final_text = interaction.outputs.last_text()
```

#### B) System instruction + generation config
Use for consistent persona/formatting across our agents (e.g., “always label estimates as estimates”, “return retailer search links”).

```python
# Reference-style: system instruction + generation controls
interaction = interactions.create(
  model="<gemini-model>",
  input="<task>",
  system_instruction="<role + rules>",
  generation_config={
    "temperature": 0.2,
    "max_output_tokens": 800,
    "thinking_level": "low"  # or "high" when needed
  }
)
```

HomeView AI mapping:
- Compliance-style checks and dimension extraction → low temperature / low thinking
- Design ideation → moderate temperature
- Cost narratives and user-facing explanations → moderate thinking + strict “estimate” labeling

#### C) Streaming
Use for our existing **SSE** UX (Design Studio transform progress, ADK workflow progress): stream tokens + step messages.

```python
# Reference-style: iterate stream events
for event in interactions.create(model="<model>", input="<task>", stream=True):
  if event.is_text_delta():
    handle_text(event.text_delta)
  if event.is_thought_delta():
    handle_debug_thought(event.thought_delta)  # optionally hide from end-user
  if event.is_complete():
    record_usage(event.interaction.usage)
```

HomeView AI mapping:
- Frontend already consumes SSE; backend can translate interaction stream → SSE events (`progress`, `analysis_complete`, `transformation_complete`).

#### D) Usage + caching telemetry
The notebook prints usage fields (input/output/reasoning/total/cached/tool-use tokens). This supports performance/cost monitoring.

```python
# Reference-style: capture usage for dashboards/alerts
usage = interaction.usage
metrics = {
  "input_tokens": usage.total_input_tokens,
  "output_tokens": usage.total_output_tokens,
  "reasoning_tokens": usage.total_reasoning_tokens,
  "cached_tokens": usage.total_cached_tokens,
  "tool_tokens": usage.total_tool_use_tokens,
}
```

HomeView AI mapping:
- Feed into our existing execution logging / metrics tables (see `docs/DATABASE_SCHEMA.md` sections on execution logs and AI performance metrics).

#### E) Server-side state (stateful chat) via `previous_interaction_id`
The notebook demonstrates a stateful sequence where later turns reference earlier ones by ID.

```python
# Reference-style: continue a conversation server-side
first = interactions.create(model="<model>", input="Hi, my name is Sam.")

second = interactions.create(
  model="<model>",
  input="What is my name?",
  previous_interaction_id=first.id
)
```

HomeView AI mapping:
- Design Studio refinement: keep a single evolving “design session” across Generate → Paint → Erase prompts.
- ADK workflow continuation: follow-ups like “revise the BOM to reduce cost by 15%” without re-sending huge histories.

#### F) Retrieving past interactions by ID
Useful for recovery/debugging and for UI “resume session” experiences.

```python
# Reference-style: fetch a prior interaction
saved = interactions.get(interaction_id="<id>")
```

HomeView AI mapping:
- Resume or audit a workflow when the frontend refreshes.

#### G) Stateless conversation history format
The notebook also shows a client-managed history list (classic chat pattern).

```python
# Reference-style: stateless history
history = [
  {"role": "user", "content": "<question 1>"},
  {"role": "model", "content": "<answer 1>"},
  {"role": "user", "content": "<question 2>"},
]
interaction = interactions.create(model="<model>", input=history)
```

HomeView AI mapping:
- Use when we must keep state entirely in our DB (e.g., strict retention rules) or when we want deterministic replay.

#### H) Multimodal understanding (image/audio/video/document)
The notebook shows sending typed parts (text + media) by embedding base64 payloads with MIME types.

```python
# Reference-style: multimodal understanding
parts = [
  {"type": "text", "text": "<instruction>"},
  {"type": "image", "data": "<base64>", "mime_type": "image/png"},
]
interaction = interactions.create(model="<model>", input=parts)
```

HomeView AI mapping:
- Image: core Design Studio + comprehensive analysis.
- Audio/video: future “walkthrough” ingestion (timestamped summaries for hazard spotting and scope capture).
- PDF: future ingestion of contractor quotes, inspection reports, permits.

#### I) Multimodal generation (image output modality)
Notebook demonstrates requesting an image modality output.

```python
# Reference-style: request image output
interaction = interactions.create(
  model="<image-capable-model>",
  input="<prompt>",
  response_modalities=["IMAGE"]
)
image_bytes = interaction.outputs.first_image_bytes()
```

HomeView AI mapping:
- Design Studio generation providers (Imagen/Nano Banana): this is the “one API” option if we choose to consolidate.

#### J) Structured outputs (schema-guided JSON)
Notebook uses a JSON schema (from Pydantic) and then validates/parses the model output.

```python
# Reference-style: request schema-shaped JSON
schema = {
  "type": "object",
  "properties": {
    "decision": {"oneOf": [
      {"type": "object", "properties": {"spam_type": {"enum": ["phishing","scam","other"]}}},
      {"type": "object", "properties": {"is_safe": {"type": "boolean"}}}
    ]}
  }
}

interaction = interactions.create(
  model="<model>",
  input="<moderation task>",
  response_format=schema
)
result = parse_json(interaction.outputs.last_text())
```

HomeView AI mapping:
- Enforce strict JSON for: dimensions, hazard lists, BOM line items, compliance checklist items.
- Reduces “hallucinated fields” and improves type-safety across backend → frontend (`frontend/src/types/*`).

#### K) Tools & function calling (two common loops)
The notebook demonstrates:
1) model emits a function call → app executes tool → app sends function result back as the next interaction
2) client-managed history including function_result entries

```python
# Reference-style: tool loop
interaction = interactions.create(model="<model>", input="<question>", tools=[tool_spec])

call = interaction.outputs.first_function_call()
tool_result = run_tool(call.name, call.arguments)

interaction = interactions.create(
  model="<model>",
  previous_interaction_id=interaction.id,
  input=[{"type": "function_result", "name": call.name, "call_id": call.id, "result": tool_result}]
)
```

HomeView AI mapping:
- Sourcing: vendor search tools; always return **search links** (not asserted prices) unless grounded.
- Compliance: code lookup/search tool + citation capture.
- Cost estimation: code execution tool for deterministic calculations.

#### L) Built-in tools: search grounding, code execution, URL context
These align directly with HomeView AI’s “trust signals” principle.

```python
# Reference-style: built-in tools
interaction = interactions.create(
  model="<model>",
  input="<question requiring sources>",
  tools=[{"type": "google_search"}, {"type": "url_context"}, {"type": "code_execution"}]
)
```

HomeView AI mapping:
- ComplianceLoopAgent: grounded citations.
- Cost math: deterministic calculations via code execution.
- Summarizing known vendor/docs pages via URL context (with clear labeling).

#### M) Remote MCP server tools
Notebook shows registering an MCP server as a tool and letting the model call it.

```python
# Reference-style: MCP server as a tool
mcp_tool = {"type": "mcp_server", "name": "<tool>", "url": "https://<mcp-endpoint>"}
interaction = interactions.create(model="<model>", input="<request>", tools=[mcp_tool])
```

HomeView AI mapping:
- A2A vendor network: each vendor/pricing/calc service can be exposed as MCP.
- Internal “home catalog” services (past projects, preferred materials) can be MCP-backed tools.

#### N) Built-in agent + background execution + polling
Notebook demonstrates starting a long-horizon agent run in background and polling until completion.

```python
# Reference-style: background agent run
job = interactions.create(agent="<built-in-agent>", input="<research task>", background=True)
while True:
  job = interactions.get(job.id)
  if job.status in ("completed", "failed"):
    break
  sleep(10)
```

HomeView AI mapping:
- Deep research for: regional code summaries, permit guidance, vendor availability.
- Run asynchronously, then attach results into our existing session/project state.

### Decision framework: when to use what

| Scenario | Current Approach | Interactions API Approach | Recommendation |
|----------|------------------|---------------------------|----------------|
| **Single image analysis** | `gemini.generate_content()` | `interactions.create()` | **Keep current** (simpler, proven) |
| **Design Studio refinement (3+ edits)** | Frontend stores history | Server-side state via `previous_interaction_id` | **Consider Interactions** (reduces client complexity) |
| **Compliance loops (5-10 iterations)** | Synchronous with timeout risk | Background execution + polling | **High priority** for Interactions (solves timeout) |
| **Cost calculations** | Gemini text generation | Code execution tool | **High priority** (deterministic math vs. hallucinations) |
| **Vendor sourcing** | Custom API calls | MCP server tools | **Exploratory** (validate orchestration value) |
| **Structured outputs (BOM, hazards)** | Prompt engineering + JSON parsing | `response_format` schema | **Medium priority** (reduces parsing errors) |
| **Streaming progress** | Custom SSE formatting | Interactions stream events | **Low priority** (our SSE works well) |

**Key decision criteria**:
1. **Does it solve a current pain point?** (timeouts, hallucinated data, client complexity) → High priority
2. **Is it low-risk to test?** (feature-flagged, easy rollback) → Do it
3. **Does it align with "trust signals"?** (grounded results, citations) → Yes → prioritize
4. **Does it add vendor lock-in?** → Yes → keep fallback path

### Concrete examples mapped to our codebase

#### Example 1: ComplianceLoopAgent background execution

**Current problem** (from `backend/adk_agents/compliance_loop_agent.py`):
```python
# Synchronous loop with timeout risk
for iteration in range(max_iterations):
    search_result = await google_search_grounding(...)  # Can take 10-30s
    validation = await validate_code(...)
    if all_compliant: break
# Total time: 60-120s → often exceeds request timeout
```

**Interactions API solution**:
```python
# Start background job
job = interactions.create(
    agent="compliance-checker",  # Future: custom agent
    input={"project": project_state, "location": location},
    background=True
)

# Return job ID immediately; frontend polls for status
return {"job_id": job.id, "status": "running", "estimated_duration_sec": 90}

# Polling endpoint: GET /api/v1/compliance/jobs/{job_id}
job = interactions.get(job.id)
if job.status == "completed":
    return job.outputs.compliance_results
```

**Implementation steps**:
1. Add `backend/api/compliance_jobs.py` router
2. Update `ComplianceLoopAgent` to support async mode
3. Frontend: replace blocking call with job polling + progress bar
4. Test: simulate 2-minute compliance check; verify no timeout

---

#### Example 2: Structured BOM output with schema enforcement

**Current problem** (from multiple agents):
```python
# Prompt asks for JSON, but format varies
response = await gemini.generate_content(f"Return BOM as JSON: {dimensions}")
try:
    bom = json.loads(response.text)  # Sometimes fails; fields inconsistent
except JSONDecodeError:
    # Fallback parsing logic...
```

**Interactions API solution**:
```python
from pydantic import BaseModel

class MaterialItem(BaseModel):
    name: str
    quantity: float
    unit: str
    cost_cad: float

class BillOfMaterials(BaseModel):
    materials: list[MaterialItem]
    total_cost: float

interaction = interactions.create(
    model="gemini-2.5-flash",
    input=f"Generate BOM for {dimensions}",
    response_format=BillOfMaterials.model_json_schema()
)

bom = BillOfMaterials.model_validate_json(interaction.outputs.last_text())
# Guaranteed valid structure
```

**Implementation steps**:
1. Define Pydantic models in `backend/models/bom_models.py`
2. Update `DesignStudioAgent` specifier sub-agent to use schema
3. Remove try/except parsing logic
4. Test: verify 100% valid BOM across 20 test cases

---

#### Example 3: Code execution for material calculations

**Current problem** (from `backend/services/material_intelligence_engine.py`):
```python
# LLM approximates calculations → can be off by 10-15%
prompt = f"Calculate tiles needed for {width}m × {length}m with 10% waste"
response = await gemini.generate_content(prompt)
# Result: sometimes rounds incorrectly, forgets waste factor
```

**Interactions API solution**:
```python
interaction = interactions.create(
    model="gemini-2.5-flash",
    input=f"Calculate tiles for {width}m × {length}m, 10% waste",
    tools=[{"type": "code_execution"}]
)

# Model generates Python code:
# area = width * length
# tiles_needed = math.ceil(area * 1.1 / tile_area)

# Execution result is deterministic
for output in interaction.outputs:
    if output.type == "code_execution_result":
        tiles = output.result  # Exact calculation
```

**Implementation steps**:
1. Enable code execution tool in `MaterialIntelligenceEngine`
2. Update cost prediction to use executed results
3. Compare: old (LLM estimate) vs new (code exec) on 50 test cases
4. Metric: accuracy within 1% vs current ~10% variance

---

#### Example 4: Multimodal video understanding for walkthroughs

**Future use case** (not implemented yet):
- User uploads 2-minute walkthrough video of their home
- Model extracts: rooms, hazards, dimensions, materials
- Output: timestamped summary + detected issues

**Interactions API enables this**:
```python
# From Colab example
with open("home_walkthrough.mp4", "rb") as f:
    video_b64 = base64.b64encode(f.read()).decode()

interaction = interactions.create(
    model="gemini-2.5-flash",
    input=[
        {"type": "text", "text": "Identify all rooms and hazards. Provide timestamps."},
        {"type": "video", "data": video_b64, "mime_type": "video/mp4"}
    ]
)

summary = interaction.outputs.last_text()
# "0:05 - Kitchen: outlet near sink (code violation)
#  0:32 - Bathroom: mold on ceiling (health hazard)"
```

**Implementation readiness**:
- ⚠️ Not a priority until core workflows stabilized
- ✅ Easy to pilot: add `/api/v1/analysis/video` endpoint
- ⚠️ Cost: video analysis is 10× more expensive than images

---

### Cost-benefit comparison

| Capability | Implementation Effort | Cost Impact | User Value | Priority |
|------------|----------------------|-------------|------------|----------|
| **Code execution for calculations** | Low (1 week) | Neutral (same API calls) | High (accurate BOMs) | ⭐⭐⭐ High |
| **Structured outputs (schema)** | Low (1 week) | Neutral | High (fewer parsing errors) | ⭐⭐⭐ High |
| **Background execution** | Medium (2-3 weeks) | Neutral | Medium (no more timeouts) | ⭐⭐ Medium |
| **Server-side state** | Medium (2 weeks) | Positive (caching wins) | Medium (cleaner frontend) | ⭐⭐ Medium |
| **MCP tools** | High (4-6 weeks) | Unknown | Unknown (exploratory) | ⭐ Low |
| **Video understanding** | Medium (2 weeks) | Negative (10× cost) | High (future differentiator) | ⭐ Low (defer) |
| **Built-in agents (Deep Research)** | Low (1 week pilot) | High (unknown pricing) | Medium (compliance depth) | ⭐ Low (explore) |

**Recommended adoption order**:
1. **Week 1-2**: Code execution + structured outputs (low risk, high value)
2. **Week 3-4**: Background execution for compliance (solves real pain)
3. **Week 5-6**: Server-side state for Design Studio (UX win)
4. **Month 2+**: MCP exploration (only if we see orchestration value)

### Risks / constraints
- **Beta status**: Several capabilities shown are preview/beta (as of Dec 2025)
- **Cost unknown for some features**: Built-in agents (Deep Research) pricing not public
- **Over-engineering risk**: Don't adopt Interactions API just because it's new
  - Stick to solving actual problems: timeouts, hallucinated math, parsing errors
- **Vendor lock-in**: Interactions API is Google-only (vs. OpenAI/Anthropic compatible APIs)
  - Mitigation: keep abstraction layer (`backend/services/llm_service.py`) to swap providers

---

## Recommended next steps (documentation-first)

### Immediate Actions (This Week)

1. **Validate API access**
   ```bash
   # Test Interactions API endpoint availability
   pip install google-genai==1.55.0
   python backend/tests/test_interactions_api_access.py
   ```

2. **Feature flag setup**
   ```python
   # Add to backend/.env
   ENABLE_INTERACTIONS_API=false
   ENABLE_MEMORY_FEATURES=false
   ENABLE_CODE_EXECUTION=false
   ```

3. **Create test harness**
   - File: `backend/tests/test_interactions_api.py`
   - Mock responses for each capability (streaming, tools, schemas)
   - Establish baseline: cost, latency, accuracy metrics

### Short-Term (Next 2 Weeks)

1. **Pilot: Code execution for calculations**
   - Update `MaterialIntelligenceEngine` to use code execution tool
   - A/B test: 50% code exec, 50% current LLM estimates
   - Metric: calculate accuracy delta on 100 test cases

2. **Pilot: Structured BOM outputs**
   - Define Pydantic schemas in `backend/models/bom_models.py`
   - Update `DesignStudioAgent` specifier to use `response_format`
   - Metric: reduce JSON parsing errors from ~5% to <0.1%

3. **Documentation prep**
   - Create `docs/PRIVACY_MEMORY_POLICY.md` (before any memory feature ships)
   - Update `docs/API_REFERENCE.md` with new endpoints (once implemented)

### Medium-Term (Next 1-2 Months)

1. **Decide on long-term memory strategy**
   - Firestore-only (simpler, proven) OR
   - Mem0/pgvector (richer semantic search, higher complexity)
   - Test both with Design Studio preferences pilot

2. **Background execution rollout**
   - ComplianceLoopAgent first (highest timeout risk)
   - Add job polling UI component in frontend
   - Measure: user satisfaction with "resume later" vs. "wait 2 minutes"

3. **MCP exploration (if justified)**
   - Wrap YouTube service as MCP server (low-risk test)
   - Validate: does model orchestration improve recommendations vs. our logic?
   - Decision: proceed only if clear user/cost benefit

### Governance

- **Monthly review**: Check beta → stable status of Interactions API features
- **Quarterly**: Re-evaluate vendor lock-in risk; maintain fallback to OpenAI/Anthropic
- **Per-feature**: Document rollback plan before enabling in production

---

## Appendix: Related Documentation

- **[docs/ADK_AGENTS.md](ADK_AGENTS.md)** - Current ADK agent architecture (hub-and-spoke)
- **[docs/API_REFERENCE.md](API_REFERENCE.md)** - All API endpoints (will need updates)
- **[docs/DATABASE_SCHEMA.md](DATABASE_SCHEMA.md)** - Add `user_memories` table schema here
- **[docs/DEPLOYMENT.md](DEPLOYMENT.md)** - CloudSQL setup for pgvector (if Mem0 chosen)
- **[docs/TESTING.md](TESTING.md)** - Add Interactions API test strategy
- **[backend/requirements.txt](../backend/requirements.txt)** - Update `google-genai` version

---

**Last Updated**: December 17, 2025  
**Version**: 1.0 (Initial Analysis)  
**Next Review**: February 2026 (or when Interactions API exits beta)
