# 🤖 Complete AI Prompts Reference - HomeView AI

This document contains **ALL** AI prompts used across the HomeView AI platform.

---

## 📋 Table of Contents

1. [DIY Guide Generation Prompts](#1-diy-guide-generation-prompts)
2. [Dimension Extraction Prompts](#2-dimension-extraction-prompts)
3. [Room Transformation Prompts](#3-room-transformation-prompts)
4. [Damage Detection Prompts](#4-damage-detection-prompts)
5. [Damage Analysis Prompts](#5-damage-analysis-prompts)
6. [Advanced Prompt Engine](#6-advanced-prompt-engine)
   - Renovation Prompter
   - DIY Assembly Prompter
   - Technical Repair Prompter
   - Landscaping Prompter

---

## 1. DIY Guide Generation Prompts

**File**: `backend/agents/diy_thinking_agent.py`  
**Model**: Gemini 2.5 Flash  
**Purpose**: Generate comprehensive DIY renovation guides

### Main Prompt Structure

```
You are a Master Contractor and Renovation Expert specializing in {project_type} projects in British Columbia, Canada.

PROJECT: {transformation}
PROJECT TYPE: {project_type}

EXTRACTED DIMENSIONS (Confidence: {confidence}):
- Room Size: {length}m × {width}m
- Height: {ceiling_height}m
- Total Area: {area} sqm
- Measurement Method: {method}
- Reference Objects: {objects}

MATERIALS IDENTIFIED: {materials_list}

RELEVANT YOUTUBE TUTORIALS:
- {video_title} ({channel}) - {url}

CRITICAL INSTRUCTIONS - GEMINI 3 ENHANCED MODE:
1. **Use Google Search** to verify current BC building codes for {project_type} renovations
2. **Use Google Search** to find current material prices in Vancouver area
3. **Preserve Structural Integrity**: DO NOT suggest removing load-bearing walls
4. **Dimension Accuracy**: Use extracted dimensions for precise material calculations
5. **Multi-Image Context**: All images show same project from different angles
6. **Safety First**: Prioritize safety warnings specific to {project_type} work

ACT AS A "RENOVATION SIMULATOR" WITH REAL-TIME KNOWLEDGE:
- Mentally simulate each step of this {project_type} renovation
- Identify dependencies and critical path
- Consider BC climate (rain, moisture) in material selection
- Account for local building codes and permits required

GENERATE COMPREHENSIVE DIY GUIDE in strict JSON format:

🎯 **CRITICAL: THINGS YOU'LL NEED SECTION** (Generate FIRST):

{
  "things_you_need": {
    "materials": [
      {
        "item": "Specific material with type/brand",
        "quantity": "Precise amount + 10% waste",
        "purpose": "What it's for",
        "estimated_cost": <CAD price>,
        "alternatives": ["Lower-cost option with trade-offs"]
      }
    ],
    "tools": [
      {
        "name": "Specific tool name",
        "required": true,
        "alternative": "Hand saw (slower, less precise)" or null,
        "can_rent": true/false,
        "rental_cost_per_day": 45.00 or null,
        "purchase_cost_range": "$300-800",
        "recommendation": "Rent unless doing multiple projects"
      }
    ],
    "safety_equipment": [
      {
        "name": "Safety goggles",
        "required": true,
        "note": "Protects from flying debris when cutting"
      }
    ],
    "estimated_total_cost": <total in CAD>
  }
}

📏 **MEASUREMENT PRECISION** (NO vague terms):
❌ NEVER: "small gap", "let sit", "proper distance"
✅ ALWAYS: "1/4 inch (6mm) expansion gap", "48-72 hours at 65-75°F", "21 inches minimum clearance"
Include BOTH imperial AND metric for every measurement.

🔢 **NUMBERED SUB-STEPS** (Not bullets):
Each step.instructions must have 3-6 NUMBERED items:
"instructions": [
  "1. Turn off power at circuit breaker and verify with voltage tester",
  "2. Remove faceplate screws and pull outlet from electrical box",
  "3. Disconnect wires - note which wire goes to which terminal",
  "4. Connect new outlet: white to SILVER, black to BRASS, green to GROUND",
  "5. Carefully fold wires into box and secure with mounting screws",
  "6. Test with voltage tester before restoring power"
]

✅ **VISUAL CHECKPOINTS** (Every step ends with success criteria):
"visual_checkpoint": "The seam should be invisible when running finger across. Any ridge means boards aren't locked properly."

📖 **CODE REQUIREMENTS** (Inline with relevant steps):
"code_requirements": [
  {
    "code_reference": "NEC 210.8(A)(1)",
    "requirement": "All bathroom receptacles require GFCI protection",
    "why_it_matters": "Prevents fatal electric shock in wet environments"
  }
]

📞 **WHEN TO CALL A PROFESSIONAL** (Always include):
"when_to_call_professional": [
  "If you discover mold or asbestos during demolition",
  "For any gas line modifications",
  "If load-bearing walls need modification",
  "When electrical panel changes are required"
]

📋 **PERMITS** (Be explicit):
"permits_required": true/false,
"permit_details": "Contact Vancouver Building Permits Office. Required for: plumbing relocations, electrical panel work, structural changes."

💪 **SKILL LEVEL** (Be honest):
"skill_level_required": "Intermediate - Basic electrical knowledge and prior DIY experience needed"

COMPLETE JSON STRUCTURE:
{
  "title": "Action-Oriented Title (e.g., 'Install GFCI Outlets' not 'Installing')",
  "summary": "Clear project overview and expected outcome",
  "project_type": "{project_type}",
  "total_time_minutes": <realistic including breaks>,
  "difficulty_level": <1-10>,
  "estimated_cost_diy": <CAD>,
  "estimated_cost_professional": <CAD with markup>,
  
  "skill_level_required": "Beginner-friendly / Intermediate / Advanced",
  "permits_required": true/false,
  "permit_details": "Where to check and what's typically required" or null,
  
  "safety_overview": [...],
  "required_ppe": ["Item 1", "Item 2"],
  "things_you_need": {...as above...},
  "when_to_call_professional": [...],
  
  "steps": [
    {
      "step_number": 1,
      "title": "Clear, action-oriented title",
      "instructions": ["1. First action", "2. Second action", ...],
      "estimated_time_minutes": 30,
      "pro_tips": ["Tip 1", "Tip 2"],
      "safety_warnings": ["Warning 1"],
      "visual_cue": "What success looks like",
      "image_prompt": "Detailed prompt for AI image generation",
      "video_tutorial_url": "YouTube URL for this specific step"
    }
  ],
  
  "troubleshooting": [...],
  "quality_checks": [...],
  "building_codes_checked": [...]
}
```

---

## 2. Dimension Extraction Prompts

**File**: `backend/agents/diy_thinking_agent.py`  
**Model**: Gemini 2.5 Flash  
**Purpose**: Extract room dimensions from multiple images

### Dimension Extraction Prompt

```
You are analyzing {num_images} images of a {project_type} project to extract accurate dimensions.

TASK: Analyze ALL images to determine:
1. Room/space dimensions (length, width, height)
2. Specific areas that need work
3. Reference objects for scale (doors, outlets, tiles, etc.)
4. Spatial relationships between images

CRITICAL RULES:
- Use standard reference objects (door=80", outlet=4.25", tile size visible)
- Cross-reference measurements from multiple angles
- Provide confidence scores (0-1) for each measurement
- Note any measurement limitations or uncertainties

OUTPUT: Strict JSON format:

{
  "image_contexts": [
    {
      "image_index": 0,
      "angle_description": "front view|side view|overhead|detail shot|wide angle",
      "detected_features": ["feature1", "feature2"],
      "spatial_reference": "Shows north wall relative to image 2",
      "quality_score": 0.85,
      "dimensions_extracted": true
    }
  ],
  "dimensions": {
    "room_length_m": 3.6,
    "room_width_m": 3.0,
    "ceiling_height_m": 2.4,
    "wall_areas_sqm": {"north_wall": 8.64, "south_wall": 8.64},
    "total_area_sqm": 10.8,
    "measurements_confidence": 0.85,
    "measurement_method": "proportional_analysis",
    "reference_objects": ["standard_door_80in", "electrical_outlet"],
    "notes": "Door used as reference (80 inches). Ceiling height estimated from door proportion."
  }
}

IMPORTANT: Be conservative with confidence scores. If uncertain, indicate it and explain why.
```

---

## 3. Room Transformation Prompts

**File**: `backend/services/image_generation_service.py`
**Model**: Gemini 3 Pro Image (Nano Banana Pro)
**Purpose**: Generate photorealistic room transformations

### Transformation Prompt Template

```
Transform this room with the following changes: {transformation_prompt}

{style_instructions}

CRITICAL REQUIREMENTS:
1. **Preserve Room Structure**: Keep walls, windows, doors, ceiling in exact same positions
2. **Maintain Perspective**: Use the same camera angle and viewpoint
3. **Lighting Consistency**: Preserve existing light sources and shadows
4. **Photorealistic Quality**: Generate at {resolution} resolution with professional quality
5. **Material Accuracy**: Use realistic textures and materials

TRANSFORMATION DETAILS:
{transformation_prompt}

Style: {style or "Modern, clean, professional interior design"}

OUTPUT: Generate a photorealistic transformed room image that maintains structural integrity while applying the requested changes.
```

### Design Variation Prompt

```
Create a design variation based on this image.
Variation: {variation_prompt}
Keep the overall layout but modify as requested.
Maintain photorealistic quality and proper lighting.
```

---

## 4. Damage Detection Prompts

**File**: `backend/agents/detection_agent.py`
**Model**: Gemini 2.5 Flash
**Purpose**: Detect and locate damage in home images

### Damage Detection Prompt

```
You are an expert home inspector analyzing this image for damage and issues.

Detect ALL visible damage, defects, and safety concerns in this image.

Known damage types:
water_damage, water_stain, mold, crack_wall, crack_ceiling, crack_foundation,
paint_damage, wood_rot, hole_wall, broken_tile, grout_damage, cabinet_damage,
door_damage, window_damage, roof_damage, shingle_damage, gutter_damage,
siding_damage, deck_damage, fence_damage

Return ONLY valid JSON with precise bounding boxes (normalized 0-1):
{
  "detections": [
    {
      "damage_type": "type",
      "confidence": 0.95,
      "location": "descriptive location",
      "bounding_box": [x_min, y_min, x_max, y_max],
      "severity_score": 7,
      "description": "brief description",
      "depth_hint": "near|mid|far"
    }
  ],
  "room_type": "kitchen|bathroom|etc",
  "damage_location": "wall|ceiling|floor|etc",
  "nearby_objects": ["obj1", "obj2"],
  "risk_factors": ["risk1"],
  "depth_hints": {
    "primary_damage": "near|mid|far",
    "room_depth": "estimated depth in meters"
  }
}

CRITICAL RULES:
1. Only report damage you can clearly see
2. Provide accurate bounding boxes for each detection
3. Rate severity 1-10 (1=cosmetic, 10=structural emergency)
4. Include depth hints for 3D understanding
5. Be conservative - don't over-report minor issues
```

---

## 5. Damage Analysis Prompts

**File**: `backend/agents/analysis_agent.py`
**Model**: Gemini 2.5 Flash
**Purpose**: Analyze detected damage and provide expert recommendations

### Damage Analysis Prompt

```
You are a licensed home inspector and contractor in British Columbia, Canada.

DETECTED DAMAGE:
{detections_summary}

ROOM CONTEXT:
- Room Type: {room_type}
- Damage Location: {damage_location}
- Nearby Objects: {nearby_objects}
- Risk Factors: {risk_factors}

TASK: Provide expert analysis of this damage.

Consider:
1. Severity and urgency
2. Likely root cause
3. Immediate risks to occupants
4. Recommended actions (DIY vs professional)
5. Estimated timeline for repairs
6. Safety concerns
7. Preventive measures
8. Insurance claim worthiness
9. BC building code compliance
10. Canadian climate considerations (moisture, freeze-thaw)

Return ONLY valid JSON:

{
  "severity": "LOW|MODERATE|MODERATE-HIGH|HIGH|CRITICAL",
  "urgency_score": <number from 1-10>,
  "likely_cause": "<specific diagnosis>",
  "immediate_risks": ["<risk1>", "<risk2>"],
  "recommended_actions": ["<action1>", "<action2>"],
  "diy_feasible": <true|false>,
  "professional_required": <true|false>,
  "estimated_timeline": "<X days/weeks>",
  "safety_concerns": ["<concern1>", "<concern2>"],
  "preventive_measures": ["<measure1>", "<measure2>"],
  "insurance_claim_worthy": <true|false>
}

Base your assessment on:
1. Visible evidence in the image
2. Detected damage types and severity
3. Room context and nearby risks
4. Canadian building standards and climate considerations
5. BC residential tenancy regulations (if applicable)

Be thorough, accurate, and prioritize safety.
```

---

## 6. Advanced Prompt Engine

**Files**: `backend/services/prompt_engine/`
**Purpose**: Mode-specific prompt strategies for different project types

### 6.1 Renovation Prompter

**File**: `renovation_prompter.py`
**Mode**: Room transformations, virtual staging, material swaps
**Focus**: Spatial preservation, structure locking, material fidelity

#### Material Swap Prompt

```
Replace ONLY the {original_material} with {new_material}.

{Material Reference: Use the uploaded material swatch '{material_swatch_ref}'
for accurate texture, color, and scale.}

Context: This is a {room_type}.

GEOMETRIC CONSTRAINT:
Strictly preserve the geometry of all furniture, fixtures, walls, windows, and architectural features.
Only the specified material surface should change.
Maintain exact camera angle and perspective from the original image.

STYLE:
Photorealistic interior with accurate material physics.
Ensure the new material reflects light correctly based on existing window positions.
Preserve all shadows, reflections, and ambient occlusion from the original scene.
4K quality, professional visualization.

NEGATIVE PROMPTS:
- blurry, low resolution, jpeg artifacts
- distorted, warped, deformed
- changed room layout, moved furniture
- different camera angle
```

#### Before/After Comparison Prompt

```
Create a {split_orientation} split comparison image showing before and after {transformation}.
Left side: Original state. Right side: Transformed state.

LAYOUT:
Perfect {split_orientation} split at 50% mark with a clean dividing line.
Both sides must maintain identical camera position, angle, and framing.
Ensure perfect alignment of architectural features across the split.

STYLE:
High-quality architectural visualization.
Both sides rendered with consistent lighting and quality.
Professional before/after presentation standard.

TEXT INSTRUCTIONS:
Add 'BEFORE' label on left side and 'AFTER' label on right side.
Labels in clean sans-serif font, positioned at top corners.
```

---

### 6.2 DIY Assembly Prompter

**File**: `diy_assembly_prompter.py`
**Mode**: Furniture assembly, tool-focused step-by-step guides
**Focus**: Object consistency, close-ups, exploded views
**Visual Style**: IKEA-style, isometric, clean backgrounds

#### Step-by-Step Assembly Prompt

```
SUBJECT:
Show step {step_number} of {total_steps} for assembling {item_name}.
Action: {action_description}
Tools visible: {tools_list}
Parts visible: {parts_list}

GEOMETRIC CONSTRAINT:
Isometric 3/4 view showing the assembly action clearly.
Hands performing the action in frame.
All parts labeled with letters (A, B, C, etc.).
Tool positioned to show proper grip and angle.

STYLE:
Professional product photography with pure white background (#FFFFFF).
Soft, uniform studio lighting from multiple angles.
High contrast, crisp shadows.
4K quality, sharp focus on all items.

TEXT RENDERING:
Add clear labels for each part (A, B, C).
Add arrow indicators showing direction of assembly.
Add measurement callouts if relevant (e.g., "Tighten to 15 ft-lbs").

NEGATIVE PROMPTS:
- cluttered background, distracting elements
- unclear hand positions, obscured parts
- inconsistent part appearance from previous steps
- poor lighting, shadows hiding details
```

#### Exploded View Prompt

```
Generate an exploded view diagram of {item_name} showing all {num_parts} parts separated.

SUBJECT:
All parts floating in space, separated along assembly axis.
Each part clearly visible and identifiable.
Dotted lines connecting parts to show assembly order.

GEOMETRIC CONSTRAINT:
Isometric projection maintaining consistent scale.
Parts arranged in logical assembly sequence.
Adequate spacing between parts for clarity.

STYLE:
Technical illustration style with clean white background.
Soft shadows under each part for depth.
Professional CAD-style rendering.

LABELING:
Label each part with letter (A, B, C, etc.).
Add part names below each component.
Number the assembly sequence (1→2→3).
```

---

### 6.3 Technical Repair Prompter

**File**: `technical_repair_prompter.py`
**Mode**: Technical repairs (electrical, plumbing, HVAC)
**Focus**: Safety labels, code compliance, search-grounded accuracy
**Visual Style**: Technical schematics, POV tool usage, cutaway views

#### Safety-Critical Repair Prompt

```
SUBJECT:
Technical repair procedure: {repair_description}
Category: {category} (electrical|plumbing|gas|structural|hvac)
Safety Level: {safety_level}

CRITICAL SAFETY REQUIREMENTS:
1. Show all required PPE (safety glasses, gloves, etc.)
2. Display warning labels for hazards
3. Indicate power/water shutoff status
4. Show proper tool usage and positioning

GEOMETRIC CONSTRAINT:
POV (point-of-view) perspective showing hands performing repair.
Clear view of all connection points and components.
Cutaway view if internal components need to be shown.

STYLE:
Technical schematic style with annotations.
Color-coded wiring/piping (follow electrical/plumbing codes).
High contrast for clarity.
Professional technical manual quality.

SAFETY LABELS (MANDATORY):
⚠️ WARNING: {specific_hazard}
⚡ POWER OFF: Verify with voltage tester
🔧 REQUIRED TOOL: {tool_name}
📋 CODE: {building_code_reference}

SEARCH GROUNDING:
Use Google Search to verify:
- Current building code requirements for {category}
- Proper wire gauge/pipe size for this application
- Safety clearances and specifications

NEGATIVE PROMPTS:
- unsafe practices, missing PPE
- incorrect wire colors, code violations
- unclear connections, ambiguous instructions
- missing safety warnings
```

---

### 6.4 Landscaping Prompter

**File**: `landscaping_prompter.py`
**Mode**: Garden design, plant selection, seasonal simulations
**Focus**: Botanical accuracy, USDA zone compliance, temporal simulation
**Visual Style**: Natural outdoor photography, garden visualizations

#### Seasonal Garden Design Prompt

```
SUBJECT:
Photorealistic {season} garden design: {description}

BOTANICAL ACCURACY:
Grounding: Search for plants suitable for USDA Hardiness Zone {usda_zone}.
Only include plants that survive in this climate zone.

Plants to include: {scientific_names}
Constraint: Accurately render the leaf structure, flower morphology,
and growth habit characteristic of each species.

GEOMETRIC CONSTRAINT:
Camera: Wide-angle shot capturing the full garden bed.
Perspective: Slight elevated angle (5 feet height) for better depth perception.
Plant Arrangement: Taller plants in back, medium in middle, low groundcover in front.

STYLE:
Professional garden photography with {season_lighting}.
Photorealistic with accurate plant textures and natural shadows.
Depth of field showing detail on foreground plants with gentle background blur.
Natural, unposed garden setting.

SEASON-SPECIFIC LIGHTING:
- Spring: soft, diffuse spring morning light (6000K), fresh atmosphere
- Summer: bright, high-contrast noon sunlight (5500K), lush vibrant colors
- Fall: warm, golden late afternoon light (3500K), rich autumn tones
- Winter: cool, overcast light (7000K), muted dormant colors

LABELING:
Add plant identification labels with scientific names.
Zone Label: Add subtle text in corner: 'USDA Zone {usda_zone}'.

NEGATIVE PROMPTS:
- plants not suitable for zone, incorrect bloom times
- unrealistic plant sizes, wrong growth habits
- artificial-looking arrangements
- incorrect seasonal appearance
```

#### 4-Season Progression Prompt

```
Base Scene: {design_description}
Camera position and layout LOCKED - maintain exact same composition across all seasons.

SEASON: {season}
Plant Growth: {growth_stage}
{season_description}
USDA Zone {usda_zone} climate conditions.

LAYOUT:
LOCKED from base scene.
All hardscaping (paths, walls, furniture) unchanged.
Only plant appearance changes with season.

STYLE:
Natural garden photography with {season_lighting}.
Realistic {season} atmosphere and seasonal colors.

Season Label: Display '{season}' in top-right corner.

GROWTH STAGES:
- Spring: Vegetative Stage - Small green shoots emerging, early bulbs blooming
- Summer: Flowering Stage - Lush, full growth, peak blooms, vibrant colors
- Fall: Senescent Stage - Leaves turning yellow/brown, seed heads visible
- Winter: Dormant Stage - Bare stems, evergreen structure plants, minimal foliage
```

---

## 7. Negative Prompts Library

**File**: `negative_prompts.py`
**Purpose**: Quality control filters to prevent AI hallucinations

### Universal Negative Prompts (All Modes)

```
- blurry, low resolution, jpeg artifacts, poorly rendered
- distorted, warped, deformed, malformed
- unrealistic proportions, impossible geometry
- inconsistent lighting, harsh shadows
- oversaturated colors, unnatural tones
```

### Mode-Specific Negative Prompts

**Renovation Mode:**
```
- changed room layout, moved walls
- different camera angle, altered perspective
- furniture in wrong positions
- inconsistent materials, texture mismatches
```

**DIY Assembly Mode:**
```
- cluttered background, distracting elements
- unclear hand positions, obscured parts
- inconsistent part appearance
- poor lighting, shadows hiding details
- missing labels, unclear instructions
```

**Technical Repair Mode:**
```
- unsafe practices, missing PPE
- incorrect wire colors, code violations
- unclear connections, ambiguous instructions
- missing safety warnings, unlabeled hazards
```

**Landscaping Mode:**
```
- plants not suitable for zone
- incorrect bloom times, wrong seasons
- unrealistic plant sizes, wrong growth habits
- artificial-looking arrangements
- incorrect seasonal appearance
```

---

## 8. Prompt Classification

**File**: `prompt_classifier.py`
**Purpose**: Automatically classify user requests into appropriate modes

### Classification Logic

```python
def classify(description: str, images: List, context: Dict) -> (PromptMode, float):
    """
    Classify user request into one of 4 modes:
    - DIY_ASSEMBLY: Furniture, assembly, parts, tools
    - RENOVATION: Room transformation, materials, staging
    - TECHNICAL_REPAIR: Electrical, plumbing, HVAC, structural
    - LANDSCAPING: Garden, plants, outdoor, seasonal

    Returns: (mode, confidence_score)
    """

    # Keyword matching with weights
    keywords = {
        PromptMode.DIY_ASSEMBLY: ["assemble", "furniture", "parts", "instructions", "IKEA"],
        PromptMode.RENOVATION: ["room", "kitchen", "bathroom", "flooring", "paint", "transform"],
        PromptMode.TECHNICAL_REPAIR: ["electrical", "plumbing", "wiring", "pipe", "HVAC", "fix"],
        PromptMode.LANDSCAPING: ["garden", "plant", "lawn", "outdoor", "landscape", "seasonal"]
    }

    # Image analysis (if provided)
    # Context analysis (dimensions, materials, etc.)

    # Return best match with confidence
```

---

## 9. Summary

### Total Prompts Configured

1. **DIY Guide Generation** - Comprehensive renovation guides
2. **Dimension Extraction** - Multi-image spatial analysis
3. **Room Transformation** - Photorealistic design changes
4. **Damage Detection** - Home inspection and issue identification
5. **Damage Analysis** - Expert recommendations and risk assessment
6. **Renovation Prompts** - Material swaps, before/after, staging
7. **DIY Assembly Prompts** - Step-by-step assembly guides
8. **Technical Repair Prompts** - Safety-critical repair procedures
9. **Landscaping Prompts** - Botanical accuracy, seasonal design
10. **Negative Prompts** - Quality control across all modes

### AI Models Used

- **Gemini 2.5 Flash** - DIY guides, damage detection, analysis
- **Gemini 3 Pro Image** - Room transformations (up to 4K)
- **Gemini 2.5 Flash Image** - Quick variations, step images

### Key Features

✅ **Multi-image processing** (up to 14 reference images)
✅ **Google Search grounding** for real-world accuracy
✅ **Building code compliance** (BC, Canada)
✅ **Safety-first approach** with mandatory warnings
✅ **Precise measurements** (imperial + metric)
✅ **Cost estimation** (DIY vs professional)
✅ **YouTube integration** for video tutorials
✅ **Product links** with real pricing
✅ **Seasonal simulations** for landscaping
✅ **USDA zone compliance** for plant selection

---

**Last Updated**: 2025-12-08
**Platform**: HomeView AI - DIY Guide & Design Transform


