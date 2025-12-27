# Design Studio - Complete Guide

## Overview

The **Design Studio** is HomeView AI's flagship feature for AI-powered renovation visualization. It combines advanced image generation, spatial analysis, and agentic workflows to transform room photos into photorealistic design concepts.

## Architecture

### System Components

```
┌─────────────────────────────────────────────────────────────┐
│                    Design Studio Frontend                   │
│  (React + TypeScript - DesignStudioPage.tsx)               │
└────────────────┬────────────────────────────────────────────┘
                 │
                 │ HTTP/SSE
                 ▼
┌─────────────────────────────────────────────────────────────┐
│              FastAPI Design Router                          │
│         /api/v1/design/transform (SSE)                      │
│         /api/v1/design/studio (JSON)                        │
└────────────────┬────────────────────────────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────────────────────────────┐
│              DesignStudioAgent (ADK)                        │
│                                                              │
│  ┌──────────────────┐        ┌──────────────────┐          │
│  │ Visualizer       │        │ Specifier        │          │
│  │ Sub-Agent        │  ║     │ Sub-Agent        │          │
│  │                  │  ║     │                  │          │
│  │ • Image Gen      │  ║     │ • Material BOM   │          │
│  │ • Spatial        │  ║     │ • Cost Estimate  │          │
│  │   Analysis       │  ║     │ • Code Execution │          │
│  └──────────────────┘  ║     └──────────────────┘          │
│         Parallel Execution (ADK ParallelAgent)              │
└────────────────┬────────────────────────────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────────────────────────────┐
│              External Services                              │
│  • Gemini Pro Vision (image analysis)                       │
│  • Imagen 3 / Nano Banana (image generation)                │
│  • Code Execution (material calculations)                   │
└─────────────────────────────────────────────────────────────┘
```

### Key Technologies

- **Frontend**: React 18, TypeScript, TailwindCSS, Canvas API
- **Backend**: FastAPI, Python 3.11+
- **AI Models**: 
  - Gemini 2.0 Flash (vision analysis, spatial detection)
  - Imagen 3 (photorealistic generation)
  - Nano Banana (fast mask-based editing)
- **ADK Features**: ParallelAgent, Code Execution, Context Caching

---

## Features

### 1. Visual Transformation Modes

#### **Generate Mode** 🪄
Full room transformation with style preferences.

- **Input**: Room photo + style selection + optional prompt
- **Styles**: Modern, Rustic, Coastal, Industrial, Traditional, Scandinavian
- **Output**: Photorealistic transformed image with preserved dimensions
- **Endpoint**: `POST /api/v1/design/transform`
- **Response**: Server-Sent Events (SSE) stream

**Example Usage:**
```typescript
for await (const event of api.transformRoom(file, 'modern', 'Add plants')) {
  if (event.type === 'transformation_complete') {
    setImage(event.transformed_image);
  }
}
```

#### **Paint Mode** 🎨
Mask-based inline editing for specific areas.

- **Input**: Original image + mask (white=edit, black=preserve) + prompt
- **Use Case**: "Change kitchen island to marble" without affecting other areas
- **Technology**: Nano Banana inpainting
- **Endpoint**: `POST /api/v1/design/studio`

**Example Usage:**
```typescript
const formData = new FormData();
formData.append('prompt', 'White marble countertop');
formData.append('original_image', imageBlob);
formData.append('mask', maskBlob);  // Canvas-drawn mask

const response = await fetch('/api/v1/design/studio', {
  method: 'POST',
  body: formData,
});
```

#### **Erase Mode** 🧹
Remove objects while maintaining spatial coherence.

- **Input**: Original image + eraser mask
- **Use Case**: Remove furniture to see empty space
- **Technology**: Context-aware inpainting

#### **Compare Mode** ⇄
Before/after slider view.

- **Interactive slider** to compare original vs transformed
- **Synchronized zoom** and pan across both images

---

### 2. Spatial Analysis

The Design Studio automatically extracts room dimensions and features using Gemini Vision:

