# A2UI Implementation Plan for HomeView AI

**Date**: December 15, 2025  
**Status**: Strategic Planning  
**Priority**: High Impact - Revolutionary UX Enhancement

---

## Executive Summary

**A2UI** (Agent-to-User Interface) is Google's open-source framework that enables AI agents to generate **safe, declarative, interactive UIs** instead of just text responses. This is a **game-changer** for HomeView AI's renovation planning platform.

### Why This Matters for HomeView AI

Our current system returns:
- ✅ Text-based analysis
- ✅ Static images
- ✅ JSON data for frontend parsing

**With A2UI, our agents can generate**:
- 🎯 **Interactive cost calculators** embedded in chat
- 🎯 **Dynamic material selection forms** (sliders, color pickers, dropdowns)
- 🎯 **Live progress dashboards** for renovation tracking
- 🎯 **Before/after comparison widgets** with interactive controls
- 🎯 **Approval interfaces** for HITL workflows (purchase confirmations)
- 🎯 **Multi-option design carousels** (swipe through variations)

**Key Benefit**: Instead of the frontend hardcoding UI logic, **agents decide what UI to show based on context**.

---

## 🎯 Core Concept: Declarative Agent UIs

### Current Flow (Rigid)
```
User: "Show me kitchen renovation options"
  ↓
Agent: Returns JSON with design URLs
  ↓
Frontend: Hardcoded React components display results
```

### A2UI Flow (Dynamic)
```
User: "Show me kitchen renovation options"
  ↓
Agent: Generates A2UI JSON describing:
  - Card with before/after slider
  - Material selection dropdown
  - Cost calculator with budget slider
  - "Get Quote" button
  ↓
Frontend: A2UI Renderer dynamically creates UI from JSON
```

**The agent adapts the UI to the conversation context!**

---

## 🏗️ Architecture Integration

### A2UI in HomeView AI Stack

```
┌─────────────────────────────────────────────────────┐
│         Frontend (React + A2UI Renderer)            │
│  ┌──────────────────────────────────────────────┐  │
│  │  A2UI Renderer (Lit/React Components)        │  │
│  │  - Maps A2UI JSON → React Components         │  │
│  │  - Handles events → sends to backend         │  │
│  └──────────────────────────────────────────────┘  │
└──────────────┬──────────────────────────────────────┘
               │ A2UI JSON Payloads
               ▼
┌──────────────────────────────────────────────────────┐
│          Backend (FastAPI + ADK Agents)              │
│  ┌──────────────────────────────────────────────┐  │
│  │  ProjectManagerAgent (Hub)                   │  │
│  │  - Generates A2UI responses                  │  │
│  │  - Uses Gemini to create dynamic UIs         │  │
│  └──┬───────────────────────────────────────────┘  │
│     │                                               │
│  ┌──▼────────────────────────────────────────────┐ │
│  │  IntakeVisionAgent                            │ │
│  │  Returns: A2UI form for room details          │ │
│  └───────────────────────────────────────────────┘ │
│                                                     │
│  ┌────────────────────────────────────────────────┐│
│  │  DesignStudioAgent                             ││
│  │  Returns: A2UI carousel of design options      ││
│  └────────────────────────────────────────────────┘│
│                                                     │
│  ┌────────────────────────────────────────────────┐│
│  │  SourcingAgent                                 ││
│  │  Returns: A2UI product comparison table        ││
│  └────────────────────────────────────────────────┘│
└─────────────────────────────────────────────────────┘
```

---

## 💡 Revolutionary Use Cases for HomeView AI

### 1. **Contextual Room Analysis Forms**

**Scenario**: User uploads kitchen photo

**Current**: Agent returns text analysis  
**With A2UI**: Agent generates interactive form:

```json
{
  "type": "form",
  "id": "room_details_form",
  "components": [
    {
      "type": "text_field",
      "id": "room_width",
      "label": "Confirm Room Width",
      "value": "4.2m",
      "hint": "Detected from photo using door reference"
    },
    {
      "type": "slider",
      "id": "budget_slider",
      "label": "Budget Range (CAD)",
      "min": 5000,
      "max": 50000,
      "value": 15000
    },
    {
      "type": "dropdown",
      "id": "style_preference",
      "label": "Preferred Style",
      "options": ["Modern", "Rustic", "Industrial", "Scandinavian"]
    },
    {
      "type": "button",
      "id": "generate_designs",
      "label": "Generate Design Options",
      "action": "submit"
    }
  ]
}
```

**Impact**: User refines analysis interactively instead of re-prompting.

---

### 2. **Dynamic Design Comparison Widgets**

**Scenario**: Agent generates 3 kitchen designs

**Current**: Display 3 static images  
**With A2UI**: Agent creates interactive comparison:

```json
{
  "type": "carousel",
  "id": "design_options",
  "components": [
    {
      "type": "card",
      "id": "design_1",
      "image": "data:image/png;base64,...",
      "title": "Modern White Kitchen",
      "metadata": {
        "cost": "$12,500",
        "timeline": "6 weeks",
        "diy_difficulty": "Moderate"
      },
      "actions": [
        {"label": "Get Details", "action": "expand"},
        {"label": "Select This", "action": "confirm"}
      ]
    },
    // ... more designs
  ]
}
```

**Impact**: In-chat design selection with cost/timeline comparison.

---

### 3. **Live Cost Estimation Calculator**

**Scenario**: User modifies material choices

**Current**: Re-run entire cost estimation  
**With A2UI**: Agent embeds live calculator:

```json
{
  "type": "calculator",
  "id": "cost_estimator",
  "components": [
    {
      "type": "material_selector",
      "id": "flooring",
      "label": "Flooring Material",
      "options": [
        {"name": "Ceramic Tile", "cost_per_sqft": 3.50},
        {"name": "Hardwood", "cost_per_sqft": 8.00},
        {"name": "Vinyl", "cost_per_sqft": 2.00}
      ]
    },
    {
      "type": "number_input",
      "id": "floor_area",
      "label": "Floor Area (sq ft)",
      "value": 150,
      "readonly": true
    },
    {
      "type": "text",
      "id": "total_cost",
      "label": "Total Flooring Cost",
      "value": "$525",
      "style": "bold"
    }
  ]
}
```

