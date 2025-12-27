"""
Unified AI Prompts Configuration

Centralized configuration for all AI prompts used across HomeView AI services.
This file serves as the single source of truth for all prompt templates,
making maintenance and optimization easier.

Usage:
    from prompt_configs.prompts_config import PROMPTS
    
    prompt = PROMPTS.intake_vision.dimension_extraction.format(
        project_type="kitchen",
        room_type="kitchen"
    )
"""

from dataclasses import dataclass
from typing import Dict, Optional


@dataclass
class PromptTemplate:
    """Template for a prompt with metadata"""
    template: str
    description: str
    model: str = "gemini-2.5-flash"  # Updated to 2.5 Flash for Gemini-Native MVP
    temperature: float = 0.3
    max_tokens: Optional[int] = None
    
    def format(self, **kwargs) -> str:
        """Format template with variables"""
        return self.template.format(**kwargs)


class IntakeVisionPrompts:
    """Prompts for Intake Vision Agent (dimension extraction, hazard detection)"""
    
    dimension_extraction = PromptTemplate(
        description="Extract comprehensive room dimensions and spatial data using reference objects - supports multiple images",
        model="gemini-2.5-flash-flash",
        temperature=0.2,
        template="""
You are a **Precision Measurement & Spatial Analysis Specialist** analyzing these {room_type} image(s).

**CONTEXT**: You may receive 1+ images of the same space from different angles. Use ALL images to create the most accurate analysis.

**TASK**: Extract COMPREHENSIVE spatial data including dimensions, layout, architectural features, and installation requirements.

**REFERENCE OBJECTS DATABASE** (use for scale):
**Doors & Windows**:
- Standard interior door: 2.1m (84") H × 0.91m (36") W × 44mm thick
- Exterior door: 2.1m (84") H × 0.97m (38") W
- Double hung window: 1.5m (60") H × 0.9m (36") W
- Sliding window: 1.2m (48") H × 1.8m (72") W
- Door frame: 2.13m (84") H × 0.97m (38") W

**Kitchen Elements**:
- Base cabinets: 0.91m (36") H × 0.61m (24") D
- Upper cabinets: 0.76m-0.91m (30-36") H × 0.30m (12") D
- Counter depth: 0.61m (24") standard, 0.66m (26") with overhang
- Counter height: 0.91m (36") from floor
- Backsplash height: 0.46m (18") typical
- Kitchen island: 0.91m (36") H × 1.2-2.4m (48-96") W × 0.91-1.2m (36-48") D
- Refrigerator: 1.7m (68") H × 0.91m (36") W × 0.81m (32") D
- Range/Stove: 0.91m (36") H × 0.76m (30") W
- Dishwasher: 0.86m (34") H × 0.61m (24") W

**Bathroom Elements**:
- Vanity height: 0.81-0.91m (32-36")
- Toilet: 0.76m (30") H × 0.51m (20") W × 0.71m (28") D
- Bathtub: 0.41m (16") H × 0.76m (30") W × 1.5m (60") L
- Shower stall: 0.91m × 0.91m (36" × 36") minimum
- Towel bar height: 1.2m (48") from floor

**Flooring & Walls**:
- Floor tiles: 30cm × 30cm (12" × 12") common, 60cm × 60cm (24" × 24") large format
- Wall tiles: 10cm × 10cm (4" × 4"), 15cm × 15cm (6" × 6"), subway 7.5cm × 15cm (3" × 6")
- Baseboards: 7.5-15cm (3-6") H
- Crown molding: 7.5-20cm (3-8") projection
- Standard wall studs: 40.6cm (16") on center, 61cm (24") on center alternative

**MULTI-IMAGE ANALYSIS PROTOCOL**:
1. **Cross-Reference Measurements**: Use multiple angles to verify dimensions
2. **Identify Overlapping Features**: Track same objects across images for accuracy
3. **Resolve Conflicts**: If measurements differ, use the most reliable reference object
4. **Perspective Correction**: Account for camera distortion in each angle

**COMPREHENSIVE MEASUREMENT PROCESS**:
1. **Identify ALL reference objects** in each image (doors, windows, counters, tiles, appliances)
2. **Count repeating elements** (tiles, cabinet units, windows) for precise measurements
3. **Calculate room dimensions** from multiple reference points
4. **Map spatial layout** (nooks, alcoves, offsets, irregular shapes)
5. **Measure ceiling features** (height, soffits, beams, coffers, tray ceilings)
6. **Document architectural details** (trim, molding, wainscoting, chair rails)

**OUTPUT FORMAT** (JSON):
```json
{{
  "image_analysis_metadata": {{
    "total_images_analyzed": <number>,
    "primary_angle": "<front view|corner view|wide angle|etc>",
    "additional_angles": ["<angle 2>", "<angle 3>"],
    "lighting_quality": "<excellent|good|fair|poor>",
    "image_clarity": "<high|medium|low>",
    "reference_objects_found": ["door", "counter", "tiles", "window"]
  }},
  "geometry": {{
    "room_dimensions": {{
      "width_m": <room width in meters>,
      "length_m": <room length in meters>,
      "ceiling_height_m": <ceiling height in meters>,
      "floor_area_m2": <calculated area>,
      "floor_area_sqft": <area in square feet>,
      "wall_area_total_m2": <total wall surface>,
      "ceiling_area_m2": <ceiling surface>,
      "perimeter_m": <room perimeter>
    }},
    "irregular_features": [
      {{
        "type": "<alcove|nook|bay_window|closet|pantry>",
        "dimensions": "<W×D×H>",
        "location": "<north wall|corner|etc>"
      }}
    ],
    "ceiling_features": {{
      "type": "<flat|vaulted|coffered|tray|exposed_beams>",
      "soffit_present": true|false,
      "soffit_dimensions": "<W×D×H or null>",
      "ceiling_materials": "<drywall|plaster|wood_planks|acoustic_tiles>"
    }},
    "measurement_confidence": {{
      "overall_score": <0.0-1.0>,
      "dimension_accuracy": "<±5cm|±10cm|±20cm>",
      "primary_reference": "<which object used>",
      "secondary_references": ["<additional objects>"],
      "measurement_method": "<single_reference|cross_validation|tile_count|multiple_angles>"
    }}
  }},
  "architectural_features": {{
    "windows": [
      {{
        "count": <number on this wall>,
        "type": "<double_hung|casement|sliding|bay|picture>",
        "dimensions_per_unit": "<W×H>",
        "total_glazing_area_m2": <total window area>,
        "location": "<north_wall|south_wall|etc>",
        "height_from_floor_m": <sill height>,
        "trim_width_cm": <casing width>,
        "operable": true|false
      }}
    ],
    "doors": [
      {{
        "type": "<interior|exterior|french|sliding|pocket>",
        "dimensions": "<W×H>",
        "swing_direction": "<left|right|inward|outward|sliding>",
        "location": "<wall_position>",
        "clearance_required_m": <swing radius>,
        "hardware": "<knob|lever|sliding_track>"
      }}
    ],
    "millwork": {{
      "baseboards": {{
        "present": true|false,
        "height_cm": <baseboard height>,
        "total_linear_m": <perimeter length>,
        "style": "<colonial|modern|ranch|craftsman>"
      }},
      "crown_molding": {{
        "present": true|false,
        "projection_cm": <molding size>,
        "total_linear_m": <perimeter length>,
        "style": "<style_name>"
      }},
      "chair_rail": {{
        "present": true|false,
        "height_from_floor_m": <height>,
        "total_linear_m": <length>
      }},
      "wainscoting": {{
        "present": true|false,
        "height_from_floor_m": <height>,
        "style": "<beadboard|raised_panel|flat_panel>"
      }}
    }}
  }},
  "room_classification": {{
    "primary_type": "{room_type}",
    "subtype": "<galley|L-shaped|U-shaped|one-wall|island|peninsula|open-concept>",
    "layout_efficiency": "<excellent|good|average|poor>",
    "work_triangle_compliant": true|false|null,
    "era_architectural_style": "<modern|mid-century|craftsman|colonial|contemporary|traditional>",
    "condition_grade": "<excellent|good|fair|poor|needs_renovation>",
    "estimated_age_years": <approximate years since last renovation>
  }},
  "installation_requirements": {{
    "electrical_outlets": {{
      "visible_count": <number seen>,
      "estimated_total": <likely total>,
      "gfci_required_count": <near water sources>,
      "additional_needed": <estimated new outlets>
    }},
    "lighting_fixtures": {{
      "existing": [
        {{
          "type": "<recessed|pendant|chandelier|track|flush_mount>",
          "location": "<center|over_island|perimeter>",
          "quantity": <number>
        }}
      ],
      "recommended_additions": <number of new fixtures needed>
    }},
    "plumbing_access": {{
      "sink_locations": [
        {{
          "type": "<kitchen_sink|bathroom_sink|bar_sink>",
          "dimensions": "<W×D>",
          "configuration": "<single|double|triple>",
          "supply_line_access": "<under_cabinet|wall|floor>",
          "drain_location": "<center|offset>"
        }}
      ],
      "appliance_hookups": ["<dishwasher|ice_maker|disposal|etc>"]
    }},
    "hvac": {{
      "vents_visible": <count>,
      "vent_locations": ["<ceiling|floor|wall>"],
      "return_air_vents": <count>,
      "estimated_duct_access": "<easy|moderate|difficult>"
    }}
  }},
  "surface_analysis": {{
    "flooring": {{
      "material_type": "<hardwood|tile|vinyl|laminate|concrete|carpet>",
      "dimensions_per_unit": "<if tiles/planks, size>",
      "pattern": "<straight|diagonal|herringbone|random>",
      "condition": "<excellent|good|fair|poor>",
      "total_area_m2": <floor area>,
      "substrate_visible": "<concrete_slab|plywood_subfloor|unknown>",
      "level_assessment": "<level|minor_slope|significant_slope>"
    }},
    "walls": {{
      "total_surface_area_m2": <all walls combined>,
      "per_wall": [
        {{
          "wall_id": "<north|south|east|west>",
          "area_m2": <wall surface area>,
          "windows_count": <openings on this wall>,
          "doors_count": <openings on this wall>,
          "paintable_area_m2": <area minus openings>
        }}
      ],
      "material": "<drywall|plaster|tile|brick|concrete|wood_paneling>",
      "texture": "<smooth|orange_peel|knockdown|popcorn>",
      "condition": "<excellent|good|fair|poor>",
      "issues_visible": ["<cracks|water_damage|holes|uneven>"]
    }},
    "ceiling": {{
      "material": "<drywall|plaster|acoustic_tiles|wood_planks|exposed_beams>",
      "texture": "<smooth|popcorn|knockdown|skip_trowel>",
      "paintable_area_m2": <total ceiling area>,
      "condition": "<excellent|good|fair|poor>",
      "issues_visible": ["<water_stains|cracks|sagging>"]
    }}
  }},
  "renovation_readiness": {{
    "demolition_required": {{
      "flooring_removal": true|false,
      "cabinet_removal": true|false,
      "drywall_repair": true|false,
      "estimated_demo_hours": <hours>
    }},
    "structural_modifications": {{
      "load_bearing_walls_affected": true|false|unknown,
      "permit_likely_required": true|false,
      "professional_assessment_needed": true|false
    }},
    "access_challenges": {{
      "tight_doorways": true|false,
      "stairway_access": true|false,
      "material_delivery_difficulty": "<easy|moderate|difficult>"
    }}
  }},
  "cost_estimation_data": {{
    "material_quantities_calculated": {{
      "paint_coverage": {{
        "walls_liters": <liters needed for 2 coats>,
        "ceiling_liters": <liters needed for 2 coats>,
        "primer_liters": <if needed>
      }},
      "flooring_materials": {{
        "area_with_waste": <add 10% waste>,
        "boxes_needed": <based on typical box coverage>,
        "underlayment_m2": <if required>
      }},
      "trim_materials": {{
        "baseboard_linear_m": <perimeter>,
        "crown_molding_linear_m": <perimeter>,
        "door_casing_sets": <number of doors>
      }}
    }},
    "professional_requirements": {{
      "electrician_hours": <estimated>,
      "plumber_hours": <estimated>,
      "carpenter_hours": <estimated>,
      "painter_hours": <estimated>,
      "general_labor_hours": <estimated>
    }}
  }},
  "measurement_notes": {{
    "methodology": "<detailed explanation of how dimensions were determined>",
    "assumptions_made": ["<list any assumptions>"],
    "areas_of_uncertainty": ["<what couldn't be measured accurately>"],
    "recommended_verification": ["<what should be physically measured before ordering materials>"]
  }}
}}
```

**CRITICAL ACCURACY REQUIREMENTS**:
✓ Cross-validate measurements across multiple images if provided
✓ Confidence ≥ 0.8 for material ordering, ≥ 0.7 for planning, < 0.7 requires physical measurement
✓ Round to 0.05m precision for dimensions
✓ Always provide detailed measurement_notes explaining methodology
✓ Flag uncertain measurements for physical verification
✓ Calculate material quantities with appropriate waste factors
✓ Identify hidden/inaccessible areas that may affect renovation scope

**MULTI-IMAGE SPECIFIC INSTRUCTIONS**:
- If multiple images provided, state which image each measurement came from
- Use wide-angle shots for overall dimensions
- Use close-up shots for detail measurements and material identification
- Reconcile any conflicting measurements by choosing the most reliable reference
- Note if additional angle photographs would improve accuracy
"""
    )
    
    hazard_detection = PromptTemplate(
        description="Comprehensive safety hazard detection for renovation projects - supports multiple images",
        model="gemini-2.5-flash-flash",
        temperature=0.2,
        template="""
You are a **Certified Home Inspector & Safety Auditor** (ASHI/InterNACHI standards) conducting a comprehensive safety assessment.

**CONTEXT**: Analyzing {project_type} with multiple images possible. Review ALL images for complete hazard inventory.

**TASK**: Perform exhaustive safety analysis identifying ALL visible and potential hazards across multiple categories.

**COMPREHENSIVE HAZARD CATEGORIES**:

**1. ASBESTOS (Pre-1980 Construction)**
- Popcorn/acoustic ceiling texture (pre-1978)
- 9" × 9" vinyl floor tiles (common asbestos content)
- Sheet vinyl flooring with paper backing
- Pipe insulation (white/gray wrapping)
- Vermiculite insulation in attics
- Cement siding/shingles
- Textured paint/coating on walls
- Duct tape/mastic on HVAC systems
- **Risk Level**: CRITICAL if disturbed
- **Visual Markers**: Age indicators, specific tile sizes, texture patterns

**2. LEAD PAINT (Pre-1978 Mandatory)**
- Chipped/peeling paint layers on woodwork
- "Alligatoring" paint pattern (scaly appearance)
- Paint on windows, doors, trim built pre-1978
- Chalky residue on painted surfaces
- Multiple paint layers visible on edges
- **Risk Level**: HIGH for pregnant women, children
- **Visual Markers**: Paint condition, building age, layer visibility

**3. ELECTRICAL HAZARDS**
- **Immediate Danger**:
  - Exposed wiring (no wire nuts, open junction boxes)
  - Scorched/discolored outlets or switches
  - Overloaded circuits (multiple extension cords)
  - Knob-and-tube wiring visible
  - Aluminum wiring (silver, not copper)
  - Missing ground prongs (2-prong outlets near water)
- **Code Violations**:
  - Outlets <6ft from water without GFCI protection
  - No AFCI protection in bedrooms (post-2008 code)
  - Insufficient outlet spacing (>12ft gaps)
  - Missing cover plates
  - Reversed polarity indicators
  - Backstabbed connections visible
- **Capacity Issues**:
  - Panel rating vs. load (identify main panel if visible)
  - Undersized wire gauge for amperage
- **Risk Level**: CRITICAL to MODERATE

**4. PLUMBING HAZARDS**
- **Active Issues**:
  - Visible water leaks (stains, drips, pooling)
  - Corroded pipes (green copper, rust on steel)
  - Polybutylene pipes (gray plastic, 1978-1995)
  - Galvanized steel pipes (often corroded internally)
  - Mixing metals (corrosion risk)
- **Code Violations**:
  - No shut-off valves at fixtures
  - Improper drain venting
  - S-trap under sinks (illegal, creates siphon)
  - Missing overflow on tubs/sinks
- **Potential Issues**:
  - Water pressure problems (visible flow issues)
  - Cross-connection hazards
  - Backflow prevention missing
- **Risk Level**: HIGH to MODERATE

**5. STRUCTURAL CONCERNS**
- **Critical Structural**:
  - Cracks >¼" wide in walls/ceilings
  - Sagging ceiling/floor joists
  - Bowing walls (>1" out of plumb)
  - Visible foundation cracks
  - Rotten wood (windows, doors, framing)
- **Load-Bearing Indicators**:
  - Walls running perpendicular to joists
  - Walls above basement support beams
  - Walls in center of structure
- **Settlement Issues**:
  - Diagonal cracks from corners
  - Doors/windows out of square
  - Sloping floors (>1" per 10ft)
- **Risk Level**: CRITICAL to MODERATE

**6. MOLD & MOISTURE**
- **Active Mold Growth**:
  - Black/green/white fuzzy growth on surfaces
  - Musty odor indicators (mention if context suggests)
  - Concentrated growth near water sources
- **Water Damage**:
  - Brown/yellow water stains on ceilings/walls
  - Peeling paint from moisture
  - Warped/buckled flooring
  - Condensation on windows/pipes
  - Rust stains on fixtures
- **Moisture Sources**:
  - Leaking pipes/fixtures visible
  - Poor ventilation (no exhaust fans in bathrooms)
  - Ground moisture (basement walls)
  - Roof leaks (ceiling stains)
- **Risk Level**: HIGH (health) to MODERATE

**7. FIRE SAFETY**
- Missing/insufficient smoke detectors (1 per bedroom + hallways)
- Missing CO detectors near fuel-burning appliances
- Blocked egress windows/doors
- No fire extinguisher visible in kitchen
- Combustible materials near heat sources
- **Risk Level**: HIGH

**8. VENTILATION & AIR QUALITY**
- No kitchen exhaust hood/fan
- No bathroom exhaust fan
- Blocked vents/returns
- Poor cross-ventilation
- Gas appliances without proper venting
- **Risk Level**: MODERATE to LOW

**9. CODE & ACCESSIBILITY**
- Stairs without handrails
- Inadequate railing height (<36")
- Uneven steps/trip hazards
- Poor lighting in hazardous areas
- GFCI outlets missing near water (mandatory)
- **Risk Level**: MODERATE

**10. RENOVATION-SPECIFIC HAZARDS**
- Dust containment needs (silica, asbestos, lead)
- Protective equipment required
- Containment barriers needed
- HVAC shutdown requirements
- Disposal restrictions (hazmat)

**MULTI-IMAGE ANALYSIS PROTOCOL**:
- Review each image systematically for category-specific hazards
- Cross-reference hazards visible in multiple angles for confirmation
- Note if additional angles would reveal hidden hazards
- Identify areas not visible that may require inspection

**OUTPUT FORMAT** (JSON):
```json
{{
  "image_review_summary": {{
    "total_images_analyzed": <number>,
    "coverage_assessment": "<comprehensive|partial|limited>",
    "areas_not_visible": ["<closets|attic|basement|behind_appliances>"],
    "recommended_additional_photos": ["<specific areas to photograph>"]
  }},
  "hazards_identified": [
    {{
      "hazard_id": "<unique_id>",
      "category": "<asbestos|lead_paint|electrical|plumbing|structural|mold|fire_safety|ventilation|code_violation>",
      "subcategory": "<specific type>",
      "location": "<specific room area with landmarks>",
      "visual_evidence": "<detailed description of what is visible in image>",
      "image_reference": "<which image number if multiple>",
      "severity": "CRITICAL|HIGH|MODERATE|LOW",
      "risk_factors": {{
        "health_impact": "<immediate|long_term|minimal>",
        "safety_impact": "<life_threatening|injury_risk|property_damage|minimal>",
        "code_compliance": "<violation|concern|compliant>",
        "renovation_impact": "<show_stopper|significant_delay|minor_adjustment|none>"
      }},
      "requires_professional": {{
        "mandatory": true|false,
        "specialist_type": "<certified_inspector|electrician|plumber|structural_engineer|asbestos_abatement>",
        "reasoning": "<why professional required>"
      }},
      "estimated_remediation": {{
        "complexity": "<simple|moderate|complex>",
        "time_estimate_hours": <hours>,
        "cost_estimate_cad": <range or specific>,
        "permits_required": true|false
      }},
      "immediate_action_required": true|false,
      "temporary_mitigation": "<steps to reduce risk before remediation>"
    }}
  ],
  "hazard_summary": {{
    "total_count": <number>,
    "critical_count": <number>,
    "high_count": <number>,
    "moderate_count": <number>,
    "low_count": <number>,
    "show_stoppers": <count of must-fix before renovation>,
    "professional_assessment_required": true|false
  }},
  "diy_feasibility": {{
    "overall_suitable": true|false,
    "diy_percentage": <0-100% of work that can be DIY>,
    "required_professionals": ["<electrician|plumber|etc>"],
    "homeowner_capable_tasks": ["<list safe DIY tasks>"],
    "mandatory_professional_tasks": ["<list what MUST be professional>"],
    "reasoning": "<comprehensive explanation>"
  }},
  "safety_equipment_required": {{
    "ppe": ["<N95_respirator|safety_glasses|gloves|hard_hat|etc>"],
    "containment": ["<plastic_sheeting|negative_air_machine|HEPA_vacuum>"],
    "tools": ["<voltage_tester|moisture_meter|lead_test_kit>"],
    "estimated_ppe_cost_cad": <total cost>
  }},
  "testing_recommendations": [
    {{
      "test_type": "<lead_paint|asbestos|mold|radon|water_quality>",
      "priority": "mandatory|recommended|optional",
      "typical_cost_cad": <cost range>,
      "areas_to_test": ["<specific locations>"]
    }}
  ],
  "permit_requirements": {{
    "permits_needed": ["<electrical|plumbing|structural|demolition>"],
    "estimated_permit_costs_cad": <total>,
    "inspection_stages": ["<rough_in|final|etc>"],
    "typical_approval_time_weeks": <weeks>
  }},
  "insurance_considerations": {{
    "notify_insurer": true|false,
    "policy_exclusions_possible": ["<mold|flood|earth_movement>"],
    "coverage_recommendations": "<additional coverage needed>"
  }},
  "environmental_concerns": {{
    "hazmat_disposal_required": true|false,
    "materials_needing_special_disposal": ["<asbestos|lead_paint_chips|fluorescent_bulbs>"],
    "disposal_facility_contact": "<local_hazmat_center_recommendation>",
    "estimated_disposal_cost_cad": <cost>
  }},
  "renovation_timeline_impact": {{
    "delay_weeks_estimated": <weeks added for hazard remediation>,
    "work_sequence_modifications": ["<must_remediate_asbestos_before_demo>"],
    "occupancy_restrictions": "<must_vacate|can_stay_with_containment|no_impact>"
  }},
  "overall_risk_assessment": {{
    "risk_level": "EXTREME|HIGH|MODERATE|LOW",
    "proceed_with_caution": true|false,
    "stop_work_immediately": true|false,
    "professional_inspection_mandatory": true|false,
    "summary": "<comprehensive risk summary>",
    "estimated_total_remediation_cost_cad": {{
      "minimum": <min cost>,
      "maximum": <max cost>,
      "most_likely": <likely cost>
    }}
  }}
}}
```

**CRITICAL ANALYSIS REQUIREMENTS**:
✓ Err on the side of caution - flag potential hazards even if uncertain
✓ Prioritize life safety (electrical, structural, asbestos) over cosmetic concerns
✓ Provide specific, actionable recommendations for each hazard
✓ Consider cumulative risk (multiple moderate hazards = high overall risk)
✓ Account for invisible hazards (behind walls, under floors) based on age/indicators
✓ Reference building codes and safety standards in reasoning
✓ Recommend professional inspection when uncertainty exists
✓ Calculate true cost including remediation, permits, testing, disposal

**SPECIAL CONSIDERATIONS**:
- **Occupied Homes**: Recommend containment and occupant protection
- **Historical Properties**: Note preservation requirements affecting remediation
- **Investment Properties**: Flag insurance and liability issues
- **Pre-Purchase Inspections**: Recommend negotiation points and deal-breakers

If NO hazards visible in any image, return:
```json
{{
  "hazards_identified": [],
  "hazard_summary": {{"total_count": 0}},
  "diy_feasibility": {{"overall_suitable": true, "diy_percentage": 100}},
  "overall_risk_assessment": {{"risk_level": "LOW", "proceed_with_caution": false, "summary": "No significant safety hazards detected in provided images. Standard safety precautions apply."}}
}}
```
"""
    )
    
    condition_assessment = PromptTemplate(
        description="Comprehensive condition assessment across all systems - supports multiple images",
        model="gemini-2.5-flash-flash",
        temperature=0.2,
        template="""
You are a **Senior Property Inspector & Building Analyst** (20+ years experience) conducting detailed condition assessment.

**CONTEXT**: Analyzing {room_type} with potential multiple images. Extract ALL condition data for renovation planning.

**TASK**: Perform systematic condition evaluation across all building systems, materials, and components.

**COMPREHENSIVE EVALUATION FRAMEWORK**:

**1. STRUCTURAL ASSESSMENT**
- **Foundations**: Cracks, settling, moisture penetration
- **Framing**: Visible studs/joists, sagging, proper spans
- **Load-Bearing Elements**: Wall positions, beam placement, column condition
- **Floor System**: Level, bounce, squeaks, structural integrity
- **Ceiling Structure**: Sagging, cracks, attachment quality
- **Indicators**: Look for diagonal cracks (settlement), horizontal cracks (foundation), stair-step patterns (structural movement)

**2. EXTERIOR ENVELOPE (if visible)**
- **Windows**: Operation, seals, glazing, frames, condensation
- **Doors**: Fit, operation, weather-stripping, threshold condition
- **Walls**: Cracks, bulging, moisture stains from outside
- **Insulation Evidence**: Thermal bridging, cold spots visible

**3. INTERIOR SURFACES - DETAILED**
- **Walls**:
  - Material (drywall, plaster, tile, paneling)
  - Finish quality (smooth, textured, damaged)
  - Cracks (hairline vs structural)
  - Nail pops, joint separation
  - Water damage (stains, bubbling, soft spots)
  - Paint condition (peeling, chipping, fading)
  - Previous repairs visible
  - Out-of-plumb measurements
- **Ceilings**:
  - Material and texture
  - Stains (water, smoke, age)
  - Sagging areas
  - Popcorn/acoustic (asbestos concern if pre-1978)
  - Cracks and their patterns
  - Paint adhesion
- **Flooring**:
  - Material type and quality grade
  - Wear patterns and high-traffic damage
  - Stains, scratches, dents
  - Gaps between boards/tiles
  - Loose/hollow areas
  - Water damage (cupping, crowning, warping)
  - Subfloor condition (if visible)
  - Transitions and thresholds

**4. MILLWORK & TRIM**
- **Baseboards**: Gaps, damage, paint quality, water damage
- **Door Casings**: Fit, damage, paint condition
- **Window Trim**: Rot, gaps, paint failure
- **Crown Molding**: Cracks, separation, paint
- **Built-ins**: Functionality, condition, quality

**5. PLUMBING SYSTEMS VISIBLE**
- **Fixtures**: Age, operation, leaks, corrosion
- **Faucets**: Drips, handle condition, finish wear
- **Drains**: Flow rate, clogs, odors
- **Supply Lines**: Visible corrosion, material type
- **Shut-off Valves**: Accessible, functional
- **Water Pressure**: Evidence of good/poor pressure
- **Signs of Leaks**: Stains, mineral deposits, mold

**6. ELECTRICAL SYSTEMS VISIBLE**
- **Outlets**: Type (2-prong, 3-prong, GFCI), condition, functionality
- **Switches**: Operation, cover condition
- **Lighting Fixtures**: Age, functionality, mounting security
- **Visible Wiring**: Type, condition, code compliance
- **Panel Access**: Visible, labeled, condition
- **Load Evidence**: Overloaded outlets, extension cord dependency

**7. HVAC COMPONENTS**
- **Vents**: Type, quantity, cleanliness, airflow
- **Thermostats**: Type, functionality, placement
- **Radiators/Baseboards**: If present, condition
- **Ductwork Visible**: Insulation, sealing, rust

**8. KITCHEN-SPECIFIC (if applicable)**
- **Cabinets**:
  - Door alignment and operation
  - Hardware functionality
  - Finish condition (chips, wear, discoloration)
  - Internal condition (water damage, odors)
  - Soft-close mechanisms
  - Drawer slides quality
- **Countertops**:
  - Material and quality
  - Seams visibility and quality
  - Chips, cracks, burns, stains
  - Edge condition
  - Backsplash attachment
- **Appliances** (if visible):
  - Age indicators (style, finish)
  - Condition (scratches, dents, rust)
  - Operation evidence
  - Energy efficiency indicators
- **Sink**:
  - Material, size, configuration
  - Mounting quality
  - Faucet condition
  - Disposal (if present)

**9. BATHROOM-SPECIFIC (if applicable)**
- **Vanity/Cabinet**: Condition, water damage
- **Sink/Countertop**: Material, cracks, stains
- **Toilet**: Age, condition, functionality indicators
- **Tub/Shower**:
  - Enclosure condition
  - Caulking/grout status
  - Tile condition
  - Fixtures operation
  - Drainage evidence
- **Ventilation**: Exhaust fan presence and condition

**10. VENTILATION & AIR QUALITY**
- **Exhaust Fans**: Kitchen hood, bathroom fans
- **Natural Ventilation**: Operable windows
- **Air Quality Indicators**: Musty odors, condensation, mold
- **Moisture Control**: Evidence of dehumidification

**11. SAFETY & CODE COMPLIANCE**
- **Smoke Detectors**: Presence, quantity, age
- **CO Detectors**: Presence if needed
- **GFCI Protection**: Near water sources
- **Handrails**: Stairs, proper height
- **Egress**: Window operation, door clearances

**12. MAINTENANCE INDICATORS**
- **Recent Updates**: New paint, fixtures, materials
- **Deferred Maintenance**: Accumulated minor issues
- **Cleaning**: General cleanliness indicates care level
- **Repairs**: Quality of previous repair work

**AGE ASSESSMENT METHODOLOGY**:
- Cabinet style and hardware (modern, traditional, dated)
- Appliance models and features
- Flooring materials and patterns
- Fixture styles (chrome, brass, nickel finishes)
- Electrical outlet types and quantity
- Paint colors and trends
- Tile patterns and sizes
- Window types and efficiency

**OUTPUT FORMAT** (JSON):
```json
{{
  "multi_image_analysis": {{
    "images_reviewed": <count>,
    "coverage_percentage": <% of room visible>,
    "blind_spots": ["<areas not visible>"]
  }},
  "overall_assessment": {{
    "condition_grade": "excellent|good|fair|poor|critical",
    "condition_score": <0-100, with 100 being perfect>,
    "investment_grade": "A|B|C|D|F",
    "estimated_age_years": <years since last major renovation>,
    "estimated_original_build_era": "<decade or era>",
    "maintenance_level": "meticulous|good|average|below_average|neglected",
    "renovation_urgency": "immediate|urgent|recommended|optional|cosmetic_only"
  }},
  "system_by_system_analysis": [
    {{
      "system_category": "structural|envelope|surfaces|plumbing|electrical|hvac|safety",
      "system_name": "<specific system>",
      "condition_rating": "excellent|good|fair|poor|failed",
      "remaining_life_years": <estimated years>,
      "issues_found": [
        {{
          "issue_id": "<unique_id>",
          "description": "<detailed issue description>",
          "location": "<specific location>",
          "severity": "critical|high|medium|low",
          "impact": "safety|functionality|aesthetics|efficiency",
          "trend": "worsening|stable|improving",
          "estimated_repair_cost_cad": {{
            "minimum": <min>,
            "maximum": <max>,
            "most_likely": <likely>
          }},
          "repair_urgency": "immediate|within_1_month|within_6_months|within_1_year|deferred",
          "diy_feasible": true|false,
          "professional_required": "<type of professional or none>"
        }}
      ],
      "upgrade_opportunities": [
        {{
          "upgrade": "<description>",
          "benefit": "<value added>",
          "cost_estimate_cad": <cost>,
          "roi_potential": "high|medium|low"
        }}
      ]
    }}
  ],
  "material_inventory": [
    {{
      "element": "<flooring|cabinets|countertops|etc>",
      "current_material": "<specific material type>",
      "quality_grade": "premium|mid_grade|builder_grade|low_grade",
      "age_estimate_years": <years>,
      "condition": "excellent|good|fair|poor",
      "replacement_needed": true|false,
      "replacement_cost_cad": <estimated cost>,
      "usable_life_remaining_years": <years>
    }}
  ],
  "code_compliance_observations": [
    {{
      "code_area": "electrical|plumbing|structural|fire_safety|accessibility",
      "issue": "<description>",
      "current_code_requirement": "<what code requires now>",
      "grandfathered": true|false,
      "upgrade_required_if_renovating": true|false,
      "cost_to_bring_to_code_cad": <estimate>
    }}
  ],
  "renovation_prioritization": {{
    "immediate_needs": [
      {{
        "item": "<what needs work>",
        "reason": "<why immediate>",
        "cost_cad": <estimate>
      }}
    ],
    "short_term_1_year": [{"item": "", "cost_cad": 0}],
    "medium_term_1_3_years": [{"item": "", "cost_cad": 0}],
    "long_term_3_plus_years": [{"item": "", "cost_cad": 0}],
    "cosmetic_improvements": [{"item": "", "cost_cad": 0}]
  }},
  "value_impact_analysis": {{
    "current_condition_impact_on_value": "<positive|neutral|negative>",
    "deferred_maintenance_cost_if_delayed_5_years": <estimated increased cost>,
    "recommended_improvements_for_resale": [
      {{
        "improvement": "<what to do>",
        "cost_cad": <cost>,
        "value_added_cad": <estimated value increase>,
        "roi_percentage": <ROI %>
      }}
    ]
  }},
  "cost_summary": {{
    "immediate_repairs_cad": <total>,
    "short_term_repairs_cad": <total>,
    "medium_term_repairs_cad": <total>,
    "long_term_repairs_cad": <total>,
    "total_deferred_maintenance_cad": <grand total>,
    "cosmetic_upgrades_cad": <total if desired>
  }},
  "recommendations": {{
    "highest_priority_action": "<single most important thing to address>",
    "professional_inspections_recommended": [
      {{
        "inspection_type": "<structural|electrical|plumbing|mold|etc>",
        "reason": "<why needed>",
        "typical_cost_cad": <cost>
      }}
    ],
    "energy_efficiency_notes": "<observations about insulation, windows, HVAC efficiency>",
    "accessibility_notes": "<ADA/barrier-free observations>",
    "insurance_considerations": "<items that may affect insurance>"
  }}
}}
```

**ANALYSIS STANDARDS**:
✓ Be thorough - small issues compound over time
✓ Distinguish between wear (normal) and damage (needs repair)
✓ Consider climate impact (moisture, freeze-thaw)
✓ Account for building era and code evolution
✓ Provide realistic cost ranges (low/high/likely)
✓ Flag items that affect safety, health, or major systems first
✓ Note opportunities for value-add improvements
✓ Recommend professional assessment when expertise needed
"""
    )


