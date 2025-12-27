# Design Studio API Documentation

## Overview

The Design Studio API provides advanced image generation and editing capabilities for home improvement design, supporting multiple workflows from simple text-to-image to complex mask-based inpainting with reference images.

## Endpoints

### 1. Simple Transformation (Existing)

**Endpoint:** `POST /api/v1/design/transform`

**Description:** Stream-based room transformation with predefined styles.

**Content-Type:** `multipart/form-data`

**Request Parameters:**
```typescript
{
  style: string;           // "modern" | "rustic" | "coastal" | "industrial" | "traditional" | "scandinavian"
  user_prompt: string;     // Transformation description
  image: File;             // Original room image
  project_type?: string;   // Optional project type
}
```

**Response:** Server-Sent Events (SSE)
```typescript
// Event: transformation_start
{
  type: "transformation_start",
  style: string,
  timestamp: string
}

// Event: progress
{
  type: "progress",
  step: "analyzing" | "generating",
  message: string
}

// Event: transformation_complete
{
  type: "transformation_complete",
  transformed_image: string,  // base64-encoded data URL
  details: {
    style: string,
    prompt: string,
    project_type: string
  },
  style: string
}

// Event: error
{
  type: "error",
  error: string
}
```

**Usage Example:**
```typescript
import { api } from './services/api';

for await (const event of api.transformRoom(file, 'modern', 'Add plants')) {
  if (event.type === 'transformation_complete') {
    setImage(event.transformed_image);
  }
}
```

---

### 2. Advanced Studio Generation (New)

**Endpoint:** `POST /api/v1/design/studio`

**Description:** Advanced generation with mask-based editing and reference images.

**Content-Type:** `multipart/form-data`

**Request Parameters:**
```typescript
{
  prompt: string;              // Required: Design description
  creativity: number;          // Optional: 0-1, default 0.7
  seed?: number;               // Optional: For reproducibility
  original_image?: File;       // Optional: Base image to transform
  mask?: File;                 // Optional: PNG mask (white=edit, black=preserve)
  reference_0?: File;          // Optional: First reference image
  reference_1?: File;          // Optional: Second reference image
}
```

**Response:** JSON
```typescript
{
  image_url: string,           // base64-encoded data URL
  seed: number | null,         // Seed used (or null)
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
  detail: string               // Error message
}
```
**Status Codes:**
- `200 OK` - Success
- `500 Internal Server Error` - Generation failed

**Usage Example:**
```typescript
const formData = new FormData();
formData.append('prompt', 'Modern kitchen with white cabinets');
formData.append('creativity', '0.8');
formData.append('original_image', imageBlob);
formData.append('mask', maskBlob);
formData.append('reference_0', refImage1);

const response = await fetch('/api/v1/design/studio', {
  method: 'POST',
  body: formData,
});

const data = await response.json();
setImage(data.image_url);
```

---

## Workflows

### Workflow 1: Simple Style Transfer
**When to use:** Quick transformations with predefined styles

```
User uploads image
  ↓
Selects style (modern/rustic/etc.)
  ↓
Optional: Adds custom instructions
  ↓
Calls /api/v1/design/transform
  ↓
SSE stream with progress events
  ↓
Transformed image returned
```

**Frontend Code:**
```typescript
const file = new File([blob], 'room.png');
for await (const event of api.transformRoom(file, 'modern', 'Add plants')) {
  if (event.type === 'progress') {
    setProgress(event.message);
  } else if (event.type === 'transformation_complete') {
    setImage(event.transformed_image);
  }
}
```

---

### Workflow 2: Text-to-Image Generation
**When to use:** Generate designs from scratch without base image

```
User writes prompt
  ↓
Optional: Uploads reference images
  ↓
Calls /api/v1/design/studio (no original_image)
  ↓
Backend: TransformationService._text_to_image()
  ↓
Generated image returned
```

**Request:**
```typescript
const formData = new FormData();
formData.append('prompt', 'Spa-like bathroom with natural stone');
formData.append('creativity', '0.7');
formData.append('reference_0', stylePinterestImage);
```

**Backend Flow:**
```python
# In TransformationService.advanced_generation()
if not original_image:
    result = await self._text_to_image(
        prompt=prompt,
        reference_images=reference_images,
        creativity=creativity,
        seed=seed
    )
```

---

### Workflow 3: Image-to-Image Transformation
**When to use:** Transform existing image with new style/features

