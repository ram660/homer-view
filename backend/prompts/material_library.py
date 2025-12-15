"""
Material Physics Library for DIY Guide Image Generation

Provides detailed physical specifications for common home improvement materials
to enable realistic, accurate AI image generation via Gemini.
"""

from typing import Dict, Optional
import logging

logger = logging.getLogger(__name__)


# Complete material physics specifications
MATERIAL_PHYSICS = {
    # === FLOORING MATERIALS ===
    
    "vinyl_plank_oak": {
        "category": "flooring",
        "name": "Luxury Vinyl Plank - Oak Finish",
        "texture": "Wide-plank with embossed wood grain texture matching oak pattern",
        "finish": "Matte urethane wear layer with slight micro-texture for slip resistance",
        "light_interaction": "Low reflectivity (10-15%), diffuse reflection only, no specular highlights. Light scatters evenly across surface.",
        "color": "Warm honey oak tones (RGB: 200, 160, 110) with natural grain variation showing darker browns in grain lines",
        "scale": "8-inch wide planks, 48-inch length, subtle beveled edges (2mm), random stagger pattern",
        "installation": "Click-lock floating installation over underlayment, 1/4 inch expansion gap at walls",
        "surface_properties": "Slight texture prevents mirror-like reflections, appears natural under all lighting"
    },
    
    "ceramic_tile_12x12": {
        "category": "flooring",
        "name": "Glazed Ceramic Floor Tile",
        "texture": "Smooth glazed ceramic with subtle orange peel texture from firing process",
        "finish": "High-gloss ceramic glaze (80-90% reflectivity) with slight surface undulation",
        "light_interaction": "Strong specular highlights at shallow angles (Fresnel effect), wet-looking appearance, clear reflections of light sources",
        "color": "Uniform base color with 2-3% variation tile-to-tile, grout provides contrast",
        "scale": "Precise 12x12 inch grid pattern, 1/8 inch gray sanded grout lines, slightly recessed grout (1mm)",
        "installation": "Thin-set mortar bed, level surface critical for proper light reflection",
        "surface_properties": "Acts like semi-mirror under direct light, shows reflections of overhead lights"
    },
    
    "hardwood_oak_natural": {
        "category": "flooring",
        "name": "Red Oak Hardwood - Natural Finish",
        "texture": "Natural oak grain with visible cathedral and straight patterns, occasional mineral streaks and small knots",
        "finish": "Satin polyurethane (3 coats) with 30-40% sheen, not glossy but visible reflection",
        "light_interaction": "Anisotropic reflection (sheen changes based on grain direction and viewing angle), moderate Fresnel effect",
        "color": "Natural oak varies from pale cream (RGB: 230, 210, 180) to medium brown (RGB: 180, 140, 100), color shifts with viewing angle",
        "scale": "2.25 to 3.25 inch strip flooring, random length (12-84 inches), staggered end joints minimum 6 inches",
        "installation": "Nail-down to subfloor, runs perpendicular to floor joists, tight edge joints",
        "surface_properties": "Grain creates directional sheen - boards appear shinier when viewed along grain vs. across"
    },
    
    "carpet_berber_loop": {
        "category": "flooring",
        "name": "Berber Loop Carpet - Commercial Grade",
        "texture": "Dense loop pile creates consistent surface with subtle height variation, flecked multi-color pattern",
        "finish": "No finish - textile surface, treated with stain resistance",
        "light_interaction": "Entirely diffuse, no shine or reflection, absorbs light, appears matte under all conditions",
        "color": "Neutral beige base (RGB: 200, 190, 170) with darker brown/gray flecks providing visual texture",
        "scale": "Tight loop construction, 1/4 inch pile height, loops create micro-shadows",
        "installation": "Stretch-in over pad using tack strips, seams heat-sealed",
        "surface_properties": "Shadows between loops create depth, no specular reflection ever"
    },
    
    # === WALL FINISHES ===
    
    "paint_eggshell_white": {
        "category": "wall",
        "name": "Interior Wall Paint - Eggshell White",
        "texture": "Slight texture from roller application, smooth to touch but visible surface variation",
        "finish": "Eggshell sheen (10-25% reflectivity), washable surface, between matte and satin",
        "light_interaction": "Mostly diffuse with subtle sheen visible in direct/raking light, no mirror-like reflections",
        "color": "Warm white with slight cream undertone (RGB: 250, 248, 242), not pure white",
        "application": "Two coats over primer, slight roller texture pattern visible, brush marks at edges",
        "surface_properties": "Light reflects softly, provides gentle glow without harsh specular highlights"
    },
    
    "paint_semi_gloss_trim": {
        "category": "wall",
        "name": "Semi-Gloss Trim Paint - White",
        "texture": "Smooth surface with minimal texture, flows to self-level",
        "finish": "Semi-gloss (40-60% reflectivity), hard washable surface",
        "light_interaction": "Moderate specular highlights, clear reflections of bright light sources, noticeable sheen",
        "color": "Pure white (RGB: 255, 255, 255) or off-white (RGB: 252, 252, 248)",
        "application": "Brush and roll on trim/doors, shows application marks if not flowed properly",
        "surface_properties": "Distinctly shinier than walls, highlights architectural details"
    },
    
    # === COUNTERTOPS ===
    
    "quartz_carrara_white": {
        "category": "countertop",
        "name": "Engineered Quartz - Carrara Marble Look",
        "texture": "Perfectly smooth polished surface, consistent feel across entire slab",
        "finish": "Mirror polish (80-95% reflectivity), glass-like surface hardness",
        "light_interaction": "Strong specular highlights, clear reflections of objects above counter, pronounced Fresnel effect (more reflective at shallow viewing angles)",
        "color": "White base (RGB: 245, 245, 245) with gray veining (RGB: 180, 180, 180) simulating Carrara marble, consistent pattern across slabs",
        "scale": "Large format slabs (up to 10 feet), seamless appearance, 1.25-inch thickness standard",
        "edge": "Eased edge profile (slightly rounded corner) or bullnose (full radius), polished to same finish",
        "surface_properties": "Reflects overhead lights clearly, shows outlines of objects placed on surface"
    },
    
    "granite_black_absolute": {
        "category": "countertop",
        "name": "Absolute Black Granite",
        "texture": "Fine-grain natural stone, consistent black color, polished smooth",
        "finish": "High polish (70-85% reflectivity), deep mirror-like finish",
        "light_interaction": "Deep black absorbs light but polished surface creates strong specular reflections, dramatic contrast",
        "color": "True black (RGB: 20, 20, 20) with minimal variation, no visible crystals or veining",
        "surface_properties": "Acts like dark mirror, shows reflections dramatically against black background"
    },
    
    "laminate_butcherblock": {
        "category": "countertop",
        "name": "Laminate Countertop - Butcher Block Pattern",
        "texture": "Printed wood grain pattern on laminate surface, embossed to simulate wood texture",
        "finish": "Matte to low-sheen protective coating (10-20% reflectivity)",
        "light_interaction": "Mostly diffuse with slight sheen, simulates real wood but lacks depth of grain",
        "color": "Butcher block pattern alternating light (RGB: 220, 190, 150) and medium (RGB: 180, 140, 90) wood tones",
        "scale": "Continuous surface with heat-sealed seams, 1-1/8 inch thickness, rolled edges",
        "surface_properties": "Flatter reflection than real wood, printed pattern visible upon close inspection"
    },
    
    # === CABINETS & MILLWORK ===
    
    "cabinet_maple_natural": {
        "category": "cabinet",
        "name": "Maple Cabinet - Natural Finish",
        "texture": "Smooth maple grain with subtle figure, closed grain structure",
        "finish": "Clear catalyzed conversion varnish, satin sheen (25-35% reflectivity)",
        "light_interaction": "Controlled sheen highlights wood grain, some anisotropic reflection along grain direction",
        "color": "Pale cream to light tan (RGB: 235, 215, 190) with minimal color variation",
        "construction": "Frame and panel doors, reveals show wood grain direction changes",
        "surface_properties": "Grain creates subtle directional sheen, professional cabinet-quality finish"
    },
    
    "cabinet_painted_white_shaker": {
        "category": "cabinet",
        "name": "Painted Shaker Cabinet - White",
        "texture": "Smooth painted surface on frame-and-panel construction, slight texture from spray application",
        "finish": "Satin or semi-gloss paint (30-50% reflectivity), durable cabinet-grade finish",
        "light_interaction": "Moderate sheen highlights panel reveals and molding profiles, even reflection across surface",
        "color": "Warm white (RGB: 250, 248, 245) or pure white (RGB: 255, 255, 255)",
        "construction": "Shaker-style flat panel with square inside edge, frame creates shadow lines",
        "surface_properties": "Panel recesses create light/shadow depth, frame stands proud visually"
    },
    
    # === BACKSPLASH ===
    
    "subway_tile_3x6_white": {
        "category": "backsplash",
        "name": "White Subway Tile 3x6",
        "texture": "Smooth glazed ceramic with very slight surface undulation from firing",
        "finish": "Glossy ceramic glaze (75-90% reflectivity), beveled edge adds depth",
        "light_interaction": "Strong specular highlights, wet-looking appearance, beveled edges create shadow lines",
        "color": "Pure white (RGB: 255, 255, 255) or off-white (RGB: 248, 248, 245)",
        "scale": "3x6 inch tiles in running bond pattern (brick-lay), 1/16 to 1/8 inch grout lines",
        "installation": "Thin-set mortar, perfectly level for proper light reflection, tight grout lines",
        "surface_properties": "Bevel catches light and creates dimensional shadow, very reflective like bathroom ceramics"
    },
    
    # === SPECIALTY MATERIALS ===
    
    "stainless_steel_brushed": {
        "category": "appliance",
        "name": "Brushed Stainless Steel",
        "texture": "Linear brush marks create fine parallel lines, directional surface texture",
        "finish": "Brushed matte finish (30-45% reflectivity), directional reflection",
        "light_interaction": "Anisotropic - sheen appears different when viewed along vs. across brush lines, controlled specular highlights",
        "color": "Cool gray metallic (RGB: 180, 180, 185) with blue undertones in shadow areas",
        "surface_properties": "Distinctive appliance look, shows fingerprints, brush lines must align with appliance form"
    }
}