**Impact**: Real-time cost updates without re-running agent.

---

### 4. **HITL Approval Interfaces**

**Scenario**: SourcingAgent needs approval for $2,500 purchase

**Current**: Console log or email notification  
**With A2UI**: Agent generates approval card:

```json
{
  "type": "approval_card",
  "id": "purchase_approval",
  "components": [
    {
      "type": "header",
      "text": "Purchase Approval Required",
      "style": "warning"
    },
    {
      "type": "data_table",
      "id": "purchase_items",
      "headers": ["Item", "Quantity", "Cost"],
      "rows": [
        ["Ceramic Tile", "45 sq ft", "$157.50"],
        ["Grout", "2 bags", "$24.00"],
        // ...
      ]
    },
    {
      "type": "text",
      "id": "total",
      "label": "Total",
      "value": "$2,500.00",
      "style": "bold_large"
    },
    {
      "type": "button_group",
      "components": [
        {"label": "Approve", "action": "approve", "style": "primary"},
        {"label": "Reject", "action": "reject", "style": "secondary"},
        {"label": "Modify", "action": "edit", "style": "tertiary"}
      ]
    }
  ]
}
```

**Impact**: Embedded approval workflow in chat - no context switching.

---

### 5. **Multi-Room Project Dashboard**

**Scenario**: User planning kitchen + bathroom + living room

**Current**: Separate pages or text summaries  
**With A2UI**: Agent generates unified dashboard:

```json
{
  "type": "dashboard",
  "id": "multi_room_project",
  "components": [
    {
      "type": "progress_tracker",
      "id": "project_progress",
      "stages": [
        {"name": "Kitchen", "status": "completed", "progress": 100},
        {"name": "Bathroom", "status": "in_progress", "progress": 60},
        {"name": "Living Room", "status": "pending", "progress": 0}
      ]
    },
    {
      "type": "cost_summary",
      "id": "budget_tracker",
      "total_budget": 50000,
      "spent": 18500,
      "remaining": 31500,
      "breakdown": [
        {"room": "Kitchen", "cost": 12500},
        {"room": "Bathroom", "cost": 6000}
      ]
    },
    {
      "type": "timeline",
      "id": "project_timeline",
      "milestones": [
        {"date": "2025-12-20", "event": "Kitchen complete"},
        {"date": "2026-01-15", "event": "Bathroom complete"}
      ]
    }
  ]
}
```

**Impact**: Agent-generated, context-aware project management UI.

---

## 🚀 Implementation Roadmap

### Phase 1: Foundation (Week 1-2)

**Goal**: Integrate A2UI renderer into frontend

#### Tasks
1. **Setup A2UI Renderer**
   - Install A2UI npm packages:
     ```bash
     npm install @google/a2ui-renderer-lit
     ```
   - Create `frontend/src/components/A2UIRenderer.tsx`
   - Wrap existing chat interface with A2UI support

2. **Backend A2UI Response Generator**
   - Create `backend/services/a2ui_service.py`
   - Add helper functions to generate A2UI JSON:
     ```python
     def create_card(title, content, actions):
         return {
             "type": "card",
             "id": generate_id(),
             "title": title,
             "content": content,
             "actions": actions
         }
     ```

3. **Test with Simple Use Case**
   - Modify `IntakeVisionAgent` to return A2UI card instead of text
   - Render in frontend

**Deliverable**: First agent returns A2UI-rendered card

---

### Phase 2: Core Workflows (Week 3-4)

**Goal**: Migrate key workflows to A2UI

#### Tasks
1. **IntakeVisionAgent → Interactive Analysis Form**
   - Return A2UI form with detected dimensions
   - Add budget/timeline inputs
   - Submit button triggers design generation

2. **DesignStudioAgent → Design Carousel**
   - Return A2UI carousel of design variations
   - Add before/after slider component
   - Interactive material selectors

3. **ComplianceLoopAgent → Checklist Widget**
   - Return A2UI compliance checklist
   - Green/red indicators for pass/fail
   - Expandable sections with code citations

**Deliverable**: 3 agents generating dynamic UIs

---

### Phase 3: Advanced Features (Week 5-6)

**Goal**: Implement sophisticated A2UI components

#### Tasks
1. **Live Cost Calculator**
   - Create custom A2UI component for real-time cost updates
   - Material dropdown → instant price recalculation
   - No backend calls needed for updates

2. **HITL Approval Workflow**
   - SourcingAgent returns approval card
   - User clicks "Approve" → event sent to backend
   - Agent receives confirmation → proceeds with purchase

3. **Multi-Room Dashboard**
   - ProjectManagerAgent generates dashboard UI
   - Progress bars, cost breakdowns, timelines
   - Drill-down into individual rooms

**Deliverable**: Full A2UI-powered renovation planning flow

---

### Phase 4: Custom Components (Week 7-8)

**Goal**: Build HomeView-specific A2UI components

#### Tasks
1. **Material Swatch Selector**
   - Visual color picker with Benjamin Moore/Sherwin-Williams matches
   - Image-based material selection (tile patterns, wood grains)

2. **3D Floor Plan Viewer** (Future)
   - Embed 3D model viewer as A2UI component
   - Rotate, zoom, measure tools

3. **AR Preview Widget** (Future)
   - Trigger AR view on mobile
   - A2UI component with "View in Your Space" button

**Deliverable**: Custom component catalog

---

## 🔧 Technical Implementation Details

### Critical Insights from A2UI Repository Analysis

After deep-diving into the official A2UI repository, here are **key discoveries** that fundamentally change our implementation approach:

#### **1. A2UI Specification 0.9 (Latest)**
- **Standard Component Catalog**: 17 built-in components
- **JSON Schema Validation**: Full validation support with `jsonschema` library
- **Strict Component Structure**: Components reference by ID, no inline definitions

#### **2. ADK Integration Pattern (Restaurant Finder)**
- **Validation Loop**: Agent retries with error feedback on invalid A2UI JSON
- **Schema Enforcement**: `jsonschema.validate()` ensures compliance
- **Delimiter Pattern**: Uses `---a2ui_JSON---` to separate text from UI
- **Array Wrapper**: UI responses are **arrays** of messages, not single objects

#### **3. Available Components** (from `standard_catalog_definition.json`)
```
Layout: Row, Column, List, Card, Tabs, Modal, Divider
Content: Text, Image, Icon, Video, AudioPlayer
Input: Button, CheckBox, TextField, DateTimeInput, ChoicePicker, Slider
```

#### **4. Critical Security Pattern**
- **Untrusted Agent Data**: Always validate external agent responses
- **No Inline Components**: All components must be pre-defined with IDs
- **CSP Required**: Content Security Policies for embedded content
- **Action Sanitization**: Validate all button actions before execution

---

### Frontend Integration

#### 1. Install A2UI Renderer

```bash
cd frontend
npm install @google/a2ui-renderer-lit
npm install lit
```

#### 2. Create React Wrapper Component

**File**: `frontend/src/components/A2UIRenderer.tsx`

```typescript
import React, { useEffect, useRef } from 'react';
import { A2UIRenderer } from '@google/a2ui-renderer-lit';

interface A2UIRendererProps {
  payload: any; // A2UI JSON payload
  onEvent?: (event: any) => void;
}

export const A2UIRenderer: React.FC<A2UIRendererProps> = ({ 
  payload, 
  onEvent 
}) => {
  const containerRef = useRef<HTMLDivElement>(null);
  const rendererRef = useRef<A2UIRenderer | null>(null);

  useEffect(() => {
    if (containerRef.current && !rendererRef.current) {
      // Initialize A2UI renderer
      rendererRef.current = new A2UIRenderer();
      containerRef.current.appendChild(rendererRef.current);
      
      // Listen for events
      rendererRef.current.addEventListener('a2ui-event', (e: any) => {
        if (onEvent) {
          onEvent(e.detail);
        }
      });
    }
  }, []);

  useEffect(() => {
    if (rendererRef.current && payload) {
      // Render A2UI payload
      rendererRef.current.render(payload);
    }
  }, [payload]);

  return <div ref={containerRef} className="a2ui-container" />;
};
```

#### 3. Integrate into Chat Interface

**File**: `frontend/src/pages/ChatPage.tsx`

```typescript
import { A2UIRenderer } from '../components/A2UIRenderer';

function ChatPage() {
  const [messages, setMessages] = useState<Message[]>([]);
  
  const handleA2UIEvent = async (event: any) => {
    // User clicked button in A2UI component
    if (event.action === 'approve') {
      await api.confirmPurchase(event.data);
    } else if (event.action === 'generate_designs') {
      await api.generateDesigns(event.formData);
    }
  };

  return (
    <div className="chat-container">
      {messages.map((msg) => (
        <div key={msg.id} className="message">
          {msg.type === 'a2ui' ? (
            <A2UIRenderer 
              payload={msg.a2ui_payload} 
              onEvent={handleA2UIEvent}
            />
          ) : (
            <p>{msg.text}</p>
          )}
        </div>
      ))}
    </div>
  );
}
```

---

### Backend Integration

#### 1. Create A2UI Service

**File**: `backend/services/a2ui_service.py`

```python
from typing import Dict, List, Any
import uuid

class A2UIService:
    """Generate A2UI JSON payloads for agent responses"""
    
    @staticmethod
    def create_card(
        title: str,
        content: str,
        image_url: str = None,
        actions: List[Dict] = None
    ) -> Dict[str, Any]:
        """Create A2UI card component"""
        return {
            "type": "card",
            "id": str(uuid.uuid4()),
            "title": title,
            "content": content,
            "image": image_url,
            "actions": actions or []
        }
    
    @staticmethod
    def create_form(
        fields: List[Dict],
        submit_action: str = "submit"
    ) -> Dict[str, Any]:
        """Create A2UI form component"""
        return {
            "type": "form",
            "id": str(uuid.uuid4()),
            "components": fields,
            "submit_action": submit_action
        }
    
    @staticmethod
    def create_carousel(
        items: List[Dict]
    ) -> Dict[str, Any]:
        """Create A2UI carousel component"""
        return {
            "type": "carousel",
            "id": str(uuid.uuid4()),
            "components": items
        }
    
    @staticmethod
    def create_approval_card(
        title: str,
        items: List[Dict],
        total_cost: float
    ) -> Dict[str, Any]:
        """Create HITL approval card"""
        return {
            "type": "approval_card",
            "id": str(uuid.uuid4()),
            "components": [
                {
                    "type": "header",
                    "text": title,
                    "style": "warning"
                },
                {
                    "type": "data_table",
                    "id": "purchase_items",
                    "headers": ["Item", "Quantity", "Cost"],
                    "rows": items
                },
                {
                    "type": "text",
                    "label": "Total",
                    "value": f"${total_cost:,.2f}",
                    "style": "bold_large"
                },
                {
                    "type": "button_group",
                    "components": [
                        {"label": "Approve", "action": "approve", "style": "primary"},
                        {"label": "Reject", "action": "reject", "style": "secondary"}
                    ]
                }
            ]
        }
```

#### 2. Modify Agents to Return A2UI

**File**: `backend/adk_agents/intake_vision_agent.py`