```
User uploads room photo
  ↓
Writes transformation prompt
  ↓
Optional: Uploads reference images
  ↓
Calls /api/v1/design/studio (with original_image, no mask)
  ↓
Backend: TransformationService._image_to_image()
  ↓
Transformed image returned
```

**Request:**
```typescript
const formData = new FormData();
formData.append('prompt', 'Transform to modern farmhouse style');
formData.append('original_image', currentImageBlob);
formData.append('reference_0', farmhouseKitchenRef);
formData.append('creativity', '0.8');
```

**Backend Flow:**
```python
# In TransformationService.advanced_generation()
if original_image and not mask:
    if reference_images:
        result = await self.image_service.generate_with_references(...)
    else:
        result = await self.image_service.generate_room_transformation(...)
```

---

### Workflow 4: Mask-Based Inpainting (Most Advanced)
**When to use:** Edit specific regions only (e.g., just cabinets, just backsplash)

```
User uploads room photo
  ↓
Switches to Paint mode
  ↓
Paints mask over areas to edit (canvas overlay)
  ↓
Writes edit instructions
  ↓
Canvas converts mask to PNG blob
  ↓
Calls /api/v1/design/studio (with original_image + mask)
  ↓
Backend: TransformationService._mask_based_edit()
  ↓
Seamlessly edited image returned
```

**Request:**
```typescript
const maskCanvas = canvasRef.current;
const maskBlob = await new Promise<Blob>((resolve) => {
  maskCanvas.toBlob((blob) => resolve(blob!));
});

const formData = new FormData();
formData.append('prompt', 'Replace with white shaker cabinets');
formData.append('original_image', roomImageBlob);
formData.append('mask', maskBlob);  // PNG with transparency
formData.append('creativity', '0.7');
```

**Mask Format:**
- **White regions (255, 255, 255)**: Areas to edit
- **Black regions (0, 0, 0)**: Areas to preserve unchanged
- **Semi-transparent**: Blend edges for seamless integration

**Backend Flow:**
```python
# In TransformationService.advanced_generation()
if mask and original_image:
    result = await self._mask_based_edit(
        prompt=prompt,
        original_image=original_image,
        mask=mask,
        creativity=creativity,
        seed=seed
    )
```

---

## Backend Architecture

### Service Layer

```
design_router.py (FastAPI endpoint)
  ↓
transformation_service.py (Orchestration)
  ↓
image_generation_service.py (Gemini API calls)
```

### TransformationService Methods

#### `advanced_generation()`
**Main entry point** - Routes to appropriate workflow

```python
async def advanced_generation(
    prompt: str,
    creativity: float = 0.7,
    seed: Optional[int] = None,
    original_image: Optional[bytes] = None,
    mask: Optional[bytes] = None,
    reference_images: Optional[List[bytes]] = None
) -> Dict[str, Any]:
    """
    Routes to:
    - _mask_based_edit() if mask + original_image
    - _image_to_image() if original_image (no mask)
    - _text_to_image() if no original_image
    """
```

#### `_mask_based_edit()`
**Mask-based inpainting workflow**

```python
async def _mask_based_edit(
    prompt: str,
    original_image: bytes,
    mask: bytes,
    creativity: float,
    seed: Optional[int]
) -> Dict[str, Any]:
    """
    Calls: image_service.generate_masked_edit()
    
    Prompt Enhancement:
    - Adds "edit only masked region" instruction
    - Adds seamless blending requirements
    - Adds lighting/perspective matching
    """
```

#### `_image_to_image()`
**Standard transformation with optional references**

```python
async def _image_to_image(
    prompt: str,
    original_image: bytes,
    reference_images: Optional[List[bytes]],
    creativity: float,
    seed: Optional[int]
) -> Dict[str, Any]:
    """
    Calls:
    - image_service.generate_with_references() if refs provided
    - image_service.generate_room_transformation() otherwise
    
    Prompt Enhancement:
    - Uses _build_imagen_prompt() for quality instructions
    - Adds style preservation rules
    """
```

#### `_text_to_image()`
**Generate from text with optional style references**

```python
async def _text_to_image(
    prompt: str,
    reference_images: Optional[List[bytes]],
    creativity: float,
    seed: Optional[int]
) -> Dict[str, Any]:
    """
    Calls:
    - image_service.generate_from_text_and_references() if refs
    - image_service.generate_from_text() otherwise
    
    Prompt Enhancement:
    - Adds professional photography instructions
    - Adds resolution and quality specs
    """
```

