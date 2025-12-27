# Cost Estimator V2: Research-Based Prompt Engineering

## 📋 Overview

The Cost Estimator V2 system represents a complete rewrite of the cost estimation functionality, built from the ground up using professional construction estimating methodologies and AI prompt engineering best practices.

### Key Improvements Over V1

| Aspect | V1 (Old) | V2 (Research-Based) |
|--------|----------|---------------------|
| **Spatial Measurement** | Generic estimation | Reference object database with 40+ objects, scale factor calculation |
| **Cost Tiers** | Single estimate | Budget/Mid-Range/Premium with material-specific pricing |
| **Regional Pricing** | US-only | Auto-adjusts for BC, West Coast, Northeast, Midwest (12 regions) |
| **Customer Segmentation** | Generic | Detects DIY/Homeowner/Contractor, adapts output format |
| **Waste Factors** | Fixed 10% | Material-specific (tile 15%, lumber 12%, paint 10%, etc.) |
| **Hazard Detection** | Basic warnings | 25+ hazard indicators with severity levels (CRITICAL/HIGH/MEDIUM/LOW) |
| **Project Taxonomy** | Limited categories | 150+ project types across 5 complexity levels (L1-L5) |
| **Prompt Structure** | Inline string | Centralized config with 8-phase analysis protocol |
| **Output Format** | Markdown-prone | Forced JSON with `response_mime_type="application/json"` |

---

## 🔬 Research Foundation

### 1. Professional Estimating Standards

**Sources**: RSMeans, Procore, PlanSwift, Construction Industry Institute

**Key Takeaways**:
- Material takeoffs require verifiable reference objects for scale
- Waste factors vary by material type and installation complexity
- Cost estimates should provide ranges (low/high) not single numbers
- Hazard identification must precede cost estimation
- Regional multipliers critical for accurate pricing

**Implementation**:
```python
# Reference Object Database (40+ objects)
REFERENCE_OBJECTS = {
    "kitchen": {
        "counter_height": {"height": 36, "unit": "inches", "reliability": "high"},
        "base_cabinet_height": {"height": 36, "depth": 24, "unit": "inches", "reliability": "high"},
        ...
    }
}

# Material-Specific Waste Factors
WASTE_FACTORS = {
    "tile": {"factor": 0.15, "range": "15-20%", "notes": "Add 20% for diagonal patterns"},
    "lumber": {"factor": 0.12, "range": "10-15%", "notes": "Add 15% for complex framing"},
    ...
}
```

### 2. Computer Vision Estimating

**Sources**: PlanSwift digital takeoff software, Autodesk Quantity Takeoff

**Key Takeaways**:
- Pixels-to-inches conversion requires visible reference anchor
- Measurement confidence scoring essential (HIGH/MEDIUM/LOW)
- Perspective distortion >15° angle significantly reduces accuracy
- Multi-image cross-referencing improves accuracy

**Implementation**:
```python
# Scale Factor Calculation Protocol
"""
STEP 1: Identify reference anchor (e.g., standard door = 80" height)
STEP 2: Measure pixel dimension (e.g., 450 pixels)
STEP 3: Calculate PPI = 450px ÷ 80" = 5.625 pixels/inch
STEP 4: Measure project area in pixels, divide by PPI
STEP 5: Apply obstacle deduction (15%) and perimeter waste (+10%)
"""
```

### 3. AI Structured Output Best Practices

**Sources**: Google Gemini API documentation, Gemini 3 structured output examples

**Key Takeaways**:
- Use `response_mime_type="application/json"` to force JSON
- Provide explicit JSON schema with type constraints
- Temperature 0.2-0.3 for deterministic output
- Max tokens 8192 for comprehensive estimates
- Include validation checklist in prompt

**Implementation**:
```python
# Gemini Configuration
generation_config=genai.types.GenerationConfig(
    temperature=0.2,  # Low for deterministic results
    max_output_tokens=8192,  # Large budget for detailed estimates
    response_mime_type="application/json",  # Force JSON
)
```

### 4. Customer Segment Adaptation

**Sources**: Construction industry surveys (CII, Procore), user research

**Key Takeaways**:
- DIY users need tool lists, YouTube links, safety emphasis
- Homeowners want DIY vs. Pro comparisons, ROI analysis
- Contractors require SKU-level detail, disposal quantification

