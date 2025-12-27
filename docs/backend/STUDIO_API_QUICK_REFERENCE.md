# Studio API - Quick Reference

**Base URL**: `http://localhost:8000/api/v1/studio`  
**Interactive Docs**: `http://localhost:8000/api/docs`

---

## Foundation Tier

### 1. Virtual Staging

**Endpoint**: `POST /virtual-staging`

Transform empty rooms into furnished spaces.

```bash
curl -X POST http://localhost:8000/api/v1/studio/virtual-staging \
  -F "image=@empty_living_room.jpg" \
  -F "style=modern" \
  -F "room_type=living_room" \
  -F "preserve_architecture=true" \
  -F "furniture_only=false"
```

**Parameters**:
- `image` (file, required): Empty room photo
- `style` (string, required): `modern`, `cozy`, or `budget`
- `room_type` (string, required): `living_room`, `bedroom`, `kitchen`, etc.
- `preserve_architecture` (bool, optional): Keep walls/windows unchanged (default: true)
- `furniture_only` (bool, optional): Only add furniture, no decor (default: false)

**Response**:
```json
{
  "staged_image_url": "data:image/png;base64,...",
  "style": "modern",
  "room_type": "living_room",
  "room_analysis": {
    "dimensions": {"length_m": 4.2, "width_m": 3.8},
    "lighting": {"natural_light": "large window on south wall"},
    "recommended_zones": [...]
  },
  "existing_furniture": [],
  "furniture_added": [
    {
      "item": "sectional sofa",
      "dimensions_m": {"width": 2.5, "depth": 1.5, "height": 0.8},
      "style": "modern",
      "color": "charcoal gray",
      "value_tier": "medium"
    }
  ],
  "generation_time_ms": 4500,
  "prompt_used": "Virtual staging with modern furniture..."
}
```

---

### 2. Unstaging (Furniture Removal)

**Endpoint**: `POST /unstaging`

Remove furniture from furnished rooms.

```bash
# Remove all furniture
curl -X POST http://localhost:8000/api/v1/studio/unstaging \
  -F "image=@furnished_bedroom.jpg" \
  -F "mode=remove_all" \
  -F "fill_method=contextual"

# Remove specific items
curl -X POST http://localhost:8000/api/v1/studio/unstaging \
  -F "image=@living_room.jpg" \
  -F "mode=selective" \
  -F "items_to_remove=sofa,coffee table" \
  -F "fill_method=contextual"
```

**Parameters**:
- `image` (file, required): Furnished room photo
- `mode` (string, required): `remove_all` or `selective`
- `items_to_remove` (string, optional): Comma-separated list (e.g., "sofa,table,chair")
- `fill_method` (string, optional): `contextual` (smart fill) or `empty_white` (plain white) (default: contextual)

**Response**:
```json
{
  "unstaged_image_url": "data:image/png;base64,...",
  "mode": "selective",
  "items_removed": ["sofa", "coffee table"],
  "all_furniture_detected": [
    {
      "item": "sofa",
      "location": "against left wall",
      "dimensions_m": {...}
    }
  ],
  "fill_method": "contextual",
  "generation_time_ms": 3200
}
```

---

### 3. Material Swap

**Endpoint**: `POST /material-swap`

Change specific surfaces without affecting rest of room.

```bash
curl -X POST http://localhost:8000/api/v1/studio/material-swap \
  -F "image=@kitchen.jpg" \
  -F "target_surface=countertops" \
  -F "new_material=white quartz" \
  -F "new_color=pure white" \
  -F "preserve_other_surfaces=true"
```

**Parameters**:
- `image` (file, required): Room photo
- `target_surface` (string, required): `walls`, `flooring`, `countertops`, or `cabinets`
- `new_material` (string, required): Description (e.g., "oak hardwood", "white subway tile")
- `new_color` (string, optional): Color specification (e.g., "navy blue", "warm white")
- `preserve_other_surfaces` (bool, optional): Keep everything else unchanged (default: true)

**Response**:
```json
{
  "swapped_image_url": "data:image/png;base64,...",
  "target_surface": "countertops",
  "new_material": "white quartz",
  "new_color": "pure white",
  "generation_time_ms": 2800
}
```

---

### 4. Fill Spaces

**Endpoint**: `POST /fill-spaces`