---

### ImageGenerationService Methods

#### `generate_masked_edit()`
**Core mask-based editing**

```python
async def generate_masked_edit(
    input_image_bytes: bytes,
    mask_bytes: bytes,
    edit_prompt: str,
    creativity: float = 0.7,
    seed: Optional[int] = None,
    resolution: str = "2048x2048"
) -> Dict[str, Any]:
    """
    Uses: Gemini 2.5 Flash Image with multi-modal input
    
    Input:
    - PIL Image (original)
    - PIL Image (mask)
    - Enhanced prompt
    
    Output:
    - generated_images: [bytes]
    - seed, creativity, prompt
    """
```

#### `generate_with_references()`
**Transform with style reference images**

```python
async def generate_with_references(
    input_image_bytes: bytes,
    reference_images: List[bytes],
    transformation_prompt: str,
    creativity: float = 0.7,
    seed: Optional[int] = None,
    resolution: str = "2048x2048"
) -> Dict[str, Any]:
    """
    Multi-modal input:
    - Prompt
    - Input image (to transform)
    - Reference images (max 2, for style)
    
    Instruction:
    "Apply style from references to input image"
    """
```

#### `generate_from_text_and_references()`
**Text-to-image with style references**

```python
async def generate_from_text_and_references(
    text_prompt: str,
    reference_images: List[bytes],
    creativity: float = 0.7,
    seed: Optional[int] = None,
    resolution: str = "1024x1024"
) -> Dict[str, Any]:
    """
    Multi-modal input:
    - Text description
    - Reference images (for style/color palette)
    
    Use case: Generate new design inspired by Pinterest images
    """
```

#### `generate_from_text()`
**Simple text-to-image**

```python
async def generate_from_text(
    text_prompt: str,
    creativity: float = 0.7,
    seed: Optional[int] = None,
    resolution: str = "1024x1024"
) -> Dict[str, Any]:
    """
    Text-only input
    
    Enhanced with:
    - "Professional interior photography"
    - "Photorealistic, high-quality"
    - Resolution specs
    """
```

#### `_extract_image_from_response()` ⚠️ TODO
**Extract image bytes from Gemini response**

```python
async def _extract_image_from_response(response) -> bytes:
    """
    PLACEHOLDER IMPLEMENTATION
    
    Current: Returns placeholder image
    TODO: Update with actual Gemini image extraction API
    
    Expected formats:
    - response.image_bytes (direct)
    - response.parts[].inline_data.data (multi-part)
    """
```

---

## Data Flow Diagram

### Simple Mode (Existing API)
```
Frontend                Backend                      Gemini
--------                -------                      ------
Upload image     →     /design/transform
Select style           ↓
                       transformation_service
                       .transform_room()
                       ↓
                       image_service
                       .generate_room_transformation()  →  Imagen 3
                       ↓                                   ↓
SSE events      ←      Stream progress                    Generate
Display image   ←      Stream result                   ←  Return PNG
```

### Advanced Mode (New API)
```
Frontend                     Backend                              Gemini
--------                     -------                              ------
Paint mask on canvas  →     /design/studio
Upload refs                 ↓
                            transformation_service
                            .advanced_generation()
                            ↓
                            Routes to workflow:
                            - _mask_based_edit()          →  Gemini 2.5 Flash Image
                            - _image_to_image()           →  (multi-modal input:
                            - _text_to_image()            →   prompt + image + mask)
                            ↓                                    ↓
JSON response        ←      image_service methods              Generate
Display image        ←      Return base64 data URL         ←   Return PNG
```

---

## Error Handling

### Frontend Error Handling

```typescript
try {
  const response = await fetch('/api/v1/design/studio', {
    method: 'POST',
    body: formData,
  });
  
  if (!response.ok) {
    throw new Error('Generation failed');
  }
  
  const data = await response.json();
  setCurrentImage(data.image_url);
  
} catch (error) {
  console.error('Generation error:', error);
  setProgress('Generation failed. Using simple mode instead...');
  // Fallback to simple transformation
  await handleSimpleTransform();
}
```

### Backend Error Responses

```python
# 500 Internal Server Error
{
  "detail": "Image generation failed: <error_message>"
}

# Example errors:
- "No images generated"
- "Mask and original_image required for masked editing"
- "Invalid image format"
- "Gemini API quota exceeded"
```