```python
import json
import jsonschema
from typing import Dict, Any, Tuple
from config.prompts_config import PROMPTS

# Load A2UI JSON Schema for validation (from official spec 0.9)
with open('backend/config/a2ui_schema_0.9.json') as f:
    A2UI_SCHEMA = json.load(f)
    # CRITICAL: Wrap in array validator (A2UI responses are arrays)
    A2UI_SCHEMA_ARRAY = {"type": "array", "items": A2UI_SCHEMA}

class IntakeVisionAgent:
    """ADK agent with A2UI output validation (pattern from restaurant_finder)"""
    
    def __init__(self, gemini_client):
        self.client = gemini_client
        self.use_a2ui = True
        self.max_retries = 1  # Total 2 attempts (original + 1 retry)
    
    async def analyze_room(self, image_bytes, user_prompt):
        """Analyze room and return validated A2UI JSON"""
        
        # Extract analysis data (existing logic)
        dimensions = await self._extract_dimensions(image_bytes)
        hazards = await self._detect_hazards(image_bytes)
        
        # Build A2UI prompt with examples
        a2ui_prompt = self._build_a2ui_prompt(dimensions, hazards)
        
        # VALIDATION RETRY LOOP (from restaurant_finder/agent.py)
        attempt = 0
        current_prompt = a2ui_prompt
        
        while attempt <= self.max_retries:
            attempt += 1
            
            # Call Gemini
            response = await self.client.generate_content(
                [current_prompt, image_bytes],
                generation_config={"temperature": 0.3}
            )
            
            final_response = response.text
            
            # Validate A2UI JSON
            is_valid, error_msg = self._validate_a2ui(final_response)
            
            if is_valid:
                # Extract JSON from delimiter pattern
                text_part, json_string = final_response.split('---a2ui_JSON---', 1)
                json_cleaned = json_string.strip().lstrip('```json').rstrip('```').strip()
                
                return {
                    "type": "a2ui",
                    "payload": json.loads(json_cleaned),
                    "text": text_part.strip(),
                    "metadata": {
                        "dimensions": dimensions,
                        "hazards": hazards
                    }
                }
            
            # Retry with error feedback to LLM
            if attempt <= self.max_retries:
                current_prompt = f"""Your previous response was invalid: {error_msg}

You MUST generate valid A2UI JSON following the schema.

REQUIREMENTS:
1. Plain text explanation
2. Delimiter: ---a2ui_JSON---
3. JSON array (not single object) with:
   - beginRendering
   - surfaceUpdate with components array
   - dataModelUpdate with data

Original request: {user_prompt}
"""
                continue
        
        # Fallback to text-only response after retries exhausted
        return {
            "type": "text",
            "content": f"Analysis complete. Room: {dimensions['width_m']}m × {dimensions['length_m']}m"
        }
    
    def _validate_a2ui(self, response: str) -> Tuple[bool, str]:
        """Validate A2UI JSON response (pattern from restaurant_finder)"""
        try:
            # Check delimiter
            if '---a2ui_JSON---' not in response:
                return False, "Missing delimiter '---a2ui_JSON---'"
            
            text_part, json_string = response.split('---a2ui_JSON---', 1)
            
            if not json_string.strip():
                return False, "JSON part is empty"
            
            # Clean JSON (remove markdown code fences)
            json_cleaned = json_string.strip().lstrip('```json').rstrip('```').strip()
            
            # Parse JSON
            parsed_json = json.loads(json_cleaned)
            
            # CRITICAL: Validate against schema (jsonschema library)
            jsonschema.validate(instance=parsed_json, schema=A2UI_SCHEMA_ARRAY)
            
            return True, ""
            
        except (ValueError, json.JSONDecodeError) as e:
            return False, f"JSON parsing failed: {e}"
        except jsonschema.exceptions.ValidationError as e:
            return False, f"Schema validation failed: {e.message}"
    
    def _build_a2ui_prompt(self, dimensions: Dict, hazards: list) -> str:
        """Build prompt with A2UI examples from repository"""
        
        return f"""You are a HomeView AI renovation assistant.

ANALYSIS RESULTS:
- Room dimensions: {dimensions['width_m']}m × {dimensions['length_m']}m
- Hazards detected: {len(hazards)} items

GENERATE A2UI RESPONSE:
You MUST return a valid A2UI JSON array following this exact structure:

BREAKDOWN:
1. Plain text explanation
2. Delimiter: ---a2ui_JSON---
3. JSON array with three messages:

EXAMPLE A2UI STRUCTURE (from official spec 0.9):
[
  {{
    "beginRendering": {{
      "surfaceId": "default",
      "root": "root-column",
      "styles": {{"primaryColor": "#1976D2", "font": "Roboto"}}
    }}
  }},
  {{
    "surfaceUpdate": {{
      "surfaceId": "default",
      "components": [
        {{"id": "root-column", "component": {{"Column": {{"children": {{"explicitList": ["title", "form"]}}}}}}}},
        {{"id": "title", "component": {{"Text": {{"usageHint": "h1", "text": {{"path": "title"}}}}}}}},
        {{"id": "form", "component": {{"Column": {{"children": {{"explicitList": ["width-field", "budget-slider", "submit-btn"]}}}}}}}},
        {{"id": "width-field", "component": {{"TextField": {{"label": {{"literalString": "Room Width (m)"}}, "text": {{"path": "width"}}}}}}}},
        {{"id": "budget-slider", "component": {{"Slider": {{"label": {{"literalString": "Budget (CAD)"}}, "min": 5000, "max": 50000, "value": {{"path": "budget"}}}}}}}},
        {{"id": "submit-btn", "component": {{"Button": {{"child": "submit-text", "primary": true, "action": {{"name": "generate_designs"}}}}}}}},
        {{"id": "submit-text", "component": {{"Text": {{"text": {{"literalString": "Generate Designs"}}}}}}}}
      ]
    }}
  }},
  {{
    "dataModelUpdate": {{
      "surfaceId": "default",
      "path": "/",
      "contents": [
        {{"key": "title", "valueString": "Room Analysis Results"}},
        {{"key": "width", "valueString": "{dimensions['width_m']}"}},
        {{"key": "budget", "valueNumber": 15000}}
      ]
    }}
  }}
]

RULES:
- Response MUST be an array
- Components defined by ID only (no inline)
- Data binding uses {{"path": "/key"}} syntax
- All components must have unique "id" field

Now generate the A2UI response for this room analysis.
"""
```

