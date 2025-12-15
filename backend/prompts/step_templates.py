"""
Structured Prompt Templates for DIY Guide Step Image Generation

Provides optimized, research-backed prompt templates for generating
photorealistic, room-specific step visualizations using Gemini Image.
"""

from typing import Dict, Optional, List
from prompts.material_library import get_material_prompt, detect_materials_in_text
import logging

logger = logging.getLogger(__name__)


# Main renovation template following best practices research
RENOVATION_STEP_TEMPLATE = """
STEP {step_number}: {step_title}

SUBJECT DEFINITION:
- Primary Action: {action_description}
- Focus Area: {focus_area}
- Spatial Context: {spatial_context}
- Visual Progression: {progression_type}

PRESERVATION CONSTRAINTS (CRITICAL):
- PRESERVE EXACTLY from reference image:
  * Room geometry: Wall positions, angles, ceiling height
  * Architectural features: Windows, doors, moldings, built-ins
  * Lighting: Direction, quality, and intensity of natural/artificial light
  * Spatial relationships: Furniture placement (unless being moved)
  * Floor plan: Overall room layout and proportions
{dimension_constraint}

- CHANGE ONLY: {specific_changes}

GEOMETRIC/CAMERA CONSTRAINT:
- Perspective: {perspective_description}
- Camera Position: {camera_height} at {camera_angle}
- Focal Length Equivalent: {focal_length}
- Frame Includes: {frame_elements}

{material_specifications}

STYLE & RENDERING REQUIREMENTS:
- Render Quality: Photorealistic architectural visualization (4K quality)
- Lighting Behavior: {lighting_description}
- Atmosphere: Professional renovation documentation aesthetic
- Time of Representation: {time_shown}
- Detail Level: Show {detail_elements}

{tool_visualization}

TEXT RENDERING & ANNOTATIONS:
- Step Badge: "Step {step_number}" in {badge_location}
- Required Labels: {label_requirements}
- Directional Arrows: {arrow_instructions}
- Safety Callouts: {safety_annotations}

NEGATIVE PROMPTS (Must Avoid):
- Do NOT alter: Room dimensions, wall positions, ceiling height
- Do NOT change: Window/door locations or sizes
- Do NOT modify: Architectural features unless explicitly stated
- Do NOT add: People, hands, faces (focus on workspace only)
- Do NOT include: {additional_negatives}
- Do NOT create: Unrealistic material physics or impossible lighting
- Do NOT show: Cluttered backgrounds or distracting decorative elements

PHYSICS & REALISM CHECKS:
- Light must behave realistically (shadows fall opposite light source)
- Materials must have correct reflectivity and texture
- Gravity applies (objects don't float)
- Scale must be consistent across all elements
"""


# Assembly mode template for tool/material instructions
ASSEMBLY_STEP_TEMPLATE = """
STEP {step_number}: {step_title}

SUBJECT DEFINITION:
- Isometric exploded view showing: {components_list}
- Components separated along: {explosion_axis}
- Visual separation: {spacing_description}
- Assembly relationship: {connection_type}

GEOMETRIC CONSTRAINT:
- Projection: Isometric perspective (30° angle from horizontal)
- Component Scale: Consistent across all parts, true-to-life proportions
- Part Labeling: Letters (A, B, C...) with leader lines
- Spacing: 10cm visual gaps between components for clarity

STYLE REQUIREMENTS:
- Aesthetic: Clean technical illustration, professional assembly manual quality
- Background: Pure white (#FFFFFF), no shadows or distractions
- Line Work: Vector-style with black outlines (2px), minimal shading
- Focus: Sharp throughout (no depth-of-field blur)
- Reference Style: IKEA assembly instructions, patent drawings

TEXT RENDERING:
- Step Number: "Step {step_number}" in circular badge at top-left
- Part Labels: "A", "B", "C" in clean sans-serif font (16pt)
- Measurement Annotations: {measurement_callouts}
- Assembly Direction: Arrows showing insertion/connection direction

NEGATIVE PROMPTS:
- No human hands or people
- No photorealistic rendering (keep technical/schematic)
- No cluttered backgrounds
- No ambiguous part positions or unclear assembly order
"""