### Graceful Degradation

1. **Advanced mode failure** → Fallback to simple mode
2. **Mask parsing error** → Use full-image transformation
3. **Reference image error** → Generate without references
4. **Gemini API unavailable** → Return placeholder with error message

---

## Testing

### Manual Testing Checklist

#### Simple Mode
- [ ] Upload image → transformation completes
- [ ] Progress events display correctly
- [ ] Result image displays
- [ ] Error handling works (invalid file, network error)

#### Advanced Mode - Text-to-Image
- [ ] Prompt-only generation works
- [ ] Reference images influence style
- [ ] Creativity slider affects variation
- [ ] Seed produces reproducible results

#### Advanced Mode - Image-to-Image
- [ ] Upload + prompt generates transformation
- [ ] Reference images guide style transfer
- [ ] Result maintains room structure

#### Advanced Mode - Mask-Based Editing
- [ ] Paint mask on canvas → overlay visible
- [ ] Erase mask → overlay removed
- [ ] Clear mask → canvas reset
- [ ] Mask sent to backend correctly (PNG blob)
- [ ] Only masked regions edited
- [ ] Seamless blending with preserved areas

### API Testing (curl)

#### Simple transformation:
```bash
curl -X POST http://localhost:8000/api/v1/design/transform \
  -F "style=modern" \
  -F "user_prompt=Add plants" \
  -F "image=@room.jpg"
```

#### Advanced generation (text-only):
```bash
curl -X POST http://localhost:8000/api/v1/design/studio \
  -F "prompt=Modern kitchen with white cabinets" \
  -F "creativity=0.7"
```

#### Advanced generation (with mask):
```bash
curl -X POST http://localhost:8000/api/v1/design/studio \
  -F "prompt=Replace with marble countertops" \
  -F "original_image=@kitchen.jpg" \
  -F "mask=@countertop_mask.png" \
  -F "creativity=0.8"
```

---

## Performance Considerations

### Image Size Limits
- **Recommended**: Max 10MB per upload
- **Resolution**: 2048x2048 for transformations, 1024x1024 for text-to-image
- **Format**: JPEG, PNG supported

### Generation Times (Estimated)
- Simple transformation: 5-15 seconds
- Text-to-image: 3-8 seconds
- Image-to-image: 8-20 seconds
- Mask-based editing: 10-25 seconds

### Optimization Tips
1. **Client-side image resizing**: Resize before upload to reduce bandwidth
2. **Canvas optimization**: Use lower resolution mask (512x512) then upscale
3. **Batch operations**: Generate multiple variants in parallel (future feature)
4. **Caching**: IndexedDB for history (prevents re-upload)

---

## Security Considerations

### Input Validation
- **File type checking**: Validate MIME types (image/jpeg, image/png)
- **File size limits**: Enforce 10MB max per file
- **Prompt sanitization**: Strip potentially harmful content
- **Rate limiting**: Prevent API abuse (TODO: implement)

### Authentication
- Currently: No auth on `/design/studio` endpoint
- TODO: Add JWT token validation
- TODO: User quota tracking (generations per day)

### Data Privacy
- **Uploaded images**: Stored temporarily, deleted after generation
- **No permanent storage**: Images not saved unless user clicks "Save to Project"
- **Mask data**: Never logged or persisted

---

## Future Enhancements

### Phase 1: Core Improvements
- [ ] Implement actual Gemini image extraction (remove placeholder)
- [ ] Add JWT authentication to `/design/studio`
- [ ] Rate limiting (10 generations per hour per user)
- [ ] Better error messages with retry suggestions

### Phase 2: Advanced Features
- [ ] Variant generation (multiple outputs per request)
- [ ] Undo/redo tree persistence (IndexedDB)
- [ ] Generation history cloud sync
- [ ] Side-by-side comparison view

### Phase 3: Professional Tools
- [ ] Batch processing (upload folder, generate all)
- [ ] Video generation (room walkthrough)
- [ ] 3D model integration (floor plan → 3D → render)
- [ ] Real-time collaboration (shared design sessions)

---

## Troubleshooting

### Issue: "Generation failed" error
**Causes:**
- Gemini API quota exceeded
- Invalid image format
- Network timeout

**Solutions:**
1. Check Gemini API key is valid
2. Verify image is JPEG or PNG
3. Reduce image size (< 5MB)
4. Retry with lower resolution

---