def get_material_prompt(material_key: str) -> str:
    """
    Generate detailed material description for AI prompting
    
    Args:
        material_key: Key from MATERIAL_PHYSICS dictionary
        
    Returns:
        Formatted material specification string for prompt injection
    """
    mat = MATERIAL_PHYSICS.get(material_key)
    
    if not mat:
        logger.warning(f"Material '{material_key}' not found in library, using generic")
        return f"Material: {material_key} (standard finish)"
    
    return f"""
**Material: {mat['name']}**
- Texture: {mat['texture']}
- Finish: {mat['finish']}
- Light Interaction: {mat['light_interaction']}
- Color/Appearance: {mat['color']}
- Surface Properties: {mat['surface_properties']}
{'- Scale/Pattern: ' + mat['scale'] if 'scale' in mat else ''}
"""


def detect_materials_in_text(text: str) -> list[str]:
    """
    Detect material keywords in step description
    
    Args:
        text: Step title or description
        
    Returns:
        List of matched material keys
    """
    text_lower = text.lower()
    matched = []
    
    # Material keyword mappings
    keywords = {
        "vinyl_plank_oak": ["vinyl plank", "lvp", "luxury vinyl"],
        "ceramic_tile_12x12": ["ceramic tile", "floor tile", "tile floor"],
        "hardwood_oak_natural": ["hardwood", "oak floor", "wood floor"],
        "carpet_berber_loop": ["carpet", "berber"],
        "paint_eggshell_white": ["paint", "painted wall", "wall paint"],
        "quartz_carrara_white": ["quartz", "quartz counter", "carrara"],
        "granite_black_absolute": ["granite", "black granite"],
        "subway_tile_3x6_white": ["subway tile", "backsplash tile"],
        "cabinet_maple_natural": ["maple cabinet", "natural wood cabinet"],
        "cabinet_painted_white_shaker": ["painted cabinet", "white cabinet", "shaker"],
        "stainless_steel_brushed": ["stainless steel", "stainless appliance"]
    }
    
    for material_key, keywords_list in keywords.items():
        if any(kw in text_lower for kw in keywords_list):
            matched.append(material_key)
    
    return matched


