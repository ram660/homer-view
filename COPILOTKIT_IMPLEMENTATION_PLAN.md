# CopilotKit Implementation Plan for HomeView AI

> **Framework**: CopilotKit v1.50+  
> **Target**: HomeView AI Renovation Platform  
> **Timeline**: 2-3 weeks (1 developer)  
> **Date**: December 15, 2025

---

## 📋 Table of Contents

1. [Executive Summary](#executive-summary)
2. [Architecture Overview](#architecture-overview)
3. [Phase 1: Foundation Setup](#phase-1-foundation-setup-week-1)
4. [Phase 2: Frontend Integration](#phase-2-frontend-integration-week-1-2)
5. [Phase 3: Backend CoAgents](#phase-3-backend-coagents-week-2)
6. [Phase 4: Production Polish](#phase-4-production-polish-week-3)
7. [Integration with Existing System](#integration-with-existing-system)
8. [Security & Best Practices](#security--best-practices)
9. [Testing Strategy](#testing-strategy)
10. [Deployment Guide](#deployment-guide)

---

## 🎯 Executive Summary

### Why CopilotKit for HomeView AI

**Perfect Fit Because**:
- ✅ React-native (works with existing frontend/src)
- ✅ Generative UI (AI generates React components directly)
- ✅ HITL built-in (`useHumanInTheLoop` for purchase approvals)
- ✅ LangGraph integration (works with your ADK agent architecture)
- ✅ TypeScript-first (type-safe parameters, auto-completion)

### What We'll Build

1. **AI Chat Interface** - `<CopilotChat>` sidebar for room analysis
2. **Generative Material Selectors** - AI creates product cards dynamically
3. **HITL Purchase Approvals** - User confirmations for orders >$100
4. **Interactive Cost Calculator** - Real-time budget adjustments
5. **CoAgents Backend** - LangGraph state machines for multi-step workflows

### Implementation Metrics

| Metric | Target |
|--------|--------|
| **Setup Time** | 1 hour (npm install + config) |
| **First Action Working** | Day 1 (room analysis) |
| **Full Integration** | Week 2 (all agents migrated) |
| **Production Ready** | Week 3 (security + polish) |

---

## 🏗️ Architecture Overview

### High-Level System Diagram

```
┌─────────────────────────────────────────────────────────────┐
│           React Frontend (Existing: frontend/src)           │
│                                                              │
│  ┌──────────────────────────────────────────────────────┐  │
│  │ <CopilotKit runtimeUrl="/api/copilotkit">           │  │
│  │   <CopilotChat />  ← AI chat sidebar                │  │
│  │   <DesignStudioPage>                                 │  │
│  │     {useCopilotAction(...)} ← Material selector     │  │
│  │     {useHumanInTheLoop(...)} ← Purchase approval    │  │
│  │   </DesignStudioPage>                                │  │
│  │ </CopilotKit>                                        │  │
│  └──────────────────────────────────────────────────────┘  │
└────────────────────┬─────────────────────────────────────────┘
                     │ HTTP/WebSocket
                     ▼
┌─────────────────────────────────────────────────────────────┐
│      FastAPI Backend (Existing: backend/api/main.py)        │
│                                                              │
│  @app.post("/api/copilotkit")                               │
│  async def copilot_endpoint(request):                       │
│    runtime = CopilotRuntime()                               │
│    return await runtime.response(request)                   │
└────────────────────┬─────────────────────────────────────────┘
                     │ LangGraph State Machine
                     ▼
┌─────────────────────────────────────────────────────────────┐
│             CoAgents (New: backend/coagents/)               │
│                                                              │
│  IntakeVisionCoAgent:                                        │
│    - Analyze room images (existing Gemini logic)            │
│    - Extract dimensions, hazards                            │
│    - Return generative UI (Material selector)               │
│                                                              │
│  DesignStudioCoAgent:                                        │
│    - Generate transformations (existing image gen)          │
│    - Return before/after UI components                      │
│                                                              │
│  SourcingCoAgent:                                            │
│    - Multi-vendor pricing (existing logic)                  │
│    - HITL approval for purchases >$100                      │
└─────────────────────────────────────────────────────────────┘
```

**Key Integration Points**:
1. Frontend: Add `<CopilotKit>` wrapper to `frontend/src/main.tsx`
2. Backend: New `/api/copilotkit` endpoint in `backend/api/main.py`
3. Agents: Migrate existing agents to CoAgent pattern (keep Gemini logic)

---

## 📦 Phase 1: Foundation Setup (Week 1)

### 1.1 Install Dependencies

**Frontend** (Reference: [CopilotKit Quickstart](https://docs.copilotkit.ai/quickstart)):

```bash
cd frontend
npm install @copilotkit/react-core @copilotkit/react-ui
```

**Backend** (Reference: [CopilotKit Python SDK](https://docs.copilotkit.ai/reference/python)):

```bash
cd backend
pip install copilotkit
```

**Expected**: ~2 minutes install time

---

### 1.2 Frontend Provider Setup

**File**: `frontend/src/main.tsx`

**Reference**: [CopilotKit Component Docs](https://docs.copilotkit.ai/reference/components/CopilotKit)

```typescript
// frontend/src/main.tsx
import { CopilotKit } from "@copilotkit/react-core";
import { CopilotSidebar } from "@copilotkit/react-ui";
import "@copilotkit/react-ui/styles.css";

ReactDOM.createRoot(document.getElementById('root')!).render(
  <React.StrictMode>
    <CopilotKit 
      runtimeUrl="/api/copilotkit"
      agent="homeview_agent"
    >
      <CopilotSidebar>
        <App />
      </CopilotSidebar>
    </CopilotKit>
  </React.StrictMode>
)
```

**What This Does**:
- Wraps app in CopilotKit context
- Adds AI chat sidebar (collapsible)
- Connects to backend runtime endpoint

**Expected**: Chat icon appears in bottom-right corner

---

### 1.3 Backend Runtime Endpoint

**File**: `backend/api/main.py`

**Reference**: [CopilotRuntime Class](https://docs.copilotkit.ai/reference/classes/CopilotRuntime)

```python
# backend/api/main.py
from fastapi import FastAPI, Request
from copilotkit import CopilotRuntime, CopilotRuntimeOptions
from copilotkit.integrations.fastapi import add_fastapi_endpoint

app = FastAPI()

# Existing routes...
# @app.post("/api/v1/design/transform") ...

# NEW: CopilotKit runtime endpoint
runtime = CopilotRuntime(
    options=CopilotRuntimeOptions(
        model="gemini-2.0-flash",  # Use existing Gemini key
        api_key=os.getenv("GEMINI_API_KEY")
    )
)

add_fastapi_endpoint(app, runtime, "/api/copilotkit")
```

**What This Does**:
- Creates `/api/copilotkit` endpoint for AI interactions
- Reuses your existing `GEMINI_API_KEY` from `.env`
- Handles WebSocket connections for streaming

**Test**: `curl http://localhost:8000/api/copilotkit/health` → `{"status":"ok"}`

---

### 1.4 Environment Variables

**File**: `backend/.env` (already exists)

**Add**:
```env
# Existing
GEMINI_API_KEY=your_existing_key
GCP_PROJECT_ID=homeview-ai-project

# NEW: CopilotKit (optional)
COPILOTKIT_PUBLIC_API_KEY=  # For CopilotCloud (optional)
```

**Note**: No new API keys needed if using Gemini directly

---

### 1.5 Verification Checklist

Run existing servers:
```bash
.\start.ps1
```

Then verify:
- [ ] Frontend shows chat icon (bottom-right)
- [ ] Click icon → chat sidebar opens
- [ ] Backend logs show `/api/copilotkit` registered
- [ ] Type "Hello" in chat → AI responds

**Expected**: Chat works end-to-end (even without custom actions yet)

---

## 🎨 Phase 2: Frontend Integration (Week 1-2)

### 2.1 Room Analysis Action

**File**: `frontend/src/pages/DesignStudioPage.tsx`

**Reference**: [useCopilotAction Hook](https://docs.copilotkit.ai/reference/hooks/useCopilotAction)

**Goal**: Let AI analyze uploaded room images and display results

```typescript
// frontend/src/pages/DesignStudioPage.tsx
import { useCopilotAction } from "@copilotkit/react-core";

export function DesignStudioPage() {
  const [analysisResults, setAnalysisResults] = useState(null);
  
  useCopilotAction({
    name: "analyze_room_image",
    description: "Analyze uploaded room photo to extract dimensions and detect hazards",
    parameters: [
      {
        name: "image_data_url",
        type: "string",
        description: "Base64-encoded image data URL"
      },
      {
        name: "room_type",
        type: "string",
        description: "Type of room (kitchen, bathroom, living_room, etc.)",
        enum: ["kitchen", "bathroom", "living_room", "bedroom", "outdoor"]
      }
    ],
    render: ({ status, args }) => {
      if (status === 'inProgress') {
        return <AnalysisLoadingCard />;
      }
      
      if (status === 'complete' && args.result) {
        return (
          <Card>
            <h3>Room Analysis</h3>
            <p>Type: {args.result.room_type}</p>
            <p>Dimensions: {args.result.dimensions.width_m}m × {args.result.dimensions.length_m}m</p>
            <p>Floor Area: {args.result.dimensions.floor_area_m2}m²</p>
            
            {args.result.hazards.length > 0 && (
              <Alert variant="warning">
                <h4>Hazards Detected:</h4>
                <ul>
                  {args.result.hazards.map((h, i) => (
                    <li key={i}>{h.type}: {h.description}</li>
                  ))}
                </ul>
              </Alert>
            )}
          </Card>
        );
      }
      
      return null;
    },
    handler: async ({ image_data_url, room_type }) => {
      // Call existing backend API
      const response = await fetch('/api/v1/vision/analyze', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ 
          image: image_data_url, 
          room_type 
        })
      });
      
      const result = await response.json();
      setAnalysisResults(result);
      
      return result;  // Returned to AI for context
    }
  });
  
  // Existing UI components...
}
```

**What This Does**:
- AI can call `analyze_room_image` when user uploads photo
- Shows loading state while analyzing
- Renders results as React components (not JSON)
- Reuses existing `/api/v1/vision/analyze` endpoint

**Test Prompt**: "Analyze this kitchen photo" → AI calls action, shows dimensions

---

### 2.2 Material Selector (Generative UI)

**File**: `frontend/src/components/MaterialSelector.tsx`

**Reference**: [Generative UI Guide](https://docs.copilotkit.ai/guides/generative-ui)

**Goal**: AI dynamically generates product catalog based on room analysis

```typescript
// frontend/src/components/MaterialSelector.tsx
import { useCopilotAction } from "@copilotkit/react-core";

export function MaterialSelector() {
  useCopilotAction({
    name: "show_material_catalog",
    description: "Display flooring material options with prices, images, and filters",
    parameters: [
      {
        name: "materials",
        type: "object[]",
        description: "Array of material options",
        attributes: [
          { name: "id", type: "string", description: "Material ID" },
          { name: "name", type: "string", description: "Material name (e.g., Oak Hardwood)" },
          { name: "category", type: "string", description: "flooring, tile, carpet, etc." },
          { name: "image_url", type: "string", description: "Product image URL" },
          { name: "cost_per_sqft", type: "number", description: "Price per square foot CAD" },
          { name: "in_stock", type: "boolean", description: "Availability" },
          { name: "durability_rating", type: "number", description: "1-10 scale" }
        ]
      },
      {
        name: "recommended_id",
        type: "string",
        description: "AI's recommended material based on room analysis"
      }
    ],
    render: ({ status, args }) => {
      if (status === 'inProgress') {
        return (
          <div className="grid grid-cols-2 gap-4">
            {[1,2,3,4].map(i => <SkeletonCard key={i} />)}
          </div>
        );
      }
      
      return (
        <div className="material-catalog">
          <h3>Material Options</h3>
          <p className="text-sm text-gray-600">
            AI analyzed your {args.floor_area}m² room and found {args.materials?.length} options
          </p>
          
          <div className="grid grid-cols-2 gap-4 mt-4">
            {args.materials?.map(material => (
              <Card 
                key={material.id}
                className={material.id === args.recommended_id ? 'border-blue-500' : ''}
              >
                <img src={material.image_url} alt={material.name} />
                
                {material.id === args.recommended_id && (
                  <Badge className="bg-blue-500">AI Recommended</Badge>
                )}
                
                <h4>{material.name}</h4>
                <p className="text-sm">{material.category}</p>
                
                <div className="flex justify-between items-center mt-2">
                  <span className="font-bold">${material.cost_per_sqft}/sq ft</span>
                  <DurabilityRating value={material.durability_rating} />
                </div>
                
                <Badge variant={material.in_stock ? 'success' : 'secondary'}>
                  {material.in_stock ? 'In Stock' : 'Out of Stock'}
                </Badge>
                
                <Button 
                  className="w-full mt-2"
                  onClick={() => handleSelectMaterial(material)}
                >
                  Select
                </Button>
              </Card>
            ))}
          </div>
        </div>
      );
    },
    handler: async ({ materials, recommended_id }) => {
      // Store in app state
      setMaterialOptions(materials);
      setRecommendedMaterial(recommended_id);
      
      return `Displayed ${materials.length} material options`;
    }
  });
}
```

**What This Does**:
- AI generates material catalog dynamically
- Uses existing React components (Card, Badge, Button)
- Real-time streaming (skeleton cards → actual products)
- Highlights AI's recommendation

**Test Prompt**: "Show me flooring options for a 15m² kitchen" → AI generates catalog

---

### 2.3 Purchase Approval (HITL)

**File**: `frontend/src/components/PurchaseApproval.tsx`

**Reference**: [useHumanInTheLoop Hook](https://docs.copilotkit.ai/reference/hooks/useHumanInTheLoop)

**Goal**: User approval for purchases over $100 (existing requirement)

```typescript
// frontend/src/components/PurchaseApproval.tsx
import { useHumanInTheLoop } from "@copilotkit/react-core";

export function PurchaseApproval() {
  useHumanInTheLoop({
    name: "approve_material_purchase",
    description: "Request user approval for material purchases over $100 CAD",
    parameters: [
      {
        name: "items",
        type: "object[]",
        description: "Items to purchase",
        attributes: [
          { name: "material_id", type: "string" },
          { name: "name", type: "string" },
          { name: "quantity", type: "number" },
          { name: "unit_cost", type: "number" },
          { name: "total_cost", type: "number" }
        ]
      },
      {
        name: "total_amount",
        type: "number",
        description: "Total purchase amount CAD"
      },
      {
        name: "vendor",
        type: "string",
        description: "Vendor name (Home Depot, Lowe's, etc.)"
      }
    ],
    renderAndWaitForResponse: ({ args, respond }) => (
      <Card className="border-2 border-yellow-500">
        <div className="flex items-center gap-2 mb-4">
          <AlertCircle className="text-yellow-500" />
          <h3 className="font-bold">Purchase Approval Required</h3>
        </div>
        
        <p className="mb-4">
          Total: <span className="font-bold text-2xl">${args.total_amount} CAD</span>
        </p>
        
        <p className="text-sm text-gray-600 mb-4">
          Vendor: {args.vendor}
        </p>
        
        <table className="w-full mb-4">
          <thead>
            <tr>
              <th>Item</th>
              <th>Qty</th>
              <th>Unit Price</th>
              <th>Total</th>
            </tr>
          </thead>
          <tbody>
            {args.items?.map((item, i) => (
              <tr key={i}>
                <td>{item.name}</td>
                <td>{item.quantity}</td>
                <td>${item.unit_cost}</td>
                <td>${item.total_cost}</td>
              </tr>
            ))}
          </tbody>
        </table>
        
        <div className="flex gap-4">
          <Button 
            variant="primary"
            className="flex-1"
            onClick={() => respond({ 
              approved: true, 
              timestamp: new Date().toISOString() 
            })}
          >
            ✓ Approve Purchase
          </Button>
          
          <Button 
            variant="outline"
            className="flex-1"
            onClick={() => respond({ 
              approved: false,
              reason: "User rejected"
            })}
          >
            ✗ Reject
          </Button>
        </div>
        
        <p className="text-xs text-gray-500 mt-4">
          This action requires your confirmation before proceeding.
        </p>
      </Card>
    ),
    handler: async ({ approved, timestamp, reason }) => {
      if (approved) {
        // Call existing purchase API
        await fetch('/api/v1/sourcing/purchase', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ 
            items: args.items, 
            approved_at: timestamp 
          })
        });
        
        return { 
          success: true, 
          message: "Purchase executed successfully" 
        };
      } else {
        return { 
          success: false, 
          message: `Purchase rejected: ${reason}` 
        };
      }
    }
  });
}
```

**What This Does**:
- AI workflow **pauses** when purchase >$100
- Component stays rendered until user clicks button
- `respond()` function unblocks workflow
- Integrates with existing `/api/v1/sourcing/purchase` endpoint

**Test**: "Buy 50 sq ft of oak hardwood at $8/sq ft" → Approval UI appears → Click approve → Purchase executes

---

### 2.4 Make App State Readable to AI

**File**: `frontend/src/pages/DesignStudioPage.tsx`

**Reference**: [useCopilotReadable Hook](https://docs.copilotkit.ai/reference/hooks/useCopilotReadable)

**Goal**: AI sees current user selections and preferences

```typescript
// frontend/src/pages/DesignStudioPage.tsx
import { useCopilotReadable } from "@copilotkit/react-core";

export function DesignStudioPage() {
  const [selectedStyle, setSelectedStyle] = useState('modern');
  const [budget, setBudget] = useState(15000);
  const [roomDimensions, setRoomDimensions] = useState(null);
  
  // Make state visible to AI
  useCopilotReadable({
    description: "User's current design preferences and constraints",
    value: {
      style: selectedStyle,
      budget_cad: budget,
      room: roomDimensions,
      timestamp: new Date().toISOString()
    }
  });
  
  // Existing components...
}
```

**What This Does**:
- AI automatically sees user's current selections
- No need to pass context manually in every prompt
- AI can make informed recommendations

**Test**: Change style to "rustic" → Ask "What materials fit my style?" → AI suggests rustic options

---

## 🔧 Phase 3: Backend CoAgents (Week 2)

### 3.1 CoAgent Architecture

**Reference**: [CoAgents Guide](https://docs.copilotkit.ai/coagents)

**Goal**: Convert existing ADK agents to LangGraph CoAgents (keep Gemini logic)

**File Structure**:
```
backend/
├── coagents/
│   ├── __init__.py
│   ├── intake_vision_coagent.py      # NEW (uses existing vision logic)
│   ├── design_studio_coagent.py      # NEW (uses existing image gen)
│   ├── sourcing_coagent.py           # NEW (uses existing pricing)
│   └── state.py                       # Shared LangGraph state
├── adk_agents/                        # KEEP (existing logic)
│   ├── intake_vision_agent.py        # Reused by CoAgent
│   └── design_studio_agent.py        # Reused by CoAgent
```

**Strategy**: CoAgents are **wrappers** around existing agents (don't rewrite Gemini logic)

---

### 3.2 Shared State Definition

**File**: `backend/coagents/state.py`

**Reference**: [LangGraph State Documentation](https://langchain-ai.github.io/langgraph/concepts/)

```python
# backend/coagents/state.py
from typing import TypedDict, Optional, List
from dataclasses import dataclass

class HomeViewState(TypedDict):
    """Shared state across all CoAgents"""
    
    # User context
    user_id: str
    session_id: str
    
    # Room analysis (from IntakeVisionCoAgent)
    image_data: Optional[bytes]
    room_type: Optional[str]
    dimensions: Optional[dict]  # {width_m, length_m, ceiling_height_m, floor_area_m2}
    hazards: Optional[List[dict]]
    
    # Design preferences (from frontend)
    selected_style: Optional[str]
    budget_cad: Optional[float]
    
    # Design output (from DesignStudioCoAgent)
    design_artifacts: Optional[List[dict]]
    bill_of_materials: Optional[List[dict]]
    
    # Sourcing (from SourcingCoAgent)
    vendor_quotes: Optional[List[dict]]
    selected_materials: Optional[List[dict]]
    
    # Workflow control
    current_step: str
    requires_approval: bool
```

**What This Does**:
- Single source of truth for workflow state
- Passed between CoAgents automatically
- Persists in Firestore (CopilotKit handles this)

---

### 3.3 IntakeVision CoAgent

**File**: `backend/coagents/intake_vision_coagent.py`

**Reference**: [CoAgent Python SDK](https://docs.copilotkit.ai/reference/python)

```python
# backend/coagents/intake_vision_coagent.py
from copilotkit import CoAgent
from .state import HomeViewState

# Import EXISTING agent logic (no rewrite needed)
from adk_agents.intake_vision_agent import IntakeVisionAgent

class IntakeVisionCoAgent(CoAgent):
    """
    Wrapper around existing IntakeVisionAgent.
    Adds LangGraph state management + CopilotKit UI integration.
    """
    
    def __init__(self, gemini_client):
        super().__init__(
            name="intake_vision",
            description="Analyze room images to extract dimensions and detect hazards"
        )
        # Reuse existing agent
        self.vision_agent = IntakeVisionAgent(gemini_client)
    
    async def run(self, state: HomeViewState) -> HomeViewState:
        """
        Main execution method called by LangGraph.
        """
        
        # Use EXISTING logic (no changes)
        analysis_result = await self.vision_agent.analyze_room(
            image_bytes=state['image_data'],
            room_type=state['room_type']
        )
        
        # Update state with results
        state['dimensions'] = analysis_result['dimensions']
        state['hazards'] = analysis_result['hazards']
        state['current_step'] = 'design'
        
        # Return UI for frontend (CopilotKit renders this automatically)
        return {
            **state,
            "ui": {
                "component": "RoomAnalysisResults",
                "props": {
                    "dimensions": state['dimensions'],
                    "hazards": state['hazards'],
                    "room_type": state['room_type']
                }
            }
        }
```

**What This Does**:
- Wraps existing `IntakeVisionAgent` (reuses all Gemini logic)
- Adds state management (LangGraph)
- Returns UI components for frontend
- No duplication of vision analysis code

---

### 3.4 DesignStudio CoAgent

**File**: `backend/coagents/design_studio_coagent.py`

```python
# backend/coagents/design_studio_coagent.py
from copilotkit import CoAgent
from .state import HomeViewState

# Import EXISTING agent logic
from adk_agents.design_studio_agent import DesignStudioAgent

class DesignStudioCoAgent(CoAgent):
    """
    Wrapper around existing DesignStudioAgent.
    Handles parallel visual + material generation.
    """
    
    def __init__(self, gemini_client, image_gen_service):
        super().__init__(
            name="design_studio",
            description="Generate design transformations and material specifications"
        )
        # Reuse existing agent
        self.studio_agent = DesignStudioAgent(gemini_client, image_gen_service)
    
    async def run(self, state: HomeViewState) -> HomeViewState:
        """
        Generate designs using existing parallel execution logic.
        """
        
        # Build project state from LangGraph state
        project_state = {
            'dimensions': state['dimensions'],
            'room_type': state['room_type'],
            'selected_style': state['selected_style'],
            'budget_cad': state['budget_cad']
        }
        
        # Use EXISTING logic (parallel Visualizer + Specifier)
        design_result = await self.studio_agent.run(
            project_state=project_state,
            reference_image=state['image_data']
        )
        
        # Update state
        state['design_artifacts'] = design_result['design_artifacts']
        state['bill_of_materials'] = design_result['bill_of_materials']
        
        # Check if purchase approval needed
        total_cost = sum(m['total_cost_cad'] for m in state['bill_of_materials'])
        state['requires_approval'] = total_cost > 100
        
        if state['requires_approval']:
            state['current_step'] = 'approval'
        else:
            state['current_step'] = 'sourcing'
        
        return {
            **state,
            "ui": {
                "component": "DesignResults",
                "props": {
                    "before_image": state['image_data'],
                    "after_images": state['design_artifacts'],
                    "materials": state['bill_of_materials'],
                    "total_cost": total_cost
                }
            }
        }
```

**What This Does**:
- Reuses existing parallel execution (Visualizer + Specifier)
- Checks if HITL approval needed
- Routes to next step automatically

---

### 3.5 LangGraph Workflow

**File**: `backend/coagents/workflow.py`

**Reference**: [LangGraph Documentation](https://langchain-ai.github.io/langgraph/)

```python
# backend/coagents/workflow.py
from langgraph.graph import StateGraph, END
from .state import HomeViewState
from .intake_vision_coagent import IntakeVisionCoAgent
from .design_studio_coagent import DesignStudioCoAgent
from .sourcing_coagent import SourcingCoAgent

def create_homeview_workflow(gemini_client, image_gen_service):
    """
    Build LangGraph state machine for renovation workflow.
    """
    
    # Initialize CoAgents
    intake_agent = IntakeVisionCoAgent(gemini_client)
    design_agent = DesignStudioCoAgent(gemini_client, image_gen_service)
    sourcing_agent = SourcingCoAgent()
    
    # Create state graph
    workflow = StateGraph(HomeViewState)
    
    # Add nodes
    workflow.add_node("intake", intake_agent.run)
    workflow.add_node("design", design_agent.run)
    workflow.add_node("approval", lambda state: state)  # HITL pauses here
    workflow.add_node("sourcing", sourcing_agent.run)
    
    # Define edges (workflow transitions)
    workflow.add_edge("intake", "design")
    
    # Conditional edge: approval if cost >$100
    workflow.add_conditional_edges(
        "design",
        lambda state: "approval" if state['requires_approval'] else "sourcing"
    )
    
    workflow.add_edge("approval", "sourcing")
    workflow.add_edge("sourcing", END)
    
    # Set entry point
    workflow.set_entry_point("intake")
    
    return workflow.compile()
```

**What This Does**:
- Defines workflow: Intake → Design → (Approval) → Sourcing
- Conditional routing based on state
- HITL approval automatically pauses workflow

---

### 3.6 Connect to CopilotRuntime

**File**: `backend/api/main.py` (update)

```python
# backend/api/main.py (updated)
from copilotkit import CopilotRuntime
from copilotkit.integrations.fastapi import add_fastapi_endpoint
from coagents.workflow import create_homeview_workflow

# Initialize workflow
gemini_client = ...  # Existing
image_gen_service = ...  # Existing

homeview_workflow = create_homeview_workflow(gemini_client, image_gen_service)

# Create runtime with workflow
runtime = CopilotRuntime(
    agents=[homeview_workflow],
    options={
        "model": "gemini-2.0-flash",
        "api_key": os.getenv("GEMINI_API_KEY")
    }
)

# Add endpoint
add_fastapi_endpoint(app, runtime, "/api/copilotkit")
```

**What This Does**:
- Connects LangGraph workflow to CopilotKit
- Single endpoint handles entire renovation flow
- Reuses all existing Gemini/image generation logic

---

## ✨ Phase 4: Production Polish (Week 3)

### 4.1 Custom Chat Suggestions

**File**: `frontend/src/components/ChatSuggestions.tsx`

**Reference**: [useCopilotChatSuggestions Hook](https://docs.copilotkit.ai/reference/hooks/useCopilotChatSuggestions)

```typescript
// frontend/src/components/ChatSuggestions.tsx
import { useCopilotChatSuggestions } from "@copilotkit/react-core";

export function ChatSuggestions() {
  useCopilotChatSuggestions({
    instructions: "Suggest relevant follow-up questions based on context",
    
    // Predefined suggestions
    suggestions: [
      "Analyze my room photo",
      "Show me flooring options under $5/sq ft",
      "What's the total cost for this renovation?",
      "Are there any safety hazards in this room?"
    ],
    
    // Dynamic suggestions based on state
    dynamicSuggestions: ({ state }) => {
      const suggestions = [];
      
      if (state.dimensions) {
        suggestions.push(`Calculate materials for ${state.dimensions.floor_area_m2}m²`);
      }
      
      if (state.budget_cad) {
        suggestions.push(`Find options under $${state.budget_cad}`);
      }
      
      return suggestions;
    }
  });
}
```

**What This Does**:
- Shows suggested prompts below chat input
- Adapts to user's current context
- Guides users to useful actions

---

### 4.2 Error Handling & Fallbacks

**File**: `frontend/src/components/ErrorBoundary.tsx`

```typescript
// frontend/src/components/ErrorBoundary.tsx
import { CopilotKitErrorBoundary } from "@copilotkit/react-core";

export function App() {
  return (
    <CopilotKitErrorBoundary
      fallback={(error) => (
        <Alert variant="error">
          <h3>AI Assistant Temporarily Unavailable</h3>
          <p>{error.message}</p>
          <Button onClick={() => window.location.reload()}>
            Retry
          </Button>
        </Alert>
      )}
    >
      <CopilotKit runtimeUrl="/api/copilotkit">
        {/* App components */}
      </CopilotKit>
    </CopilotKitErrorBoundary>
  );
}
```

**What This Does**:
- Catches CopilotKit errors gracefully
- Shows user-friendly error messages
- Prevents app crashes

---

### 4.3 Loading States & Skeletons

**File**: `frontend/src/components/LoadingStates.tsx`

```typescript
// frontend/src/components/LoadingStates.tsx

export function AnalysisLoadingCard() {
  return (
    <Card className="animate-pulse">
      <div className="h-6 bg-gray-200 rounded w-1/2 mb-4"></div>
      <div className="h-4 bg-gray-200 rounded w-3/4 mb-2"></div>
      <div className="h-4 bg-gray-200 rounded w-2/3"></div>
    </Card>
  );
}

export function SkeletonCard() {
  return (
    <Card className="animate-pulse">
      <div className="h-40 bg-gray-200 rounded mb-4"></div>
      <div className="h-6 bg-gray-200 rounded w-3/4 mb-2"></div>
      <div className="h-4 bg-gray-200 rounded w-1/2"></div>
    </Card>
  );
}
```

**Usage in Actions**:
```typescript
useCopilotAction({
  render: ({ status, args }) => {
    if (status === 'inProgress') return <AnalysisLoadingCard />;
    // ... actual content
  }
});
```

---

## 🔗 Integration with Existing System

### Reuse Existing Endpoints

**File**: `backend/coagents/sourcing_coagent.py`

```python
# backend/coagents/sourcing_coagent.py
import httpx  # For calling existing APIs

class SourcingCoAgent(CoAgent):
    async def run(self, state: HomeViewState):
        # Call EXISTING /api/v1/sourcing/vendors endpoint
        async with httpx.AsyncClient() as client:
            response = await client.post(
                'http://localhost:8000/api/v1/sourcing/vendors',
                json={
                    'materials': state['bill_of_materials'],
                    'location': 'Toronto, ON'
                }
            )
            vendor_quotes = response.json()
        
        state['vendor_quotes'] = vendor_quotes
        return state
```

**What This Does**:
- CoAgents call existing FastAPI endpoints
- No duplication of business logic
- Gradual migration (keep existing APIs working)

---

## 🔒 Security & Best Practices

### 4.1 Action Whitelisting

**Reference**: [CopilotKit Security Guide](https://docs.copilotkit.ai/guides/security)

```typescript
// frontend/src/config/copilot-config.ts
export const ALLOWED_ACTIONS = [
  'analyze_room_image',
  'show_material_catalog',
  'approve_material_purchase',
  'calculate_renovation_cost',
  'generate_design_transformation'
];

// In each useCopilotAction:
useCopilotAction({
  name: "analyze_room_image",
  // Validate action is in whitelist (CopilotKit does this automatically)
});
```

---

### 4.2 Input Validation

```python
# backend/coagents/intake_vision_coagent.py
async def run(self, state: HomeViewState):
    # Validate image size
    if len(state['image_data']) > 10_000_000:  # 10MB
        raise ValueError("Image too large (max 10MB)")
    
    # Validate room type
    if state['room_type'] not in ['kitchen', 'bathroom', 'living_room', 'bedroom']:
        raise ValueError(f"Invalid room type: {state['room_type']}")
    
    # Continue with existing logic...
```

---

## 🧪 Testing Strategy

### Unit Tests

**File**: `backend/tests/test_coagents.py`

```python
# backend/tests/test_coagents.py
import pytest
from coagents.intake_vision_coagent import IntakeVisionCoAgent

@pytest.mark.asyncio
async def test_intake_vision_coagent():
    agent = IntakeVisionCoAgent(mock_gemini_client)
    
    state = {
        'image_data': test_image_bytes,
        'room_type': 'kitchen'
    }
    
    result = await agent.run(state)
    
    assert 'dimensions' in result
    assert result['dimensions']['width_m'] > 0
    assert result['current_step'] == 'design'
```

**Reference**: Existing test patterns in `backend/tests/`

---

### Frontend Tests

**File**: `frontend/src/tests/copilot-actions.test.tsx`

```typescript
// frontend/src/tests/copilot-actions.test.tsx
import { render, waitFor } from '@testing-library/react';
import { CopilotKit } from '@copilotkit/react-core';

test('material selector renders correctly', async () => {
  const { getByText } = render(
    <CopilotKit runtimeUrl="mock://test">
      <MaterialSelector />
    </CopilotKit>
  );
  
  // Simulate AI calling action
  // ... (use CopilotKit test utilities)
  
  await waitFor(() => {
    expect(getByText('Material Options')).toBeInTheDocument();
  });
});
```

---

## 🚀 Deployment Guide

### Development

```bash
# Terminal 1: Backend
cd backend
python -m uvicorn api.main:app --reload --port 8000

# Terminal 2: Frontend
cd frontend
npm run dev
```

**Verify**: Chat works at `http://localhost:3000`

---

### Production (Google Cloud Run)

**File**: `backend/Dockerfile` (update)

```dockerfile
FROM python:3.11-slim

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt copilotkit

# Copy application
COPY . .

# Run FastAPI with CopilotKit endpoint
CMD ["uvicorn", "api.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

**Deploy**:
```bash
gcloud run deploy homeview-backend \
  --source ./backend \
  --region us-central1 \
  --allow-unauthenticated \
  --set-env-vars GEMINI_API_KEY=$GEMINI_API_KEY
```

**Frontend** (no changes needed):
```bash
# Build with backend URL
VITE_API_URL=https://homeview-backend-xxx.run.app npm run build

# Deploy
gcloud run deploy homeview-frontend --source ./frontend
```

---

## 📊 Success Metrics

### Week 1 Checklist
- [ ] CopilotKit installed (frontend + backend)
- [ ] Chat sidebar working
- [ ] First action (`analyze_room_image`) functional
- [ ] Material selector renders dynamically

### Week 2 Checklist
- [ ] All 3 CoAgents implemented (Intake, Design, Sourcing)
- [ ] LangGraph workflow end-to-end
- [ ] HITL approval working for purchases >$100
- [ ] Existing APIs integrated (no logic duplication)

### Week 3 Checklist
- [ ] Error handling + loading states
- [ ] Security validation (input sanitization, action whitelist)
- [ ] Unit tests passing
- [ ] Production deployment tested

---

## 📚 Reference Documentation

### Official CopilotKit Docs
- **Quickstart**: https://docs.copilotkit.ai/quickstart
- **CoAgents Guide**: https://docs.copilotkit.ai/coagents
- **Generative UI**: https://docs.copilotkit.ai/guides/generative-ui
- **useCopilotAction**: https://docs.copilotkit.ai/reference/hooks/useCopilotAction
- **useHumanInTheLoop**: https://docs.copilotkit.ai/reference/hooks/useHumanInTheLoop
- **CopilotRuntime**: https://docs.copilotkit.ai/reference/classes/CopilotRuntime

### HomeView AI Existing Docs
- **Architecture**: `ARCHITECTURE.md`
- **API Reference**: `docs/API_REFERENCE.md`
- **ADK Agents**: `docs/ADK_AGENTS.md`
- **Database Schema**: `docs/DATABASE_SCHEMA.md`

---

## 🎯 Next Steps

1. **Install CopilotKit** (5 minutes):
   ```bash
   cd frontend && npm install @copilotkit/react-core @copilotkit/react-ui
   cd ../backend && pip install copilotkit
   ```

2. **Add Provider** (10 minutes):
   - Update `frontend/src/main.tsx` with `<CopilotKit>` wrapper
   - Add `/api/copilotkit` endpoint in `backend/api/main.py`

3. **First Action** (1 hour):
   - Create `analyze_room_image` action in DesignStudioPage
   - Test with "Analyze this kitchen photo" prompt

4. **CoAgent Migration** (Week 2):
   - Start with IntakeVisionCoAgent (reuse existing logic)
   - Build LangGraph workflow
   - Test end-to-end flow

---

**Ready to start?** Run `npm install @copilotkit/react-core @copilotkit/react-ui` in `frontend/` directory! 🚀