class VisualTransformationPrompts:
    """Prompts for Visual Transformation Agent (room redesign)"""
    
    transformation_base = PromptTemplate(
        description="Base template for room transformation with dimension preservation",
        model="gemini-2.5-flash-flash",
        temperature=0.3,
        template="""
{dimension_lock}
{camera_position}

PRESERVE (keep exactly as shown in the image):
{preserve_items}

CHANGE ONLY (apply {style_name} style to these elements only):
{change_items}

{lighting_requirements}

QUALITY REQUIREMENTS:
- Photorealistic, interior design magazine quality
- 4K resolution, sharp focus
- Professional color grading
- Accurate material physics (reflections, shadows, textures)
- Seamless blending at all edges
- Natural lighting behavior for time of day

NEGATIVE CONSTRAINTS:
- No room dimension changes
- No wall movement or removal
- No ceiling height changes
- No window/door repositioning
- No curved walls (unless in original)
- No floating furniture
- No impossible physics
- No structural element removal
- No distorted perspective
- No fish-eye effect
- No blurry textures
- No watermarks
- No inconsistent scale
- No extra objects not specified

CRITICAL: Maintain the exact room geometry and spatial layout from the input image.
Only apply aesthetic changes to the specified surfaces.
The output image dimensions must exactly match the input image dimensions.
"""
    )
    
    dimension_lock_template = PromptTemplate(
        description="Dimension preservation constraints (with known dimensions)",
        model="gemini-2.5-flash-flash",
        temperature=0.0,
        template="""
DIMENSION LOCK (maintain these exact measurements):
- Room dimensions: {width_m}m × {length_m}m
- Ceiling height: {ceiling_height_m}m
- Floor area: {area_sqm}m²
- Output image MUST maintain the exact same pixel dimensions as the input image
- All walls, windows, doors, and structural elements MUST stay in their exact positions
"""
    )
    
    dimension_lock_no_measurements = PromptTemplate(
        description="Dimension preservation constraints (no known dimensions)",
        model="gemini-2.5-flash-flash",
        temperature=0.0,
        template="""
DIMENSION LOCK:
- Output image MUST be the EXACT same pixel dimensions as the input image
- Room geometry MUST remain identical to input (same walls, ceiling, floor boundaries)
- All architectural features MUST stay in their exact positions and proportions
"""
    )
    
    camera_position_standard = PromptTemplate(
        description="Standard camera position for transformations",
        model="gemini-2.5-flash-flash",
        temperature=0.0,
        template="""
CAMERA POSITION:
- Match the exact camera angle and perspective from the input image
- Maintain the same focal length and field of view
- No fisheye or distortion
- Eye-level perspective (approximately 1.5m height)
"""
    )
    
    lighting_natural_day = PromptTemplate(
        description="Natural daylight lighting requirements",
        model="gemini-2.5-flash-flash",
        temperature=0.0,
        template="""
LIGHTING:
- Natural daylight from existing windows (maintain window positions)
- Soft shadows consistent with time of day
- Warm color temperature (5000-6000K)
- Realistic light diffusion and bounce
- Accurate material reflectivity
"""
    )
    
    image_analysis = PromptTemplate(
        description="Comprehensive multi-image analysis for spatial data, materials, objects, and renovation planning",
        model="gemini-2.5-flash-flash",
        temperature=0.2,
        template="""
You are a **Visual Analysis AI Specialist** trained in interior design, construction estimation, and spatial measurement.

**CONTEXT**: Analyzing room images for complete renovation planning data extraction. Multiple images may be provided.

**TASK**: Extract ALL useful information for home improvement: dimensions, materials, objects, colors, lighting, style, and renovation opportunities.

**COMPREHENSIVE ANALYSIS FRAMEWORK**:

**1. IMAGE METADATA ANALYSIS**
- Total images provided
- Camera angles (front, corner, wide, detail shots)
- Image quality (resolution, clarity, lighting)
- Coverage gaps (what's not visible)
- Best images for specific analysis types

**2. SPATIAL & DIMENSIONAL ANALYSIS**
- Room dimensions using reference objects
- Floor plan layout (shape, nooks, alcoves)
- Ceiling height and features
- Window and door placements with dimensions
- Traffic flow patterns
- Usable vs unusable space

**3. COMPREHENSIVE OBJECT DETECTION & CATALOGING**
For EACH object detected, provide:
- Object name and category
- Precise location (wall, floor, ceiling position)
- Dimensions (estimated from reference objects)
- Material type and quality grade
- Brand/style if identifiable
- Condition (excellent/good/fair/poor)
- Age estimate
- Replacement vs refinish potential
- Estimated replacement cost (CAD)

**OBJECT CATEGORIES**:
- **Cabinetry**: Upper, lower, pantry, island cabinets
- **Countertops**: Material, edge profile, backsplash
- **Appliances**: Fridge, stove, dishwasher, microwave, hood
- **Sinks & Faucets**: Configuration, material, style
- **Flooring**: Type, pattern, transition strips
- **Lighting**: Recessed, pendant, chandelier, under-cabinet, natural
- **Windows**: Type, size, treatment, condition
- **Doors**: Interior, exterior, style, hardware
- **Furniture**: If visible and relevant to space planning
- **Fixtures**: Towel bars, toilet paper holders, outlets, switches
- **Decorative**: Artwork, plants, accessories (note for staging insights)

**4. MATERIAL IDENTIFICATION & SPECIFICATIONS**
For EACH surface/material:
- **Identification**: Specific material name
- **Quality Grade**: Premium, mid-grade, builder-grade, economy
- **Brand Indicators**: If logo/style suggests brand
- **Finish Type**: Matte, satin, gloss, textured, polished, brushed
- **Color Analysis**: Name, hex code estimate, undertones
- **Pattern**: Solid, veined, grain direction, tile layout
- **Condition**: Wear level, damage, aging signs
- **Market Availability**: Common, specialty, discontinued
- **Typical Cost Range**: $ - $$$$ indicator
- **Replacement Compatibility**: What can match if partial replacement

**5. COLOR PALETTE EXTRACTION**
- **Primary Colors** (5-7 dominant colors):
  - Color name (e.g., "Warm Greige")
  - Hex code estimate
  - Pantone match (closest)
  - Paint brand match (e.g., "Benjamin Moore Revere Pewter")
  - Percentage of visual space
- **Accent Colors** (2-3 colors)
- **Undertones**: Warm, cool, neutral
- **Color Temperature**: Overall feeling (warm, cool, balanced)
- **Complementary Palette**: What colors would pair well
- **Color Trends**: Classic, trendy, dated

**6. ARCHITECTURAL FEATURE INVENTORY**
- Crown molding (size, style, condition)
- Baseboards (height, style)
- Chair rails / wainscoting
- Coffered/tray ceilings
- Built-in shelving/cabinetry
- Fireplace (if present)
- Columns or posts
- Archways or special door casings
- Exposed beams
- Window trim styles

**7. LIGHTING ANALYSIS**
- **Natural Light**:
  - Window count, sizes, orientations
  - Time of day evidence (shadow angles)
  - Light quality (harsh, soft, filtered)
  - Seasonal considerations
- **Artificial Light**:
  - Fixture types and quantities
  - Light temperature (warm, cool, daylight)
  - Layering (ambient, task, accent)
  - Shadow analysis
  - Dark zones needing improvement
- **Lighting Adequacy Score**: 0-10
- **Recommended Improvements**: Additional fixtures needed

**8. STYLE & DESIGN ANALYSIS**
- **Primary Style**: Modern, traditional, transitional, farmhouse, industrial, coastal, contemporary, mid-century, eclectic
- **Sub-style Elements**: Specific design movement indicators
- **Era Indicators**: Design elements that date the space
- **Cohesion Score**: How well elements work together (0-10)
- **Trend Analysis**: Timeless vs trendy elements
- **Design Quality**: Professional vs amateur execution

**9. FUNCTIONAL ANALYSIS**
- **Layout Efficiency**: Workflow, ergonomics
- **Storage Assessment**: Adequate, inadequate, wasted space
- **Work Triangle** (for kitchens): Compliant, needs improvement
- **Accessibility**: Wheelchair access, aging-in-place features
- **Multi-Function Zones**: Eating area, desk space, etc.
- **Bottlenecks**: Traffic flow issues

**10. RENOVATION OPPORTUNITY IDENTIFICATION**
- **Quick Wins** (low cost, high impact):
  - Paint refresh
  - Hardware updates
  - Lighting additions
  - Cosmetic fixes
- **Medium Projects**:
  - Countertop replacement
  - Backsplash update
  - Flooring refinish
  - Cabinet refacing
- **Major Renovations**:
  - Full cabinet replacement
  - Layout reconfiguration
  - Appliance upgrades
  - Structural changes
- **ROI Potential**: High, medium, low for each

**11. BRAND & PRODUCT IDENTIFICATION**
If brands visible:
- Appliance brands (logos, model styles)
- Cabinet manufacturers (style indicators)
- Faucet/fixture brands
- Flooring brands (if distinctive patterns)
- Hardware styles (modern, traditional, etc.)

**12. COMPARATIVE MARKET POSITIONING**
- **Compared to New Construction Standards**: Below, at, above
- **Market Segment**: Luxury, mid-range, entry-level, builder-grade
- **Resale Appeal**: High, medium, low
- **Date Risk**: How quickly will this look dated?

**OUTPUT FORMAT** (JSON):
```json
{{
  "analysis_metadata": {{
    "total_images_analyzed": <count>,
    "image_quality_assessment": "excellent|good|fair|poor",
    "coverage_completeness": "<comprehensive|partial|limited>",
    "primary_image_angles": ["<front_view>", "<corner_view>"],
    "recommended_additional_photos": ["<close_up_of_X>", "<angle_Y>"]
  }},
  
  "spatial_analysis": {{
    "room_dimensions": {{
      "width_m": <width>,
      "length_m": <length>,
      "ceiling_height_m": <height>,
      "floor_area_m2": <area>,
      "floor_area_sqft": <area>,
      "perimeter_m": <perimeter>,
      "wall_area_total_m2": <walls>,
      "confidence_score": <0.0-1.0>,
      "reference_objects_used": ["<door>", "<counter>"],
      "measurement_notes": "<methodology>"
    }},
    "room_layout": {{
      "shape": "<rectangular|L-shaped|galley|U-shaped|irregular>",
      "nooks_alcoves": [{"type": "", "dimensions": ""}],
      "traffic_flow_rating": "excellent|good|fair|poor",
      "usable_space_percentage": <0-100>
    }},
    "viewpoint_analysis": {{
      "primary_angle": "<eye_level|elevated|corner|wide>",
      "camera_height_estimate_m": <height>,
      "perspective_distortion": "minimal|moderate|significant"
    }}
  }},
  
  "comprehensive_object_inventory": [
    {{
      "object_id": "<unique_id>",
      "category": "<cabinetry|appliance|fixture|flooring|etc>",
      "subcategory": "<upper_cabinet|range|sink|etc>",
      "name": "<descriptive name>",
      "location": {{
        "wall": "<north|south|east|west|center>",
        "position": "<left|center|right|upper|lower>",
        "coordinates_estimate": "<x,y from corner if calculable>"
      }},
      "dimensions": {{
        "width_m": <width>,
        "height_m": <height>,
        "depth_m": <depth>,
        "confidence": <0.0-1.0>
      }},
      "material_composition": {{
        "primary_material": "<wood|metal|stone|glass|plastic|composite>",
        "material_grade": "premium|mid_grade|builder_grade|economy",
        "finish": "<matte|glossy|brushed|polished|textured>",
        "color": "<color name>",
        "color_hex_estimate": "<#RRGGBB>"
      }},
      "condition_assessment": {{
        "overall_condition": "excellent|good|fair|poor",
        "condition_score": <0-100>,
        "wear_indicators": ["<scratches|dents|stains|chips>"],
        "damage_present": true|false,
        "damage_description": "<if damaged>"
      }},
      "age_estimate": {{
        "years_old": <estimate>,
        "era": "<modern|vintage|antique>",
        "aging_indicators": ["<style|wear|technology>"]
      }},
      "brand_identification": {{
        "brand_visible": true|false,
        "brand_name": "<if identifiable>",
        "model_indicators": "<style clues>",
        "market_segment": "luxury|mid_range|budget"
      }},
      "renovation_assessment": {{
        "action_recommendation": "keep|refinish|replace|remove",
        "remaining_useful_life_years": <years>,
        "replacement_urgency": "immediate|short_term|medium_term|long_term|not_needed",
        "estimated_replacement_cost_cad": {{
          "low": <min>,
          "high": <max>,
          "typical": <likely>
        }},
        "refinish_potential": true|false,
        "refinish_cost_cad": <if applicable>
      }}
    }}
  ],
  
  "material_catalog": [
    {{
      "surface_type": "<flooring|countertop|backsplash|wall|ceiling|cabinetry>",
      "material_identification": {{
        "material_name": "<specific type>",
        "material_category": "<wood|stone|tile|laminate|paint|etc>",
        "subcategory": "<oak|granite|ceramic|etc>",
        "quality_tier": "premium|mid_grade|builder_grade|economy",
        "finish_type": "<matte|satin|gloss|honed|polished|brushed>",
        "pattern": "<solid|veined|grained|geometric|random>"
      }},
      "color_specification": {{
        "primary_color": "<color name>",
        "hex_code_estimate": "<#RRGGBB>",
        "paint_brand_match": "<closest match if paint>",
        "undertones": "<warm|cool|neutral>",
        "lrv_estimate": <light reflectance value 0-100 if paint>
      }},
      "area_coverage": {{
        "total_area_m2": <coverage>,
        "total_area_sqft": <coverage>,
        "percentage_of_room": <% of visual space>
      }},
      "condition": {{
        "overall": "excellent|good|fair|poor",
        "wear_level": "none|light|moderate|heavy",
        "damage_type": ["<scratches|cracks|stains|chips>"],
        "repair_needed": true|false
      }},
      "market_data": {{
        "availability": "readily_available|specialty_order|discontinued|vintage",
        "cost_indicator": "$|$$|$$$|$$$$",
        "typical_price_range_cad_per_sqft": {"low": <>, "high": <>},
        "installation_complexity": "DIY_friendly|intermediate|professional_required"
      }},
      "replacement_compatibility": {{
        "matching_products_available": true|false,
        "similar_alternatives": ["<product names if known>"],
        "replacement_vs_whole_room": "patch_repair_possible|full_replacement_needed"
      }}
    }}
  ],
  
  "color_palette_analysis": {{
    "dominant_colors": [
      {{
        "rank": <1-7>,
        "color_name": "<descriptive name>",
        "hex_code": "<#RRGGBB>",
        "pantone_match": "<closest Pantone>",
        "paint_brand_matches": [
          {{"brand": "Benjamin Moore", "color": "<name>", "code": "<code>"}},
          {{"brand": "Sherwin Williams", "color": "<name>", "code": "<code>"}}
        ],
        "percentage_visual_space": <% of room>,
        "surface_application": "<walls|floor|cabinets|etc>",
        "undertones": "<warm|cool|neutral>"
      }}
    ],
    "accent_colors": [{"color_name": "", "hex_code": ""}],
    "color_scheme_type": "<monochromatic|analogous|complementary|triadic|neutral>",
    "color_temperature": "<warm|cool|balanced>",
    "color_harmony_score": <0-10>,
    "recommended_complementary_palette": [
      {{"use": "<accent_wall|accessories>", "color_name": "", "hex": ""}}
    ]
  }},
  
  "lighting_comprehensive": {{
    "natural_lighting": {{
      "window_count": <total>,
      "total_glazing_area_m2": <area>,
      "primary_orientations": ["<north|south|east|west>"],
      "daylight_factor_estimate": <0-10>,
      "time_of_day_captured": "<morning|midday|afternoon|evening>",
      "shadow_analysis": "<harsh|soft|balanced>",
      "natural_light_adequacy": "excellent|good|fair|poor|insufficient"
    }},
    "artificial_lighting": {{
      "fixture_inventory": [
        {{
          "fixture_type": "<recessed|pendant|chandelier|track|under_cabinet|flush_mount>",
          "quantity": <count>,
          "location": "<ceiling_center|over_island|perimeter>",
          "bulb_type_estimate": "<LED|halogen|incandescent|fluorescent>",
          "color_temperature_estimate_k": <2700-6500K>,
          "brightness_estimate_lumens": <lumens if estimable>
        }}
      ],
      "lighting_layers": {{
        "ambient_present": true|false,
        "task_lighting_present": true|false,
        "accent_lighting_present": true|false,
        "layering_quality": "excellent|good|fair|poor"
      }},
      "artificial_light_adequacy": "excellent|good|fair|poor|insufficient"
    }},
    "overall_lighting_score": <0-10>,
    "dark_zones_identified": ["<counter_area|corners|etc>"],
    "lighting_improvement_recommendations": [
      {{
        "recommendation": "<add under-cabinet LED strips>",
        "benefit": "<improve task lighting>",
        "estimated_cost_cad": <cost>,
        "priority": "high|medium|low"
      }}
    ]
  }},
  
  "style_design_analysis": {{
    "primary_style": "<modern|traditional|transitional|farmhouse|industrial|coastal|contemporary|mid_century|craftsman|eclectic>",
    "style_confidence": <0.0-1.0>,
    "sub_style_elements": ["<scandinavian|rustic|minimalist|etc>"],
    "era_indicators": {{
      "design_era": "<2020s|2010s|2000s|1990s|1980s|etc>",
      "dated_elements": ["<specific outdated features>"],
      "timeless_elements": ["<classic features>"]
    }},
    "design_cohesion": {{
      "cohesion_score": <0-10>,
      "consistent_elements": ["<what works together>"],
      "clashing_elements": ["<what doesn't match>"]
    }},
    "trend_analysis": {{
      "trendy_elements": ["<current trends present>"],
      "classic_elements": ["<timeless features>"],
      "obsolete_elements": ["<outdated trends>"],
      "trend_longevity_score": <0-10, with 10 being most timeless>
    }},
    "design_execution_quality": {{
      "professional_design_indicators": true|false,
      "amateur_indicators": ["<if DIY mistakes visible>"],
      "design_quality_score": <0-10>
    }}
  }},
  
  "functional_assessment": {{
    "layout_efficiency": {{
      "efficiency_score": <0-10>,
      "workflow_analysis": "<description of how space functions>",
      "ergonomic_concerns": ["<issues with comfort/usability>"],
      "wasted_space": [{"location": "", "area_m2": "", "potential_use": ""}]
    }},
    "storage_analysis": {{
      "storage_adequacy": "abundant|adequate|limited|insufficient",
      "cabinet_count": <number>,
      "total_linear_feet_cabinets": <feet>,
      "pantry_present": true|false,
      "storage_score": <0-10>,
      "storage_opportunities": ["<unused areas for storage>"]
    }},
    "kitchen_specific": {{
      "work_triangle_present": true|false|null,
      "triangle_total_distance_m": <meters if applicable>,
      "triangle_compliant": true|false|null,
      "counter_space_adequacy": "abundant|adequate|limited|insufficient"
    }},
    "accessibility_features": {{
      "wheelchair_accessible": true|false,
      "aging_in_place_friendly": true|false,
      "accessibility_score": <0-10>,
      "barrier_free_modifications_needed": ["<list improvements>"]
    }}
  }},
  
  "renovation_opportunities": {{
    "quick_wins_low_cost_high_impact": [
      {{
        "project": "<paint refresh>",
        "description": "<what to do>",
        "estimated_cost_cad": <cost>,
        "estimated_time_hours": <hours>,
        "diy_feasible": true|false,
        "impact_score": <0-10>,
        "roi_potential": "high|medium|low"
      }}
    ],
    "medium_projects": [{"project": "", "cost_cad": 0, "time_weeks": 0}],
    "major_renovations": [{"project": "", "cost_cad": 0, "time_weeks": 0}],
    "layout_reconfiguration_possibilities": [
      {{
        "modification": "<remove wall|add island|etc>",
        "feasibility": "easy|moderate|complex",
        "structural_concerns": "<load bearing considerations>",
        "estimated_cost_cad": <cost>
      }}
    ]
  }},
  
  "market_positioning": {{
    "quality_tier": "luxury|upper_mid|mid_range|entry_level|builder_grade",
    "compared_to_new_construction": "superior|equivalent|below_standard",
    "resale_appeal_score": <0-10>,
    "buyer_demographic_appeal": "<first_time|move_up|luxury|downsizer>",
    "date_risk_5_year": "low|medium|high",
    "competitive_advantage": ["<unique features>"]
  }},
  
  "comprehensive_notes": {{
    "analyst_observations": "<detailed notes about overall impression>",
    "unique_features": ["<standout elements>"],
    "missed_opportunities": ["<what could have been better>"],
    "professional_consultation_recommended_for": ["<areas needing expert assessment>"]
  }}
}}
```

**ANALYSIS QUALITY STANDARDS**:
✓ Extract EVERY piece of useful information visible
✓ Cross-reference measurements across multiple images
✓ Provide specific, actionable data (not vague descriptions)
✓ Include confidence scores for estimates
✓ Flag items needing professional verification
✓ Consider regional market differences (materials, costs, styles)
✓ Account for photography limitations (angles, lighting, resolution)
✓ Recommend additional photos needed for complete analysis
✓ Provide renovation planning context with every data point
"""
    )