def get_category_defaults(category: str) -> list[str]:
    """
    Get default materials for a room category
    
    Args:
        category: Project type (kitchen, bathroom, etc.)
        
    Returns:
        List of commonly used materials for that category
    """
    category_defaults = {
        "kitchen": [
            "quartz_carrara_white",
            "cabinet_painted_white_shaker", 
            "subway_tile_3x6_white",
            "hardwood_oak_natural",
            "stainless_steel_brushed"
        ],
        "bathroom": [
            "ceramic_tile_12x12",
            "paint_semi_gloss_trim",
            "quartz_carrara_white",
            "subway_tile_3x6_white"
        ],
        "living_room": [
            "hardwood_oak_natural",
            "paint_eggshell_white",
            "carpet_berber_loop"
        ],
        "bedroom": [
            "carpet_berber_loop",
            "paint_eggshell_white",
            "hardwood_oak_natural"
        ]
    }
    
    return category_defaults.get(category, ["paint_eggshell_white"])


if __name__ == "__main__":
    # Test material library
    print("=== Material Physics Library Test ===\n")
    
    # Test getting a material
    print(get_material_prompt("quartz_carrara_white"))
    
    # Test detection
    text = "Install new quartz countertop with subway tile backsplash"
    detected = detect_materials_in_text(text)
    print(f"\n Detected materials in '{text}':")
    for mat in detected:
        print(f"  - {mat}")