Add decor or furniture to empty areas.

```bash
curl -X POST http://localhost:8000/api/v1/studio/fill-spaces \
  -F "image=@living_room.jpg" \
  -F "fill_type=decor" \
  -F "target_area=blank wall above sofa" \
  -F "style_preference=modern farmhouse" \
  -F "items_to_add=wall art,decorative mirror"
```

**Parameters**:
- `image` (file, required): Room photo
- `fill_type` (string, required): `decor` or `furniture`
- `target_area` (string, required): Description of area (e.g., "empty corner", "blank wall")
- `style_preference` (string, optional): Style hint (e.g., "bohemian", "minimalist")
- `items_to_add` (string, optional): Comma-separated suggestions (e.g., "plants,bookshelf")

**Response**:
```json
{
  "filled_image_url": "data:image/png;base64,...",
  "fill_type": "decor",
  "target_area": "blank wall above sofa",
  "items_added": ["wall art", "decorative mirror"],
  "generation_time_ms": 3100
}
```

---

## Workflows Tier

### 5. Sketch-to-Render

**Endpoint**: `POST /sketch-to-render`

Convert architectural sketches to photorealistic renders.

```bash
curl -X POST http://localhost:8000/api/v1/studio/sketch-to-render \
  -F "sketch_image=@floor_plan_sketch.jpg" \
  -F "render_style=photorealistic" \
  -F "color_palette=warm neutrals" \
  -F "materials_description=white walls, oak flooring, marble counters"
```

**Parameters**:
- `sketch_image` (file, required): Architectural drawing/sketch
- `render_style` (string, optional): `photorealistic`, `architectural`, or `artistic` (default: photorealistic)
- `color_palette` (string, optional): Color scheme description
- `materials_description` (string, optional): Materials to use in render

**Response**:
```json
{
  "rendered_image_url": "data:image/png;base64,...",
  "render_style": "photorealistic",
  "generation_time_ms": 5200
}
```

---

### 6. Sky Colors

**Endpoint**: `POST /sky-colors`

Change outdoor sky/lighting conditions.

```bash
curl -X POST http://localhost:8000/api/v1/studio/sky-colors \
  -F "image=@house_exterior.jpg" \
  -F "sky_type=sunset" \
  -F "preserve_indoor=true"
```

**Parameters**:
- `image` (file, required): Outdoor/exterior photo
- `sky_type` (string, required): `blue_sky`, `sunset`, `overcast`, or `golden_hour`
- `preserve_indoor` (bool, optional): Keep indoor areas unchanged (default: true)

**Response**:
```json
{
  "swapped_image_url": "data:image/png;base64,...",
  "sky_type": "sunset",
  "generation_time_ms": 2500
}
```

---

### 7. Precision Edit

**Endpoint**: `POST /precision-edit`

Targeted modifications with surgical precision.

```bash
curl -X POST http://localhost:8000/api/v1/studio/precision-edit \
  -F "image=@living_room.jpg" \
  -F "edit_description=change throw pillow color to navy blue" \
  -F "target_area=sofa" \
  -F "preserve_everything_else=true"
```

**Parameters**:
- `image` (file, required): Room photo
- `edit_description` (string, required): Detailed edit description
- `target_area` (string, optional): Specific area to edit
- `preserve_everything_else` (bool, optional): Keep all other elements unchanged (default: true)

**Response**:
```json
{
  "edited_image_url": "data:image/png;base64,...",
  "edit_description": "change throw pillow color to navy blue",
  "target_area": "sofa",
  "generation_time_ms": 2200
}
```

---

## Error Responses

All endpoints return standard error format:

**400 Bad Request** (invalid parameters):
```json
{
  "detail": "style must be one of: modern, cozy, budget"
}
```

**500 Internal Server Error** (processing failed):
```json
{
  "detail": "Virtual staging failed: Nano Banana API timeout"
}
```

---

## Usage Examples

### Python Client