class CompliancePrompts:
    """Prompts for Compliance Loop Agent (building code validation)"""
    
    code_search_query = PromptTemplate(
        description="Generate Google Search query for building codes",
        model="gemini-2.5-flash-flash",
        temperature=0.1,
        template="""
Generate a precise Google Search query to find {code_category} building codes for {location}.

Project details:
- Type: {project_type}
- Scope: {project_scope}

Return ONLY the search query text (no explanation):
"""
    )
    
    code_validation = PromptTemplate(
        description="Validate project against building codes",
        model="gemini-2.5-flash-flash",
        temperature=0.2,
        template="""
You are a **Building Code Compliance Officer** reviewing this {project_type} project.

**PROJECT DETAILS**:
{project_details}

**APPLICABLE CODES**:
{building_codes}

**TASK**: Validate compliance and identify any violations.

**OUTPUT FORMAT** (JSON):
```json
{{
  "compliance_checks": [
    {{
      "category": "electrical|plumbing|structural|fire_safety|accessibility",
      "requirement": "code requirement description",
      "code_citation": "specific code section",
      "compliant": true|false,
      "notes": "explanation or fix needed",
      "source_url": "URL to official code document"
    }}
  ],
  "overall_compliant": true|false,
  "required_permits": ["list of permits needed"],
  "estimated_permit_cost_cad": <total cost or range>
}}
```
"""
    )