**Implementation**:
```python
CUSTOMER_SEGMENTS = {
    "diy_enthusiast": {
        "detection_keywords": ["I want to", "my weekend project", "how do I"],
        "focus_areas": ["tool lists", "safety warnings", "YouTube tutorials"],
        "waste_factor_multiplier": 1.15,  # Extra margin for learning curve
    },
    "homeowner": {
        "detection_keywords": ["get quotes", "should I hire", "best value"],
        "focus_areas": ["cost/sq ft", "ROI", "DIY vs Pro"],
        "default_tier": "mid_range",
    },
    "contractor": {
        "detection_keywords": ["BOM", "takeoff", "client", "bid"],
        "focus_areas": ["material specs", "labor hours", "disposal"],
        "default_tier": "all_tiers",
    },
}
```

---

## 🏗️ Architecture

### System Components

```
┌─────────────────────────────────────────────────────────┐
│           Frontend (Cost Estimator Workflow)            │
│  - User inputs: description, images, location           │
│  - API request to /api/v1/workflows/cost-estimator      │
└─────────────────┬───────────────────────────────────────┘
                  │
                  ▼
┌─────────────────────────────────────────────────────────┐
│     workflows_router.py (FastAPI Endpoint)              │
│  - Validates CostEstimatorRequest                       │
│  - Decodes base64 images                                │
│  - Calls cost_estimator_service_v2                      │
└─────────────────┬───────────────────────────────────────┘
                  │
                  ▼
┌─────────────────────────────────────────────────────────┐
│   cost_estimator_service_v2.py (Service Layer)          │
│  - Loads images (PIL)                                   │
│  - Builds prompt from centralized config                │
│  - Calls Gemini 2.5 Flash with vision                   │
│  - Validates/enriches response                          │
└─────────────────┬───────────────────────────────────────┘
                  │
                  ▼
┌─────────────────────────────────────────────────────────┐
│  cost_estimator_prompts.py (Prompt Configuration)       │
│  - Reference object database                            │
│  - Regional pricing logic                               │
│  - Waste factors table                                  │
│  - 8-phase analysis protocol                            │
│  - JSON schema definition                               │
│  - Quality validation checklist                         │
└─────────────────┬───────────────────────────────────────┘
                  │
                  ▼
┌─────────────────────────────────────────────────────────┐
│          Gemini 2.5 Flash API (Google)                  │
│  - Multimodal input (text + images)                     │
│  - Structured JSON output                               │
│  - Max 8192 tokens                                      │
└─────────────────┬───────────────────────────────────────┘
                  │
                  ▼
┌─────────────────────────────────────────────────────────┐
│         JSON Response → Frontend/PDF Generator          │
│  - Spatial analysis with measurements                   │
│  - Material takeoff with 3 tiers                        │
│  - Labor costs (DIY vs Pro)                             │
│  - Tool costs (purchase vs rental)                      │
│  - Safety observations with hazards                     │
│  - Location-specific product search queries             │
└─────────────────────────────────────────────────────────┘
```

---

## 📐 8-Phase Analysis Protocol

### Phase 1: Spatial Metrology
**Purpose**: Calculate project dimensions from images using reference objects

**Process**:
1. Identify highest-priority reference object (Priority 1: tape measure, Priority 2: standard building element, Priority 3: household item)
2. Calculate scale factor (PPI = pixel dimension ÷ real dimension)
3. Measure project area in pixels, convert to square footage
4. Apply obstacle deduction (15% for windows/doors)
5. Add perimeter waste (10% for intricate cuts)
6. Assign confidence score (HIGH/MEDIUM/LOW)

**Output Fields**:
```json
{
  "spatial_analysis": {
    "reference_anchor_used": "Standard interior door: 80 inches height",
    "anchor_pixel_measurement": "450 pixels",
    "scale_factor": "5.625 pixels/inch",
    "dimensions": {
      "length": "8 ft 4 in",
      "width": "3 ft 2 in",
      "total_area": "26.7 sq ft",
      "calculation_notes": "Deducted 15% for window (4 sq ft), added 10% perimeter waste"
    }
  }
}
```

### Phase 2: Material Quantification
**Purpose**: Calculate material quantities with appropriate waste factors

**Process**:
1. Analyze surface condition (bare/stable/demo-required)
2. Select primary and secondary materials
3. Apply material-specific waste factor from database
4. Price all three tiers (Budget/Mid-Range/Premium)
5. Apply regional multiplier if location provided

**Output Fields**:
```json
{
  "material_takeoff": [
    {
      "item_category": "Surface",
      "item_name": "Porcelain floor tile",
      "specifications": "12×24, matte finish",
      "quantity_base": "32.0 sq ft",
      "waste_factor_applied": "15%",
      "quantity_with_waste": "36.8 sq ft",
      "budget_unit_cost": 2.50,
      "mid_range_unit_cost": 4.50,
      "premium_unit_cost": 8.00
    }
  ]
}
```