#### 3. Update API Router

**File**: `backend/api/design_router.py`

```python
from services.a2ui_service import A2UIService

@router.post("/api/v1/design/analyze")
async def analyze_room_with_a2ui(
    image: UploadFile,
    user_prompt: str = ""
):
    """Return A2UI-powered analysis instead of plain JSON"""
    
    image_bytes = await image.read()
    
    # Agent returns A2UI payload
    result = await intake_vision_agent.analyze_room(
        image_bytes, 
        user_prompt
    )
    
    return {
        "type": "a2ui",
        "payload": result["payload"],
        "metadata": result["metadata"]
    }
```

---

## 🎨 Custom Component Catalog

### Official A2UI Components (Spec 0.9)

From `specification/0.9/json/standard_catalog_definition.json`:

**Layout Components**:
- `Column` - Vertical layout container with flex direction
- `Row` - Horizontal layout container
- `List` - Scrollable list with template-based rendering
- `Card` - Elevated container with shadow/border
- `Tabs` - Tabbed navigation with multiple surfaces
- `Modal` - Popup overlay dialog
- `Divider` - Visual separator (horizontal/vertical)

**Content Components**:
- `Text` - Text display with usageHints: `h1`, `h2`, `h3`, `h4`, `h5`, `caption`, `body`
- `Image` - Image display with fit options: `contain`, `cover`, `fill`
- `Icon` - 50+ Material Design icons:
  - Common: `accountCircle`, `add`, `arrowBack`, `arrowForward`, `check`, `close`
  - Actions: `delete`, `edit`, `favorite`, `home`, `menu`, `search`, `settings`, `share`
  - Content: `attach`, `call`, `email`, `link`, `mic`, `send`
  - Navigation: `expand`, `firstPage`, `lastPage`, `navigate`, `refresh`
  - Alerts: `error`, `info`, `warning`
  - Media: `play`, `pause`, `stop`, `volume`
- `Video` - Video player with controls
- `AudioPlayer` - Audio playback interface

**Input Components**:
- `Button` - Action button with `primary` flag and action callbacks
- `CheckBox` - Boolean checkbox with `checked` state
- `TextField` - Text input with kinds:
  - `shortText` - Single-line input
  - `longText` - Multi-line textarea
  - `number` - Numeric input
  - `obscured` - Password field
- `DateTimeInput` - Date/time picker
- `ChoicePicker` - Selection component with views:
  - `dropdown` - Dropdown menu
  - `radio` - Radio button group
  - `multiSelect` - Multiple selection checkboxes
- `Slider` - Numeric range selector with min/max/value

**Universal Component Properties**:
- `id` (required) - Unique identifier string
- `weight` (optional) - Flex-grow weight for layout (default: 1)
- Children referenced by **ID only** - no inline component definitions allowed

**Data Binding Syntax**:
- `{"path": "/model/path"}` - Bind to data model
- `{"literalString": "value"}` - Static string value
- `{"value": {"path": "/key"}}` - Nested path reference

**Action Context Pattern**:
```json
{
  "action": {
    "name": "action_name",
    "context": {
      "param1": {"value": {"path": "/item/id"}},
      "param2": {"value": {"literalString": "static_value"}}
    }
  }
}
```

---

### 1. Material Swatch Selector (Custom Component)

**A2UI Definition** (following official spec 0.9):

The key insight from the repository: **A2UI responses are ARRAYS**, not single objects. Each response contains multiple messages: `beginRendering`, `surfaceUpdate`, and `dataModelUpdate`.

```json
[
  {
    "beginRendering": {
      "surfaceId": "default",
      "root": "root-column",
      "styles": {
        "primaryColor": "#1976D2",
        "font": "Roboto"
      }
    }
  },
  {
    "surfaceUpdate": {
      "surfaceId": "default",
      "components": [
        {
          "id": "root-column",
          "component": {
            "Column": {
              "children": {
                "explicitList": ["title-text", "material-list"]
              }
            }
          }
        },
        {
          "id": "title-text",
          "component": {
            "Text": {
              "usageHint": "h2",
              "text": {"literalString": "Select Flooring Material"}
            }
          }
        },
        {
          "id": "material-list",
          "component": {
            "List": {
              "direction": "vertical",
              "children": {
                "template": {
                  "componentId": "material-card",
                  "dataBinding": "/materials"
                }
              }
            }
          }
        },
        {
          "id": "material-card",
          "component": {
            "Card": {"child": "card-content"}
          }
        },
        {
          "id": "card-content",
          "component": {
            "Row": {
              "children": {
                "explicitList": ["material-image", "material-details"]
              }
            }
          }
        },
        {
          "id": "material-image",
          "weight": 1,
          "component": {
            "Image": {
              "url": {"path": "imageUrl"},
              "usageHint": "mediumFeature"
            }
          }
        },
        {
          "id": "material-details",
          "weight": 2,
          "component": {
            "Column": {
              "children": {
                "explicitList": ["name-text", "cost-text", "select-button"]
              }
            }
          }
        },
        {
          "id": "name-text",
          "component": {
            "Text": {
              "usageHint": "h3",
              "text": {"path": "name"}
            }
          }
        },
        {
          "id": "cost-text",
          "component": {
            "Text": {
              "text": {"path": "costPerSqft"}
            }
          }
        },
        {
          "id": "select-button",
          "component": {
            "Button": {
              "child": "select-text",
              "primary": true,
              "action": {
                "name": "select_material",
                "context": {
                  "materialId": {"value": {"path": "id"}},
                  "materialName": {"value": {"path": "name"}}
                }
              }
            }
          }
        },
        {
          "id": "select-text",
          "component": {
            "Text": {
              "text": {"literalString": "Select"}
            }
          }
        }
      ]
    }
  },
  {
    "dataModelUpdate": {
      "surfaceId": "default",
      "path": "/",
      "contents": [
        {
          "key": "materials",
          "valueMap": [
            {
              "key": "material1",
              "valueMap": [
                {"key": "id", "valueString": "oak_hardwood"},
                {"key": "name", "valueString": "Oak Hardwood"},
                {"key": "imageUrl", "valueString": "https://example.com/oak.jpg"},
                {"key": "costPerSqft", "valueString": "$8.00/sq ft"}
              ]
            },
            {
              "key": "material2",
              "valueMap": [
                {"key": "id", "valueString": "ceramic_tile"},
                {"key": "name", "valueString": "Ceramic Tile"},
                {"key": "imageUrl", "valueString": "https://example.com/tile.jpg"},
                {"key": "costPerSqft", "valueString": "$3.50/sq ft"}
              ]
            }
          ]
        }
      ]
    }
  }
]
```