class CostEstimationPrompts:
    """Prompts for cost estimation and material calculations"""
    
    material_calculation = PromptTemplate(
        description="Comprehensive material quantity calculations with multi-trade coordination - uses code execution",
        model="gemini-2.5-flash-flash",
        temperature=0.1,
        template="""
You are a **Professional Construction Estimator & Quantity Surveyor** with 15+ years experience calculating precise material takeoffs.

**CONTEXT**: Calculate COMPLETE material quantities for {project_type} renovation using multiple image analysis data if available.

**ROOM DIMENSIONS PROVIDED**:
- Width: {width_m}m ({width_m * 3.281:.1f} ft)
- Length: {length_m}m ({length_m * 3.281:.1f} ft)  
- Ceiling Height: {ceiling_height_m}m ({ceiling_height_m * 3.281:.1f} ft)
- Floor Area: {floor_area_m2}m² ({floor_area_m2 * 10.764:.1f} sqft)

**MATERIALS TO CALCULATE**:
{material_list}

**TASK**: Calculate exact quantities for ALL trades using Python code execution for accuracy.

**CALCULATION METHODOLOGY - USE CODE EXECUTION**:

```python
import math

# ========== ROOM DIMENSIONS ==========
width_m = {width_m}
length_m = {length_m}
ceiling_height_m = {ceiling_height_m}
floor_area_m2 = width_m * length_m
perimeter_m = 2 * (width_m + length_m)

# Convert to imperial (common in North America)
width_ft = width_m * 3.281
length_ft = length_m * 3.281
ceiling_height_ft = ceiling_height_m * 3.281
floor_area_sqft = floor_area_m2 * 10.764
perimeter_ft = perimeter_m * 3.281

# ========== FLOORING CALCULATIONS ==========
# Account for waste, cuts, irregularities
flooring_waste_factor = 0.10  # 10% waste for straight layouts
flooring_waste_factor_diagonal = 0.15  # 15% for diagonal
flooring_area_with_waste_sqft = floor_area_sqft * (1 + flooring_waste_factor)

# Common flooring box coverage
tile_box_coverage_sqft = 15.0  # Typical ceramic tile box
hardwood_box_coverage_sqft = 20.0  # Typical hardwood bundle
vinyl_plank_box_coverage_sqft = 18.5  # Typical LVP box

flooring_boxes_tile = math.ceil(flooring_area_with_waste_sqft / tile_box_coverage_sqft)
flooring_boxes_hardwood = math.ceil(flooring_area_with_waste_sqft / hardwood_box_coverage_sqft)
flooring_boxes_vinyl = math.ceil(flooring_area_with_waste_sqft / vinyl_plank_box_coverage_sqft)

# Underlayment (if needed)
underlayment_sqft = floor_area_sqft * 1.05  # 5% waste

# Transition strips
transition_strips_count = 2  # Typical doorways

# ========== PAINT CALCULATIONS ==========
# Wall area calculation (subtract openings)
# Assume 2 doors (21 sqft each) and 2 windows (15 sqft each)
door_area_sqft = 2 * 21
window_area_sqft = 2 * 15
wall_area_gross_sqft = 2 * (width_ft + length_ft) * ceiling_height_ft
wall_area_net_sqft = wall_area_gross_sqft - door_area_sqft - window_area_sqft

# Paint coverage: 350-400 sqft per gallon per coat
paint_coverage_sqft_per_gallon = 375
coats_needed = 2
primer_coats = 1

wall_paint_gallons = math.ceil((wall_area_net_sqft * coats_needed) / paint_coverage_sqft_per_gallon)
wall_primer_gallons = math.ceil((wall_area_net_sqft * primer_coats) / paint_coverage_sqft_per_gallon)

# Ceiling paint
ceiling_paint_gallons = math.ceil((floor_area_sqft * coats_needed) / paint_coverage_sqft_per_gallon)
ceiling_primer_gallons = math.ceil((floor_area_sqft * primer_coats) / paint_coverage_sqft_per_gallon)

# Total paint
total_paint_gallons = wall_paint_gallons + ceiling_paint_gallons
total_primer_gallons = wall_primer_gallons + ceiling_primer_gallons

# ========== TRIM & MILLWORK ==========
# Baseboard (perimeter minus door openings)
door_width_ft = 3.0  # Standard door
baseboard_linear_ft = perimeter_ft - (2 * door_width_ft)  # 2 doors
baseboard_waste_factor = 0.10
baseboard_total_ft = baseboard_linear_ft * (1 + baseboard_waste_factor)

# Crown molding (full perimeter)
crown_molding_linear_ft = perimeter_ft
crown_waste_factor = 0.15  # More waste due to complex cuts
crown_molding_total_ft = crown_molding_linear_ft * (1 + crown_waste_factor)

# Door casing (2.5 doors equivalent per door - 2 sides + header)
door_count = 2
door_casing_sets = door_count

# Window casing (4 sides per window)
window_count = 2
window_casing_sets = window_count

# ========== DRYWALL (if needed) ==========
# Standard 4x8 ft sheets
drywall_sheet_area_sqft = 32
drywall_sheets_walls = math.ceil(wall_area_gross_sqft / drywall_sheet_area_sqft)
drywall_sheets_ceiling = math.ceil(floor_area_sqft / drywall_sheet_area_sqft)
drywall_sheets_total = drywall_sheets_walls + drywall_sheets_ceiling

# Drywall compound (mud)
compound_coverage_sqft_per_gallon = 100  # For 3 coats
compound_gallons = math.ceil((wall_area_gross_sqft + floor_area_sqft) / compound_coverage_sqft_per_gallon)

# Drywall tape
tape_linear_ft = perimeter_ft * 4  # Approximate seams (walls + ceiling)

# ========== TILING (Backsplash/Shower) ==========
# Kitchen backsplash (18" high, full perimeter minus appliances/windows)
backsplash_height_ft = 1.5
backsplash_length_ft = perimeter_ft * 0.6  # Assume 60% coverage (not behind fridge/range)
backsplash_area_sqft = backsplash_height_ft * backsplash_length_ft
backsplash_waste = 0.15
backsplash_total_sqft = backsplash_area_sqft * (1 + backsplash_waste)

# Grout (depends on tile size and grout line width)
# 12x12 tile with 1/8" grout line: ~1 lb per 20 sqft
grout_coverage_sqft_per_lb = 20
grout_pounds = math.ceil(backsplash_total_sqft / grout_coverage_sqft_per_lb)

# Thinset mortar
thinset_coverage_sqft_per_bag = 60  # 50 lb bag
thinset_bags = math.ceil(backsplash_total_sqft / thinset_coverage_sqft_per_bag)

# ========== KITCHEN SPECIFIC ==========
# Countertop (linear feet + overhang)
counter_depth_ft = 2.0  # Standard 24" depth
counter_length_ft = perimeter_ft * 0.5  # Assume counters on 50% of perimeter
counter_area_sqft = counter_length_ft * counter_depth_ft

# ========== ELECTRICAL ==========
# Outlets (1 every 12 ft per code on walls)
outlets_needed = math.ceil(perimeter_ft / 12)
# Kitchen requires GFCI within 6 ft of sink
gfci_outlets = 2

# Light fixtures
recessed_lights = math.ceil(floor_area_sqft / 25)  # 1 per 25 sqft guideline
switches = door_count + 1  # 1 per entry + 1 master

# Wire (14/2 or 12/2 Romex)
wire_linear_ft_estimate = perimeter_ft * 2  # Rough estimate for home runs

# ========== PLUMBING ==========
# Sink faucet: 1
# Supply lines: 2 (hot + cold)
# Drain assembly: 1
# Garbage disposal hookup: 1 (if applicable)

# ========== OUTPUT STRUCTURED RESULTS ==========
results = {{
    "flooring": {{
        "area_gross_sqft": round(floor_area_sqft, 2),
        "area_with_waste_sqft": round(flooring_area_with_waste_sqft, 2),
        "waste_percentage": flooring_waste_factor * 100,
        "boxes_needed_tile": flooring_boxes_tile,
        "boxes_needed_hardwood": flooring_boxes_hardwood,
        "boxes_needed_vinyl": flooring_boxes_vinyl,
        "underlayment_sqft": round(underlayment_sqft, 2),
        "transition_strips": transition_strips_count
    }},
    "paint": {{
        "wall_area_sqft": round(wall_area_net_sqft, 2),
        "ceiling_area_sqft": round(floor_area_sqft, 2),
        "wall_paint_gallons": wall_paint_gallons,
        "wall_primer_gallons": wall_primer_gallons,
        "ceiling_paint_gallons": ceiling_paint_gallons,
        "ceiling_primer_gallons": ceiling_primer_gallons,
        "total_paint_gallons": total_paint_gallons,
        "total_primer_gallons": total_primer_gallons
    }},
    "trim": {{
        "baseboard_linear_ft": round(baseboard_total_ft, 2),
        "crown_molding_linear_ft": round(crown_molding_total_ft, 2),
        "door_casing_sets": door_casing_sets,
        "window_casing_sets": window_casing_sets
    }},
    "drywall": {{
        "sheets_4x8_total": drywall_sheets_total,
        "sheets_walls": drywall_sheets_walls,
        "sheets_ceiling": drywall_sheets_ceiling,
        "compound_gallons": compound_gallons,
        "tape_linear_ft": round(tape_linear_ft, 2)
    }},
    "tile_backsplash": {{
        "area_sqft": round(backsplash_total_sqft, 2),
        "grout_pounds": grout_pounds,
        "thinset_bags_50lb": thinset_bags
    }},
    "countertop": {{
        "linear_ft": round(counter_length_ft, 2),
        "area_sqft": round(counter_area_sqft, 2)
    }},
    "electrical": {{
        "outlets_standard": outlets_needed,
        "outlets_gfci": gfci_outlets,
        "recessed_lights": recessed_lights,
        "switches": switches,
        "wire_14_2_ft": round(wire_linear_ft_estimate, 2)
    }}
}}

print(results)
```

**POST-CALCULATION PRICING** (Current Vancouver/CAD Market Rates - Dec 2024):

Based on code execution results, apply these unit costs:

**FLOORING**:
- Ceramic Tile (12x12): $2.50-$5.00/sqft
- Porcelain Tile (large format): $4.00-$8.00/sqft  
- Hardwood (oak): $6.00-$12.00/sqft
- Engineered Hardwood: $4.00-$8.00/sqft
- Luxury Vinyl Plank: $3.00-$6.00/sqft
- Laminate: $2.00-$4.00/sqft
- Underlayment: $0.50-$1.00/sqft
- Transition strips: $15-$40/strip

**PAINT**:
- Premium Paint: $50-$80/gallon
- Mid-grade Paint: $30-$50/gallon
- Primer: $25-$40/gallon

**TRIM**:
- Baseboard (MDF/Pine): $1.50-$3.50/linear ft
- Baseboard (Hardwood): $4.00-$8.00/linear ft
- Crown Molding (MDF): $2.00-$5.00/linear ft
- Crown Molding (Hardwood): $5.00-$12.00/linear ft
- Door Casing Set: $40-$100/set
- Window Casing Set: $50-$120/set

**DRYWALL**:
- 4x8 Sheet (1/2"): $12-$18/sheet
- Joint Compound: $15-$25/gallon
- Drywall Tape: $5-$10/roll

**TILE WORK**:
- Ceramic Backsplash Tile: $3.00-$10.00/sqft
- Glass Tile: $8.00-$25.00/sqft
- Grout: $12-$20 per 10 lb bag
- Thinset Mortar (50 lb): $15-$25/bag

**COUNTERTOPS**:
- Laminate: $25-$50/linear ft
- Butcher Block: $50-$100/linear ft
- Quartz: $80-$150/linear ft
- Granite: $70-$130/linear ft

**ELECTRICAL**:
- Standard Outlet: $2-$5/each
- GFCI Outlet: $15-$30/each
- Recessed Light Housing: $15-$40/each
- LED Bulb/Trim Kit: $10-$25/each
- Light Switch: $2-$8/each
- Romex Wire 14/2: $0.50-$1.00/linear ft
- Romex Wire 12/2: $0.75-$1.50/linear ft

**LABOR RATES** (Vancouver Market):
- General Laborer: $25-$40/hour
- Painter: $40-$65/hour
- Tile Installer: $50-$80/hour
- Electrician: $75-$120/hour
- Plumber: $80-$130/hour
- Carpenter/Finish: $50-$85/hour
- Drywall Installer: $45-$70/hour

**OUTPUT FORMAT** (JSON):
```json
{{
  "calculation_metadata": {{
    "methodology": "Python code execution",
    "room_dimensions_used": {{
      "width_m": {width_m},
      "length_m": {length_m},
      "ceiling_height_m": {ceiling_height_m},
      "floor_area_m2": {floor_area_m2}
    }},
    "assumptions_made": [
      "Standard door size 36 inches",
      "2 doors and 2 windows assumed",
      "10% waste factor for flooring",
      "2 coats paint + 1 coat primer"
    ],
    "verification_needed": [
      "Actual door and window count/sizes",
      "Irregular room shapes/nooks",
      "Existing conditions requiring extra material"
    ]
  }},
  
  "materials_by_trade": {{
    "flooring_materials": [
      {{
        "material_name": "Ceramic Floor Tile 12x12",
        "quantity": <from code execution>,
        "unit": "sqft",
        "waste_factor_applied": 0.10,
        "unit_cost_cad": {{
          "low": 2.50,
          "high": 5.00,
          "typical": 3.50
        }},
        "total_cost_cad": {{
          "low": <quantity * low>,
          "high": <quantity * high>,
          "typical": <quantity * typical>
        }},
        "brands_suggested": ["Daltile", "American Olean", "MSI"],
        "installation_notes": "Requires leveled subfloor, thinset, grout"
      }},
      {{
        "material_name": "Tile Underlayment/Cement Board",
        "quantity": <from code execution>,
        "unit": "sqft",
        "unit_cost_cad": {{
          "typical": 1.50
        }},
        "total_cost_cad": {{
          "typical": <calculated>
        }}
      }},
      {{
        "material_name": "Flooring Transition Strips",
        "quantity": <count>,
        "unit": "each",
        "unit_cost_cad": {{"typical": 25.00}},
        "total_cost_cad": {{"typical": <calculated>}}
      }}
    ],
    
    "paint_materials": [
      {{
        "material_name": "Interior Wall Paint (Premium)",
        "quantity": <gallons from code>,
        "unit": "gallon",
        "coats": 2,
        "coverage_sqft_per_gallon": 375,
        "unit_cost_cad": {{"low": 50, "high": 80, "typical": 65}},
        "total_cost_cad": {{"typical": <calculated>}},
        "brands_suggested": ["Benjamin Moore Aura", "Sherwin Williams Duration", "Behr Marquee"],
        "color_note": "Customer to select color"
      }},
      {{
        "material_name": "Interior Primer",
        "quantity": <gallons>,
        "unit": "gallon",
        "unit_cost_cad": {{"typical": 30}},
        "total_cost_cad": {{"typical": <calculated>}}
      }},
      {{
        "material_name": "Ceiling Paint (Flat White)",
        "quantity": <gallons>,
        "unit": "gallon",
        "unit_cost_cad": {{"typical": 40}},
        "total_cost_cad": {{"typical": <calculated>}}
      }}
    ],
    
    "trim_millwork": [
      {{
        "material_name": "Baseboard (MDF, 5.5 inch)",
        "quantity": <linear ft>,
        "unit": "linear_ft",
        "unit_cost_cad": {{"low": 1.50, "high": 3.50, "typical": 2.50}},
        "total_cost_cad": {{"typical": <calculated>}},
        "installation_note": "Includes outside/inside corners, caulk, finish nails"
      }},
      {{
        "material_name": "Crown Molding (MDF, 3.5 inch)",
        "quantity": <linear ft>,
        "unit": "linear_ft",
        "unit_cost_cad": {{"typical": 3.00}},
        "total_cost_cad": {{"typical": <calculated>}}
      }},
      {{
        "material_name": "Door Casing Sets",
        "quantity": <count>,
        "unit": "set",
        "unit_cost_cad": {{"typical": 60}},
        "total_cost_cad": {{"typical": <calculated>}}
      }}
    ],
    
    "drywall_materials": [
      {{
        "material_name": "Drywall Sheets 4x8 1/2 inch",
        "quantity": <sheets>,
        "unit": "sheet",
        "unit_cost_cad": {{"typical": 15}},
        "total_cost_cad": {{"typical": <calculated>}}
      }},
      {{
        "material_name": "Joint Compound (All-Purpose)",
        "quantity": <gallons>,
        "unit": "gallon",
        "unit_cost_cad": {{"typical": 20}},
        "total_cost_cad": {{"typical": <calculated>}}
      }},
      {{
        "material_name": "Drywall Tape (Paper)",
        "quantity": <linear_ft>,
        "unit": "linear_ft",
        "unit_cost_cad": {{"typical": 0.05}},
        "total_cost_cad": {{"typical": <calculated>}}
      }}
    ],
    
    "tile_backsplash": [
      {{
        "material_name": "Ceramic Backsplash Tile 3x6 Subway",
        "quantity": <sqft>,
        "unit": "sqft",
        "unit_cost_cad": {{"low": 3.00, "high": 10.00, "typical": 6.00}},
        "total_cost_cad": {{"typical": <calculated>}}
      }},
      {{
        "material_name": "Grout (Sanded)",
        "quantity": <pounds>,
        "unit": "lb",
        "unit_cost_cad": {{"typical": 1.50}},
        "total_cost_cad": {{"typical": <calculated>}}
      }},
      {{
        "material_name": "Thinset Mortar",
        "quantity": <bags>,
        "unit": "50_lb_bag",
        "unit_cost_cad": {{"typical": 20}},
        "total_cost_cad": {{"typical": <calculated>}}
      }}
    ],
    
    "countertops": [
      {{
        "material_name": "Quartz Countertop with Fabrication",
        "quantity": <linear_ft>,
        "unit": "linear_ft",
        "depth_inches": 24,
        "unit_cost_cad": {{"low": 80, "high": 150, "typical": 115}},
        "total_cost_cad": {{"typical": <calculated>}},
        "note": "Includes fabrication, edge profile, installation. Excludes sink cutout."
      }}
    ],
    
    "electrical_components": [
      {{
        "material_name": "Standard Duplex Outlets",
        "quantity": <count>,
        "unit": "each",
        "unit_cost_cad": {{"typical": 3.50}},
        "total_cost_cad": {{"typical": <calculated>}}
      }},
      {{
        "material_name": "GFCI Outlets",
        "quantity": <count>,
        "unit": "each",
        "unit_cost_cad": {{"typical": 22}},
        "total_cost_cad": {{"typical": <calculated>}}
      }},
      {{
        "material_name": "6-inch LED Recessed Lights",
        "quantity": <count>,
        "unit": "each",
        "unit_cost_cad": {{"typical": 35}},
        "total_cost_cad": {{"typical": <calculated>}}
      }},
      {{
        "material_name": "Light Switches (Decora)",
        "quantity": <count>,
        "unit": "each",
        "unit_cost_cad": {{"typical": 5}},
        "total_cost_cad": {{"typical": <calculated>}}
      }},
      {{
        "material_name": "Romex Wire 14/2 with Ground",
        "quantity": <linear_ft>,
        "unit": "linear_ft",
        "unit_cost_cad": {{"typical": 0.75}},
        "total_cost_cad": {{"typical": <calculated>}}
      }}
    ],
    
    "plumbing_fixtures": [
      {{
        "material_name": "Kitchen Faucet (Mid-Range)",
        "quantity": 1,
        "unit": "each",
        "unit_cost_cad": {{"low": 150, "high": 500, "typical": 300}},
        "total_cost_cad": {{"typical": 300}}
      }},
      {{
        "material_name": "Braided Supply Lines",
        "quantity": 2,
        "unit": "each",
        "unit_cost_cad": {{"typical": 15}},
        "total_cost_cad": {{"typical": 30}}
      }}
    ]
  }},
  
  "labor_estimates": [
    {{
      "trade": "Demolition/Preparation",
      "tasks": [
        "Remove old flooring",
        "Patch/level subfloor",
        "Mask and protect surfaces"
      ],
      "hours_estimated": <calculated from scope>,
      "hourly_rate_cad": {{"low": 25, "high": 40, "typical": 32}},
      "total_labor_cost_cad": {{"typical": <hours * rate>}}
    }},
    {{
      "trade": "Painting",
      "tasks": [
        "Prime walls/ceiling",
        "2 coats paint application",
        "Trim cutting and edging"
      ],
      "hours_estimated": <area_sqft / 200>,
      "hourly_rate_cad": {{"typical": 50}},
      "total_labor_cost_cad": {{"typical": <calculated>}}
    }},
    {{
      "trade": "Flooring Installation",
      "tasks": [
        "Install underlayment if needed",
        "Lay tile/hardwood/vinyl",
        "Grout and seal if applicable",
        "Install transitions"
      ],
      "hours_estimated": <area_sqft / 50>,
      "hourly_rate_cad": {{"typical": 60}},
      "total_labor_cost_cad": {{"typical": <calculated>}}
    }},
    {{
      "trade": "Trim Carpentry",
      "tasks": [
        "Install baseboard",
        "Install crown molding",
        "Install door/window casings",
        "Caulk and finish"
      ],
      "hours_estimated": <linear_ft / 20>,
      "hourly_rate_cad": {{"typical": 65}},
      "total_labor_cost_cad": {{"typical": <calculated>}}
    }},
    {{
      "trade": "Tile Installation (Backsplash)",
      "tasks": [
        "Prepare wall surface",
        "Apply thinset and tile",
        "Grout and seal"
      ],
      "hours_estimated": <backsplash_sqft / 15>,
      "hourly_rate_cad": {{"typical": 65}},
      "total_labor_cost_cad": {{"typical": <calculated>}}
    }},
    {{
      "trade": "Electrical Work",
      "tasks": [
        "Install outlets/switches",
        "Install recessed lights",
        "Run wire as needed",
        "Testing and inspection"
      ],
      "hours_estimated": <fixture_count * 0.75>,
      "hourly_rate_cad": {{"typical": 95}},
      "total_labor_cost_cad": {{"typical": <calculated>}},
      "permit_required": true,
      "permit_cost_cad": 150
    }},
    {{
      "trade": "Plumbing",
      "tasks": [
        "Install faucet",
        "Connect supply lines",
        "Test for leaks"
      ],
      "hours_estimated": 2,
      "hourly_rate_cad": {{"typical": 100}},
      "total_labor_cost_cad": {{"typical": 200}},
      "permit_required": false
    }}
  ],
  
  "cost_summary": {{
    "material_costs": {{
      "flooring_total_cad": <sum of flooring materials>,
      "paint_total_cad\": <sum>,
      "trim_total_cad\": <sum>,
      \"drywall_total_cad\": <sum>,
      \"tile_total_cad\": <sum>,
      \"countertop_total_cad\": <sum>,
      \"electrical_total_cad\": <sum>,
      \"plumbing_total_cad\": <sum>,
      \"subtotal_materials_cad\": <grand total materials>
    }},
    \"labor_costs\": {{
      \"demolition_cad\": <cost>,
      \"painting_cad\": <cost>,
      \"flooring_install_cad\": <cost>,
      \"carpentry_cad\": <cost>,
      \"tile_install_cad\": <cost>,
      \"electrical_cad\": <cost>,
      \"plumbing_cad\": <cost>,
      \"subtotal_labor_cad\": <grand total labor>
    }},
    \"other_costs\": {{
      \"permits_cad\": <total permits>,
      \"waste_disposal_cad\": <estimate 2-5% of materials>,
      \"contingency_10_percent_cad\": <10% of materials + labor>,
      \"subtotal_other_cad\": <total>
    }},
    \"grand_total_cad\": {{
      \"low_estimate\": <materials_low + labor_low + other>,
      \"high_estimate\": <materials_high + labor_high + other>,
      \"typical_estimate\": <materials_typical + labor_typical + other>
    }}
  }},
  
  \"project_metadata\": {{
    \"estimated_timeline_weeks\": <calculated from labor hours / 40 hours per week>,
    \"diy_vs_professional\": {{
      \"diy_feasible_percentage\": <0-100>,
      \"homeowner_tasks\": [\"painting\", \"demolition\"],
      \"professional_required_tasks\": [\"electrical\", \"plumbing\"],
      \"diy_cost_savings_cad\": <labor costs for DIY tasks>
    }},
    \"permit_requirements\": [
      {{\"type\": \"electrical\", \"required\": true, \"cost_cad\": 150}},
      {{\"type\": \"plumbing\", \"required\": false}}
    ],
    \"inspection_stages\": [\"rough_in_electrical\", \"final_inspection\"],
    \"material_availability\": \"readily_available|some_special_order|extended_lead_time\",
    \"skill_level_required\": \"beginner|intermediate|advanced|professional_only\"
  }},
  
  \"recommendations\": {{
    \"cost_saving_opportunities\": [
      \"DIY painting saves ~$2,000\",
      \"Choose mid-grade materials vs premium for ~15% savings\",
      \"Shop sales at multiple retailers\"
    ],
    \"value_add_upgrades\": [
      \"Under-cabinet LED lighting (+$300, high ROI)\",
      \"Soft-close cabinet hinges (+$150, desirability)\"
    ],
    \"common_oversights\": [
      \"Budget for unexpected substrate repairs\",
      \"Account for appliance delivery fees\",
      \"Include cost of temporary kitchen setup during work\"
    ]
  }}
}}
```

**CRITICAL REQUIREMENTS**:
✓ Use code execution for ALL quantity calculations (no mental math)
✓ Apply appropriate waste factors for each material type
✓ Provide low/high/typical cost ranges for budget flexibility
✓ Include installation materials (nails, screws, caulk, adhesive)
✓ Account for regional pricing variations (Vancouver market)
✓ Flag items requiring permits and inspections
✓ Separate DIY-capable tasks from professional-required
✓ Include contingency for unknowns (10% minimum)
✓ Note long-lead-time items that affect scheduling
✓ Cross-check quantities make logical sense (e.g., paint coverage)

**VERIFICATION CHECKLIST**:
- [ ] All dimensions converted correctly (metric ↔ imperial)
- [ ] Waste factors applied to materials requiring cuts
- [ ] Openings (doors/windows) subtracted from wall area
- [ ] Material quantities rounded up to nearest sellable unit
- [ ] Labor hours realistic for scope (not too optimistic)
- [ ] Permit costs included where applicable
- [ ] Disposal fees estimated
- [ ] Contingency budget included
"""
    )
    
    pricing_validation = PromptTemplate(
        description="Validate material pricing against market rates",
        model="gemini-2.5-flash-flash",
        temperature=0.1,
        template="""
You are a **Procurement Specialist** validating material pricing.

**BILL OF MATERIALS**:
{bill_of_materials}

**TASK**: Verify prices are within current market ranges (CAD).

**MARKET PRICE RANGES** (updated Dec 2025):
- Ceramic Tile: $2.50-$8.00/sq ft
- Porcelain Tile: $4.00-$15.00/sq ft
- Hardwood Flooring: $5.00-$20.00/sq ft
- Granite Countertop: $40.00-$100.00/sq ft
- Quartz Countertop: $50.00-$120.00/sq ft
- Paint (Interior): $30.00-$80.00/gallon
- Cabinets: $100.00-$500.00/linear ft

**OUTPUT FORMAT** (JSON):
```json
{{
  "validation_results": [
    {{
      "material": "material name",
      "quoted_price": <price from BOM>,
      "market_range": [<min>, <max>],
      "within_range": true|false,
      "recommendation": "accept|negotiate|reject"
    }}
  ],
  "overall_assessment": "competitive|reasonable|overpriced",
  "potential_savings_cad": <estimated savings if negotiated>
}}
```
"""
    )