### Phase 3: Hazard Detection
**Purpose**: Identify safety issues before cost estimation

**Process**:
1. Scan image for visual indicators (mold, water stains, exposed wires, etc.)
2. Classify severity (CRITICAL/HIGH/MEDIUM/LOW)
3. Provide recommended action for each hazard
4. Include testing recommendations (lead paint, asbestos, etc.)

**Hazard Database**: 25+ indicators across 3 severity categories

### Phase 4: Customer Segment Adaptation
**Purpose**: Tailor output to user type

**Detection**: Analyze project description language for keywords
- DIY: "I want to", "weekend project", "how do I"
- Homeowner: "get quotes", "should I hire", "best value"
- Contractor: "BOM", "takeoff", "client", "bid"

**Adaptation**:
- **DIY**: Tool purchase/rental analysis, YouTube tutorial links, safety emphasis, extra waste margin
- **Homeowner**: DIY vs. Pro cost comparison, ROI analysis, contractor hiring tips
- **Contractor**: All tiers, SKU suggestions, labor hour estimates, disposal quantification

### Phase 5: Regional Pricing
**Purpose**: Adjust costs for geographic location

**Regions Supported**: 12 regions with specific multipliers
- BC, Canada: 1.15x materials, 15-18% labor premium
- West Coast (CA/WA/OR): 1.08-1.10x materials
- Northeast (NY/MA/CT): 1.08x materials
- Default (US National Avg): 1.00x materials

**Output**: Location-specific retailer suggestions (Home Depot Canada, RONA, Windsor Plywood, etc.)

### Phase 6: Labor & Tools
**Purpose**: Calculate DIY time vs. professional costs

**DIY Assessment**:
- Estimated hours based on project complexity
- Skill level required (beginner/intermediate/advanced)
- Learning curve description
- Tool requirements (basic vs. specialty)

**Professional Assessment**:
- Typical hourly rate by trade
- Estimated hours
- Cost range (low/high)
- Contractor type needed

### Phase 7: Compliance & Permits
**Purpose**: Identify permit requirements

**Logic**:
- L1-L2 (DIY-Friendly): Usually no permit
- L3+ (Pro-Assisted): Permit likely required
- Specific triggers: Electrical panel changes, structural modifications, gas line work, plumbing rough-in

### Phase 8: Output Validation
**Purpose**: Ensure JSON completeness

**Quality Checklist** (13 validation points):
- ☐ Reference anchor explicitly named with pixel measurement
- ☐ Scale factor calculation shown
- ☐ Waste factors applied correctly
- ☐ All three cost tiers populated
- ☐ 3+ location-specific product search queries
- ☐ Hazards flagged with severity
- ☐ Permit requirement assessed
- ☐ Skill level aligns with complexity
- ☐ Tools list complete (basic vs. specialty)
- ☐ Timeline realistic for segment
- ☐ Mandatory disclaimer present
- ☐ Regional pricing applied (if location provided)
- ☐ Customer segment detected

---

## 📊 JSON Schema

### Complete Output Structure

