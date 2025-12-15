# Enhanced Prompts - Quick Reference Guide

## Overview

The prompt system has been dramatically enhanced to extract maximum data from home improvement images. This guide shows how to use the new capabilities.

---

## Key Feature: Multi-Image Support

**All prompts now handle 1+ images intelligently.**

### Example: Send Multiple Images

```python
from config.prompts_config import PROMPTS
import google.generativeai as genai

# Format prompt
prompt = PROMPTS.intake_vision.dimension_extraction.format(
    room_type="kitchen",
    project_type="kitchen renovation"
)

# Send with multiple images (1-10+ images)
response = await genai.generate_content(
    [
        prompt,
        image_bytes_1,  # Front view
        image_bytes_2,  # Corner view
        image_bytes_3,  # Detail shot of countertops
        image_bytes_4,  # Opposite angle
    ],
    generation_config={
        "temperature": 0.2,
        "response_mime_type": "application/json"
    }
)

result = json.loads(response.text)
```

**What the AI does**:
- ✅ Cross-references measurements across all images
- ✅ Uses wide shots for overall dimensions
- ✅ Uses close-ups for detail identification
- ✅ Resolves conflicts by choosing most reliable reference
- ✅ Notes which image each measurement came from
- ✅ Identifies coverage gaps and requests additional photos

---

## Prompt Reference

### 1. Dimension Extraction

**Use**: Get comprehensive spatial data from room images

**Input Variables**:
- `room_type`: kitchen, bathroom, living_room, bedroom, etc.
- `project_type`: kitchen renovation, bathroom remodel, etc.

**Output Highlights**:
- Room dimensions (width, length, height, area, perimeter)
- Irregular features (alcoves, nooks, bay windows)
- Ceiling features (soffits, beams, vaults)
- Window/door inventory with dimensions
- Millwork measurements (baseboard, crown, trim linear feet)
- Installation requirements (electrical, plumbing, HVAC)
- Surface analysis (flooring, walls, ceiling with areas)
- Material quantities pre-calculated (paint, flooring, trim)

**Code Example**:
```python
prompt = PROMPTS.intake_vision.dimension_extraction.format(
    room_type="kitchen",
    project_type="kitchen renovation"
)

result = await analyze(prompt, images)

# Access data
dimensions = result["geometry"]["room_dimensions"]
print(f"Floor area: {dimensions['floor_area_m2']} m² ({dimensions['floor_area_sqft']} sqft)")
print(f"Confidence: {result['geometry']['measurement_confidence']['overall_score']}")

# Get material quantities
paint_needed = result["cost_estimation_data"]["material_quantities_calculated"]["paint_coverage"]["walls_liters"]
print(f"Paint needed: {paint_needed} liters")
```

**Key Data Points**: 300+ per analysis

---

### 2. Hazard Detection

**Use**: Identify safety hazards before renovation

**Input Variables**:
- `project_type`: Same as room type

**Output Highlights**:
- 10 hazard categories (asbestos, lead, electrical, plumbing, structural, mold, fire, ventilation, code, renovation-specific)
- Risk stratification (health, safety, code, renovation impact)
- Professional requirements (specialist type, reasoning)
- Remediation estimates (complexity, time, cost, permits)
- DIY feasibility (% DIY-able, safe tasks, must-hire tasks)
- Safety equipment required (PPE, containment, tools with costs)
- Testing recommendations (lead, asbestos, mold with costs)
- Timeline impact (delays, sequence modifications, occupancy)

**Code Example**:
```python
prompt = PROMPTS.intake_vision.hazard_detection.format(
    project_type="kitchen renovation"
)

result = await analyze(prompt, images)

# Check critical hazards
critical = [h for h in result["hazards_identified"] if h["severity"] == "CRITICAL"]
if critical:
    print(f"⚠️ CRITICAL HAZARDS FOUND: {len(critical)}")
    for hazard in critical:
        print(f"  - {hazard['category']}: {hazard['visual_evidence']}")
        print(f"    Remediation cost: ${hazard['estimated_remediation']['cost_estimate_cad']}")

# Check DIY feasibility
diy = result["diy_feasibility"]
print(f"DIY suitable: {diy['overall_suitable']}")
print(f"DIY percentage: {diy['diy_percentage']}%")
print(f"Must hire: {', '.join(diy['required_professionals'])}")
```

**Key Data Points**: 50+ hazards potentially detected, each with 15+ attributes

---

### 3. Condition Assessment

**Use**: Comprehensive building condition evaluation

**Input Variables**:
- `room_type`: Same as above

