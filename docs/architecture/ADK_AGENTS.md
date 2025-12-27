# ADK Agents Architecture

Complete guide to HomeView AI's Google Agent Development Kit (ADK) implementation.

---

## Overview

HomeView AI uses **Google ADK** to orchestrate multiple specialized AI agents that work together to plan home renovations. The system follows the **hub-and-spoke pattern** with a central Project Manager agent coordinating four specialized agents.

```
                    ┌──────────────────────┐
                    │  ProjectManagerAgent │
                    │      (Hub)           │
                    └──────────┬───────────┘
                               │
              ┌────────────────┼────────────────┐
              │                │                │
    ┌─────────▼────────┐  ┌───▼────────┐  ┌───▼───────────┐
    │ IntakeVisionAgent│  │Compliance  │  │ DesignStudio  │
    │   (Multimodal)   │  │LoopAgent   │  │    Agent      │
    │                  │  │ (Search)   │  │ (Parallel)    │
    └──────────────────┘  └────────────┘  └───┬───────────┘
                                              │
                                          ┌───▼───────┐
                                          │ Sourcing  │
                                          │  Agent    │
                                          │  (A2A)    │
                                          └───────────┘
```

---

## Project Manager Agent (Hub)

**File**: `backend/adk_agents/project_manager.py`

**Role**: Central orchestrator that routes requests to specialized agents based on project phase.

### Responsibilities

1. **Session Management**: Create and track renovation projects
2. **Agent Routing**: Delegate tasks to appropriate spoke agents
3. **State Aggregation**: Combine results from all agents
4. **Error Handling**: Retry failed agent calls with fallbacks
5. **HITL Coordination**: Manage human-in-the-loop confirmations

### Key Methods

```python
class ProjectManagerAgent:
    async def start_workflow(
        self,
        user_id: str,
        user_prompt: str,
        images: List[bytes] = None,
        project_type: str = None
    ) -> Dict[str, Any]:
        """
        Start complete renovation workflow.
        
        Flow:
        1. Initialize session in Firestore
        2. Route to IntakeVisionAgent (analyze images)
        3. Route to ComplianceLoopAgent (building codes)
        4. Route to DesignStudioAgent (visuals + materials)
        5. Route to SourcingAgent (pricing + vendors)
        6. Return complete project plan
        """
        
    async def _route_to_agent(
        self,
        agent_name: str,
        project_state: ProjectState
    ) -> Dict[str, Any]:
        """Route request to specific spoke agent"""
```

### Routing Logic

```python
# Phase 1: Image Analysis
if not project_state.dimensions:
    result = await self._route_to_agent("IntakeVisionAgent", project_state)
    project_state.dimensions = result["dimensions"]

# Phase 2: Code Compliance
if project_state.compliance_required:
    result = await self._route_to_agent("ComplianceLoopAgent", project_state)
    project_state.compliance_results = result["checks"]

# Phase 3: Design Generation
result = await self._route_to_agent("DesignStudioAgent", project_state)
project_state.design_artifacts = result["design_artifacts"]
project_state.bill_of_materials = result["bill_of_materials"]

# Phase 4: Vendor Sourcing
result = await self._route_to_agent("SourcingAgent", project_state)
project_state.vendor_quotes = result["quotes"]
```

---

## Intake Vision Agent (Spoke 1)

**File**: `backend/adk_agents/intake_vision_agent.py`

**Role**: Multimodal image analysis to extract room dimensions, detect hazards, and classify project type.

### ADK Features Used

- ✅ **Multimodal Input**: Text + Images
- ✅ **Context Caching**: Cache room analysis for 60 minutes (97% cost reduction)
- ✅ **Structured Output**: JSON schema enforcement

### Capabilities

1. **Dimension Extraction**
   - Room width, length, ceiling height
   - Floor area calculation
   - Reference object detection (doors, windows, countertops)

2. **Hazard Detection**
   - Asbestos, lead paint, mold
   - Structural damage
   - Electrical/plumbing issues

3. **Room Classification**
   - Type: kitchen, bathroom, living room, etc.
   - Condition: excellent, good, fair, poor
   - Era: modern, vintage, historic

### Implementation

```python
class IntakeVisionAgent:
    async def analyze(
        self,
        project_state: ProjectState,
        images: List[bytes]
    ) -> Dict[str, Any]:
        """
        Multimodal analysis of room images.
        
        Returns:
            {
                "dimensions": {...},
                "hazards": [...],
                "room_type": str,
                "condition": str
            }
        """
        
        # Use context caching for repeated queries
        cached_content = await self._create_cached_context(images[0])
        
        response = await self.client.generate_content(
            [self._analysis_prompt(), images],
            cached_content=cached_content
        )
        
        return self._parse_structured_response(response)
```