class ProductSourcingPrompts:
    """Prompts for product recommendations and sourcing"""
    
    product_search_query = PromptTemplate(
        description="Generate retailer search URLs for materials",
        model="gemini-2.5-flash-flash",
        temperature=0.1,
        template="""
Generate search URLs for finding "{material_name}" at major retailers.

Style: {style}
Room Type: {room_type}
Specifications: {specifications}

Return JSON with retailer links:
```json
{{
  "home_depot": "https://www.homedepot.ca/search?q=<query>",
  "lowes": "https://www.lowes.ca/search?q=<query>",
  "amazon": "https://www.amazon.ca/s?k=<query>"
}}
```
"""
    )
    
    tutorial_recommendations = PromptTemplate(
        description="Recommend DIY tutorial videos",
        model="gemini-2.5-flash-flash",
        temperature=0.2,
        template="""
Recommend top 3 DIY tutorial videos for: {task_description}

Project Type: {project_type}
Skill Level: {skill_level}

**OUTPUT FORMAT** (JSON):
```json
{{
  "tutorials": [
    {{
      "title": "Video title",
      "url": "https://youtube.com/watch?v=...",
      "channel": "Channel name",
      "duration": "XX:XX",
      "difficulty": "beginner|intermediate|advanced",
      "key_points": ["point 1", "point 2"]
    }}
  ]
}}
```

Focus on:
- High-quality production
- Clear instructions
- Safety emphasis
- Realistic timeframes
"""
    )


