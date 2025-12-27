# ADK Session Management - Complete Implementation Guide

## Overview

This implementation provides full **Google ADK session management** based on the official documentation:

- **Session Lifecycle**: https://google.github.io/adk-docs/sessions/session/#the-session-lifecycle
- **Session Rewind**: https://google.github.io/adk-docs/sessions/rewind/
- **State Persistence**: https://google.github.io/adk-docs/sessions/state/
- **Memory Management**: https://google.github.io/adk-docs/sessions/memory/

## Features Implemented

### ✅ Session Lifecycle Management
- **States**: `CREATED → ACTIVE → SUSPENDED ⇄ ACTIVE → COMPLETED`
- **Actions**: create, activate, suspend, resume, complete
- **Use Case**: Multi-day renovation planning with pause/resume capability

### ✅ Rewind Capability
- **Checkpoints**: Create savepoints before major decisions
- **Rollback**: Restore session to previous checkpoint
- **Tree Exploration**: Try multiple design paths without losing progress
- **Use Case**: User tries "modern kitchen" → doesn't like it → rewinds → tries "rustic kitchen"

### ✅ State Persistence
- **Scopes**: `user_*` (cross-session), `session_*` (project), `temp_*` (ephemeral)
- **Versioning**: Checkpoint-based state snapshots
- **Storage**: Firestore with automatic timestamping
- **Use Case**: Resume renovation planning after weeks/months

### ✅ Memory Management
- **Conversation History**: All user-agent turns stored
- **Importance Scoring**: 0-1 score for pruning old memories
- **Context Search**: Find relevant past conversations
- **Pruning**: Keep recent + important, discard old + low-importance
- **Use Case**: "Remember when we discussed white cabinets?" → contextual recommendations

---

## Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                    Frontend (React)                             │
│  - SessionHistory component (timeline UI)                       │
│  - Rewind controls (back button)                                │
│  - Memory context display                                       │
└────────────────────┬────────────────────────────────────────────┘
                     │ HTTP/REST
                     ▼
┌─────────────────────────────────────────────────────────────────┐
│              FastAPI Session Router                             │
│  /api/v1/sessions/create                                        │
│  /api/v1/sessions/{id}/checkpoint                               │
│  /api/v1/sessions/{id}/rewind                                   │
│  /api/v1/sessions/{id}/history                                  │
│  /api/v1/sessions/{id}/suspend|resume|complete                  │
└────────────────────┬────────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────────┐
│            ADKSessionManager                                    │
│  - Lifecycle: create, activate, suspend, resume, complete       │
│  - Rewind: create_checkpoint, rewind_to_checkpoint             │
│  - Memory: add_memory, search_memories, prune_memories         │
│  - State: set_user_state, set_session_state, set_temp_state   │
└────────────────────┬────────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────────┐
│                 Firestore (adk_sessions)                        │
│  {                                                               │
│    "session_id": "sess_123",                                    │
│    "user_id": "user_456",                                       │
│    "status": "active",                                          │
│    "checkpoints": [...],                                        │
│    "conversation_memory": [...],                                │
│    "user_state": {...},                                         │
│    "session_state": {...},                                      │
│    "temp_state": {...}                                          │
│  }                                                              │
└─────────────────────────────────────────────────────────────────┘
```

---

## Files Created

### 1. `backend/adk_agents/session_manager.py` (735 lines)
Core session management implementation.

**Key Classes**:
- `SessionStatus`: Enum for lifecycle states
- `SessionCheckpoint`: Checkpoint data model
- `ConversationMemory`: Memory item data model
- `SessionState`: Complete session state
- `ADKSessionManager`: Main manager class

**Key Methods**:
```python
# Lifecycle
await manager.create_session(user_id, project_type, budget_cap)
await manager.activate_session(session_id)
await manager.suspend_session(session_id, reason)
await manager.resume_session(session_id)
await manager.complete_session(session_id, outcome)

# Rewind
checkpoint_id = await manager.create_checkpoint(session_id, user_msg)
await manager.rewind_to_checkpoint(session_id, checkpoint_id, discard_future=True)

# Memory
await manager.add_memory(session_id, user_msg, agent_response, importance=0.8)
memories = await manager.search_memories(session_id, query="white cabinets", limit=3)