def build_renovation_step_prompt(
    step_number: int,
    step_title: str,
    step_description: str,
    project_type: str,
    has_context_image: bool = False,
    user_room_dimensions: Optional[Dict] = None,
    detected_materials: Optional[List[str]] = None
) -> str:
    """
    Build optimized renovation step prompt with material physics
    
    Args:
        step_number: Step index
        step_title: Step title (e.g., "Remove Existing Flooring")
        step_description: Detailed description of action
        project_type: Room type (kitchen, bathroom, etc.)
        has_context_image: Whether user uploaded reference image
        user_room_dimensions: Optional dimensions from vision analysis
        detected_materials: Materials identified in step description
        
    Returns:
        Formatted prompt string ready for Gemini
    """
    
    # Auto-detect materials from description
    if not detected_materials:
        detected_materials = detect_materials_in_text(step_description)
    
    # Build material specifications section
    material_specs = _build_material_section(detected_materials)
    
    # Determine focus area from step
    focus_area = _determine_focus_area(step_title, step_description)
    
    # Build dimension constraint if available
    dimension_constraint = ""
    if user_room_dimensions:
        dimension_constraint = f"""
  * Exact dimensions: {user_room_dimensions.get('width')}ft x {user_room_dimensions.get('length')}ft
  * Floor area: {user_room_dimensions.get('area')} sqft
  * Maintain these proportions precisely"""
    
    # Determine what changes vs. what's preserved
    specific_changes = _extract_changes(step_description, focus_area)
    
    # Camera/perspective based on action type
    perspective_desc, camera_height, camera_angle, focal_length = _determine_camera(step_title, focus_area)
    
    # Lighting description
    lighting_desc = _get_lighting_instructions(has_context_image, project_type)
    
    # Tool visualization if tools mentioned
    tool_viz = _build_tool_section(step_description)
    
    # Determine time shown (before, during, or after)
    time_shown = _determine_time_representation(step_title)
    
    # Additional negative prompts based on common mistakes
    additional_negatives = _get_additional_negatives(step_description)
    
    return RENOVATION_STEP_TEMPLATE.format(
        step_number=step_number,
        step_title=step_title,
        action_description=step_description,
        focus_area=focus_area,
        spatial_context=f"{project_type} during renovation",
        progression_type=time_shown,
        dimension_constraint=dimension_constraint,
        specific_changes=specific_changes,
        perspective_description=perspective_desc,
        camera_height=camera_height,
        camera_angle=camera_angle,
        focal_length=focal_length,
        frame_elements=_get_frame_elements(focus_area),
        material_specifications=material_specs,
        lighting_description=lighting_desc,
        time_shown=time_shown,
        detail_elements=_get_detail_elements(step_description),
        tool_visualization=tool_viz,
        badge_location="bottom-right corner",
        label_requirements=_get_label_requirements(step_description),
        arrow_instructions=_get_arrow_instructions(step_description),
        safety_annotations=_get_safety_annotations(step_description),
        additional_negatives=additional_negatives
    )


def _build_material_section(materials: List[str]) -> str:
    """Build MATERIAL PHYSICS section from detected materials"""
    if not materials:
        return "MATERIAL SPECIFICATIONS:\n- Standard materials for this application"
    
    specs = ["MATERIAL PHYSICS SPECIFICATIONS:"]
    for mat in materials:
        specs.append(get_material_prompt(mat))
    
    return "\n".join(specs)