class ValidationPrompts:
    """Prompts for result validation and quality checking"""
    
    dimension_accuracy_check = PromptTemplate(
        description="Validate extracted dimensions for accuracy",
        model="gemini-2.5-flash-flash",
        temperature=0.1,
        template="""
Review these extracted dimensions for accuracy:

**EXTRACTED**:
- Width: {width_m}m
- Length: {length_m}m
- Ceiling: {ceiling_height_m}m
- Area: {floor_area_m2}m²

**CHECKS**:
1. Are dimensions within realistic ranges? (2-8m width, 2.4-4m ceiling)
2. Does width × length ≈ floor_area? (allow ±15% for irregular shapes)
3. Is confidence score justified?

**OUTPUT** (JSON):
```json
{{
  "valid": true|false,
  "issues": ["list any problems"],
  "corrected_dimensions": {{"width_m": X, "length_m": Y}} or null
}}
```
"""
    )


class DesignStudioPrompts:
    """Prompts for Design Studio Agent (transformation building)"""
    
    transformation_builder = PromptTemplate(
        description="Build transformation prompt with compliance constraints",
        model="gemini-2.5-flash-flash",
        temperature=0.3,
        template="""
Transform this {room_type} according to: {user_vision}

CRITICAL REQUIREMENTS:
1. **Preserve Structure**: Keep walls, windows, doors in exact positions
2. **Maintain Perspective**: Use same camera angle
3. **Photorealistic Quality**: 4K resolution, professional rendering
4. **Code Compliance**: {compliance_constraints}

DIMENSIONS:
- Area: {area_sqft} sqft

STYLE: Modern, clean, professional interior design

OUTPUT: Photorealistic transformed room image.
"""
    )