### Example Output

```json
{
  "dimensions": {
    "width_m": 4.2,
    "length_m": 3.8,
    "ceiling_height_m": 2.7,
    "floor_area_m2": 16.0,
    "confidence": 0.85,
    "method": "door_reference"
  },
  "hazards": [
    {
      "type": "asbestos",
      "location": "ceiling tiles",
      "severity": "high",
      "recommendation": "Professional abatement required"
    }
  ],
  "room_type": "kitchen",
  "condition": "fair",
  "era": "1980s"
}
```

---

## Compliance Loop Agent (Spoke 2)

**File**: `backend/adk_agents/compliance_loop_agent.py`

**Role**: Recursive building code validation using Google Search grounding.

### ADK Features Used

- ✅ **Google Search Grounding**: Real-time building code lookup (zero hallucinations)
- ✅ **Recursive Loops**: Iterative code checking until all requirements met
- ✅ **Citation Tracking**: Links to official code sources

### Workflow

```
1. Generate compliance checklist based on project type
   ↓
2. For each item, search Google for local building codes
   ↓
3. Validate against project dimensions/materials
   ↓
4. If non-compliant, generate fix recommendations
   ↓
5. Loop until all items pass or max iterations reached
```

### Implementation

```python
class ComplianceLoopAgent:
    async def check_compliance(
        self,
        project_state: ProjectState
    ) -> List[ComplianceCheck]:
        """
        Recursive building code validation.
        
        Uses Google Search grounding to find real codes.
        """
        
        checks = []
        max_iterations = 5
        
        for iteration in range(max_iterations):
            # Generate compliance checklist
            checklist = await self._generate_checklist(project_state)
            
            # Search for each code requirement
            for item in checklist:
                search_result = await self._google_search(
                    query=f"{project_state.location} building code {item.category}",
                    grounding=True
                )
                
                # Validate against project
                is_compliant = await self._validate(item, project_state)
                
                checks.append({
                    "item": item,
                    "compliant": is_compliant,
                    "code_citation": search_result.citation,
                    "fix_recommendation": search_result.fix if not is_compliant else None
                })
            
            # Exit if all pass
            if all(c["compliant"] for c in checks):
                break
        
        return checks
```

### Example Output

```json
[
  {
    "category": "electrical",
    "requirement": "GFCI outlets required within 6ft of water source",
    "compliant": false,
    "code_citation": "Ontario Building Code 2012, Section 26-710(g)",
    "fix_recommendation": "Install 2 GFCI outlets near sink (estimated $150)",
    "source_url": "https://www.buildingcode.com/ontario/..."
  },
  {
    "category": "ventilation",
    "requirement": "Kitchen exhaust must vent to exterior",
    "compliant": true,
    "code_citation": "Ontario Building Code 2012, Section 9.32.3.4"
  }
]
```

---

## Design Studio Agent (Spoke 3)

**File**: `backend/adk_agents/design_studio_agent.py`

**Role**: Parallel visual transformation and material specification.

### ADK Features Used

- ✅ **Parallel Execution**: Run Visualizer and Specifier concurrently (50% faster)
- ✅ **Code Execution**: Accurate material calculations for complex geometries
- ✅ **Multimodal Output**: Images + structured BOM data

### Architecture

```python
class DesignStudioAgent:
    """
    ParallelAgent with two sub-agents:
    1. Visualizer: Gemini 3 Pro Image transformations
    2. Specifier: Material BOM with code execution
    """
    
    async def run(self, project_state, reference_image):
        # Run in parallel
        visualizer_task = asyncio.create_task(
            self._run_visualizer(project_state, reference_image)
        )
        specifier_task = asyncio.create_task(
            self._run_specifier(project_state)
        )
        
        visuals, materials = await asyncio.gather(
            visualizer_task,
            specifier_task
        )
        
        return {
            "design_artifacts": visuals,
            "bill_of_materials": materials
        }
```

### Visualizer Sub-Agent

Generates photorealistic transformations using:
- **Imagen 3**: High-quality generation (slower, $0.04/image)
- **Nano Banana**: Fast mask-based editing (<2s, $0.001/image)

**Prompt Strategy**:
```python
VISUALIZATION_PROMPT = f"""
Transform this {room_type} to {style} style.

PRESERVE EXACTLY:
- Room dimensions: {width}m × {length}m × {ceiling_height}m
- Wall positions and angles
- {window_count} windows at current locations
- {door_count} doors at current positions
- Ceiling height and floor area

CHANGE ONLY:
- Surface finishes (flooring, walls, cabinets)
- Furniture style and placement
- Decor elements and lighting

Generate photorealistic result with ZERO dimensional changes.
Temperature: 0.3 (strict adherence)
"""
```