# State
await manager.set_user_state(session_id, "preferred_styles", ["modern"])
await manager.set_session_state(session_id, "room_dimensions", {...})
```

### 2. `backend/adk_agents/session_examples.py` (550 lines)
Complete integration examples showing how to use session manager in agents.

**Examples**:
1. **Visual transformation with lifecycle** - Complete workflow with rewind
2. **Multi-day project** - Suspend/resume over 3 days
3. **Memory-based recommendations** - Contextual suggestions from past conversations
4. **Checkpoint tree exploration** - Try multiple design paths
5. **FastAPI integration** - How to use in endpoints

### 3. `backend/api/session_router.py` (550 lines)
FastAPI router with all session management endpoints.

**Endpoints**:
- `POST /api/v1/sessions/create` - Create new session
- `POST /api/v1/sessions/{id}/checkpoint` - Create rewind point
- `POST /api/v1/sessions/{id}/rewind` - Restore to checkpoint
- `GET /api/v1/sessions/{id}/history` - Get timeline for UI
- `POST /api/v1/sessions/{id}/suspend` - Pause session
- `POST /api/v1/sessions/{id}/resume` - Resume session
- `POST /api/v1/sessions/{id}/complete` - Mark complete
- `GET /api/v1/sessions/user/{user_id}` - List user's sessions
- `POST /api/v1/sessions/{id}/memory/search` - Search conversation history

---

## Integration Guide

### Step 1: Register Router in FastAPI

**File**: `backend/api/main.py`

```python
from api.session_router import router as session_router

app.include_router(session_router)
```

### Step 2: Use in Design Studio Transformation

**File**: `backend/api/design_router.py`

```python
from adk_agents.session_manager import ADKSessionManager
from adk_config import get_firestore_client

db = get_firestore_client()
session_mgr = ADKSessionManager(db)

@router.post("/transform")
async def transform_room(...):
    # 1. Create session
    session = await session_mgr.create_session(
        user_id=current_user_id,
        project_type="kitchen"
    )
    
    # 2. Create checkpoint before transformation
    checkpoint_id = await session_mgr.create_checkpoint(
        session.session_id,
        user_message=f"Transform to {style} style with: {user_prompt}"
    )
    
    # 3. Run transformation agent
    result = await visual_transformation_agent.transform(...)
    
    # 4. Store result in session state
    await session_mgr.set_session_state(
        session.session_id,
        "transformations",
        [result]
    )
    
    # 5. Add to conversation memory
    await session_mgr.add_memory(
        session.session_id,
        user_message=f"Transform to {style}",
        agent_response=f"Generated design, cost: ${result['cost']}",
        importance_score=0.8
    )
    
    # 6. Emit checkpoint ID in SSE stream for frontend
    yield f"data: {json.dumps({'type': 'checkpoint_created', 'checkpoint_id': checkpoint_id})}\n\n"
    
    # ... continue with transformation
```

### Step 3: Frontend Integration

**File**: `frontend/src/hooks/useSessionManager.ts`

```typescript
interface SessionManager {
  createSession: (userId: string, projectType?: string) => Promise<string>;
  createCheckpoint: (sessionId: string, userMessage: string) => Promise<string>;
  rewindToCheckpoint: (sessionId: string, checkpointId: string) => Promise<void>;
  getHistory: (sessionId: string) => Promise<SessionHistory>;
}

export const useSessionManager = (): SessionManager => {
  const createSession = async (userId: string, projectType?: string) => {
    const response = await fetch('/api/v1/sessions/create', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ user_id: userId, project_type: projectType })
    });
    const data = await response.json();
    return data.session_id;
  };

  const createCheckpoint = async (sessionId: string, userMessage: string) => {
    const response = await fetch(`/api/v1/sessions/${sessionId}/checkpoint`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ user_message: userMessage })
    });
    const data = await response.json();
    return data.checkpoint_id;
  };

  const rewindToCheckpoint = async (sessionId: string, checkpointId: string) => {
    await fetch(`/api/v1/sessions/${sessionId}/rewind`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ checkpoint_id: checkpointId, discard_future: true })
    });
  };

  const getHistory = async (sessionId: string) => {
    const response = await fetch(`/api/v1/sessions/${sessionId}/history`);
    return await response.json();
  };

  return { createSession, createCheckpoint, rewindToCheckpoint, getHistory };
};
```

### Step 4: Create Timeline UI Component

**File**: `frontend/src/components/design-studio/SessionHistory.tsx`

```typescript
import { useState, useEffect } from 'react';
import { Clock, RotateCcw } from 'lucide-react';

interface Checkpoint {
  checkpoint_id: string;
  turn: number;
  timestamp: string;
  user_message: string;
}

interface SessionHistoryProps {
  sessionId: string;
  onRewind: (checkpointId: string) => void;
}