```json
{
  "project_summary": {
    "project_type": "Kitchen Backsplash Installation",
    "room_type": "Kitchen",
    "complexity_level": "L2_ADVANCED_DIY",
    "confidence_level": "HIGH",
    "image_limitations": null
  },
  
  "spatial_analysis": {
    "reference_anchor_used": "Counter height: 36 inches",
    "anchor_pixel_measurement": "225 pixels",
    "scale_factor": "6.25 pixels/inch",
    "dimensions": {
      "length": "8 ft 4 in",
      "width": "2 ft 6 in",
      "total_area": "20.8 sq ft",
      "calculation_notes": "Measured wall area minus window (3.5 sq ft), added 10% perimeter waste"
    }
  },
  
  "material_takeoff": [
    {
      "item_category": "Surface",
      "item_name": "Subway tile (3x6 ceramic)",
      "specifications": "Glossy white, standard grade",
      "quantity_base": "20.8 sq ft",
      "waste_factor_applied": "15%",
      "quantity_with_waste": "23.9 sq ft",
      "purpose": "Field tile for backsplash",
      "budget_unit_cost": 2.50,
      "mid_range_unit_cost": 4.00,
      "premium_unit_cost": 7.50
    }
  ],
  
  "cost_estimates": {
    "budget": {
      "material_total": "$187.50",
      "price_per_unit": "$9.02/sq ft",
      "regional_multiplier_applied": "1.0x (US National Average)"
    },
    "mid_range": {
      "material_total": "$312.00",
      "price_per_unit": "$15.00/sq ft"
    },
    "premium": {
      "material_total": "$585.00",
      "price_per_unit": "$28.13/sq ft"
    }
  },
  
  "labor_costs": {
    "diy_option": {
      "estimated_hours": 12,
      "skill_level_required": "intermediate",
      "time_commitment": "2-3 weekends",
      "difficulty_rating": "3/5 - requires tile cutting and level layout",
      "learning_curve": "Moderate - watch tutorials for thinset mixing and grout application"
    },
    "professional_option": {
      "estimated_cost_low": 400.0,
      "estimated_cost_high": 800.0,
      "typical_hourly_rate": 75.0,
      "estimated_hours": 6.0,
      "contractor_type": "Licensed tile installer"
    },
    "cost_comparison": {
      "diy_savings": 600.0,
      "diy_savings_percentage": 60.0,
      "recommendation": "Good DIY project for intermediate skill level with proper tools"
    }
  },
  
  "tool_costs": {
    "required_tools": [
      {
        "tool_name": "Tile wet saw",
        "purchase_cost": 150.0,
        "rental_cost_per_day": 45.0,
        "rental_recommended": true,
        "already_owned_likely": false,
        "notes": "Rental recommended for one-time projects"
      }
    ],
    "total_tool_cost": {
      "purchase_all": 285.0,
      "rental_recommended": 135.0,
      "assuming_basic_tools": 135.0
    },
    "basic_tools_assumed": ["Drill", "Tape measure", "Level", "Trowel"],
    "specialty_tools_needed": ["Tile wet saw", "Tile spacers", "Grout float"]
  },
  
  "additional_costs": {
    "permits_and_fees": [],
    "disposal_and_cleanup": {"low": 0.0, "high": 50.0},
    "delivery_and_shipping": {"low": 0.0, "high": 75.0},
    "contingency": {"low": 50.0, "high": 100.0}
  },
  
  "total_project_cost": {
    "budget_diy": {"low": 375.0, "high": 550.0, "currency": "USD"},
    "budget_professional": {"low": 775.0, "high": 1350.0, "currency": "USD"},
    "mid_range_professional": {"low": 900.0, "high": 1500.0, "currency": "USD"},
    "premium_professional": {"low": 1200.0, "high": 2000.0, "currency": "USD"}
  },
  
  "timeline_estimate": {
    "diy": "2-3 weekends (12-15 hours total)",
    "professional": "1-2 days",
    "factors_affecting_timeline": ["Material delivery time", "Tile adhesive curing (24 hours)", "Grout curing (48 hours)"]
  },
  
  "product_sourcing": {
    "search_queries": [
      "3x6 white subway tile Home Depot [City]",
      "thinset mortar Lowe's [City]",
      "tile wet saw rental [City]"
    ],
    "suggested_retailers": "Home Depot, Lowe's, Floor & Decor",
    "online_options": ["TileBar.com", "BuildDirect.com"]
  },
  
  "safety_observations": {
    "immediate_hazards": [],
    "potential_issues": ["Ensure electrical outlets are de-energized before tiling around them"],
    "testing_recommended": [],
    "ppe_required": ["Safety glasses", "Work gloves", "Dust mask for cutting"]
  },
  
  "alternatives": [
    {
      "material_substitution": "Peel-and-stick tile instead of traditional ceramic",
      "cost_savings": "-$4.50/sq ft materials, -$400 labor",
      "trade_offs": "Less durable, may not last 10+ years, not heat-resistant behind stove",
      "recommended_for": "DIY beginners, renters, temporary updates"
    }
  ],
  
  "observations": {
    "visible_conditions": ["Drywall in good condition", "No visible water damage", "Electrical outlets present"],
    "image_quality": "Good - orthogonal view with clear reference anchor (counter height)",
    "recommended_next_steps": [
      "Measure on-site to verify dimensions before purchasing",
      "Get 3 contractor quotes for comparison",
      "Watch DIY tutorials on tile layout and cutting"
    ],
    "accuracy_disclaimer": "This is a preliminary visual estimate based on image analysis. All measurements have ±10% accuracy for HIGH confidence estimates. Professional on-site measurement REQUIRED before purchasing materials. Labor costs, permits, and unforeseen conditions may vary significantly. Verify all local building codes and material compatibility."
  }
}
```

---

