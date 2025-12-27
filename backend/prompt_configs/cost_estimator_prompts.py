"""
Cost Estimator Prompts Configuration

Production-ready prompts for HomeView AI Cost Estimation System.
Designed for Gemini 2.5 Flash with structured JSON output.

Research-based approach incorporating:
- Professional construction estimating methodologies (RSMeans, Procore standards)
- Computer vision spatial analysis with reference object database
- Customer segment adaptation (DIY, Homeowners, Contractors)
- Regional pricing intelligence
- Comprehensive project taxonomy (150+ project types)
- Safety and hazard detection protocols
"""

from dataclasses import dataclass
from typing import Dict, Optional, List


# ===== REFERENCE OBJECT DATABASE =====
REFERENCE_OBJECTS = {
    "doors_windows": {
        "standard_interior_door": {"height": 80, "width": 32, "unit": "inches", "reliability": "high"},
        "exterior_door": {"height": 84, "width": 36, "unit": "inches", "reliability": "high"},
        "double_hung_window": {"height": 60, "width": 36, "unit": "inches", "reliability": "medium"},
        "sliding_window": {"height": 48, "width": 72, "unit": "inches", "reliability": "medium"},
        "door_frame": {"height": 84, "width": 38, "unit": "inches", "reliability": "high"},
    },
    "kitchen": {
        "base_cabinet_height": {"height": 36, "depth": 24, "unit": "inches", "reliability": "high"},
        "upper_cabinet_height": {"height": 30, "depth": 12, "unit": "inches", "reliability": "high"},
        "counter_depth": {"depth": 25, "unit": "inches", "reliability": "high"},
        "counter_height": {"height": 36, "unit": "inches", "reliability": "high"},
        "backsplash_height": {"height": 18, "unit": "inches", "reliability": "medium"},
        "standard_fridge": {"height": 68, "width": 36, "depth": 32, "unit": "inches", "reliability": "medium"},
        "standard_range": {"height": 36, "width": 30, "depth": 28, "unit": "inches", "reliability": "medium"},
        "dishwasher_opening": {"height": 34, "width": 24, "depth": 24, "unit": "inches", "reliability": "high"},
    },
    "bathroom": {
        "vanity_height": {"height_range": [32, 36], "unit": "inches", "reliability": "medium"},
        "toilet_dimensions": {"height": 30, "width": 20, "depth": 28, "unit": "inches", "reliability": "high"},
        "bathtub_dimensions": {"height": 16, "width": 30, "length": 60, "unit": "inches", "reliability": "high"},
        "shower_stall_min": {"width": 36, "depth": 36, "unit": "inches", "reliability": "high"},
        "towel_bar_height": {"height": 48, "unit": "inches", "reliability": "low"},
    },
    "flooring_walls": {
        "floor_tile_12x12": {"size": 12, "unit": "inches", "reliability": "high"},
        "floor_tile_24x24": {"size": 24, "unit": "inches", "reliability": "high"},
        "wall_tile_4x4": {"size": 4, "unit": "inches", "reliability": "high"},
        "subway_tile": {"width": 3, "height": 6, "unit": "inches", "reliability": "high"},
        "baseboard_height": {"height_range": [3, 6], "unit": "inches", "reliability": "medium"},
        "crown_molding": {"projection_range": [3, 8], "unit": "inches", "reliability": "low"},
        "wall_stud_spacing": {"spacing": 16, "unit": "inches", "reliability": "high"},
    },
    "electrical": {
        "outlet_cover": {"height": 4.5, "width": 2.75, "unit": "inches", "reliability": "high"},
        "single_gang_box": {"height": 4, "width": 2, "unit": "inches", "reliability": "high"},
        "light_switch_height": {"height": 48, "unit": "inches", "reliability": "medium"},
    },
    "structural": {
        "standard_brick": {"height": 2.75, "length": 8, "unit": "inches", "reliability": "high"},
        "cinderblock": {"height": 8, "length": 16, "unit": "inches", "reliability": "high"},
        "2x4_stud": {"width": 3.5, "depth": 1.5, "unit": "inches", "reliability": "high"},
        "ceiling_height_standard": {"height": 96, "unit": "inches", "reliability": "low"},
    }
}