**Critical Patterns from Repository**:
- ✅ Responses are **arrays of messages**, not single objects
- ✅ Components referenced by **ID only** - no inline definitions
- ✅ Data binding uses **`{"path": "/model/path"}`** notation
- ✅ Lists use **templates** with `dataBinding` for repeated items
- ✅ Buttons include **action context** for passing data to handlers

**React Implementation**:
```typescript
// frontend/src/components/a2ui/MaterialSwatchSelector.tsx
export function MaterialSwatchSelector({ options, onSelect }) {
  return (
    <div className="grid grid-cols-3 gap-4">
      {options.map((material) => (
        <div 
          key={material.name}
          className="cursor-pointer border-2 hover:border-blue-500"
          onClick={() => onSelect(material)}
        >
          <img src={material.image} alt={material.name} />
          <p>{material.name}</p>
          <p>${material.cost_per_sqft}/sq ft</p>
        </div>
      ))}
    </div>
  );
}
```

### 2. Before/After Slider

**A2UI Definition**:
```json
{
  "type": "before_after_slider",
  "id": "kitchen_comparison",
  "before_image": "data:image/png;base64,...",
  "after_image": "data:image/png;base64,...",
  "labels": {
    "before": "Original",
    "after": "Modern Style"
  }
}
```

---

## 📊 Benefits Analysis

### Developer Experience

| Before A2UI | After A2UI |
|-------------|------------|
| Hardcode 10+ React components for each workflow | Agents generate UI dynamically |
| Frontend/backend tight coupling | Declarative JSON interface |
| UI changes require frontend deploy | Agents can evolve UI without code changes |
| Manual state management for forms | A2UI handles data binding |

### User Experience

| Before A2UI | After A2UI |
|-------------|------------|
| Text-heavy responses | Rich, interactive UIs |
| Re-prompt to refine | In-chat refinement widgets |
| Context switching for approvals | Embedded approval cards |
| Static design previews | Interactive comparison carousels |

### Agent Capabilities

| Before A2UI | After A2UI |
|-------------|------------|
| Text-only responses | UI-aware responses |
| One-size-fits-all output | Context-adaptive UIs |
| Limited interactivity | Full interactive components |
| No embedded workflows | HITL workflows in chat |

---

## 🔒 Security Considerations

### A2UI's Built-in Security

✅ **Declarative, not executable**: A2UI is JSON, not code - no `eval()` risks  
✅ **Component catalog**: Only pre-approved components can render  
✅ **Event sandboxing**: User actions go through controlled handlers  
✅ **No arbitrary HTML**: Agents can't inject `<script>` tags

---

### Security Best Practices (from Official Repository)

**⚠️ CRITICAL DISCLAIMER** from A2UI repository:

> "When building production applications, it is critical to treat any agent  
> operating outside of your direct control as a potentially untrusted entity."

**Threat Model**:

1. **Prompt Injection**: Malicious data in fields could manipulate LLM
2. **UI Spoofing**: Crafted interfaces to deceive users (phishing)
3. **XSS Attacks**: Malicious scripts via property values
4. **DoS Attacks**: Excessive layout complexity
5. **Iframe Exploits**: Malicious embedded content

**Mitigation Strategies**:

```python
import bleach

# 1. Input Sanitization
def sanitize_a2ui_text(text: str) -> str:
    return bleach.clean(text, tags=[], strip=True)

# 2. Component Complexity Limits
def validate_a2ui_complexity(payload: list) -> bool:
    max_components = 100
    component_count = sum(
        len(msg.get('surfaceUpdate', {}).get('components', [])) 
        for msg in payload if 'surfaceUpdate' in msg
    )
    if component_count > max_components:
        raise ValueError(f"Too many components: {component_count}")
    return True

# 3. Action Whitelist
ALLOWED_ACTIONS = [
    'generate_designs', 'select_material', 
    'approve_purchase', 'submit_booking'
]

def validate_action(action_name: str):
    if action_name not in ALLOWED_ACTIONS:
        raise ValueError(f"Unauthorized action: {action_name}")
```

**Content Security Policy**:

```html
<meta http-equiv="Content-Security-Policy" 
      content="default-src 'self'; 
               script-src 'self' 'unsafe-inline'; 
               img-src 'self' https: data:; 
               frame-src 'none';">
```

---

### HomeView AI Security Enhancements

1. **Component Whitelist**
   ```typescript
   const ALLOWED_COMPONENTS = [
     'card', 'form', 'button', 'text_field', 'slider',
     'carousel', 'data_table', 'approval_card'
   ];
   
   // Reject unknown components
   function validateA2UIPayload(payload) {
     if (!ALLOWED_COMPONENTS.includes(payload.type)) {
       throw new Error('Unauthorized component type');
     }
   }
   ```