### Issue: Mask not applying correctly
**Causes:**
- Mask canvas dimensions don't match image
- Mask colors inverted (black where should be white)
- Mask not converted to PNG properly

**Solutions:**
1. Verify canvas.width/height match image naturalWidth/naturalHeight
2. Check mask color: white (255, 255, 255) = edit, black (0, 0, 0) = preserve
3. Test mask blob: `maskCanvas.toBlob((blob) => console.log(blob.size))`

---

### Issue: Reference images not influencing result
**Causes:**
- Reference images too small (< 512px)
- Reference images not semantically related
- Gemini ignoring multi-modal input

**Solutions:**
1. Use high-quality reference images (1024x1024+)
2. Ensure references match room type (don't use kitchen ref for bathroom)
3. Enhance prompt: "Match the color palette and style from reference images"

---

## Code Examples

### Frontend: Complete Mask-Based Edit Flow

```typescript
// 1. User paints mask
const handlePaint = (e: React.MouseEvent<HTMLCanvasElement>) => {
  const canvas = canvasRef.current;
  const ctx = canvas.getContext('2d');
  const rect = canvas.getBoundingClientRect();
  
  const x = (e.clientX - rect.left) * (canvas.width / rect.width);
  const y = (e.clientY - rect.top) * (canvas.height / rect.height);
  
  ctx.strokeStyle = 'rgba(147, 51, 234, 0.4)';
  ctx.lineWidth = brushSize;
  ctx.lineCap = 'round';
  ctx.lineTo(x, y);
  ctx.stroke();
};

// 2. Convert mask to blob
const getMaskBlob = async (): Promise<Blob> => {
  return new Promise((resolve) => {
    canvasRef.current.toBlob((blob) => resolve(blob!), 'image/png');
  });
};

// 3. Send to API
const handleGenerate = async () => {
  const maskBlob = await getMaskBlob();
  const imageBlob = await fetch(currentImage).then(r => r.blob());
  
  const formData = new FormData();
  formData.append('prompt', prompt);
  formData.append('original_image', imageBlob);
  formData.append('mask', maskBlob);
  formData.append('creativity', creativity.toString());
  
  const response = await fetch('/api/v1/design/studio', {
    method: 'POST',
    body: formData,
  });
  
  const data = await response.json();
  setCurrentImage(data.image_url);
};
```

### Backend: Custom Workflow Example

```python
# services/transformation_service.py

async def generate_kitchen_remodel(
    self,
    original_image: bytes,
    cabinet_style: str,
    countertop_material: str,
    backsplash_pattern: str
) -> Dict[str, Any]:
    """
    Specialized workflow for kitchen remodels.
    
    Automatically generates masks for:
    - Cabinets
    - Countertops
    - Backsplash
    
    Then applies targeted edits to each region.
    """
    # 1. Use Gemini vision to detect cabinet/countertop/backsplash regions
    masks = await self._detect_kitchen_regions(original_image)
    
    # 2. Edit cabinets
    cabinet_result = await self._mask_based_edit(
        prompt=f"{cabinet_style} style cabinets",
        original_image=original_image,
        mask=masks['cabinets'],
        creativity=0.6,
        seed=None
    )
    
    # 3. Edit countertops (using cabinet result as base)
    countertop_result = await self._mask_based_edit(
        prompt=f"{countertop_material} countertops",
        original_image=cabinet_result['generated_images'][0],
        mask=masks['countertops'],
        creativity=0.6,
        seed=None
    )
    
    # 4. Edit backsplash
    final_result = await self._mask_based_edit(
        prompt=f"{backsplash_pattern} backsplash tile",
        original_image=countertop_result['generated_images'][0],
        mask=masks['backsplash'],
        creativity=0.7,
        seed=None
    )
    
    return final_result
```

---

## Conclusion

The Design Studio API provides a flexible, multi-workflow approach to home improvement design generation:

1. **Simple mode** for quick transformations (existing `/design/transform`)
2. **Advanced mode** for professional-grade control (new `/design/studio`)

Key capabilities:
- ✅ Text-to-image generation
- ✅ Image-to-image transformation
- ✅ Mask-based inpainting (region-specific edits)
- ✅ Reference-guided style transfer
- ✅ Creativity and seed controls

**Next Steps:**
1. Update `_extract_image_from_response()` with actual Gemini API
2. Add authentication and rate limiting
3. Implement variant generation
4. Build specialized workflows (kitchen, bathroom, etc.)