#### **Dimensions Extracted:**
- Room width and length (meters)
- Ceiling height (meters)
- Floor area (m²)
- Room type detection (kitchen, bathroom, living room, etc.)

#### **Detection Methods:**
- Reference objects (doors ~2.1m, countertops ~0.9m, windows ~1.5m)
- Perspective analysis
- Floor tile counting
- Architectural feature recognition

**Example Output:**
```json
{
  "room_type": "kitchen",
  "dimensions": {
    "width_m": 4.2,
    "length_m": 3.8,
    "ceiling_height_m": 2.7,
    "floor_area_m2": 16.0
  },
  "confidence": 0.85,
  "method": "door_reference"
}
```

---

### 3. Object & Material Detection

#### **Objects Detected:**
- Name (e.g., "cabinets", "island", "countertop")
- Location (e.g., "upper wall", "center", "left side")
- Condition (good/fair/poor)
- Estimated replacement cost

#### **Materials Identified:**
- Surface type (flooring, walls, cabinets, countertops)
- Material classification (hardwood, tile, granite, laminate)
- Color description (light oak, warm white, charcoal gray)
- Finish type (matte, glossy, brushed, textured)

**Example Output:**
```json
{
  "objects": [
    {
      "name": "kitchen island",
      "location": "center",
      "condition": "good",
      "material": "granite countertop"
    }
  ],
  "materials": [
    {
      "surface": "countertops",
      "material": "granite",
      "color": "black speckled",
      "finish": "polished"
    }
  ]
}
```

---

### 4. Cost Estimation & Sourcing

After transformation, the Design Studio provides:

#### **Bill of Materials (BOM):**
- Material name and quantity
- Unit cost (CAD)
- Total cost per material
- Retailer search links (Home Depot, Lowe's, Amazon)

#### **Labor Estimates:**
- Task breakdown (demo, install, finishing)
- Hours required per task
- Hourly rates (by region)

#### **YouTube Tutorials:**
- DIY installation guides
- Professional tips
- Tool recommendations

**Example BOM:**
```json
{
  "materials": [
    {
      "name": "Ceramic Floor Tile (12x12)",
      "quantity": 45.0,
      "unit": "sq ft",
      "unit_cost_cad": 3.50,
      "total_cost_cad": 157.50,
      "search_links": {
        "home_depot": "https://...",
        "lowes": "https://..."
      }
    }
  ],
  "total_material_cost": 2340.00,
  "estimated_labor_hours": 16,
  "estimated_labor_cost": 1200.00
}
```

---

## API Reference

### Endpoint 1: Simple Transformation (SSE)

**`POST /api/v1/design/transform`**

Stream-based room transformation with predefined styles.

**Request (multipart/form-data):**
```typescript
{
  style: "modern" | "rustic" | "coastal" | "industrial" | "traditional" | "scandinavian"
  user_prompt: string           // Optional custom instructions
  image: File                   // Room photo
  project_type?: string         // Optional (kitchen, bathroom, etc.)
}
```

**Response (Server-Sent Events):**
```typescript
// Event: transformation_start
data: {"type":"transformation_start","style":"modern","timestamp":"..."}

// Event: progress
data: {"type":"progress","step":"analyzing","message":"Analyzing room layout..."}
data: {"type":"progress","step":"generating","message":"Generating transformation..."}

// Event: transformation_complete
data: {
  "type":"transformation_complete",
  "transformed_image":"data:image/png;base64,...",
  "details":{...},
  "analysis":{...},
  "cost_estimate":{...}
}

// Event: error
data: {"type":"error","error":"Generation failed"}
```

**Usage:**
```typescript
const eventSource = await api.transformRoom(file, 'modern', 'Add plants');

for await (const event of eventSource) {
  switch(event.type) {
    case 'progress':
      setProgress(event.message);
      break;
    case 'transformation_complete':
      setImage(event.transformed_image);
      setAnalysis(event.analysis);
      break;
  }
}
```

---

### Endpoint 2: Advanced Studio (JSON)

**`POST /api/v1/design/studio`**

Advanced generation with mask-based editing and reference images.

**Request (multipart/form-data):**
```typescript
{
  prompt: string                // Required: Design description
  creativity?: number           // 0-1, default 0.7
  seed?: number                 // For reproducibility
  original_image?: File         // Base image (optional for text-to-image)
  mask?: File                   // PNG mask: white=edit, black=preserve
  reference_0?: File            // Style reference image 1
  reference_1?: File            // Style reference image 2
}
```

**Response (JSON):**
```typescript
{
  image_url: string,            // base64-encoded data URL
  seed: number | null,
  metadata: {
    prompt: string,
    creativity: number,
    has_mask: boolean,
    reference_count: number
  }
}
```

**Error Response:**
```typescript
{
  detail: string                // Error message
}
```

**Usage:**
```typescript
const formData = new FormData();
formData.append('prompt', 'Modern kitchen with white cabinets');
formData.append('creativity', '0.8');
formData.append('original_image', imageBlob);
formData.append('mask', maskBlob);

const response = await fetch('/api/v1/design/studio', {
  method: 'POST',
  body: formData,
});

const data = await response.json();
setImage(data.image_url);
```

---

## Frontend Implementation

### Component Structure

```
frontend/src/pages/DesignStudioPage.tsx
├── ToolSelector (Generate, Paint, Erase, Compare)
├── ImageUpload
├── StyleSelector (6 predefined styles)
├── CanvasEditor (mask drawing)
├── BeforeAfterView (comparison slider)
├── AnalysisPanel (spatial + objects + materials)
└── CostEstimatePanel (BOM + labor + links)
```

### State Management

```typescript
const [editMode, setEditMode] = useState<'generate' | 'paint' | 'erase' | 'compare'>('generate');
const [originalImage, setOriginalImage] = useState<string | null>(null);
const [transformedImage, setTransformedImage] = useState<string | null>(null);
const [maskData, setMaskData] = useState<ImageData | null>(null);
const [analysis, setAnalysis] = useState<SpatialAnalysis | null>(null);
const [costEstimate, setCostEstimate] = useState<CostEstimate | null>(null);
```

### Canvas Interaction

The Design Studio uses HTML Canvas API for mask drawing:

```typescript
const handleCanvasMouseDown = (e: React.MouseEvent) => {
  if (editMode === 'paint' || editMode === 'erase') {
    setIsDrawing(true);
    const canvas = canvasRef.current;
    const ctx = canvas.getContext('2d');
    const rect = canvas.getBoundingClientRect();
    const x = e.clientX - rect.left;
    const y = e.clientY - rect.top;
    
    ctx.beginPath();
    ctx.moveTo(x, y);
  }
};

const handleCanvasMouseMove = (e: React.MouseEvent) => {
  if (!isDrawing) return;
  
  const canvas = canvasRef.current;
  const ctx = canvas.getContext('2d');
  const rect = canvas.getBoundingClientRect();
  const x = e.clientX - rect.left;
  const y = e.clientY - rect.top;
  
  // Paint mode: white brush
  // Erase mode: black brush
  ctx.fillStyle = editMode === 'paint' ? 'white' : 'black';
  ctx.arc(x, y, brushSize, 0, 2 * Math.PI);
  ctx.fill();
};
```

---

## Backend Implementation

### DesignStudioAgent (ADK)

The core agent uses **ADK ParallelAgent pattern** to run visual and material generation concurrently:

```python
class DesignStudioAgent:
    """
    Parallel design generation agent.
    
    Two concurrent sub-agents:
    1. Visualizer: Generates photorealistic transformations
    2. Specifier: Selects materials and creates Bill of Materials
    """
    
    async def run(self, project_state, reference_image):
        # Run sub-agents in parallel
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
            "bill_of_materials": materials,
            "total_material_cost": sum(m.total_cost_cad for m in materials)
        }
```

### Image Generation Service

Supports multiple backends:

```python
class ImageGenerationService:
    def __init__(self):
        self.provider = os.getenv('IMAGE_PROVIDER', 'nano_banana')
        # Providers: 'imagen', 'nano_banana', 'gemini'
    
    async def generate_image(
        self,
        prompt: str,
        original_image: bytes = None,
        mask: bytes = None,
        reference_images: List[bytes] = None,
        creativity: float = 0.7
    ) -> bytes:
        if self.provider == 'nano_banana':
            return await self._nano_banana_generate(...)
        elif self.provider == 'imagen':
            return await self._imagen_generate(...)
```

### Spatial Analysis Service

Uses Gemini Vision for dimension extraction:

```python
async def analyze_room_dimensions(image_bytes: bytes) -> dict:
    """
    Extract room dimensions using Gemini Vision.
    
    Returns:
        {
            "room_type": str,
            "dimensions": {
                "width_m": float,
                "length_m": float,
                "ceiling_height_m": float,
                "floor_area_m2": float
            },
            "confidence": float,
            "method": str  # How dimensions were derived
        }
    """
    prompt = """
    Analyze this room image and extract:
    1. Room type (kitchen, bathroom, bedroom, etc.)
    2. Approximate dimensions using reference objects:
       - Door height: ~2.1m
       - Kitchen countertop: ~0.9m high
       - Standard window: ~1.5m high
    3. Ceiling height estimate
    4. Floor area calculation
    
    Return as JSON.
    """
    
    response = await gemini_client.generate_content([
        prompt,
        {"mime_type": "image/png", "data": image_bytes}
    ])
    
    return json.loads(response.text)
```

---

## Prompts & Fine-Tuning

### Transformation Prompt Strategy

The Design Studio uses carefully crafted prompts to preserve spatial accuracy:

```python
TRANSFORMATION_PROMPT_TEMPLATE = """
Transform this {room_type} to {style} style.

STRICT REQUIREMENTS:
1. Preserve EXACT dimensions: {width}m × {length}m × {ceiling_height}m
2. Maintain all architectural features:
   - Wall positions and angles
   - Window locations and sizes ({window_count} windows)
   - Door positions ({door_count} doors)
   - Ceiling height and structure
   - Floor area ({floor_area}m²)

3. ONLY change surface finishes:
   - Flooring material/color
   - Wall paint/texture
   - Cabinet style/finish
   - Countertop material
   - Decor elements

4. Keep camera viewpoint identical
5. Preserve lighting direction and intensity

User request: {user_prompt}

Generate photorealistic result with ZERO dimensional changes.
"""
```

### Temperature Settings

- **Spatial Analysis**: `temperature=0.2` (high precision)
- **Material Detection**: `temperature=0.3` (structured output)
- **Image Generation**: `temperature=0.3` (consistency with original)
- **Cost Estimation**: `temperature=0.4` (realistic ranges)

---

## Testing

### Unit Tests

```bash
cd backend
python -m pytest tests/test_design_studio_agent.py -v
```

**Key Test Cases:**
- `test_parallel_execution` - Verify concurrent sub-agents
- `test_visualizer_dimensions` - Check dimension preservation
- `test_material_bom_accuracy` - Validate cost calculations
- `test_mask_inpainting` - Test mask-based editing
- `test_reference_image_matching` - Style transfer accuracy

### Integration Tests

```bash
python -m pytest tests/test_studio_endpoint.py -v
```

**Scenarios:**
- Full transformation workflow (upload → analyze → transform)
- Mask-based editing workflow
- Cost estimation accuracy
- SSE streaming behavior

### Manual Testing

1. Start backend: `uvicorn api.main:app --reload --port 8000`
2. Start frontend: `cd frontend && npm run dev`
3. Navigate to `http://localhost:3000/design-studio`
4. Upload test images from `backend/uploads/test/`
5. Test each tool mode (Generate, Paint, Erase, Compare)

---

## Performance Optimization

### Context Caching

Design Studio uses **ADK Context Caching** to reduce API costs by 75-97%:

```python
# Cache room analysis for 60 minutes
cached_context = await gemini_client.generate_content(
    [room_analysis_prompt, image],
    cached_content=CachedContent.create(
        model='gemini-2.5-flash-flash',
        contents=[room_analysis_prompt, image],
        ttl="3600s"  # 1 hour
    )
)
```

**Benefits:**
- First analysis: ~$0.05
- Subsequent analyses (same image): ~$0.001
- 97% cost reduction on repeat queries

### Parallel Processing

Using ADK ParallelAgent pattern:
- Sequential execution: ~12 seconds
- Parallel execution: ~6 seconds
- **50% faster** transformation time

### Image Optimization

- Upload: Max 4096x4096, auto-resize
- Display: Responsive lazy loading
- Masks: 1-bit PNG (90% size reduction)

---

## Troubleshooting

### Common Issues

#### **Issue: Dimensions not preserved in transformation**
**Solution:**
1. Check `TRANSFORMATION_PROMPT_TEMPLATE` includes dimension constraints
2. Lower `temperature` to 0.2 for stricter adherence
3. Verify spatial analysis extracted correct dimensions

#### **Issue: Mask not applied correctly**
**Solution:**
1. Ensure mask is white (255) for edit areas, black (0) for preserve
2. Verify mask dimensions match original image
3. Check Nano Banana API key is valid

#### **Issue: Cost estimates unrealistic**
**Solution:**
1. Verify material detection accuracy
2. Check regional pricing data is current
3. Review BOM calculations with code execution logs

#### **Issue: SSE stream disconnects**
**Solution:**
1. Check NGINX timeout settings (default 60s)
2. Implement heartbeat events every 15s
3. Add client-side reconnection logic

---

## Best Practices

### For Developers

1. **Always validate image uploads**: Check format, size, dimensions
2. **Use TypeScript types**: Import from `frontend/src/types/index.ts`
3. **Handle SSE errors gracefully**: Implement retry logic
4. **Cache spatial analysis**: Don't re-analyze same image
5. **Test with diverse room types**: Kitchen, bathroom, living room, outdoor

### For Users

1. **Upload high-quality photos**: Min 1024x1024, well-lit
2. **Use specific prompts**: "White quartz countertops" > "nice counters"
3. **Start with Generate mode**: Get full transformation before inline edits
4. **Use Compare mode**: Verify changes before committing
5. **Check cost estimates**: Review BOM before purchasing

---

## Future Enhancements

### Planned Features

- [ ] **Multi-room projects**: Link kitchen → living room → bathroom
- [ ] **3D floor plans**: Generate from 2D photos
- [ ] **Virtual staging**: Add furniture to empty rooms
- [ ] **Material swatches**: Try multiple colors/textures side-by-side
- [ ] **Video walkthroughs**: 360° room tours
- [ ] **AR preview**: View transformations in real space (mobile)
- [ ] **Contractor matching**: Connect with verified pros
- [ ] **Permit assistance**: Auto-generate building permit applications

### ADK Roadmap

- [ ] **Agent-to-Agent (A2A)**: Multi-vendor price comparison
- [ ] **HITL Confirmations**: Human approval for purchases >$100
- [ ] **Google Search Grounding**: Real-time building code compliance
- [ ] **Firestore Persistence**: Resume sessions across devices

---

## Resources

- **Frontend Code**: `frontend/src/pages/DesignStudioPage.tsx`
- **Backend Agent**: `backend/adk_agents/design_studio_agent.py`
- **API Router**: `backend/api/design_router.py`
- **Image Service**: `backend/services/image_generation_service.py`
- **Test Suite**: `backend/tests/test_design_studio_agent.py`

---

## Support

For issues or questions:
1. Check [Troubleshooting](#troubleshooting) section
2. Review [API Reference](#api-reference)
3. See [Testing](#testing) for validation steps
4. Open GitHub issue with logs and screenshots

---

**Last Updated**: December 13, 2025
**Version**: 2.0 (ADK-powered)