2. **Action Validation**
   ```python
   ALLOWED_ACTIONS = ['submit', 'approve', 'reject', 'expand', 'select']
   
   def validate_action(action: str):
       if action not in ALLOWED_ACTIONS:
           raise ValueError(f"Unauthorized action: {action}")
   ```

3. **Rate Limiting**
   - Limit A2UI event frequency (max 10 events/second)
   - Prevent spam from button clicks

---

## 🧪 Testing Strategy

### Unit Tests

**Test A2UI Validation** (pattern from restaurant_finder):

```python
# backend/tests/test_a2ui_validation.py
import json
import jsonschema
import pytest

# Load A2UI schema
with open('backend/config/a2ui_schema_0.9.json') as f:
    A2UI_SCHEMA = json.load(f)
    A2UI_SCHEMA_ARRAY = {"type": "array", "items": A2UI_SCHEMA}

def test_valid_a2ui_response():
    """Test valid A2UI JSON passes validation"""
    valid_response = [
        {
            "beginRendering": {
                "surfaceId": "default",
                "root": "root-column",
                "styles": {"primaryColor": "#FF0000", "font": "Roboto"}
            }
        },
        {
            "surfaceUpdate": {
                "surfaceId": "default",
                "components": [
                    {
                        "id": "root-column",
                        "component": {
                            "Column": {
                                "children": {"explicitList": ["title"]}
                            }
                        }
                    },
                    {
                        "id": "title",
                        "component": {
                            "Text": {
                                "text": {"literalString": "Test"}
                            }
                        }
                    }
                ]
            }
        },
        {
            "dataModelUpdate": {
                "surfaceId": "default",
                "path": "/",
                "contents": []
            }
        }
    ]
    
    # Should not raise
    jsonschema.validate(instance=valid_response, schema=A2UI_SCHEMA_ARRAY)

def test_invalid_a2ui_missing_component_id():
    """Test validation fails for missing component ID"""
    invalid_response = [
        {
            "surfaceUpdate": {
                "surfaceId": "default",
                "components": [
                    {
                        # Missing "id" field - should fail
                        "component": {"Text": {"text": {"literalString": "Test"}}}
                    }
                ]
            }
        }
    ]
    
    with pytest.raises(jsonschema.exceptions.ValidationError):
        jsonschema.validate(instance=invalid_response, schema=A2UI_SCHEMA_ARRAY)

def test_invalid_a2ui_single_object_not_array():
    """Test validation fails when response is not an array"""
    invalid_response = {
        "beginRendering": {"surfaceId": "default", "root": "test"}
    }
    
    with pytest.raises(jsonschema.exceptions.ValidationError):
        jsonschema.validate(instance=invalid_response, schema=A2UI_SCHEMA_ARRAY)

def test_agent_validation_retry_loop():
    """Test agent retries on invalid A2UI (restaurant_finder pattern)"""
    from unittest.mock import AsyncMock, MagicMock
    
    agent = IntakeVisionAgent(mock_gemini_client)
    
    # Mock Gemini to return invalid JSON first, then valid
    mock_gemini_client.generate_content = AsyncMock(side_effect=[
        # Attempt 1: Invalid (missing delimiter)
        MagicMock(text="This is just text with no JSON"),
        # Attempt 2: Valid
        MagicMock(text="Analysis complete---a2ui_JSON---[{...valid JSON array...}]")
    ])
    
    result = await agent.analyze_room(test_image, "Analyze kitchen")
    
    # Should succeed after retry
    assert result["type"] == "a2ui"
    assert mock_gemini_client.generate_content.call_count == 2

def test_delimiter_parsing():
    """Test delimiter pattern extraction"""
    response_text = """Here is the analysis of your kitchen.

---a2ui_JSON---
[
  {"beginRendering": {"surfaceId": "default", "root": "test"}}
]
"""
    
    text_part, json_string = response_text.split('---a2ui_JSON---', 1)
    
    assert "analysis of your kitchen" in text_part
    assert '{"beginRendering"' in json_string
    
    # Clean and parse JSON
    json_cleaned = json_string.strip()
    parsed = json.loads(json_cleaned)
    
    assert isinstance(parsed, list)
    assert len(parsed) == 1
```

### Integration Tests

**Test Agent → Frontend Flow**:
```typescript
// frontend/src/tests/a2ui.test.tsx
it('renders agent-generated A2UI card', async () => {
  const payload = {
    type: 'card',
    title: 'Test Card',
    content: 'Test content'
  };
  
  render(<A2UIRenderer payload={payload} />);
  
  expect(screen.getByText('Test Card')).toBeInTheDocument();
});
```

### E2E Tests

**Test Full Workflow**:
1. User uploads kitchen photo
2. IntakeVisionAgent returns A2UI form
3. User modifies budget slider
4. Submit triggers DesignStudioAgent
5. Agent returns A2UI carousel
6. User selects design
7. SourcingAgent returns A2UI approval card

---

## 📈 Metrics & Success Criteria

### KPIs to Track

1. **User Engagement**
   - % of users interacting with A2UI components (target: >80%)
   - Average actions per session (baseline: 5 → target: 15)

2. **Workflow Efficiency**
   - Time to complete renovation plan (baseline: 20 min → target: 10 min)
   - Re-prompt rate (baseline: 40% → target: 10%)

3. **Developer Velocity**
   - New workflow implementation time (baseline: 2 days → target: 4 hours)
   - UI iteration speed (baseline: 1 week → target: same day)

4. **Agent Sophistication**
   - % of responses with interactive components (target: >60%)
   - Context-aware UI generation accuracy (target: >90%)

---

## 🚧 Challenges & Mitigations

### Challenge 1: Learning Curve

**Issue**: Team unfamiliar with A2UI concepts

