# API Reference

Complete API documentation for HomeView AI backend services.

**Base URL**: `http://localhost:8000` (development) | `https://api.homerview.ai` (production)

---

## Table of Contents

1. [Design Studio API](#design-studio-api)
2. [ADK Workflow API](#adk-workflow-api)
3. [Utility Endpoints](#utility-endpoints)
4. [Authentication](#authentication)
5. [Error Handling](#error-handling)
6. [Rate Limits](#rate-limits)

---

## Design Studio API

### 1. Transform Room (SSE Stream)

Transform a room image with predefined styles.

**Endpoint**: `POST /api/v1/design/transform`

**Content-Type**: `multipart/form-data`

**Parameters**:
| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `image` | File | Yes | Room photo (PNG/JPG, max 10MB) |
| `style` | string | Yes | One of: `modern`, `rustic`, `coastal`, `industrial`, `traditional`, `scandinavian` |
| `user_prompt` | string | No | Custom transformation instructions |
| `project_type` | string | No | Room type: `kitchen`, `bathroom`, `living_room`, etc. |

**Response**: Server-Sent Events (text/event-stream)

**Event Types**:

```typescript
// 1. transformation_start
{
  type: "transformation_start",
  style: string,
  timestamp: string
}

// 2. progress
{
  type: "progress",
  step: "analyzing" | "detecting_objects" | "detecting_materials" | "generating",
  message: string
}

// 3. analysis_complete
{
  type: "analysis_complete",
  spatial_analysis: {
    room_type: string,
    dimensions: {
      width_m: number,
      length_m: number,
      ceiling_height_m: number,
      floor_area_m2: number
    },
    confidence: number
  },
  objects: Array<{
    name: string,
    location: string,
    condition: "good" | "fair" | "poor"
  }>,
  materials: Array<{
    surface: string,
    material: string,
    color: string,
    finish: string
  }>
}

// 4. transformation_complete
{
  type: "transformation_complete",
  transformed_image: string,  // base64 data URL
  details: {
    style: string,
    prompt: string,
    project_type: string
  },
  cost_estimate: {
    materials: Array<MaterialItem>,
    total_material_cost: number,
    labor_hours: number,
    total_labor_cost: number
  },
  product_links: {
    home_depot: string,
    lowes: string,
    amazon: string
  },
  tutorial_links: Array<{
    title: string,
    url: string,
    duration: string
  }>
}

// 5. error
{
  type: "error",
  error: string
}
```

**Example Usage** (JavaScript):

```javascript
const formData = new FormData();
formData.append("image", fileInput.files[0]);
formData.append("style", "modern");
formData.append("user_prompt", "Add indoor plants");

const response = await fetch("/api/v1/design/transform", {
  method: "POST",
  body: formData,
});

const reader = response.body.getReader();
const decoder = new TextDecoder();

while (true) {
  const { done, value } = await reader.read();
  if (done) break;

  const chunk = decoder.decode(value);
  const lines = chunk.split("\n");

  for (const line of lines) {
    if (line.startsWith("data: ")) {
      const event = JSON.parse(line.slice(6));

      if (event.type === "transformation_complete") {
        setImage(event.transformed_image);
        setCostEstimate(event.cost_estimate);
      }
    }
  }
}
```

**Status Codes**:

- `200 OK` - Stream started successfully
- `400 Bad Request` - Invalid parameters or file format
- `413 Payload Too Large` - File exceeds 10MB
- `500 Internal Server Error` - Generation failed

---

### 2. Advanced Studio Generation

Generate or edit images with masks and reference images.

**Endpoint**: `POST /api/v1/design/studio`

**Content-Type**: `multipart/form-data`

**Parameters**:
| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `prompt` | string | Yes | Design description |
| `creativity` | number | No | 0.0-1.0, default 0.7 |
| `seed` | number | No | Reproducibility seed |
| `original_image` | File | No | Base image (for editing) |
| `mask` | File | No | PNG mask (white=edit, black=preserve) |
| `reference_0` | File | No | Style reference image 1 |
| `reference_1` | File | No | Style reference image 2 |

**Response** (JSON):

```typescript
{
  image_url: string,      // base64 data URL
  seed: number | null,    // Seed used (or null)
  metadata: {
    prompt: string,
    creativity: number,
    has_mask: boolean,
    reference_count: number,
    generation_time_ms: number
  }
}
```

**Workflows**:

1. **Text-to-Image**: Only `prompt` required
2. **Image-to-Image**: `prompt` + `original_image`
3. **Inpainting**: `prompt` + `original_image` + `mask`
4. **Style Transfer**: `prompt` + `original_image` + `reference_0`

**Example Usage** (cURL):

```bash
curl -X POST http://localhost:8000/api/v1/design/studio \
  -F "prompt=Modern white kitchen with marble countertops" \
  -F "creativity=0.8" \
  -F "original_image=@room.jpg" \
  -F "mask=@island_mask.png" \
  -F "reference_0=@pinterest_inspo.jpg"
```

**Status Codes**:

- `200 OK` - Image generated successfully
- `400 Bad Request` - Invalid parameters
- `500 Internal Server Error` - Generation failed

---

## ADK Workflow API

### 1. Start Renovation Project

Initiate a complete renovation planning workflow with AI agents.

**Endpoint**: `POST /api/v1/adk/guide/start`

**Content-Type**: `application/json`

**Request Body**:

```typescript
{
  user_id: string,                    // User identifier
  user_prompt: string,                // Renovation goals
  images?: string[],                  // Base64-encoded images
  project_type?: "kitchen" | "bathroom" | "outdoor" | "multi_room",
  budget_cad?: number,                // Budget in CAD
  timeline_weeks?: number,            // Desired timeline
  compliance_required?: boolean       // Check building codes (default: true)
}
```

**Response** (Server-Sent Events):

```typescript
// Agent events stream
{
  agent: "IntakeVisionAgent" | "ComplianceLoopAgent" | "DesignStudioAgent" | "SourcingAgent",
  action: string,
  data: any,
  timestamp: string
}

// Final response
{
  type: "workflow_complete",
  session_id: string,
  project_state: {
    user_prompt: string,
    dimensions: {...},
    compliance_results: [...],
    design_artifacts: [...],
    bill_of_materials: [...],
    total_cost_cad: number,
    estimated_timeline_weeks: number
  }
}
```

**Example Usage**:

```javascript
const response = await fetch("/api/v1/adk/guide/start", {
  method: "POST",
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify({
    user_id: "user_123",
    user_prompt: "Renovate my kitchen with modern appliances",
    project_type: "kitchen",
    budget_cad: 15000,
    compliance_required: true,
  }),
});

for await (const event of readSSEStream(response)) {
  if (event.agent === "DesignStudioAgent") {
    console.log("Design generated:", event.data);
  }
}
```

**Status Codes**:

- `200 OK` - Workflow started
- `400 Bad Request` - Invalid parameters
- `500 Internal Server Error` - Workflow failed

---

### 2. Get Session State

Retrieve current state of a renovation project.

**Endpoint**: `GET /api/v1/adk/sessions/{session_id}`

**Response**:

```typescript
{
  session_id: string,
  user_id: string,
  created_at: string,
  updated_at: string,
  status: "in_progress" | "awaiting_approval" | "completed",
  project_state: ProjectState,
  execution_log: Array<AgentEvent>
}
```

---

### 3. Confirm HITL Action

Approve or reject a human-in-the-loop confirmation request.

**Endpoint**: `POST /api/v1/adk/sessions/{session_id}/confirm`

**Request Body**:

```typescript
{
  action: "approve" | "reject",
  data?: any  // Additional context
}
```

**Response**:

```typescript
{
  status: "confirmed",
  next_action: string
}
```

---

### 4. List User Sessions

Get all renovation projects for a user.

**Endpoint**: `GET /api/v1/adk/sessions/user/{user_id}`

**Query Parameters**:

- `status` (optional): Filter by status
- `limit` (optional): Max results (default 20)
- `offset` (optional): Pagination offset

**Response**:

```typescript
{
  sessions: Array<SessionSummary>,
  total: number,
  limit: number,
  offset: number
}
```

---

## Utility Endpoints

### Health Check

**Endpoint**: `GET /health`

**Response**:

```json
{
  "status": "healthy",
  "version": "2.0.0",
  "timestamp": "2025-12-13T10:30:00Z"
}
```

---

### OpenAPI Documentation

**Endpoint**: `GET /docs`

Interactive Swagger UI for testing all endpoints.

**Endpoint**: `GET /openapi.json`

OpenAPI 3.0 specification in JSON format.

---

## Authentication

Currently, the API uses simple user_id-based identification. Production deployment should implement:

### JWT Token Authentication (Planned)

**Headers**:

```
Authorization: Bearer <jwt_token>
```

**Token Payload**:

```json
{
  "user_id": "user_123",
  "email": "user@example.com",
  "exp": 1670940000
}
```

---

## Error Handling

### Standard Error Response

```typescript
{
  detail: string,           // Human-readable error message
  error_code?: string,      // Machine-readable code
  field?: string,           // Field causing error (validation)
  timestamp: string
}
```

### Common Error Codes

| Code                   | HTTP Status | Description                       |
| ---------------------- | ----------- | --------------------------------- |
| `INVALID_IMAGE_FORMAT` | 400         | Image must be PNG or JPG          |
| `FILE_TOO_LARGE`       | 413         | File exceeds 10MB limit           |
| `INVALID_STYLE`        | 400         | Style must be one of 6 predefined |
| `GENERATION_FAILED`    | 500         | AI model returned error           |
| `SESSION_NOT_FOUND`    | 404         | Session ID doesn't exist          |
| `RATE_LIMIT_EXCEEDED`  | 429         | Too many requests                 |

---

## Rate Limits

### Development

- No rate limits (local testing)

### Production (Planned)

| Endpoint                   | Limit        | Window   |
| -------------------------- | ------------ | -------- |
| `/api/v1/design/transform` | 10 requests  | 1 minute |
| `/api/v1/design/studio`    | 20 requests  | 1 minute |
| `/api/v1/adk/guide/start`  | 5 requests   | 1 minute |
| Other endpoints            | 100 requests | 1 minute |

**Rate Limit Headers**:

```
X-RateLimit-Limit: 10
X-RateLimit-Remaining: 7
X-RateLimit-Reset: 1670940000
```

**Rate Limit Exceeded Response** (429):

```json
{
  "detail": "Rate limit exceeded. Try again in 45 seconds.",
  "retry_after": 45
}
```

---

## WebSocket API (Future)

Real-time updates for long-running workflows.

**Endpoint**: `ws://localhost:8000/ws/sessions/{session_id}`

**Message Format**:

```json
{
  "type": "agent_update",
  "agent": "ComplianceLoopAgent",
  "action": "code_check",
  "data": {...}
}
```

---

## Versioning

API version is specified in the URL path:

- Current: `/api/v1/`
- Legacy: `/api/v0/` (deprecated)

Breaking changes will increment the major version (v2, v3, etc.).

---

## Support

- **API Issues**: Open GitHub issue with request/response logs
- **Authentication**: See [DEPLOYMENT.md](DEPLOYMENT.md) for production setup
- **Rate Limits**: Contact support@homerview.ai for higher limits

---

**Last Updated**: December 13, 2025
**API Version**: v1