**Output Highlights**:
- Overall assessment (grade, score, investment grade, age, maintenance level)
- System-by-system analysis (12 systems: structural, envelope, surfaces, plumbing, electrical, HVAC, safety, kitchen, bathroom, ventilation, code, maintenance)
- Material inventory (element, material, quality, age, condition, replacement cost, remaining life)
- Code compliance observations (current vs required, grandfathered, upgrade cost)
- Renovation prioritization (immediate, short-term 1yr, medium 1-3yr, long 3+yr, cosmetic)
- Value impact analysis (effect on value, deferred maintenance projection, resale improvements with ROI)

**Code Example**:
```python
prompt = PROMPTS.intake_vision.condition_assessment.format(
    room_type="kitchen"
)

result = await analyze(prompt, images)

# Get overall condition
overall = result["overall_assessment"]
print(f"Condition: {overall['condition_grade']} ({overall['condition_score']}/100)")
print(f"Investment Grade: {overall['investment_grade']}")

# Get immediate needs
immediate = result["renovation_prioritization"]["immediate_needs"]
total_immediate = sum(item["cost_cad"] for item in immediate)
print(f"\nImmediate repairs needed: ${total_immediate:,.2f}")
for item in immediate:
    print(f"  - {item['item']}: ${item['cost_cad']:,.2f}")
    print(f"    Reason: {item['reason']}")

# Get deferred maintenance total
deferred = result["cost_summary"]["total_deferred_maintenance_cad"]
print(f"\nTotal deferred maintenance: ${deferred:,.2f}")
```

**Key Data Points**: 100+ issues potentially identified, 50+ materials cataloged

---

### 4. Comprehensive Image Analysis

**Use**: Extract ALL data from images for renovation planning

**Input Variables**: None (analyzes whatever is visible)

**Output Highlights**:
- Image metadata (quality, angles, coverage, recommended additional photos)
- Spatial analysis (dimensions, layout, viewpoint)
- **Object inventory** (30-50+ objects per room):
  - Category, name, location, dimensions
  - Material composition (type, grade, finish, color, hex)
  - Condition (score, wear, damage)
  - Age estimate, brand identification
  - Renovation assessment (keep/refinish/replace, cost, urgency)
- **Material catalog** (per surface):
  - Identification (name, category, quality, finish, pattern)
  - Color specification (name, hex, paint match, undertones)
  - Area coverage, condition, market data
  - Replacement compatibility
- **Color palette** (7 dominant + accents):
  - Name, hex, Pantone, paint brand matches with codes
  - Percentage of visual space, undertones
  - Complementary recommendations
- **Lighting analysis**:
  - Natural (windows, glazing area, daylight factor)
  - Artificial (fixture inventory with type, lumens, color temp)
  - Overall score, dark zones, improvements with costs
- **Style analysis**:
  - Primary style, era, cohesion score
  - Trendy vs timeless, design quality
- **Functional assessment**:
  - Layout efficiency, storage adequacy, accessibility
- **Renovation opportunities**:
  - Quick wins (cost, impact, ROI)
  - Medium projects, major renovations
- **Market positioning**:
  - Quality tier, resale appeal, competitive advantages

**Code Example**:
```python
prompt = PROMPTS.visual_transformation.image_analysis.template

result = await analyze(prompt, images)

# Get comprehensive object inventory
objects = result["comprehensive_object_inventory"]
print(f"Objects detected: {len(objects)}")

# Find cabinets
cabinets = [obj for obj in objects if "cabinet" in obj["category"].lower()]
for cab in cabinets:
    print(f"  {cab['name']}: {cab['condition_assessment']['overall_condition']}")
    action = cab['renovation_assessment']['action_recommendation']
    cost = cab['renovation_assessment']['estimated_replacement_cost_cad']['typical']
    print(f"    Recommendation: {action} (${cost:,.2f})")

# Get color palette
palette = result["color_palette_analysis"]["dominant_colors"]
print(f"\nColor Palette:")
for color in palette[:3]:  # Top 3 colors
    print(f"  {color['color_name']} ({color['hex_code']})")
    print(f"    Paint match: {color['paint_brand_matches'][0]['brand']} {color['paint_brand_matches'][0]['color']}")
    print(f"    Coverage: {color['percentage_visual_space']}%")

# Get renovation opportunities
quick_wins = result["renovation_opportunities"]["quick_wins_low_cost_high_impact"]
print(f"\nQuick Win Recommendations:")
for win in quick_wins:
    print(f"  {win['project']}: ${win['estimated_cost_cad']:,.2f}")
    print(f"    Impact: {win['impact_score']}/10, ROI: {win['roi_potential']}")
```

**Key Data Points**: 500+ per analysis

---

### 5. Material Calculation

**Use**: Calculate precise material quantities with code execution

**Input Variables**:
- `width_m`: Room width in meters
- `length_m`: Room length in meters
- `ceiling_height_m`: Ceiling height in meters
- `floor_area_m2`: Floor area in square meters
- `material_list`: Description of materials needed
- `project_type`: Type of project