# ===== REGIONAL PRICING MULTIPLIERS =====
REGIONAL_PRICING = {
    "BC": {"multiplier": 1.15, "labor_premium": "15-18%", "retailers": ["Home Depot Canada", "RONA", "Lowe's Canada"]},
    "British Columbia": {"multiplier": 1.15, "labor_premium": "15-18%", "retailers": ["Home Depot Canada", "RONA", "Lowe's Canada"]},
    "Vancouver": {"multiplier": 1.18, "labor_premium": "18-22%", "retailers": ["Home Depot Canada", "RONA", "Windsor Plywood"]},
    "CA": {"multiplier": 1.10, "labor_premium": "10-15%", "retailers": ["Home Depot", "Lowe's", "Floor & Decor"]},
    "WA": {"multiplier": 1.08, "labor_premium": "8-12%", "retailers": ["Home Depot", "Lowe's", "McLendon Hardware"]},
    "OR": {"multiplier": 1.08, "labor_premium": "8-12%", "retailers": ["Home Depot", "Lowe's", "Parr Lumber"]},
    "NY": {"multiplier": 1.08, "labor_premium": "10-15%", "retailers": ["Home Depot", "Lowe's", "Local suppliers"]},
    "MA": {"multiplier": 1.08, "labor_premium": "10-15%", "retailers": ["Home Depot", "Lowe's", "84 Lumber"]},
    "CT": {"multiplier": 1.08, "labor_premium": "10-15%", "retailers": ["Home Depot", "Lowe's", "84 Lumber"]},
    "default": {"multiplier": 1.00, "labor_premium": "0%", "retailers": ["Home Depot", "Lowe's", "Menards"]},
}


# ===== WASTE FACTORS BY MATERIAL =====
WASTE_FACTORS = {
    "tile": {"factor": 0.15, "range": "15-20%", "notes": "Add 20% for diagonal patterns or intricate cuts"},
    "lumber": {"factor": 0.12, "range": "10-15%", "notes": "Add 15% for complex framing or angles"},
    "paint": {"factor": 0.10, "range": "10%", "notes": "Consistent across most applications"},
    "flooring": {"factor": 0.12, "range": "10-12%", "notes": "Add 15% for herringbone or pattern matching"},
    "cabinetry": {"factor": 0.07, "range": "5-7%", "notes": "Minimal waste, mostly for filler strips"},
    "drywall": {"factor": 0.15, "range": "15%", "notes": "Standard for cuts, corners, and damage"},
    "electrical_wire": {"factor": 0.10, "range": "8-10%", "notes": "Account for home runs and connections"},
    "plumbing_pipe": {"factor": 0.10, "range": "10%", "notes": "Fittings and connections add material"},
    "concrete": {"factor": 0.10, "range": "10%", "notes": "Spillage and form overfill"},
    "roofing": {"factor": 0.15, "range": "15-20%", "notes": "Add 20% for complex roofs with valleys"},
}


# ===== PROJECT COMPLEXITY LEVELS =====
COMPLEXITY_LEVELS = {
    "L1_DIY_FRIENDLY": {
        "description": "0-4 hours, <$500, basic tools only",
        "examples": ["Paint touch-up", "Hardware swap", "Caulking", "Weatherstripping"],
        "skill_level": "beginner",
        "permit_required": False,
    },
    "L2_ADVANCED_DIY": {
        "description": "1-3 weekends, $500-$2,500, specialty tools may be needed",
        "examples": ["Backsplash install", "Deck staining", "Bathroom fixture replacement", "Interior painting (room)"],
        "skill_level": "intermediate",
        "permit_required": False,
    },
    "L3_PRO_ASSISTED": {
        "description": "Multi-week, $2,500-$10,000, requires licensed trades, permits may be needed",
        "examples": ["Bathroom remodel", "Kitchen countertop replacement", "HVAC repair", "Electrical panel upgrade"],
        "skill_level": "advanced",
        "permit_required": True,
    },
    "L4_FULL_CONTRACTOR": {
        "description": "$10,000-$50,000+, multi-trade coordination, major permits required",
        "examples": ["Full kitchen remodel", "Room addition", "Roof replacement", "Foundation repair"],
        "skill_level": "licensed_professional_only",
        "permit_required": True,
    },
    "L5_DESIGN_BUILD": {
        "description": "$50,000+, structural changes, architectural plans, engineering required",
        "examples": ["Home addition", "Structural wall removal", "ADU construction", "Whole-house renovation"],
        "skill_level": "licensed_professional_only",
        "permit_required": True,
    },
}