def _determine_focus_area(title: str, description: str) -> str:
    """Determine what area the step focuses on"""
    text = (title + " " + description).lower()
    
    if any(word in text for word in ["floor", "flooring", "carpet", "tile floor"]):
        return "floor surface"
    elif any(word in text for word in ["wall", "paint", "drywall", "wallpaper"]):
        return "wall surfaces"
    elif any(word in text for word in ["cabinet", "counter", "countertop"]):
        return "cabinetry and countertops"
    elif any(word in text for word in ["backsplash", "tile wall"]):
        return "backsplash area"
    elif any(word in text for word in ["ceiling", "overhead"]):
        return "ceiling"
    else:
        return "general room area"


def _extract_changes(description: str, focus_area: str) -> str:
    """Extract what specifically is changing in this step"""
    desc_lower = description.lower()
    
    if "remove" in desc_lower or "demolish" in desc_lower:
        return f"Remove existing {focus_area} material, expose underlying substrate"
    elif "install" in desc_lower or "apply" in desc_lower:
        return f"Install new {focus_area} material while keeping all else unchanged"
    elif "prepare" in desc_lower or "sand" in desc_lower or "clean" in desc_lower:
        return f"Prep {focus_area} surface, no other modifications"
    elif "paint" in desc_lower:
        return "Change wall color only, preserve all structure and fixtures"
    else:
        return f"Modify {focus_area} as described, preserve everything else"


def _determine_camera(title: str, focus_area: str) -> tuple:
    """Determine optimal camera settings for this step"""
    title_lower = title.lower()
    
    if "floor" in focus_area:
        return (
            "Wide-angle interior view showing floor prominently",
            "5'6\" (eye-level standing)",
            "slight downward tilt to show floor clearly",
            "16-24mm equivalent (wide-angle for room context)"
        )
    elif "wall" in focus_area:
        return (
            "Straight-on architectural perspective",
            "5'0\" (mid-wall height)",
            "level, perpendicular to wall",
            "35mm equivalent (moderate wide-angle)"
        )
    elif "cabinet" in focus_area or "counter" in focus_area:
        return (
            "Eye-level perspective showing work surface",
            "5'6\" (standing eye-level)",
            "slight downward angle to show counter",
            "35-50mm equivalent (normal perspective)"
        )
    else:
        return (
            "Standard interior architectural perspective",
            "5'6\" (eye-level)",
            "level, straight-ahead",
            "24-35mm equivalent (moderate wide)"
        )


def _get_lighting_instructions(has_context: bool, project_type: str) -> str:
    """Generate lighting instructions"""
    if has_context:
        return "Match lighting direction, quality, and intensity from reference image precisely. Recalculate shadows and reflections based on material changes."
    else:
        return f"Natural window light typical for {project_type}, soft shadows, realistic indoor illumination. Warm color temperature (3500-4000K)."


def _build_tool_section(description: str) -> str:
    """Build tool visualization section if tools mentioned"""
    desc_lower = description.lower()
    
    tools_mentioned = []
    if "pry bar" in desc_lower:
        tools_mentioned.append("Pry bar positioned at removal edge")
    if "hammer" in desc_lower:
        tools_mentioned.append("Hammer visible near work area")
    if "drill" in desc_lower:
        tools_mentioned.append("Cordless drill in hand or nearby")
    if "roller" in desc_lower or "brush" in desc_lower:
        tools_mentioned.append("Paint roller or brush actively in use")
    
    if tools_mentioned:
        return f"""
TOOL VISUALIZATION:
- Tools to show: {', '.join(tools_mentioned)}
- Positioning: Natural placement in active use or ready position
- Scale: Accurate tool size relative to workspace"""
    else:
        return "TOOL VISUALIZATION:\n- Show relevant tools organically within scene"


def _determine_time_representation(title: str) -> str:
    """Determine if showing before, during, or after state"""
    title_lower = title.lower()
    
    if any(word in title_lower for word in ["prepare", "clean", "measure"]):
        return "Before-state (preparation phase)"
    elif any(word in title_lower for word in ["install", "apply", "remove"]):
        return "During-state (action in progress, show ~50% completion)"
    elif any(word in title_lower for word in ["finish", "cleanup", "inspect"]):
        return "After-state (completion, show results)"
    else:
        return "During-state (action in progress)"