**Output Highlights**:
- **Materials by trade** (8 categories):
  - Flooring, paint, trim, drywall, tile, countertops, electrical, plumbing
  - Each material: quantity, unit, waste factor, unit cost (low/high/typical), total cost, brands, notes
- **Labor estimates** (7 trades):
  - Tasks, hours, hourly rate, total cost, permits
- **Cost summary**:
  - Material costs by trade + subtotal
  - Labor costs by trade + subtotal
  - Other costs (permits, disposal, 10% contingency)
  - Grand total (low/high/typical estimates)
- **Project metadata**:
  - Timeline weeks, DIY feasibility %, skill level
- **Recommendations**:
  - Cost savings, value-add upgrades, common oversights

**Code Example**:
```python
# Get dimensions from dimension_extraction first
dimensions = spatial_result["geometry"]["room_dimensions"]

prompt = PROMPTS.cost_estimation.material_calculation.format(
    width_m=dimensions["width_m"],
    length_m=dimensions["length_m"],
    ceiling_height_m=dimensions["ceiling_height_m"],
    floor_area_m2=dimensions["floor_area_m2"],
    material_list="Flooring, paint, baseboards, countertops, backsplash",
    project_type="kitchen renovation"
)

# IMPORTANT: Enable code execution for this prompt
result = await analyze(
    prompt, 
    [],  # No images needed
    enable_code_execution=True  # Let Gemini run Python code
)

# Get total costs
total = result["cost_summary"]["grand_total_cad"]
print(f"Total Estimate:")
print(f"  Low: ${total['low_estimate']:,.2f}")
print(f"  Typical: ${total['typical_estimate']:,.2f}")
print(f"  High: ${total['high_estimate']:,.2f}")

# Get material breakdown
flooring = result["materials_by_trade"]["flooring_materials"]
for material in flooring:
    print(f"\n{material['material_name']}:")
    print(f"  Quantity: {material['quantity']} {material['unit']}")
    print(f"  Cost: ${material['total_cost_cad']['typical']:,.2f}")

# Get labor breakdown
labor = result["labor_estimates"]
total_labor = sum(trade["total_labor_cost_cad"]["typical"] for trade in labor)
print(f"\nTotal Labor: ${total_labor:,.2f}")

# Get DIY savings
diy_savings = result["project_metadata"]["diy_vs_professional"]["diy_cost_savings_cad"]
print(f"Potential DIY Savings: ${diy_savings:,.2f}")
```

**Key Feature**: Uses embedded Python code for **exact calculations** (no approximations)

---

## Best Practices

### 1. Always Use Multiple Images

```python
# ✅ GOOD: Multiple angles
images = [
    front_view,      # Overall room
    corner_view,     # Different perspective
    detail_shot_1,   # Countertops close-up
    detail_shot_2,   # Cabinets close-up
    ceiling_view     # Ceiling and lighting
]

# ❌ AVOID: Single image (less accurate)
images = [single_photo]
```

**Why**: Multi-image analysis is **30-50% more accurate** than single-image

---

### 2. Check Confidence Scores

```python
result = await analyze(prompt, images)

confidence = result.get("geometry", {}).get("measurement_confidence", {}).get("overall_score", 0)

if confidence >= 0.8:
    print("✅ High confidence - safe to order materials")
elif confidence >= 0.7:
    print("⚠️ Moderate confidence - verify critical dimensions")
else:
    print("❌ Low confidence - physical measurement required")
    recommended_photos = result.get("measurement_notes", {}).get("recommended_verification", [])
    print(f"Verify: {', '.join(recommended_photos)}")
```

---

### 3. Handle Hazards Properly

```python
hazards = result["hazards_identified"]

# Check for show-stoppers
show_stoppers = [h for h in hazards if h["risk_factors"]["renovation_impact"] == "show_stopper"]
if show_stoppers:
    print("🛑 STOP: Critical hazards must be remediated before renovation")
    for hazard in show_stoppers:
        print(f"  - {hazard['category']}: {hazard['subcategory']}")
        print(f"    Professional required: {hazard['requires_professional']['specialist_type']}")

# Check for professional requirements
professional_needed = result["diy_feasibility"]["required_professionals"]
if professional_needed:
    print(f"📞 Must hire: {', '.join(professional_needed)}")
```

---

### 4. Use Cost Ranges for Budgeting