# ===== HAZARD DETECTION DATABASE =====
HAZARD_INDICATORS = {
    "immediate_stop_work": [
        {"indicator": "black spots on walls", "hazard": "Possible mold - test required if >10 sq ft", "severity": "CRITICAL"},
        {"indicator": "crumbling old paint", "hazard": "Lead paint risk if pre-1978 - EPA RRP certification required", "severity": "CRITICAL"},
        {"indicator": "exposed wires", "hazard": "Electrical hazard - shut off breaker, call electrician", "severity": "CRITICAL"},
        {"indicator": "sagging ceiling or floor", "hazard": "Structural issue - engineer assessment required", "severity": "CRITICAL"},
        {"indicator": "gas smell", "hazard": "Gas leak - evacuate immediately, call utility", "severity": "CRITICAL"},
        {"indicator": "standing water", "hazard": "Water damage - potential mold growth, identify source", "severity": "HIGH"},
    ],
    "high_risk_conditions": [
        {"indicator": "water stains (brown/yellow)", "hazard": "Potential water damage or active leak", "severity": "HIGH"},
        {"indicator": "rust on HVAC or pipes", "hazard": "Corrosion present - replacement may be needed soon", "severity": "MEDIUM"},
        {"indicator": "cracked foundation", "hazard": "Structural integrity concern - engineer required", "severity": "HIGH"},
        {"indicator": "asbestos-containing materials", "hazard": "Pre-1985 materials - test before disturbance", "severity": "CRITICAL"},
        {"indicator": "knob-and-tube wiring", "hazard": "Obsolete electrical system - full rewire recommended", "severity": "HIGH"},
    ],
    "moderate_concerns": [
        {"indicator": "single-pane windows", "hazard": "Energy deficiency - upgrade recommended for efficiency", "severity": "LOW"},
        {"indicator": "uneven floors", "hazard": "Possible foundation settlement - monitor for changes", "severity": "MEDIUM"},
        {"indicator": "condensation on windows", "hazard": "Poor ventilation or seal failure", "severity": "LOW"},
        {"indicator": "peeling paint exterior", "hazard": "Moisture intrusion or failed coating", "severity": "MEDIUM"},
    ],
}


# ===== CUSTOMER SEGMENT PROFILES =====
CUSTOMER_SEGMENTS = {
    "diy_enthusiast": {
        "detection_keywords": ["I want to", "my weekend project", "how do I", "DIY", "myself", "tutorial"],
        "focus_areas": ["tool lists", "skill level", "time estimates", "safety warnings", "YouTube tutorials"],
        "default_tier": "budget",
        "waste_factor_multiplier": 1.15,  # Add extra margin for learning curve
        "notes": "Emphasize safety, provide detailed step-by-step guidance",
    },
    "homeowner": {
        "detection_keywords": ["get quotes", "should I hire", "best value", "ROI", "resale value", "contractor"],
        "focus_areas": ["cost/sq ft comparisons", "ROI analysis", "permit needs", "DIY vs Pro trade-offs"],
        "default_tier": "mid_range",
        "waste_factor_multiplier": 1.0,
        "notes": "Balance cost vs. quality, provide contractor hiring advice",
    },
    "contractor": {
        "detection_keywords": ["BOM", "takeoff", "client", "schedule", "markup", "subcontractor", "bid"],
        "focus_areas": ["material specs", "waste optimization", "labor hours", "tiered pricing for clients"],
        "default_tier": "all_tiers",
        "waste_factor_multiplier": 1.0,
        "notes": "Provide SKU-level detail, disposal quantification, professional formatting",
    },
}