**Mitigation**:
- Run A2UI restaurant finder demo locally
- Create internal A2UI component cookbook
- Start with simple use cases (cards, forms)

### Challenge 2: Gemini A2UI Generation

**Issue**: Gemini may not generate valid A2UI JSON

**Mitigation**:
- Use structured output mode with JSON schema
- Create prompt templates for common A2UI patterns
- Fallback to hardcoded A2UI for critical workflows

### Challenge 3: Frontend Complexity

**Issue**: Managing A2UI state + React state

**Mitigation**:
- Use A2UI's built-in state management
- Create React hooks for A2UI event handling
- Isolate A2UI components from main app state

### Challenge 4: Backward Compatibility

**Issue**: Existing frontend code expects JSON, not A2UI

**Mitigation**:
- Dual mode: Support both JSON and A2UI responses
- Gradual migration (one agent at a time)
- Feature flag for A2UI: `USE_A2UI=true`

---

## 🎓 Resources & References

### Official A2UI Resources

- **GitHub Repo**: https://github.com/google/a2ui
- **Documentation**: https://a2ui.org/ (when available)
- **Samples**: `samples/` folder in repo
  - `samples/agent/adk/restaurant_finder` - ADK integration example
  - `samples/client/lit/shell` - Lit renderer implementation

### Learning Path

1. **Week 1**: Run restaurant finder demo locally
2. **Week 2**: Study `samples/agent/adk/` for ADK integration patterns
3. **Week 3**: Experiment with custom components
4. **Week 4**: Build first HomeView AI A2UI workflow

### Community

- GitHub Issues: Report bugs, request features
- GitHub Discussions: Ask questions, share implementations
- CopilotKit Widget Builder: https://go.copilotkit.ai/A2UI-widget-builder

---

## 🎯 Quick Win: First Implementation

### Goal: IntakeVisionAgent Returns A2UI Card

**Estimated Time**: 4-6 hours

**Steps**:
1. Install `@google/a2ui-renderer-lit` in frontend
2. Create `A2UIRenderer.tsx` wrapper component
3. Add `A2UIService.create_card()` in backend
4. Modify `IntakeVisionAgent` to return A2UI card instead of text
5. Update `/api/v1/design/analyze` to return A2UI payload
6. Test in frontend chat interface

**Success Criteria**:
- User uploads kitchen photo
- Agent returns interactive card with:
  - Detected dimensions
  - Hazard warnings (if any)
  - "Generate Designs" button
- Clicking button triggers design generation

**Complexity**: Low  
**Impact**: High (proves A2UI works in our stack)

---

## 🔮 Future Vision: Fully Agentic UIs

### Year 1: Interactive Workflows
- All agents return A2UI components
- No hardcoded UI for agent responses
- Users interact with agents via rich UIs

### Year 2: Multi-Agent Dashboards
- ProjectManagerAgent orchestrates multiple agents
- Each agent contributes A2UI widgets to unified dashboard
- Real-time collaborative UI updates

### Year 3: Autonomous UI Evolution
- Agents A/B test different UI patterns
- ML-driven component selection based on user engagement
- Agents learn optimal UI for each user persona

---

## 📝 Action Items

### Immediate (This Week)
- [ ] Clone A2UI repo: `git clone https://github.com/google/A2UI.git`
- [ ] Run restaurant finder demo locally
- [ ] Study ADK integration samples
- [ ] Create proof-of-concept branch: `git checkout -b feature/a2ui-integration`

### Short-term (Next 2 Weeks)
- [ ] Install A2UI npm packages in frontend
- [ ] Create `A2UIRenderer.tsx` wrapper
- [ ] Build `A2UIService.py` helper library
- [ ] Implement first A2UI workflow (IntakeVisionAgent card)

### Medium-term (Next Month)
- [ ] Migrate 3+ agents to A2UI
- [ ] Build custom component catalog
- [ ] Add A2UI to Design Studio workflow
- [ ] Implement HITL approval cards

### Long-term (Next Quarter)
- [ ] 100% of agent responses use A2UI
- [ ] Custom HomeView AI component library
- [ ] A2UI-powered multi-room dashboard
- [ ] AR/3D viewer integration via A2UI

---

## 💬 Discussion Points

### For Team Review

1. **Prioritization**: Should we start with A2UI or finish current features first?
2. **Scope**: Which agent should be first to use A2UI?
3. **Timeline**: Aggressive (1 month) or conservative (3 months)?
4. **Resources**: Do we need to hire frontend specialist for A2UI?
5. **Risk**: Fallback plan if A2UI doesn't meet expectations?

### Open Questions

1. Can Gemini reliably generate valid A2UI JSON?
2. How does A2UI handle mobile responsiveness?
3. What's the performance impact of A2UI renderer?
4. Can we use A2UI with SSE streaming (partial UI updates)?
5. How to handle A2UI versioning (backward compatibility)?

---

## 🎉 Conclusion

**A2UI is a paradigm shift** for HomeView AI:

- **From**: Agents return data → Frontend renders UI
- **To**: Agents return UI → Frontend displays directly

This enables:
- ✨ **Contextual, adaptive UIs** that change based on conversation
- ✨ **Faster feature development** (no frontend coding for new workflows)
- ✨ **Richer user interactions** (embedded forms, calculators, approvals)
- ✨ **Agent autonomy** (agents decide UI, not developers)

**Recommendation**: Start with Phase 1 quick win (IntakeVisionAgent card) to validate A2UI in our stack. If successful, roll out to all agents over next 2-3 months.

**Impact**: Revolutionary improvement to UX - this could differentiate HomeView AI from all competitors.

---

**Next Steps**: Review this plan → Get team buy-in → Start Phase 1 prototype

**Questions?** Open GitHub issue or start discussion in team channel.

---

**Document Version**: 1.0  
**Last Updated**: December 15, 2025  
**Author**: HomeView AI Team  
**Status**: Awaiting Team Review
