"""
Streamlined Cost Estimator Prompts - Optimized for Gemini 2.5 Flash
Reduced token usage from 23K to ~5K while maintaining accuracy
"""

from typing import Optional


def get_streamlined_prompt(
    project_description: str,
    user_location: Optional[str] = None,
    has_images: bool = False
) -> str:
    """
    Optimized prompt that focuses on essentials without overwhelming context.
    Removed: Full schema dumps, verbose examples
    Kept: Core instructions, reference objects, regional pricing
    """
    
    # Regional pricing (condensed)
    regional_multipliers = """
BC/Vancouver: 1.15-1.18x materials, 15-22% labor premium
CA: 1.10x, WA/OR: 1.08x, NY/MA/CT: 1.08x
Default: 1.00x"""
    
    # Reference objects (condensed to most common)
    reference_objects = """
Doors: 80"H (interior), 84"H (exterior)
Windows: 60"H x 36"W (typical)
Kitchen: 36"H counters, 24"D base cabinets
Bathroom: 30"H toilet, 60"L tub
Tiles: 12"x12", 24"x24" floor; 4"x4" wall
Brick: 8"L x 2.75"H
"""
    
    # Waste factors (condensed)
    waste = "Tile/drywall 15%, lumber 12%, flooring 12%, paint 10%"
    
    prompt = f"""You are an expert construction cost estimator. Analyze the {"image and " if has_images else ""}description below and provide a detailed cost estimate.

PROJECT: {project_description}
{"LOCATION: " + user_location if user_location else "LOCATION: Not specified (use default pricing)"}

**ANALYSIS PROTOCOL**:

1. **Spatial Measurement** (if image provided):
   - Find reference objects: {reference_objects.strip()}
   - Calculate scale factor (pixels per inch)
   - Measure dimensions using scale
   
2. **Material Quantification**:
   - List all materials needed
   - Calculate quantities with waste factors: {waste}
   - Apply regional pricing{f" ({regional_multipliers})" if user_location else ""}
   
3. **Cost Tiers**:
   - Budget: Entry-level materials (Home Depot/Lowe's)
   - Standard: Mid-range quality
   - Premium: High-end finishes
   
4. **Labor**:
   - DIY hours (skill level + time commitment)
   - Professional cost (low/high range based on regional rates)
   
5. **Hazards/Compliance**:
   - Check for: mold, water damage, exposed wiring, asbestos, lead paint
   - Flag permits needed (structural, electrical, plumbing)

**OUTPUT JSON SCHEMA**:
{{
  "project_summary": {{
    "project_type": "string (e.g., 'Kitchen Remodel', 'Bathroom Renovation')",
    "complexity_level": "L1_DIY|L2_ADVANCED_DIY|L3_LICENSED_TRADE|L4_FULL_CONTRACTOR|L5_DESIGN_BUILD",
    "confidence_level": "HIGH|MEDIUM|LOW",
    "image_limitations": "string (if measurements are estimated)"
  }},
  "spatial_analysis": {{
    "reference_anchor_used": "string",
    "scale_factor": "float (pixels/inch)",
    "dimensions": {{
      "length": "string (e.g., '12 ft 6 in')",
      "width": "string",
      "total_area": "string (e.g., '150 sq ft')",
      "calculation_notes": "string"
    }}
  }},
  "material_costs": {{
    "primary_materials": [{{
      "name": "string",
      "quantity": "float",
      "unit": "string",
      "unit_cost_budget": "float",
      "unit_cost_standard": "float",
      "unit_cost_premium": "float",
      "waste_factor_applied": "float (e.g., 0.15 for 15%)",
      "total_cost": {{"low": "float", "high": "float"}},
      "notes": "string"
    }}],
    "total_material_cost": {{
      "budget_tier": {{"low": "float", "high": "float"}},
      "standard_tier": {{"low": "float", "high": "float"}},
      "premium_tier": {{"low": "float", "high": "float"}},
      "currency": "USD"
    }}
  }},
  "labor_costs": {{
    "diy_option": {{
      "estimated_hours": "float",
      "skill_level_required": "BEGINNER|INTERMEDIATE|ADVANCED|EXPERT",
      "difficulty_rating": "EASY|MODERATE|HARD|VERY_HARD"
    }},
    "professional_option": {{
      "estimated_cost_low": "float",
      "estimated_cost_high": "float",
      "typical_hourly_rate": "float",
      "estimated_hours": "float"
    }}
  }},
  "total_project_cost": {{
    "budget_diy": {{"low": "float", "high": "float"}},
    "budget_pro": {{"low": "float", "high": "float"}},
    "standard_diy": {{"low": "float", "high": "float"}},
    "standard_pro": {{"low": "float", "high": "float"}},
    "premium_pro": {{"low": "float", "high": "float"}}
  }},
  "hazards_and_compliance": {{
    "hazards_detected": [{{
      "hazard": "string",
      "severity": "CRITICAL|HIGH|MODERATE|LOW",
      "description": "string",
      "remediation_required": "boolean"
    }}],
    "permits_required": ["string"],
    "code_compliance_notes": "string"
  }},
  "product_search_queries": [
    {{"query": "string", "estimated_price": "string", "retailer_suggestions": ["string"]}}
  ]
}}

Return ONLY valid JSON (no markdown, no explanations). Be precise with measurements and calculations."""
    
    return prompt