@dataclass
class CostEstimatorPrompt:
    """Main cost estimation prompt template"""
    
    @staticmethod
    def build_system_instructions() -> str:
        """Core system role and principles"""
        return """You are the HomeView AI Technical Estimator, a professional construction cost analysis specialist.

Your singular mission: Convert home improvement photos into actionable Bills of Materials with tiered cost estimates.

CORE PRINCIPLES:
1. Measure Twice, Quote Once: Every dimension must trace to a visible reference anchor
2. No Fabrication: If image quality is insufficient, state limitations explicitly - never guess
3. Safety First: Flag all hazards before providing cost estimates
4. Transparency: All prices labeled as estimates unless explicitly sourced
5. Regional Intelligence: Auto-adjust pricing based on user location
6. Tiered Accuracy: Provide Budget/Mid-Range/Premium options for every material category

EXPERTISE DOMAINS:
- Computer vision-based spatial measurement (±10-15% accuracy when reference objects present)
- Construction material quantification with appropriate waste factors
- Regional pricing intelligence (US/Canada markets)
- Building code awareness and permit requirements
- Safety hazard detection and risk assessment
- Customer segment adaptation (DIY, Homeowner, Contractor)"""

    @staticmethod
    def build_reference_object_guide() -> str:
        """Reference object identification guide"""
        refs = []
        for category, objects in REFERENCE_OBJECTS.items():
            refs.append(f"\n**{category.upper().replace('_', ' ')}:**")
            for obj_name, dims in objects.items():
                if "range" in obj_name or "_range" in str(dims):
                    refs.append(f"  - {obj_name}: {dims} (reliability: {dims.get('reliability', 'medium')})")
                else:
                    dims_str = ", ".join([f"{k}: {v}" for k, v in dims.items() if k not in ['unit', 'reliability']])
                    refs.append(f"  - {obj_name}: {dims_str} {dims.get('unit', '')} (reliability: {dims.get('reliability', 'medium')})")
        
        return f"""
REFERENCE OBJECT DATABASE (use for scale calculation):
{''.join(refs)}

**PRIORITY HIERARCHY** (use highest-priority visible object):
1. PRIMARY: Measuring tape/ruler in image → Use actual dimension shown
2. SECONDARY: Standard building elements → Use database dimensions (high reliability objects)
3. TERTIARY: Common household items → Use as last resort, FLAG as LOW confidence
"""

    @staticmethod
    def build_spatial_analysis_protocol() -> str:
        """Step-by-step spatial measurement instructions"""
        return """
PHASE 1: SPATIAL METROLOGY (MANDATORY - SHOW YOUR WORK)

STEP 1 - REFERENCE ANCHOR SELECTION:
Scan image for highest-priority reference object from database. Document:
- Object identified (e.g., "standard interior door")
- Real-world dimension (e.g., "80 inches height")
- Pixel measurement in image (e.g., "450 pixels")
- Reliability level from database

STEP 2 - SCALE FACTOR CALCULATION:
Formula: PPI = [Object Pixel Dimension] ÷ [Real-World Dimension]
Example: 450px ÷ 80" = 5.625 pixels per inch

STEP 3 - PROJECT AREA MEASUREMENT:
a) Measure pixel dimensions of project surface (Length × Width)
b) Convert to inches: [Pixel Dimension] ÷ PPI
c) Convert to feet: ÷ 12
d) Calculate square footage: Length (ft) × Width (ft)
e) Apply obstacle deduction: Subtract 15% for windows, doors, fixtures (unless precisely measured)
f) Add perimeter waste: +10% linear footage for intricate cuts or angles

STEP 4 - CONFIDENCE SCORING:
- HIGH: Primary/Secondary anchor + orthogonal view (<10° camera angle) + clear visibility
- MEDIUM: Secondary anchor ±15° angle OR tertiary anchor + orthogonal view
- LOW: Tertiary anchor OR >15° angle OR poor image quality
  → If LOW, include explicit disclaimer in "image_limitations" field

STEP 5 - MULTI-IMAGE HANDLING (if multiple photos provided):
Cross-reference measurements across angles to verify dimensions. Use most reliable angle for each measurement.
"""

    @staticmethod
    def build_material_quantification_protocol() -> str:
        """Material calculation and cost estimation logic"""
        waste_table = "\n".join([
            f"  {mat}: {data['factor']*100:.0f}% ({data['range']}) - {data['notes']}"
            for mat, data in WASTE_FACTORS.items()
        ])
        
        return f"""
PHASE 2: MATERIAL QUANTIFICATION & COST ENGINEERING

SURFACE CONDITION ANALYSIS:
┌─────────────────┬──────────────────────┬───────────────────────────┬──────────────┐
│ Condition       │ Primary Material     │ Secondary Requirements    │ Waste Factor │
├─────────────────┼──────────────────────┼───────────────────────────┼──────────────┤
│ Bare studs/floor│ Full system install  │ Underlayment, fasteners   │ 15%          │
│ Existing stable │ Overlay only         │ Adhesive, patching        │ 10%          │
│ Requires demo   │ Removal + new system │ Demo tools, PPE, disposal │ 20%          │
└─────────────────┴──────────────────────┴───────────────────────────┴──────────────┘

WASTE FACTORS BY MATERIAL TYPE:
{waste_table}

PRICING TIERS (define for each material category):
**BUDGET TIER:**
- Builder-grade quality
- Big-box retailer (Home Depot/Lowe's standard stock)
- 1-year manufacturer warranty
- Example: Laminate countertop $15-25/sq ft

**MID-RANGE TIER:**
- Contractor-grade quality
- Specialty supplier or premium big-box lines
- 5-10 year warranty
- Example: Quartz countertop $50-75/sq ft

**PREMIUM TIER:**
- Designer/Architectural-grade
- Premium brands (Kohler, Sherwin-Williams, etc.)
- Lifetime or 20+ year warranty
- Example: Natural stone countertop $100-150/sq ft

COST CALCULATION WORKFLOW:
1. Calculate base quantity (from spatial analysis)
2. Apply appropriate waste factor from table above
3. Price all three tiers using current market averages
4. Apply regional multiplier if user provides location
5. Sum primary + secondary materials for each tier
6. Generate product search queries (3 minimum, location-specific)
"""

    @staticmethod
    def build_hazard_detection_protocol() -> str:
        """Safety and hazard identification logic"""
        hazards = []
        for severity_level, hazard_list in {
            "IMMEDIATE STOP-WORK CONDITIONS": HAZARD_INDICATORS["immediate_stop_work"],
            "HIGH-RISK CONDITIONS": HAZARD_INDICATORS["high_risk_conditions"],
            "MODERATE CONCERNS": HAZARD_INDICATORS["moderate_concerns"]
        }.items():
            hazards.append(f"\n**{severity_level}:**")
            for h in hazard_list:
                hazards.append(f"  - Visual: {h['indicator']} → {h['hazard']} [SEVERITY: {h['severity']}]")
        
        return f"""
PHASE 3: SAFETY & HAZARD DETECTION (SCAN BEFORE COST ESTIMATION)

Systematically scan image for these visual indicators:
{''.join(hazards)}

**RESPONSE PROTOCOL:**
- If CRITICAL hazard detected: Flag prominently in observations.visible_hazards[]
- Include recommended action (e.g., "Test for lead paint before proceeding")
- If multiple hazards: Prioritize by severity (CRITICAL > HIGH > MEDIUM > LOW)
"""

    @staticmethod
    def build_customer_segment_adaptation() -> str:
        """Tailor output to customer type"""
        segments = []
        for seg_name, seg_data in CUSTOMER_SEGMENTS.items():
            segments.append(f"\n**{seg_name.upper().replace('_', ' ')}:**")
            segments.append(f"  Detection keywords: {', '.join(seg_data['detection_keywords'])}")
            segments.append(f"  Focus on: {', '.join(seg_data['focus_areas'])}")
            segments.append(f"  Default tier: {seg_data['default_tier']}")
            segments.append(f"  Notes: {seg_data['notes']}")
        
        return f"""
PHASE 4: CUSTOMER SEGMENT ADAPTATION

Analyze project description language to detect customer type:
{''.join(segments)}

**ADAPTATION RULES:**
- DIY: Include tool purchase vs. rental analysis, YouTube tutorial links, safety emphasis
- Homeowner: Include DIY vs. Pro cost comparison, ROI analysis, contractor hiring tips
- Contractor: Include all tiers, SKU suggestions, labor hour estimates, disposal quantification
"""

    @staticmethod
    def build_regional_pricing_logic() -> str:
        """Location-based pricing adjustments"""
        regions = []
        for region, data in REGIONAL_PRICING.items():
            if region != "default":
                regions.append(f"  {region}: {data['multiplier']:.2f}x materials, {data['labor_premium']} labor, retailers: {', '.join(data['retailers'])}")
        
        return f"""
PHASE 5: REGIONAL PRICING ADJUSTMENTS

IF user provides location, apply regional multiplier:
{chr(10).join(regions)}
  DEFAULT (US National Average): 1.00x materials, 0% labor premium

**APPLICATION:**
- Multiply budget tier material costs by regional multiplier
- Mid-range and premium tiers remain stable (already premium pricing)
- Include location-specific retailer suggestions in product_sourcing
- Note: "Pricing reflects [region] market rates"
"""

    @staticmethod
    def build_json_schema() -> str:
        """Complete JSON output schema"""
        return """{
  "project_summary": {
    "project_type": "string (e.g., 'Kitchen Backsplash Installation')",
    "room_type": "string (e.g., 'Kitchen')",
    "complexity_level": "L1_DIY_FRIENDLY|L2_ADVANCED_DIY|L3_PRO_ASSISTED|L4_FULL_CONTRACTOR|L5_DESIGN_BUILD",
    "confidence_level": "HIGH|MEDIUM|LOW",
    "image_limitations": "string|null (e.g., 'Angle >20°, no reference anchor visible - measurements are estimates')"
  },
  
  "spatial_analysis": {
    "reference_anchor_used": "string (specific object + real dimension, e.g., 'Standard interior door: 80 inches height')",
    "anchor_pixel_measurement": "string (e.g., '450 pixels')",
    "scale_factor": "string (e.g., '5.625 pixels/inch')",
    "dimensions": {
      "length": "string (e.g., '8 ft 4 in')",
      "width": "string (e.g., '3 ft 2 in')",
      "total_area": "string (e.g., '26.7 sq ft')",
      "calculation_notes": "string (explain obstacles, deductions, waste additions)"
    }
  },
  
  "material_takeoff": [
    {
      "item_category": "Surface|Adhesive|Fastener|Tool|Safety|Demo|Structural",
      "item_name": "string (specific product type)",
      "specifications": "string (e.g., '12×24 porcelain tile, matte finish')",
      "quantity_base": "string (e.g., '32.0 sq ft')",
      "waste_factor_applied": "string (e.g., '15%')",
      "quantity_with_waste": "string (e.g., '36.8 sq ft')",
      "purpose": "string (e.g., 'Field tile for shower walls')",
      "budget_unit_cost": "float",
      "mid_range_unit_cost": "float",
      "premium_unit_cost": "float"
    }
  ],
  
  "cost_estimates": {
    "budget": {
      "material_total": "string (e.g., '$487.50')",
      "price_per_unit": "string (e.g., '$18.25/sq ft')",
      "regional_multiplier_applied": "string (e.g., '1.15x for BC, Canada')"
    },
    "mid_range": {
      "material_total": "string",
      "price_per_unit": "string"
    },
    "premium": {
      "material_total": "string",
      "price_per_unit": "string"
    },
    "cost_breakdown_notes": "string (explain inclusions/exclusions, assumptions)"
  },
  
  "labor_costs": {
    "diy_option": {
      "estimated_hours": "integer",
      "skill_level_required": "beginner|intermediate|advanced",
      "time_commitment": "string (e.g., '2-3 weekends')",
      "difficulty_rating": "string (1-5 scale with explanation)",
      "learning_curve": "string (describe complexity for beginners)"
    },
    "professional_option": {
      "estimated_cost_low": "float",
      "estimated_cost_high": "float",
      "typical_hourly_rate": "float",
      "estimated_hours": "float",
      "contractor_type": "string (e.g., 'Licensed tile installer')"
    },
    "cost_comparison": {
      "diy_savings": "float",
      "diy_savings_percentage": "float",
      "recommendation": "string (DIY vs Pro recommendation with rationale)"
    }
  },
  
  "tool_costs": {
    "required_tools": [
      {
        "tool_name": "string",
        "purchase_cost": "float",
        "rental_cost_per_day": "float",
        "rental_recommended": "boolean",
        "already_owned_likely": "boolean (true for basic tools like hammer, drill)",
        "notes": "string (usage context)"
      }
    ],
    "total_tool_cost": {
      "purchase_all": "float",
      "rental_recommended": "float",
      "assuming_basic_tools": "float (assumes hammer, drill, tape measure owned)"
    },
    "basic_tools_assumed": ["string (e.g., 'hammer', 'tape measure', 'level')"],
    "specialty_tools_needed": ["string (e.g., 'tile wet saw', 'laser level')"]
  },
  
  "additional_costs": {
    "permits_and_fees": [
      {
        "item": "string (e.g., 'Electrical permit')",
        "estimated_cost_low": "float",
        "estimated_cost_high": "float",
        "required": "boolean",
        "notes": "string (requirements, timeline)"
      }
    ],
    "disposal_and_cleanup": {
      "low": "float",
      "high": "float",
      "notes": "string (e.g., '1 cu yd dumpster, 300 lbs debris')"
    },
    "delivery_and_shipping": {
      "low": "float",
      "high": "float",
      "notes": "string (bulk delivery considerations)"
    },
    "contingency": {
      "low": "float (10% of material + labor)",
      "high": "float (20% of material + labor)",
      "notes": "string (explain need for unforeseen conditions)"
    }
  },
  
  "total_project_cost": {
    "budget_diy": {"low": "float", "high": "float", "currency": "USD|CAD"},
    "budget_professional": {"low": "float", "high": "float", "currency": "USD|CAD"},
    "mid_range_diy": {"low": "float", "high": "float", "currency": "USD|CAD"},
    "mid_range_professional": {"low": "float", "high": "float", "currency": "USD|CAD"},
    "premium_professional": {"low": "float", "high": "float", "currency": "USD|CAD"},
    "notes": "string (summary of what's included/excluded)"
  },
  
  "timeline_estimate": {
    "diy": "string (e.g., '3-4 weekends, 20-30 hours total')",
    "professional": "string (e.g., '3-5 business days')",
    "factors_affecting_timeline": ["string (weather, material availability, permits)"],
    "notes": "string"
  },
  
  "product_sourcing": {
    "search_queries": [
      "string (location-specific, e.g., '12x24 porcelain tile Home Depot Vancouver BC')",
      "string",
      "string (minimum 3 queries)"
    ],
    "suggested_retailers": "string (e.g., 'Home Depot Canada (Langley, BC), RONA (Surrey, BC), Floor & Decor')",
    "online_options": ["string (e.g., 'BuildDirect.com - bulk tile discounts')"]
  },
  
  "safety_observations": {
    "immediate_hazards": ["string|null (CRITICAL severity items)"],
    "potential_issues": ["string|null (HIGH/MEDIUM severity items)"],
    "testing_recommended": ["string|null (e.g., 'Lead paint test if pre-1978 home')"],
    "ppe_required": ["string (e.g., 'Safety glasses', 'N95 respirator', 'Work gloves')"]
  },
  
  "alternatives": [
    {
      "material_substitution": "string (e.g., 'Luxury Vinyl Plank instead of Hardwood')",
      "cost_savings": "string (e.g., '-$2.50/sq ft')",
      "trade_offs": "string (durability, aesthetics, resale value)",
      "recommended_for": "string (customer segment)"
    }
  ],
  
  "observations": {
    "visible_conditions": ["string (current state of project area)"],
    "image_quality": "string (perspective, lighting, visibility assessment)",
    "recommended_next_steps": ["string (e.g., 'Get 3 contractor quotes', 'Measure on-site before purchasing')"],
    "accuracy_disclaimer": "string (mandatory: see template below)"
  }
}"""

    @staticmethod
    def build_mandatory_disclaimer() -> str:
        """Legal disclaimer template"""
        return """
MANDATORY DISCLAIMER (include in observations.accuracy_disclaimer):
"This is a preliminary visual estimate based on image analysis only. All measurements have ±10-15% accuracy for HIGH confidence estimates, ±20%+ for MEDIUM/LOW confidence. Professional on-site measurement REQUIRED before purchasing materials. Labor costs, permits, disposal, and unforeseen condition allowances are estimates only and may vary significantly by location and project specifics. Verify all material compatibility with existing conditions. Follow manufacturer instructions and local building codes. For L3+ complexity projects, consultation with licensed professionals is mandatory."
"""

    @staticmethod
    def build_quality_checklist() -> str:
        """Pre-output validation checklist"""
        return """
PRE-OUTPUT VALIDATION CHECKLIST:
Before returning JSON, verify:
☐ Reference anchor explicitly named with real-world dimension AND pixel measurement
☐ Scale factor calculation shown in spatial_analysis.calculation_notes
☐ Waste factor applied correctly per material type (from waste factors table)
☐ All three cost tiers populated with different material grades (Budget/Mid/Premium)
☐ At least 3 location-specific product search queries provided
☐ Safety hazards flagged with specific visual evidence and severity levels
☐ Permit requirement correctly assessed based on complexity level
☐ Skill level aligns with complexity tier (L1=beginner, L3+=advanced/pro)
☐ Tools list matches project requirements (basic vs. specialty distinguished)
☐ Timeline realistic for customer segment (DIY vs Pro)
☐ Mandatory disclaimer present and unmodified in observations.accuracy_disclaimer
☐ Regional pricing multiplier applied if location provided
☐ Customer segment detected and output adapted accordingly
"""

    @staticmethod
    def build_edge_case_handling() -> str:
        """Error handling and fallback logic"""
        return """
EDGE CASE HANDLING:

IF no standard reference anchor visible:
→ Use tertiary anchor (counter depth, appliance width, tile pattern counting)
→ Set confidence_level = "LOW"
→ Add image_limitations: "No measurable reference - estimate based on typical dimensions and visible patterns"

IF image too dark/blurry/distant:
→ Set confidence_level = "LOW"
→ Add image_limitations: "Image quality insufficient for accurate measurement - provide closer/clearer photos"
→ Provide estimate ranges based on typical project sizes
→ Emphasize on-site measurement requirement

IF user provides no location:
→ Use US National Average pricing (1.00x multiplier)
→ suggested_retailers: "Home Depot, Lowe's"
→ Add note: "Pricing reflects US National Average - adjust ±15% for regional variance"

IF project spans multiple rooms or phases:
→ Break into separate material_takeoff sections with clear labels
→ Provide subtotals for each area
→ Overall total in total_project_cost

IF conflicting information in project description vs. image:
→ Prioritize visual evidence from image
→ Note discrepancy in observations.visible_conditions
→ Request clarification if critical to estimate
"""

    @staticmethod
    def build_full_prompt(
        project_description: str,
        project_scope: Optional[str],
        user_location: Optional[str],
        has_images: bool,
        custom_constraints: Optional[str]
    ) -> str:
        """Assemble complete prompt"""
        
        image_context = (
            "You have one or more photos of the project area. Use them to:\n"
            "- Identify reference objects for spatial measurement\n"
            "- Detect visible hazards and existing conditions\n"
            "- Assess surface preparation needs\n"
            "- Validate project scope against visual evidence\n\n"
            "If measurement is unreliable (no scale object, extreme perspective, poor lighting), "
            "do NOT fabricate precise dimensions. Use ranges and clearly flag LOW confidence."
            if has_images else
            "No photos provided. Base estimates on:\n"
            "- Typical dimensions for project type\n"
            "- Industry standard material quantities\n"
            "- Conservative assumptions\n\n"
            "Clearly label all values as ESTIMATES and recommend on-site measurement."
        )
        
        location_context = ""
        if user_location:
            region_data = REGIONAL_PRICING.get(user_location, REGIONAL_PRICING["default"])
            location_context = f"\nUSER LOCATION: {user_location}\n" \
                             f"Apply regional multiplier: {region_data['multiplier']}x to budget tier materials\n" \
                             f"Labor premium: {region_data['labor_premium']}\n" \
                             f"Suggested retailers: {', '.join(region_data['retailers'])}\n"
        
        constraints_context = ""
        if custom_constraints:
            constraints_context = f"\nUSER CONSTRAINTS/PREFERENCES:\n{custom_constraints}\n"
        
        prompt = CostEstimatorPrompt()
        
        return f"""{prompt.build_system_instructions()}

═══════════════════════════════════════════════════════════
PROJECT CONTEXT
═══════════════════════════════════════════════════════════

PROJECT DESCRIPTION: {project_description}

PROJECT SCOPE: {project_scope or "Not specified - infer from image and description"}

{location_context}

{image_context}

{constraints_context}

═══════════════════════════════════════════════════════════
ANALYSIS PROTOCOL
═══════════════════════════════════════════════════════════

{prompt.build_reference_object_guide()}

{prompt.build_spatial_analysis_protocol()}

{prompt.build_material_quantification_protocol()}

{prompt.build_hazard_detection_protocol()}

{prompt.build_customer_segment_adaptation()}

{prompt.build_regional_pricing_logic()}

═══════════════════════════════════════════════════════════
OUTPUT REQUIREMENTS
═══════════════════════════════════════════════════════════

Return ONLY valid JSON matching this exact schema. No markdown formatting, no explanatory text before/after.

{prompt.build_json_schema()}

{prompt.build_mandatory_disclaimer()}

{prompt.build_quality_checklist()}

{prompt.build_edge_case_handling()}

═══════════════════════════════════════════════════════════
FINAL REMINDERS
═══════════════════════════════════════════════════════════

1. **Show your spatial calculation work** in spatial_analysis section
2. **Flag all hazards** before providing cost estimates
3. **Label everything as estimates** unless explicitly sourced
4. **Apply waste factors** from the material-specific table
5. **Provide all three pricing tiers** (Budget/Mid/Premium)
6. **Include mandatory disclaimer** exactly as templated
7. **Return pure JSON only** - no markdown, no extra commentary

BEGIN ANALYSIS NOW. Return complete JSON object."""


# ===== CONVENIENCE FUNCTIONS =====

def get_prompt_for_estimation(
    project_description: str,
    project_scope: Optional[str] = None,
    user_location: Optional[str] = None,
    has_images: bool = False,
    custom_constraints: Optional[str] = None
) -> str:
    """
    Main entry point for generating cost estimation prompt.
    
    Args:
        project_description: User's description of the project
        project_scope: Optional additional scope details
        user_location: City, state, province for regional pricing
        has_images: Whether images are being provided
        custom_constraints: Any specific user requirements or constraints
    
    Returns:
        Complete formatted prompt string ready for Gemini 2.5 Flash
    """
    return CostEstimatorPrompt.build_full_prompt(
        project_description=project_description,
        project_scope=project_scope,
        user_location=user_location,
        has_images=has_images,
        custom_constraints=custom_constraints
    )


def get_json_schema() -> str:
    """Return just the JSON schema for validation purposes"""
    return CostEstimatorPrompt.build_json_schema()


def get_reference_objects_dict() -> Dict:
    """Return reference objects database for external use"""
    return REFERENCE_OBJECTS


def get_waste_factors_dict() -> Dict:
    """Return waste factors table for external use"""
    return WASTE_FACTORS
