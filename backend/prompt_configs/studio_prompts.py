"""
Studio Prompt Library for Nano Banana + Gemini Vision Workflows

This module contains all custom prompts for Studio workflows, enabling
consistent, high-quality image generation across all features.

Each prompt is designed to work with Nano Banana's inpainting/generation
capabilities, guided by Gemini Vision's spatial understanding.
"""

from typing import Dict, Optional
from dataclasses import dataclass


@dataclass
class StudioPrompt:
    """Container for a workflow-specific prompt with metadata"""
    template: str
    description: str
    creativity: float  # 0.0-1.0
    preserve_structure: bool  # Whether to maintain architectural features
    
    def format(self, **kwargs) -> str:
        """Format the prompt template with provided variables"""
        return self.template.format(**kwargs)


class StudioPrompts:
    """Centralized prompt library for all Studio workflows"""
    
    # ========================================================================
    # VIRTUAL STAGING PROMPTS
    # ========================================================================
    
    VIRTUAL_STAGING_MODERN = StudioPrompt(
        template="""Professionally stage this empty {room_type} with modern minimalist furniture.
        
Room dimensions: {length_m}m x {width_m}m, {ceiling_height_m}m ceiling.

Add furniture that fits proportionally:
- Sleek gray or beige sectional sofa ({sofa_size})
- Glass or white lacquer coffee table (center)
- Modern floor lamp (corner)
- Abstract canvas art (walls)
- Minimal decor (vase, books, throw pillows)

Style: Clean lines, neutral tones (white, gray, beige), uncluttered.
Lighting: Natural daylight, soft shadows.
Quality: High-end real estate photography, photorealistic.

MAINTAIN: All windows, doors, walls, flooring, architectural details.""",
        description="Modern minimalist virtual staging",
        creativity=0.6,
        preserve_structure=True
    )
    
    VIRTUAL_STAGING_COZY = StudioPrompt(
        template="""Professionally stage this empty {room_type} with cozy traditional furniture.
        
Room dimensions: {length_m}m x {width_m}m, {ceiling_height_m}m ceiling.

Add warm, inviting furniture:
- Plush fabric sofa in warm tones (brown, burgundy, navy)
- Wooden coffee table with rustic finish
- Traditional table lamps with fabric shades
- Framed family photos or classic art
- Textured rug, throw blankets, decorative pillows

Style: Traditional, homey, layered textures.
Lighting: Warm, golden hour glow.
Quality: Welcoming, lived-in feel, photorealistic.

MAINTAIN: All windows, doors, walls, flooring, architectural details.""",
        description="Cozy traditional virtual staging",
        creativity=0.65,
        preserve_structure=True
    )
    
    VIRTUAL_STAGING_BUDGET = StudioPrompt(
        template="""Professionally stage this empty {room_type} with budget-friendly furniture.
        
Room dimensions: {length_m}m x {width_m}m.

Add simple, functional furniture:
- Simple fabric sofa or loveseat (neutral color)
- Basic coffee table (wood or laminate)
- Single floor lamp
- 1-2 minimal wall decorations
- Essential pieces only

Style: Clean, functional, no luxury items.
Lighting: Natural daylight.
Quality: Professional but economical, photorealistic.

MAINTAIN: All windows, doors, walls, flooring, architectural details.""",
        description="Budget-friendly virtual staging",
        creativity=0.5,
        preserve_structure=True
    )
    
    # ========================================================================
    # FURNITURE REMOVAL (UNSTAGING) PROMPTS
    # ========================================================================
    
    FURNITURE_REMOVAL = StudioPrompt(
        template="""Remove all furniture and decor from this {room_type}, showing clean empty space.
        
Keep and repair if needed:
- All walls, ceiling, flooring
- Windows and window frames
- Doors and door frames
- Built-in fixtures (light fixtures, outlets, vents)
- Architectural details (moldings, baseboards)

Remove completely:
- All furniture (sofas, tables, chairs, beds, etc.)
- All decor (art, plants, rugs, curtains)
- All personal items
- All movable fixtures

Result: Clean, empty room showing only architectural elements.
Quality: Professional real estate photography, even lighting.
Inpaint removed areas naturally to match surrounding surfaces.""",
        description="Complete furniture and decor removal",
        creativity=0.4,
        preserve_structure=True
    )
    
    SELECTIVE_REMOVAL = StudioPrompt(
        template="""Remove only {items_to_remove} from this {room_type}.
        
REMOVE: {items_to_remove}

KEEP UNCHANGED:
- All other furniture
- All architectural elements
- All decor not specified for removal

Inpaint removed areas to match surrounding floor/wall texture.
Quality: Seamless, photorealistic, professional.""",
        description="Selective item removal",
        creativity=0.3,
        preserve_structure=True
    )
    
    # ========================================================================
    # MATERIAL SWAP PROMPTS
    # ========================================================================
    
    MATERIAL_SWAP_WALLS = StudioPrompt(
        template="""Change wall color/material in this {room_type} to {new_material}.
        
Target: All wall surfaces
New material: {new_material}
Color: {color} ({color_code})
Finish: {finish}

CHANGE ONLY: Wall surfaces
KEEP UNCHANGED: Furniture, flooring, ceiling, trim, windows, doors, decor

Ensure:
- Consistent lighting on new walls
- Shadows and reflections adjust naturally
- Trim/molding remains distinct
- Photorealistic texture

Quality: Professional interior design visualization.""",
        description="Wall material/color swap",
        creativity=0.4,
        preserve_structure=True
    )
    
    MATERIAL_SWAP_FLOORING = StudioPrompt(
        template="""Change flooring in this {room_type} to {new_material}.
        
Target: All floor surfaces
New material: {new_material}
Pattern: {pattern}
Color: {color}

CHANGE ONLY: Flooring
KEEP UNCHANGED: All furniture (adjust shadows if needed), walls, ceiling, decor

Ensure:
- Natural perspective and depth
- Furniture casts appropriate shadows on new floor
- Transitions at doorways are realistic
- Photorealistic wood grain/tile pattern

Quality: Professional flooring visualization.""",
        description="Flooring material swap",
        creativity=0.4,
        preserve_structure=True
    )
    
    MATERIAL_SWAP_COUNTERTOP = StudioPrompt(
        template="""Change kitchen countertop to {new_material}.
        
Target: Countertop surfaces only
New material: {new_material}
Color/pattern: {color}
Finish: {finish}

CHANGE ONLY: Countertop horizontal and edge surfaces
KEEP UNCHANGED: Cabinets, backsplash, appliances, sink, walls, floor

Ensure:
- Realistic reflections and highlights
- Edge profile matches existing
- Natural lighting on new surface
- Photorealistic stone/quartz veining if applicable

Quality: Professional kitchen design visualization.""",
        description="Countertop material swap",
        creativity=0.3,
        preserve_structure=True
    )
    
    # ========================================================================
    # FILL SPACES PROMPTS
    # ========================================================================
    
    FILL_SPACES_DECOR = StudioPrompt(
        template="""Add decorative elements to specified empty areas in this {room_type}.
        
Target areas: {empty_areas}
Style: {style}

Add to empty areas:
- Plants (potted, hanging, or both)
- Wall art (framed prints, canvas)
- Decorative objects (vases, sculptures, books)
- Throw pillows and blankets (if seating exists)
- Rugs (if floor space is empty)

Placement: Natural, balanced, not overcrowded
Style: Match existing {style} aesthetic
Quality: Professional interior styling, photorealistic

KEEP UNCHANGED: All existing furniture and architectural elements.""",
        description="Fill empty spaces with decor",
        creativity=0.7,
        preserve_structure=True
    )
    
    FILL_SPACES_FURNITURE = StudioPrompt(
        template="""Add furniture to specified empty areas in this {room_type}.
        
Target areas: {empty_areas}
Available space: {dimensions}
Style: {style}

Add appropriate furniture:
{furniture_suggestions}

Placement: Natural arrangement, proper spacing, functional layout
Scale: Proportional to room size
Style: Match existing {style} aesthetic
Quality: High-end furniture, photorealistic

KEEP UNCHANGED: Existing furniture and architectural elements.""",
        description="Fill empty spaces with furniture",
        creativity=0.65,
        preserve_structure=True
    )
    
    # ========================================================================
    # SKETCH TO RENDER PROMPTS
    # ========================================================================
    
    SKETCH_TO_RENDER = StudioPrompt(
        template="""Convert this architectural sketch to photorealistic rendering.
        
Sketch type: {sketch_type}
Room type: {room_type}
Style: {style}

Interpret sketch and create photorealistic version:
- Maintain all architectural elements from sketch
- Add realistic materials (specify if needed: {materials})
- Add appropriate lighting (natural + artificial)
- Add depth, shadows, reflections
- Include realistic textures

Quality: Professional architectural visualization, magazine-quality
Realism: Photographic, not illustrated
Lighting: Natural daylight with soft shadows

Result: Fully realized 3D-looking render from 2D sketch.""",
        description="Sketch to photorealistic render",
        creativity=0.5,
        preserve_structure=False  # Sketch interpretation allows more freedom
    )
    
    # ========================================================================
    # SKY COLORS (EXTERIOR) PROMPTS
    # ========================================================================
    
    SKY_SWAP_BLUE = StudioPrompt(
        template="""Change sky in this exterior photo to clear blue sky.
        
Target: Sky area only
New sky: Clear blue sky, few white clouds, daytime
Weather: Sunny, pleasant
Time: Mid-morning (soft shadows)

CHANGE ONLY: Sky portion above horizon/roofline
KEEP UNCHANGED: Building, landscaping, ground, all other elements

Ensure:
- Natural color transition at horizon
- Lighting on building matches new sky
- Clouds are subtle and realistic
- No halos or artifacts

Quality: Professional real estate photography.""",
        description="Swap sky to clear blue",
        creativity=0.3,
        preserve_structure=True
    )
    
    SKY_SWAP_SUNSET = StudioPrompt(
        template="""Change sky in this exterior photo to golden hour sunset.
        
Target: Sky area only
New sky: Warm sunset (orange, pink, purple gradient)
Time: Golden hour (1 hour before sunset)

CHANGE ONLY: Sky portion
ADJUST: Building lighting to warm golden tones
KEEP STRUCTURE: All architectural elements

Ensure:
- Warm golden light on building facade
- Natural sunset color gradient
- Soft, dramatic atmosphere
- Professional photography quality

Quality: High-end real estate twilight photography.""",
        description="Swap sky to sunset",
        creativity=0.4,
        preserve_structure=True
    )
    
    # ========================================================================
    # PRECISION+ (TARGETED EDITING) PROMPTS
    # ========================================================================
    
    PRECISION_EDIT = StudioPrompt(
        template="""Edit only the masked area: {edit_description}
        
Masked area: {masked_item}
Change to: {target_change}

EDIT ONLY: Content within the provided mask
KEEP UNCHANGED: Everything outside the mask

Ensure:
- Seamless blending at mask edges
- Lighting matches surrounding area
- Perspective and scale are correct
- Photorealistic result

Quality: Professional photo editing, invisible seams.""",
        description="Precision masked editing",
        creativity=0.5,
        preserve_structure=True
    )
    
    # ========================================================================
    # HELPER METHODS
    # ========================================================================
    
    @staticmethod
    def get_staging_prompt(style: str, room_type: str, dimensions: Dict) -> StudioPrompt:
        """Get appropriate staging prompt based on style"""
        style_map = {
            "modern": StudioPrompts.VIRTUAL_STAGING_MODERN,
            "modern_minimalist": StudioPrompts.VIRTUAL_STAGING_MODERN,
            "cozy": StudioPrompts.VIRTUAL_STAGING_COZY,
            "traditional": StudioPrompts.VIRTUAL_STAGING_COZY,
            "budget": StudioPrompts.VIRTUAL_STAGING_BUDGET,
            "budget_friendly": StudioPrompts.VIRTUAL_STAGING_BUDGET,
        }
        
        return style_map.get(style.lower(), StudioPrompts.VIRTUAL_STAGING_MODERN)
    
    @staticmethod
    def build_staging_prompt(
        room_type: str,
        style: str,
        dimensions: Dict,
        custom_requirements: Optional[str] = None
    ) -> str:
        """
        Build complete staging prompt with room-specific details
        
        Args:
            room_type: "living room", "bedroom", "kitchen", etc.
            style: "modern", "cozy", "budget"
            dimensions: {"length_m": 4.2, "width_m": 3.5, "ceiling_height_m": 2.7}
            custom_requirements: Optional additional instructions
            
        Returns:
            Formatted prompt string ready for Nano Banana
        """
        prompt_template = StudioPrompts.get_staging_prompt(style, room_type, dimensions)
        
        # Determine sofa size based on room dimensions
        length = dimensions.get("length_m", 4.0)
        if length > 5.0:
            sofa_size = "large sectional"
        elif length > 3.5:
            sofa_size = "standard sofa"
        else:
            sofa_size = "loveseat or small sofa"
        
        formatted_prompt = prompt_template.format(
            room_type=room_type,
            length_m=dimensions.get("length_m", "unknown"),
            width_m=dimensions.get("width_m", "unknown"),
            ceiling_height_m=dimensions.get("ceiling_height_m", "2.7"),
            sofa_size=sofa_size
        )
        
        if custom_requirements:
            formatted_prompt += f"\n\nAdditional requirements: {custom_requirements}"
        
        return formatted_prompt


# Export for easy imports
__all__ = ["StudioPrompt", "StudioPrompts"]