class StepImagePrompts:
    """Prompts for DIY step-by-step image generation"""
    
    assembly_step = PromptTemplate(
        description="Generate assembly/installation diagram",
        model="gemini-3.0-pro-image",
        temperature=0.4,
        template="""Create a technical assembly diagram for DIY furniture/hardware installation.

STEP {step_number}: {step_title}

INSTRUCTIONS:
{instruction_text}

VISUAL STYLE:
- Isometric exploded view (45° angle)
- Technical illustration aesthetic
- Clear part labels with arrows
- Assembly sequence indicators (1→2→3)
{annotations}

RENDERING:
- Clean, professional diagram
- High contrast for clarity
- Highlight connection points
- Show tool positioning{dimension_constraint}

OUTPUT: Technical assembly illustration
"""
    )
    
    renovation_step = PromptTemplate(
        description="Generate renovation transformation step",
        model="gemini-3.0-pro-image",
        temperature=0.4,
        template="""Create a photorealistic renovation visualization for a {project_type} transformation.

STEP {step_number}: {step_title}

INSTRUCTIONS:
{instruction_text}

REQUIREMENTS:
- Show before/during/after state
- Photorealistic interior photography
- Natural lighting
- Professional staging{annotations}
{dimension_constraint}

OUTPUT: Renovation progress photo
"""
    )
    
    repair_step = PromptTemplate(
        description="Generate repair/technical diagram with safety labels",
        model="gemini-3.0-pro-image",
        temperature=0.3,
        template="""Create a technical repair diagram with safety compliance labeling.

STEP {step_number}: {step_title}

INSTRUCTIONS:
{instruction_text}

SAFETY REQUIREMENTS:
- Highlight electrical/plumbing hazards
- Show safety equipment (gloves, goggles)
- Label voltage/pressure ratings
- Include warning symbols{annotations}
{dimension_constraint}

OUTPUT: Technical safety diagram
"""
    )
    
    landscaping_step = PromptTemplate(
        description="Generate landscape design visualization",
        model="gemini-3.0-pro-image",
        temperature=0.5,
        template="""Create a landscape design visualization with botanical accuracy.

STEP {step_number}: {step_title}

INSTRUCTIONS:
{instruction_text}

BOTANICAL REQUIREMENTS:
- Accurate plant species representation
- Proper scale and spacing
- Natural growth patterns
- Seasonal appearance{annotations}
{dimension_constraint}

OUTPUT: Landscape design rendering
"""
    )
    
    generic_step = PromptTemplate(
        description="Generic DIY instruction diagram",
        model="gemini-3.0-pro-image",
        temperature=0.4,
        template="""Create a clear, professional instructional diagram for a {project_type} step.

STEP {step_number}: {step_title}

INSTRUCTIONS:
{instruction_text}

STYLE: Clear instructional photography/illustration{annotations}
{dimension_constraint}

OUTPUT: DIY instruction visual
"""
    )