export const SessionHistory = ({ sessionId, onRewind }: SessionHistoryProps) => {
  const [checkpoints, setCheckpoints] = useState<Checkpoint[]>([]);

  useEffect(() => {
    const loadHistory = async () => {
      const response = await fetch(`/api/v1/sessions/${sessionId}/history`);
      const data = await response.json();
      setCheckpoints(data.checkpoints);
    };
    loadHistory();
  }, [sessionId]);

  return (
    <div className="bg-white rounded-lg shadow p-4">
      <h3 className="text-lg font-semibold mb-4 flex items-center gap-2">
        <Clock className="w-5 h-5" />
        Session History
      </h3>
      
      <div className="space-y-2">
        {checkpoints.map((cp) => (
          <div
            key={cp.checkpoint_id}
            className="flex items-center justify-between p-3 bg-gray-50 rounded hover:bg-gray-100"
          >
            <div>
              <p className="text-sm font-medium">Turn {cp.turn}</p>
              <p className="text-xs text-gray-600">{cp.user_message}</p>
              <p className="text-xs text-gray-400">
                {new Date(cp.timestamp).toLocaleString()}
              </p>
            </div>
            
            <button
              onClick={() => onRewind(cp.checkpoint_id)}
              className="flex items-center gap-1 px-3 py-1 bg-blue-500 text-white rounded hover:bg-blue-600"
            >
              <RotateCcw className="w-4 h-4" />
              Rewind
            </button>
          </div>
        ))}
      </div>
    </div>
  );
};
```

### Step 5: Integrate into Design Studio Page

**File**: `frontend/src/pages/DesignStudioPage.tsx`

```typescript
import { SessionHistory } from '../components/design-studio/SessionHistory';
import { useSessionManager } from '../hooks/useSessionManager';

const DesignStudioPage = () => {
  const [sessionId, setSessionId] = useState<string | null>(null);
  const [checkpointId, setCheckpointId] = useState<string | null>(null);
  const sessionManager = useSessionManager();

  // On page load, create session
  useEffect(() => {
    const initSession = async () => {
      const id = await sessionManager.createSession('user_123', 'kitchen');
      setSessionId(id);
    };
    initSession();
  }, []);

  const handleTransform = async (style: string) => {
    // 1. Create checkpoint before transformation
    const cpId = await sessionManager.createCheckpoint(
      sessionId!,
      `Transform to ${style} style`
    );
    setCheckpointId(cpId);

    // 2. Run transformation (existing logic)
    // ...
  };

  const handleRewind = async (targetCheckpointId: string) => {
    await sessionManager.rewindToCheckpoint(sessionId!, targetCheckpointId);
    
    // Reload page state from rewound session
    const history = await sessionManager.getHistory(sessionId!);
    // Update UI with rewound state
    // ...
  };

  return (
    <div className="grid grid-cols-12 gap-4">
      {/* Existing Design Studio content */}
      <div className="col-span-8">
        {/* ... */}
      </div>

      {/* Session History Sidebar */}
      <div className="col-span-4">
        {sessionId && (
          <SessionHistory 
            sessionId={sessionId}
            onRewind={handleRewind}
          />
        )}
      </div>
    </div>
  );
};
```

---

## Usage Examples

### Example 1: Basic Lifecycle

```python
# Create session
session = await session_mgr.create_session(
    user_id="user_123",
    project_type="kitchen",
    budget_cap_cad=15000.00
)

# Activate (auto-activated by endpoint, but can be done manually)
await session_mgr.activate_session(session.session_id)

# Work on project...

# Suspend for later (e.g., waiting for contractor quotes)
await session_mgr.suspend_session(
    session.session_id,
    reason="Waiting for contractor feedback"
)

# Days later - resume
await session_mgr.resume_session(session.session_id)

# Finalize
await session_mgr.complete_session(
    session.session_id,
    outcome={"total_cost": 12500, "timeline_weeks": 3}
)
```

### Example 2: Rewind Workflow

```python
# User uploads image
session = await session_mgr.create_session(user_id="user_456")

# Create checkpoint before trying modern style
cp1 = await session_mgr.create_checkpoint(
    session.session_id,
    user_message="Show me modern kitchen"
)

# Generate modern design
await session_mgr.set_session_state(
    session.session_id,
    "current_design",
    {"style": "modern", "image_url": "..."}
)

# User doesn't like it - rewind
await session_mgr.rewind_to_checkpoint(
    session.session_id,
    cp1,
    discard_future=True
)