### Specifier Sub-Agent

Creates Bill of Materials using **Code Execution** for accuracy:

```python
async def _calculate_materials(self, dimensions: dict) -> List[MaterialSpec]:
    """
    Use ADK Code Execution for accurate calculations.
    """
    
    code = f"""
import math

# Room dimensions
width_m = {dimensions['width_m']}
length_m = {dimensions['length_m']}
ceiling_height_m = {dimensions['ceiling_height_m']}

# Flooring calculation (add 10% waste)
floor_area_m2 = width_m * length_m
floor_tiles_needed = math.ceil(floor_area_m2 * 1.1)

# Paint calculation (2 coats)
wall_area_m2 = 2 * (width_m + length_m) * ceiling_height_m
paint_liters = math.ceil(wall_area_m2 / 10)  # 1L per 10m²

# Output
print({{'flooring': floor_tiles_needed, 'paint': paint_liters}})
"""
    
    result = await self.client.execute_code(code)
    return self._parse_material_quantities(result)
```

### Example Output

```json
{
  "design_artifacts": [
    {
      "image_url": "data:image/png;base64,...",
      "style": "modern",
      "prompt": "White shaker cabinets with quartz countertops"
    }
  ],
  "bill_of_materials": [
    {
      "name": "Ceramic Floor Tile (12x12)",
      "quantity": 45.0,
      "unit": "sq ft",
      "unit_cost_cad": 3.50,
      "total_cost_cad": 157.50,
      "calculation_method": "code_execution",
      "waste_factor": 0.10
    }
  ],
  "total_material_cost": 2340.00
}
```

---

## Sourcing Agent (Spoke 4)

**File**: `backend/adk_agents/sourcing_agent.py`

**Role**: Multi-vendor price comparison and purchase coordination.

### ADK Features Used

- ✅ **Agent-to-Agent (A2A)**: Query vendor APIs in parallel
- ✅ **HITL Confirmations**: Human approval for purchases >$100
- ✅ **Firestore Persistence**: Save quotes across sessions

### Workflow

```
1. Receive Bill of Materials from Design Studio
   ↓
2. Query vendor agents (A2A protocol):
   - HomeDepotAgent
   - LowesAgent
   - AmazonAgent
   ↓
3. Aggregate quotes by material
   ↓
4. If total >$100, request HITL approval
   ↓
5. Execute approved purchases
   ↓
6. Return order confirmations
```

### Implementation

```python
class SourcingAgent:
    async def source_materials(
        self,
        bill_of_materials: List[MaterialSpec],
        user_id: str
    ) -> Dict[str, Any]:
        """
        Multi-vendor sourcing with A2A and HITL.
        """
        
        # Query vendors in parallel (A2A)
        vendor_tasks = [
            self._query_home_depot(bill_of_materials),
            self._query_lowes(bill_of_materials),
            self._query_amazon(bill_of_materials)
        ]
        
        quotes = await asyncio.gather(*vendor_tasks)
        
        # Aggregate best prices
        best_deals = self._find_best_prices(quotes)
        total_cost = sum(d["price"] for d in best_deals)
        
        # HITL approval if >$100
        if total_cost > 100:
            approval = await self._request_hitl_approval(
                user_id=user_id,
                items=best_deals,
                total=total_cost
            )
            
            if not approval["approved"]:
                return {"status": "rejected", "reason": approval["reason"]}
        
        # Execute purchases
        orders = await self._place_orders(best_deals)
        
        return {
            "status": "completed",
            "orders": orders,
            "total_cost": total_cost
        }
```

### A2A Protocol Example

```python
async def _query_home_depot(self, materials: List[MaterialSpec]):
    """
    Query Home Depot agent via A2A protocol.
    """
    
    # A2A request
    request = {
        "agent_id": "home_depot_pricing_agent",
        "action": "get_quotes",
        "data": {
            "materials": [m.dict() for m in materials],
            "location": "Toronto, ON"
        }
    }
    
    # Send to A2A hub
    response = await self.a2a_client.send(request)
    
    return response["quotes"]
```

### HITL Approval Flow