```python
import requests

# Virtual staging
url = "http://localhost:8000/api/v1/studio/virtual-staging"
files = {"image": open("empty_room.jpg", "rb")}
data = {
    "style": "modern",
    "room_type": "living_room",
    "preserve_architecture": "true"
}

response = requests.post(url, files=files, data=data)
result = response.json()

# Save staged image
import base64
image_data = result["staged_image_url"].split(",")[1]
image_bytes = base64.b64decode(image_data)
with open("staged_room.png", "wb") as f:
    f.write(image_bytes)

# Get furniture list for shopping
furniture = result["furniture_added"]
for item in furniture:
    print(f"{item['item']}: {item['color']} - ${item.get('approx_price_cad', 'N/A')}")
```

### JavaScript Client

```javascript
// Virtual staging
const formData = new FormData();
formData.append('image', fileInput.files[0]);
formData.append('style', 'modern');
formData.append('room_type', 'living_room');

const response = await fetch('http://localhost:8000/api/v1/studio/virtual-staging', {
  method: 'POST',
  body: formData
});

const result = await response.json();

// Display staged image
const imgElement = document.getElementById('staged-image');
imgElement.src = result.staged_image_url;

// Show furniture list
const furnitureList = result.furniture_added.map(item => 
  `<li>${item.item} - ${item.color} (${item.style})</li>`
).join('');
document.getElementById('furniture-list').innerHTML = furnitureList;
```

---

## Performance Tips

1. **Image Size**: Resize to max 2048x2048 before upload (faster processing)
2. **Caching**: Same image + same parameters = same result (add client-side caching)
3. **Parallel Requests**: Different images can be processed concurrently
4. **Error Handling**: Implement retry logic with exponential backoff

---

## Rate Limits

Currently no rate limits in development. Production deployment will have:
- 10 requests/minute per user (virtual-staging, sketch-to-render)
- 20 requests/minute per user (other endpoints)

---

## Support

- **API Docs**: `http://localhost:8000/api/docs` (interactive Swagger UI)
- **Issues**: Open GitHub issue with request payload + error message
- **Questions**: Check `STUDIO_TRANSFORMATION_STRATEGY.md` for architectural details

---

## Utilities Tier

### 8. Multi-URL Product Comparison

**Endpoint**: `POST /sourcing/multi-url-compare`

Compare products from multiple retailer URLs using Gemini URL context.

```bash
curl -X POST http://localhost:8000/api/v1/sourcing/multi-url-compare \
  -H "Content-Type: application/json" \
  -d '{
    "product_urls": [
      "https://www.homedepot.com/p/...",
      "https://www.wayfair.com/furniture/pdp/...",
      "https://www.amazon.ca/dp/..."
    ],
    "comparison_criteria": ["price", "reviews", "shipping"]
  }'
```

**Response:**
```json
{
  "products": [
    {
      "url": "https://www.wayfair.com/...",
      "name": "Modern Coffee Table",
      "price": {"amount": 349.99, "currency": "CAD"},
      "rating": 4.5,
      "in_stock": true
    }
  ],
  "recommendation": {
    "best_value": "Product 1",
    "reasoning": "Best balance of price, quality, and reviews"
  }
}
```

---

### 9. Furniture Finder

**Endpoint**: `POST /sourcing/furniture-finder`

Find purchasable furniture matching virtual staging specs.

```bash
curl -X POST http://localhost:8000/api/v1/sourcing/furniture-finder \
  -H "Content-Type: application/json" \
  -d '{
    "item": "sectional sofa",
    "dimensions_m": {"width": 2.8, "depth": 1.6, "height": 0.85},
    "style": "modern",
    "color": "charcoal gray",
    "budget_cad": 1500,
    "max_results": 5
  }'
```

**Response:**
```json
[
  {
    "product_name": "Modern Sectional Sofa",
    "url": "https://www.article.com/product/...",
    "price": {"amount": 1299.00, "currency": "CAD"},
    "similarity_score": 0.92,
    "match_notes": "Excellent match - dimensions within 5%"
  }
]
```

---

### 10. Product Analysis

**Endpoint**: `POST /sourcing/product-analyze`

Analyze single product URL for detailed info.

```bash
curl -X POST http://localhost:8000/api/v1/sourcing/product-analyze \
  -H "Content-Type: application/json" \
  -d '{
    "url": "https://www.wayfair.com/furniture/pdp/...",
    "extract_fields": ["name", "price", "dimensions", "reviews"]
  }'
```

---

**Last Updated**: December 17, 2025  
**Version**: 1.1 (Phase 1 + 2 Complete)