## 🚀 Usage

### API Request Example

```bash
POST /api/v1/workflows/cost-estimator
Content-Type: application/json

{
  "project_description": "Install ceramic tile backsplash in kitchen behind stove and sink",
  "project_scope": "Approximately 8 feet wide, 2 feet tall, standard subway tile pattern",
  "user_location": "Vancouver, BC",
  "image_base64": "<base64-encoded-image>",
  "custom_prompt": "Budget under $500, prefer Home Depot materials",
  "include_visuals": true
}
```

### Python Client Example

```python
import base64
import requests

# Load image
with open("kitchen_wall.jpg", "rb") as f:
    image_b64 = base64.b64encode(f.read()).decode()

# Request
response = requests.post(
    "http://localhost:8000/api/v1/workflows/cost-estimator",
    json={
        "project_description": "Install ceramic tile backsplash",
        "user_location": "Vancouver, BC",
        "image_base64": image_b64
    }
)

# Parse response
if response.json()["success"]:
    report = response.json()["report"]
    print(f"Total Cost (Budget DIY): {report['total_project_cost']['budget_diy']}")
    print(f"Spatial Analysis: {report['spatial_analysis']['dimensions']['total_area']}")
else:
    print(f"Error: {response.json()['error']}")
```

---

## 🧪 Testing

### Test Coverage

| Test Type | Coverage |
|-----------|----------|
| Unit Tests | Prompt building, regional pricing logic, waste factor application |
| Integration Tests | End-to-end API calls with sample images |
| Validation Tests | JSON schema compliance, required fields present |
| Edge Case Tests | No images, no location, low confidence scenarios |

### Manual Testing Checklist

- [ ] Upload kitchen backsplash image → Verify scale factor calculation
- [ ] Test with BC location → Verify 1.15x multiplier applied
- [ ] Test with no images → Verify fallback estimates generated
- [ ] Test with poor image quality → Verify LOW confidence flagged
- [ ] Verify hazard detection (mold, water stains, etc.)
- [ ] Verify customer segment detection (DIY keywords → DIY-focused output)
- [ ] Verify 3 tiers populated (Budget/Mid/Premium)
- [ ] Verify product search queries include location
- [ ] Verify mandatory disclaimer present

---

## 📈 Performance Metrics

### Gemini 2.5 Flash Configuration

```python
temperature=0.2         # Low for deterministic output
max_output_tokens=8192  # Large budget for comprehensive reports
response_mime_type="application/json"  # Force JSON output
```

### Typical Response Times

- **Without images**: 2-3 seconds
- **With 1 image (vision)**: 5-8 seconds
- **With 3 images (vision)**: 10-15 seconds

### Cost Optimization

- Context caching not yet implemented (future enhancement)
- Estimated cost per request: $0.02-0.05 (vision + generation)
- Annual cost at 10,000 requests: ~$300-500

---

## 🔮 Future Enhancements

1. **Context Caching**: Cache reference object database, regional pricing, waste factors (97% cost reduction on repeated requests)
2. **A2A Retailer Integration**: Real-time pricing from Home Depot/Lowe's APIs
3. **3D Visualization**: Generate floor plan or elevation view from measurements
4. **Historical Data Learning**: Learn from completed projects to improve accuracy
5. **Multi-Room Projects**: Break down complex whole-house renovations
6. **Permit Application Assistance**: Generate permit forms based on project details
7. **Contractor Matching**: Recommend local contractors based on project type
8. **Material Substitution Engine**: Suggest eco-friendly or cost-saving alternatives

---

## 📚 References

### Research Sources

1. **RSMeans Data**: Industry-standard cost estimation database (Gordian)
2. **Procore Research**: Construction management best practices
3. **PlanSwift Documentation**: Digital takeoff software methodology
4. **Google Gemini API Docs**: Structured output, vision models, prompt engineering
5. **Construction Industry Institute (CII)**: Best practices for estimating accuracy
6. **Home Depot/Lowe's Pricing Data**: Retail material cost benchmarks (2024-2025)

### Code Documentation

- **[cost_estimator_prompts.py](backend/prompt_configs/cost_estimator_prompts.py)**: Complete prompt system with 600+ lines
- **[cost_estimator_service_v2.py](backend/services/cost_estimator_service_v2.py)**: Service implementation
- **[workflows_router.py](backend/api/workflows_router.py)**: API endpoint (line 731-800)

---

**Last Updated**: December 20, 2025  
**Version**: 2.0.0 (Research-Based Rewrite)  
**Author**: HomeView AI Development Team