# Try rustic instead
await session_mgr.set_session_state(
    session.session_id,
    "current_design",
    {"style": "rustic", "image_url": "..."}
)
```

### Example 3: Memory-Based Recommendations

```python
# Turn 1: User mentions preference
await session_mgr.add_memory(
    session.session_id,
    user_message="I love white shaker cabinets",
    agent_response="Great choice! Very versatile.",
    importance_score=0.9
)

# Turn 5: User asks about countertops
query = "What countertops work well?"
memories = await session_mgr.search_memories(
    session.session_id,
    query="white cabinets",
    limit=3
)

if memories:
    # Found user mentioned white cabinets
    response = """Based on your preference for white shaker cabinets,
    I recommend:
    1. White quartz - clean, modern
    2. Light gray granite - subtle contrast
    3. Butcher block - warm complement"""
else:
    response = "Popular options include quartz, granite..."

await session_mgr.add_memory(
    session.session_id,
    user_message=query,
    agent_response=response,
    context_used=[mem.turn_number for mem in memories],
    importance_score=0.7
)
```

---

## Testing

### Unit Tests

**File**: `backend/tests/test_session_manager.py`

```python
import pytest
from adk_agents.session_manager import ADKSessionManager

@pytest.mark.asyncio
async def test_session_lifecycle(firestore_client):
    manager = ADKSessionManager(firestore_client)
    
    # Create
    session = await manager.create_session(user_id="test_user")
    assert session.status == SessionStatus.CREATED
    
    # Activate
    session = await manager.activate_session(session.session_id)
    assert session.status == SessionStatus.ACTIVE
    
    # Suspend
    session = await manager.suspend_session(session.session_id)
    assert session.status == SessionStatus.SUSPENDED
    
    # Resume
    session = await manager.resume_session(session.session_id)
    assert session.status == SessionStatus.ACTIVE
    
    # Complete
    session = await manager.complete_session(session.session_id)
    assert session.status == SessionStatus.COMPLETED
    assert session.completed_at is not None

@pytest.mark.asyncio
async def test_checkpoint_rewind(firestore_client):
    manager = ADKSessionManager(firestore_client)
    
    session = await manager.create_session(user_id="test_user")
    
    # Set initial state
    await manager.set_session_state(session.session_id, "count", 1)
    
    # Checkpoint
    cp_id = await manager.create_checkpoint(
        session.session_id,
        user_message="First checkpoint"
    )
    
    # Change state
    await manager.set_session_state(session.session_id, "count", 2)
    
    # Rewind
    session = await manager.rewind_to_checkpoint(
        session.session_id,
        cp_id,
        discard_future=True
    )
    
    # Verify state restored
    assert session.session_state["count"] == 1
```

### API Tests

**File**: `backend/tests/test_session_router.py`

```python
from fastapi.testclient import TestClient

def test_create_session(client: TestClient):
    response = client.post("/api/v1/sessions/create", json={
        "user_id": "test_user",
        "project_type": "kitchen"
    })
    assert response.status_code == 200
    data = response.json()
    assert "session_id" in data
    assert data["status"] == "active"

def test_checkpoint_and_rewind(client: TestClient):
    # Create session
    session_resp = client.post("/api/v1/sessions/create", json={
        "user_id": "test_user"
    })
    session_id = session_resp.json()["session_id"]
    
    # Create checkpoint
    cp_resp = client.post(f"/api/v1/sessions/{session_id}/checkpoint", json={
        "user_message": "Test checkpoint"
    })
    checkpoint_id = cp_resp.json()["checkpoint_id"]
    
    # Rewind
    rewind_resp = client.post(f"/api/v1/sessions/{session_id}/rewind", json={
        "checkpoint_id": checkpoint_id,
        "discard_future": True
    })
    assert rewind_resp.status_code == 200