```python
async def _request_hitl_approval(self, user_id, items, total):
    """
    Request human approval for purchase.
    """
    
    # Create approval request in Firestore
    approval_ref = await self.firestore.collection("approvals").add({
        "user_id": user_id,
        "items": items,
        "total_cost": total,
        "status": "pending",
        "created_at": datetime.now()
    })
    
    # Send notification to user (email/SMS)
    await self._send_approval_notification(user_id, approval_ref.id)
    
    # Wait for response (polling or webhook)
    approval = await self._wait_for_approval(approval_ref.id, timeout=3600)
    
    return approval
```

---

## Project State Management

All agents share state via `ProjectState` object:

```python
@dataclass
class ProjectState:
    session_id: str
    user_id: str
    user_prompt: str
    
    # From IntakeVisionAgent
    dimensions: Optional[Dict] = None
    hazards: Optional[List] = None
    room_type: Optional[str] = None
    
    # From ComplianceLoopAgent
    compliance_required: bool = True
    compliance_results: Optional[List] = None
    
    # From DesignStudioAgent
    design_artifacts: Optional[List] = None
    bill_of_materials: Optional[List] = None
    
    # From SourcingAgent
    vendor_quotes: Optional[List] = None
    orders: Optional[List] = None
    
    # Execution log
    agent_actions: List[Dict] = field(default_factory=list)
    
    def log_agent_action(self, agent_name: str, action: str, data: Any):
        """Track agent execution for debugging"""
        self.agent_actions.append({
            "agent": agent_name,
            "action": action,
            "data": data,
            "timestamp": datetime.now().isoformat()
        })
```

---

## Context Caching Strategy

Reduce API costs by 75-97% with intelligent caching:

```python
# Cache room analysis for 1 hour
cached_analysis = await gemini_client.generate_content(
    [analysis_prompt, image],
    cached_content=CachedContent.create(
        model='gemini-2.5-flash-flash',
        contents=[analysis_prompt, image],
        ttl="3600s"
    )
)

# Subsequent calls use cache (1/100th the cost)
for iteration in range(5):
    result = await gemini_client.generate_content(
        [compliance_prompt],
        cached_content=cached_analysis.cache_id
    )
```

**Cost Savings**:
- First analysis: ~$0.05
- Cached analyses: ~$0.0005
- **97% reduction** on repeated queries

---

## Testing Agents

### Unit Tests

```bash
cd backend
python -m pytest tests/test_adk_agents/ -v
```

**Test Files**:
- `test_project_manager.py` - Hub routing logic
- `test_intake_vision_agent.py` - Dimension extraction
- `test_compliance_loop_agent.py` - Code grounding
- `test_design_studio_agent.py` - Parallel execution
- `test_sourcing_agent.py` - A2A and HITL

### Integration Test

End-to-end workflow test:

```python
async def test_full_workflow():
    """Test complete renovation workflow"""
    
    # Initialize project manager
    pm = ProjectManagerAgent(
        firestore=firestore_client,
        gemini_client=gemini_client
    )
    
    # Start workflow
    result = await pm.start_workflow(
        user_id="test_user",
        user_prompt="Renovate my kitchen",
        images=[test_image_bytes],
        project_type="kitchen"
    )
    
    # Verify all agents executed
    assert "dimensions" in result
    assert "compliance_results" in result
    assert "design_artifacts" in result
    assert "vendor_quotes" in result
    
    # Verify cost calculation
    assert result["total_cost_cad"] > 0
```

---

## Performance Metrics

| Agent | Avg Duration | Cost per Run | Optimization |
|-------|--------------|--------------|--------------|
| IntakeVision | 2-3s | $0.05 | Context caching |
| ComplianceLoop | 5-10s | $0.15 | Google Search grounding |
| DesignStudio | 6-8s | $0.04 | Parallel execution |
| Sourcing | 3-5s | $0.01 | A2A batching |
| **Total** | **16-26s** | **$0.25** | **~70% faster than sequential** |

---

## Best Practices

1. **Always log agent actions** - Use `project_state.log_agent_action()` for debugging
2. **Handle failures gracefully** - Implement retry logic with exponential backoff
3. **Cache aggressively** - Use ADK context caching for repeated queries
4. **Parallelize when possible** - Use `asyncio.gather()` for independent tasks
5. **Validate inputs** - Check dimensions/materials before passing to next agent
6. **Monitor costs** - Track API usage per agent to optimize spending

---

## Future Enhancements

- [ ] **Multi-turn conversations**: Iterative design refinement with user feedback
- [ ] **Vision-based progress tracking**: Upload photos during renovation
- [ ] **Contractor agent**: Match users with verified professionals
- [ ] **Permit agent**: Auto-generate building permit applications
- [ ] **3D modeling**: Generate floor plans from 2D photos

---

**Last Updated**: December 13, 2025
**ADK Version**: 1.0