def _get_frame_elements(focus_area: str) -> str:
    """What should be in frame"""
    if "floor" in focus_area:
        return "Entire floor or significant floor section, base of walls, transition to vertical surfaces"
    elif "wall" in focus_area:
        return "Wall surface from floor to ceiling, adjacent walls for context, window/door if present"
    else:
        return "Relevant work area with sufficient surrounding context for spatial understanding"


def _get_detail_elements(description: str) -> str:
    """What details to emphasize"""
    details = []
    desc_lower = description.lower()
    
    if "seam" in desc_lower or "joint" in desc_lower:
        details.append("seams and joints clearly")
    if "edge" in desc_lower:
        details.append("edges and transitions")
    if "texture" in desc_lower or "grain" in desc_lower:
        details.append("material texture and surface detail")
    if "level" in desc_lower:
        details.append("levelness indicators")
    
    return ", ".join(details) if details else "work in progress with clear before/after contrast"


def _get_label_requirements(description: str) -> str:
    """Determine what labels are needed"""
    labels = []
    desc_lower = description.lower()
    
    if "old" in desc_lower and "new" in desc_lower:
        labels.append("'Old Material' and 'New Material' labels")
    if any(word in desc_lower for word in ["start", "begin", "first"]):
        labels.append("'Start Here' annotation")
    if "direction" in desc_lower:
        labels.append("Directional indicators")
    
    return ", ".join(labels) if labels else "Minimal labeling, focus on visual clarity"


def _get_arrow_instructions(description: str) -> str:
    """Determine arrow annotations needed"""
    desc_lower = description.lower()
    
    if "direction" in desc_lower or "pattern" in desc_lower:
        return "Show installation direction with arrows"
    elif "remove" in desc_lower:
        return "Arrow indicating removal direction (away from surface)"
    elif "apply" in desc_lower:
        return "Arrow showing application direction"
    else:
        return "Use arrows only if they enhance clarity"


def _get_safety_annotations(description: str) -> str:
    """Extract safety callouts"""
    safety = []
    desc_lower = description.lower()
    
    if any(word in desc_lower for word in ["dust", "debris", "sand"]):
        safety.append("'Wear Dust Mask' callout")
    if "electrical" in desc_lower or "power" in desc_lower:
        safety.append("'Turn Off Power' warning")
    if "height" in desc_lower or "ladder" in desc_lower:
        safety.append("'Use Stable Ladder' reminder")
    if any(word in desc_lower for word in ["chemical", "adhesive", "paint", "stain"]):
        safety.append("'Ventilation Required' note")
    
    return ", ".join(safety) if safety else "Standard safety equipment visible (safety glasses, gloves)"


def _get_additional_negatives(description: str) -> str:
    """Additional things to avoid based on step"""
    negatives = []
    
    if "floor" in description.lower():
        negatives.extend(["floating furniture", "impossible floor patterns"])
    if "paint" in description.lower():
        negatives.extend(["paint drips defying gravity", "uneven coverage"])
    
    return ", ".join(negatives) if negatives else "generic stock photo aesthetics"


if __name__ == "__main__":
    # Test template generation
    print("=== Prompt Template Test ===\n")
    
    test_step = {
        "number": 2,
        "title": "Remove Existing Ceramic Tile Flooring",
        "description": "Use a pry bar and hammer to carefully remove the existing 12x12 ceramic tile. Start from a corner and work across the room. Dispose of broken tiles in contractor bags.",
        "project_type": "kitchen"
    }
    
    prompt = build_renovation_step_prompt(
        step_number=test_step["number"],
        step_title=test_step["title"],
        step_description=test_step["description"],
        project_type=test_step["project_type"],
        has_context_image=True,
        user_room_dimensions={"width": 12, "length": 10, "area": 120}
    )
    
    print(prompt)