```

---

## Firestore Schema

**Collection**: `adk_sessions`

**Document Structure**:
```json
{
  "session_id": "sess_abc123",
  "user_id": "user_456",
  "status": "active",
  "created_at": "2025-12-13T10:00:00Z",
  "updated_at": "2025-12-13T14:30:00Z",
  "completed_at": null,
  "turn_number": 5,
  "total_tokens": 12500,
  "total_cost_usd": 0.125,
  
  "user_state": {
    "preferred_styles": ["modern", "scandinavian"],
    "budget_preferences": "mid-range"
  },
  
  "session_state": {
    "room_dimensions": {
      "width_m": 4.2,
      "length_m": 3.5,
      "ceiling_height_m": 2.7
    },
    "transformations": [
      {
        "style": "modern",
        "image_url": "gs://...",
        "cost_estimate": 12500
      }
    ]
  },
  
  "temp_state": {},
  
  "checkpoints": [
    {
      "checkpoint_id": "ckpt_xyz789",
      "timestamp": "2025-12-13T14:15:00Z",
      "turn_number": 3,
      "state_snapshot": {
        "user_state": {...},
        "session_state": {...},
        "temp_state": {}
      },
      "user_message": "Show me modern designs",
      "agent_response": "Generated 3 options",
      "parent_checkpoint_id": null
    }
  ],
  
  "conversation_memory": [
    {
      "turn_number": 1,
      "timestamp": "2025-12-13T10:05:00Z",
      "user_message": "I want to renovate my kitchen",
      "agent_response": "Great! Let's start by analyzing your space.",
      "context_used": [],
      "importance_score": 0.8
    }
  ],
  
  "current_checkpoint_id": "ckpt_xyz789",
  "project_type": "kitchen",
  "budget_cap_cad": 15000.0
}
```

---

## Best Practices

### 1. When to Create Checkpoints

✅ **DO create checkpoints**:
- Before presenting multiple design options to user
- Before expensive operations (image generation, material calculations)
- Before major decision points (style selection, material choice)
- After completing major workflow steps

❌ **DON'T create checkpoints**:
- Every single turn (too many to manage)
- During intermediate calculations
- For temporary UI state changes

### 2. Memory Importance Scoring

**High importance (0.8-1.0)**:
- User preferences ("I prefer modern style")
- Budget constraints
- Critical decisions

**Medium importance (0.5-0.7)**:
- Follow-up questions
- Design iterations
- Material selections

**Low importance (0.0-0.4)**:
- Clarification questions
- UI interactions
- Temporary queries

### 3. State Scoping Strategy

**user_* (persistent)**:
- User preferences
- Style favorites
- Budget ranges
- Contact info

**session_* (project)**:
- Room dimensions
- Selected materials
- Current transformations
- Project timeline

**temp_* (ephemeral)**:
- UI state (loading, selected tab)
- Temporary calculations
- Draft inputs

---

## Performance Considerations

### Memory Pruning
- Default max: 100 memory items
- Keep all from last 7 days
- Prune older by importance score
- Auto-runs on `add_memory()`

### Checkpoint Limits
- No hard limit (user controls via `discard_future`)
- Recommend max 20 checkpoints per session
- Use `discard_future=True` when exploring alternatives

### Firestore Costs
- Each checkpoint = 1 write operation
- Memory search = 1 read operation
- Session load = 1 read operation
- Optimize with client-side caching

---

## Future Enhancements

### 1. Semantic Memory Search
Replace keyword matching with embedding-based search:
```python
# Current: Keyword matching
memories = await manager.search_memories(session_id, "white cabinets")

# Future: Semantic search
memories = await manager.search_memories_semantic(
    session_id,
    query_embedding=get_embedding("What colors go with my kitchen?")
)
```

### 2. Checkpoint Branching Visualization
Show checkpoint tree in UI:
```
Initial Upload
     ├─ Modern Path
     │   ├─ Dark Modern ❌
     │   └─ Light Modern ✓
     └─ Rustic Path
         └─ Warm Rustic ✓ (current)
```

### 3. Collaborative Sessions
Multiple users in same session:
```python
session = await manager.create_collaborative_session(
    user_ids=["homeowner", "contractor", "designer"]
)
```

### 4. Session Templates
Pre-configured sessions for common workflows:
```python
session = await manager.create_from_template(
    template="kitchen_renovation",
    user_id="user_123"
)
```

---

## Troubleshooting

### Issue: "Session not found"
**Cause**: Session ID doesn't exist in Firestore  
**Solution**: Verify session was created successfully, check Firestore console

### Issue: Checkpoint rewind not restoring UI
**Cause**: Frontend state not synced with session state  
**Solution**: Reload session history after rewind, update UI from session state

### Issue: Memory search returns irrelevant results
**Cause**: Simple keyword matching  
**Solution**: Improve scoring algorithm or implement semantic search

---

## Resources

- **ADK Session Docs**: https://google.github.io/adk-docs/sessions/
- **Firestore Docs**: https://firebase.google.com/docs/firestore
- **Source Code**: `backend/adk_agents/session_manager.py`
- **Examples**: `backend/adk_agents/session_examples.py`
- **API Reference**: `backend/api/session_router.py`

---

**Last Updated**: December 13, 2025  
**Version**: 1.0 (Complete ADK Implementation)