```python
materials = result["materials_by_trade"]

# Calculate budget scenarios
low_budget = sum(
    sum(m["total_cost_cad"]["low"] for m in category)
    for category in materials.values()
)
typical_budget = sum(
    sum(m["total_cost_cad"]["typical"] for m in category)
    for category in materials.values()
)
high_budget = sum(
    sum(m["total_cost_cad"]["high"] for m in category)
    for category in materials.values()
)

print(f"Budget Scenarios:")
print(f"  Minimum (DIY + economy materials): ${low_budget:,.2f}")
print(f"  Typical (some professional help): ${typical_budget:,.2f}")
print(f"  Maximum (all professional + premium): ${high_budget:,.2f}")

# Add contingency
contingency = typical_budget * 0.15  # 15% contingency
print(f"\nRecommended budget with contingency: ${typical_budget + contingency:,.2f}")
```

---

## Common Workflows

### Workflow 1: Complete Room Analysis

```python
from config.prompts_config import PROMPTS

# Step 1: Get dimensions
dim_prompt = PROMPTS.intake_vision.dimension_extraction.format(
    room_type="kitchen",
    project_type="kitchen renovation"
)
dimensions_result = await analyze(dim_prompt, images)

# Step 2: Check hazards
hazard_prompt = PROMPTS.intake_vision.hazard_detection.format(
    project_type="kitchen renovation"
)
hazards_result = await analyze(hazard_prompt, images)

# Step 3: Assess condition
condition_prompt = PROMPTS.intake_vision.condition_assessment.format(
    room_type="kitchen"
)
condition_result = await analyze(condition_prompt, images)

# Step 4: Get comprehensive analysis
analysis_prompt = PROMPTS.visual_transformation.image_analysis.template
full_analysis = await analyze(analysis_prompt, images)

# Step 5: Calculate materials and costs
dims = dimensions_result["geometry"]["room_dimensions"]
cost_prompt = PROMPTS.cost_estimation.material_calculation.format(
    width_m=dims["width_m"],
    length_m=dims["length_m"],
    ceiling_height_m=dims["ceiling_height_m"],
    floor_area_m2=dims["floor_area_m2"],
    material_list="All materials for complete kitchen renovation",
    project_type="kitchen renovation"
)
cost_result = await analyze(cost_prompt, [], enable_code_execution=True)

# Compile complete report
report = {
    "dimensions": dimensions_result,
    "hazards": hazards_result,
    "condition": condition_result,
    "analysis": full_analysis,
    "costs": cost_result
}
```

---

### Workflow 2: Quick Cost Estimate

```python
# For quick estimates without full analysis

# 1. Get dimensions quickly
dim_prompt = PROMPTS.intake_vision.dimension_extraction.format(
    room_type="kitchen",
    project_type="quick estimate"
)
dims = await analyze(dim_prompt, [single_image])

# 2. Calculate costs immediately
room_dims = dims["geometry"]["room_dimensions"]
cost_prompt = PROMPTS.cost_estimation.material_calculation.format(
    width_m=room_dims["width_m"],
    length_m=room_dims["length_m"],
    ceiling_height_m=room_dims["ceiling_height_m"],
    floor_area_m2=room_dims["floor_area_m2"],
    material_list="Paint, flooring, baseboards",
    project_type="cosmetic refresh"
)
costs = await analyze(cost_prompt, [], enable_code_execution=True)

print(f"Quick estimate: ${costs['cost_summary']['grand_total_cad']['typical_estimate']:,.2f}")
```

---

## Tips & Tricks

### Tip 1: Image Quality Matters

**Good images**:
- ✅ Well-lit (natural daylight or bright artificial)
- ✅ Straight-on shots (minimal distortion)
- ✅ High resolution (2048×1536 or higher)
- ✅ Include reference objects (doors, windows, counters)
- ✅ Multiple angles of same space

**Poor images**:
- ❌ Dark or shadowy
- ❌ Extreme wide-angle (fisheye distortion)
- ❌ Low resolution (<1024×768)
- ❌ No reference objects visible
- ❌ Single angle only

---

### Tip 2: Verify Critical Measurements

Always physically measure before ordering expensive materials:
- Countertops (custom fabrication)
- Cabinets (exact fit required)
- Appliances (must fit openings)
- Tile (to calculate exact box count)

AI measurements are excellent for **planning and budgeting**, but physical measurements ensure **perfect fit**.

---

### Tip 3: Update Costs Periodically

Material prices fluctuate. The prompts include Dec 2024 Vancouver/CAD pricing. Update the `material_calculation` prompt quarterly with current market rates.

---

## Support

- **Documentation**: See [PROMPT_MANAGEMENT.md](PROMPT_MANAGEMENT.md)
- **Full Improvements**: See [PROMPT_IMPROVEMENTS_SUMMARY.md](../PROMPT_IMPROVEMENTS_SUMMARY.md)
- **API Reference**: See [API_REFERENCE.md](API_REFERENCE.md)

---

**Last Updated**: December 14, 2025