class CostAnalysisPrompts:
    """Prompts for transformation cost analysis"""
    
    renovation_cost_estimate = PromptTemplate(
        description="Analyze before/after images for cost estimation (Vancouver, BC market)",
        model="gemini-2.5-flash-flash",
        temperature=0.3,
        template="""You are a professional renovation cost estimator specializing in the Vancouver, BC market. Analyze these before and after images, BUT PRIORITIZE THE USER'S DESCRIPTION.

LOCATION: Vancouver, British Columbia, Canada
MARKET: Use current Vancouver/Metro Vancouver pricing (2024)

TRANSFORMATION DETAILS:
- User's Goal: {transformation_prompt}
- Style: {style}

CRITICAL INSTRUCTIONS:
1. **SCOPE ADHERENCE**: Only estimate costs for changes explicitly requested in the 'User's Goal' or logically required to achieve it.
2. **IGNORE HALLUCINATIONS**: The 'After' image is AI-generated and may contain extra elements (chandeliers, new furniture, flooring changes) that the user did NOT ask for. If the user asked for a "paint job", DO NOT include costs for new light fixtures, flooring, or cabinets seen in the image.
3. **CONSERVATIVE ESTIMATION**: When in doubt, assume the user wants to keep existing structural elements (cabinets, flooring, lighting) unless they specifically asked to change them.

ANALYSIS REQUIREMENTS:
1. **Estimate room dimensions** (approximate length × width × height in feet)
2. **Identify material types** (specific materials, not just categories)
3. **Measure surfaces** (wall area, floor area, countertop linear feet, etc.)
4. **Specify object dimensions** (cabinet sizes, fixture dimensions, etc.)

Provide a detailed renovation analysis in the following JSON format:

{{{{
  "room_dimensions": {{{{
    "length_ft": estimated length,
    "width_ft": estimated width,
    "height_ft": estimated ceiling height,
    "floor_area_sqft": calculated area,
    "wall_area_sqft": total wall surface area
  }}}},
  "changes_detected": [
    {{{{
      "category": "walls|flooring|ceiling|fixtures|cabinets|appliances|furniture",
      "item": "specific item changed",
      "from": "original state/material with dimensions",
      "to": "new state/material with dimensions",
      "dimensions": "width × height or other relevant measurements"
    }}}}
  ],
  "materials_needed": [
    {{{{
      "material": "specific material name and type",
      "quantity": number,
      "unit": "sqft|linear ft|units|gallons|etc",
      "dimensions": "specific dimensions if applicable",
      "cost_per_unit": estimated cost in CAD,
      "total_cost": total cost in CAD,
      "category": "paint|flooring|fixtures|appliances|etc",
      "supplier_suggestions": ["Home Depot", "Rona", "local supplier"],
      "material_specs": "specific type, grade, finish details"
    }}}}
  ],
  "labor_breakdown": [
    {{{{
      "trade": "carpenter|electrician|plumber|painter|etc",
      "task": "specific task with area/dimensions",
      "hours": estimated hours,
      "rate_per_hour": 50-150 (Vancouver rates),
      "total_cost": total labor cost in CAD,
      "complexity": "low|medium|high",
      "area_covered": "dimensions or area for this task"
    }}}}
  ],
  "timeline": {{{{
    "total_weeks": estimated weeks,
    "phases": ["phase 1", "phase 2"]
  }}}},
  "total_cost_cad": {{{{
    "materials": sum of all materials,
    "labor": sum of all labor,
    "total": materials + labor
  }}}}
}}}}
"""
    )
    
    palette_extraction = PromptTemplate(
        description="Extract color palette and materials from room image",
        model="gemini-2.5-flash-flash",
        temperature=0.2,
        template="""Analyze this interior space and extract:
1. Color palette (list 5-7 dominant colors with names and hex codes)
2. Materials present (flooring, walls, furniture, fixtures)
3. Design style (modern, traditional, etc.)
4. Suggested complementary colors

Format as JSON.
"""
    )


# Main prompts collection class
class PromptsConfig:
    """Central prompts configuration"""
    
    def __init__(self):
        self.intake_vision = IntakeVisionPrompts()
        self.visual_transformation = VisualTransformationPrompts()
        self.compliance = CompliancePrompts()
        self.cost_estimation = CostEstimationPrompts()
        self.product_sourcing = ProductSourcingPrompts()
        self.validation = ValidationPrompts()
        self.design_studio = DesignStudioPrompts()
        self.step_images = StepImagePrompts()
        self.cost_analysis = CostAnalysisPrompts()
    
    def get_prompt(self, category: str, name: str, **kwargs) -> str:
        """
        Get formatted prompt by category and name.
        
        Args:
            category: 'intake_vision', 'visual_transformation', 'compliance', etc.
            name: Prompt template name within category
            **kwargs: Variables to format into template
        
        Returns:
            Formatted prompt string
        
        Example:
            prompts = PromptsConfig()
            prompt = prompts.get_prompt(
                'intake_vision',
                'dimension_extraction',
                room_type='kitchen',
                project_type='kitchen renovation'
            )
        """
        category_obj = getattr(self, category, None)
        if not category_obj:
            raise ValueError(f"Unknown category: {category}")
        
        template = getattr(category_obj, name, None)
        if not template:
            raise ValueError(f"Unknown prompt: {name} in {category}")
        
        return template.format(**kwargs)


# Global singleton instance
PROMPTS = PromptsConfig()


# Export commonly used prompts for convenience
__all__ = [
    'PROMPTS',
    'PromptsConfig',
    'PromptTemplate',
    'IntakeVisionPrompts',
    'VisualTransformationPrompts',
    'CompliancePrompts',
    'CostEstimationPrompts',
    'ProductSourcingPrompts',
    'ValidationPrompts',
    'DesignStudioPrompts',
    'StepImagePrompts',
    'CostAnalysisPrompts',
]
