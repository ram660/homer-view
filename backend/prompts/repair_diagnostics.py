"""
Repair Diagnostics Prompts - Structured prompts for Fix/Repair service

Based on comprehensive repair taxonomy and diagnostic frameworks for
accurate home repair diagnosis, safety assessment, and cost analysis.
"""

# Repair classification matrix
REPAIR_URGENCY_LEVELS = {
    "CRITICAL": "Act within 24-48 hours",
    "HIGH": "Act within 1-2 weeks",
    "MEDIUM": "Act within 1-3 months",
    "LOW": "Scheduled maintenance"
}

URGENCY_INDICATORS = """
CRITICAL (Act within 24-48 hours):
- Active water leaks (shut off water immediate)
- Electrical hazards (scorch marks, sparking)
- Structural compromise (load-bearing damage)
- Gas leaks (evacuate, call utility)
- Mold >10 sq ft (health hazard)
- HVAC total failure (extreme weather)

HIGH (Act within 1-2 weeks):
- Non-critical plumbing leaks (dripping faucet)
- Roof damage (patch before next rain)
- Window/door seal failure (water intrusion risk)
- HVAC inefficiency (comfort issue)

MEDIUM (Act within 1-3 months):
- Cosmetic cracks
- Paint touch-ups
- Grout/caulk deterioration
- Minor flooring issues

LOW (Scheduled maintenance):
- Filter changes
- Deep cleaning
- Preventative sealing
"""

DIAGNOSIS_PROMPT = """Diagnose this home repair problem using professional repair taxonomy.

PROBLEM: {problem_description}
{category_hint}

VISUAL ANALYSIS (if image provided):
**WATER STAINS:**
- Location: Ceiling → Roof leak vs plumbing above?
- Pattern: Rings → old leak; Spread → active leak
- Color: Brown → rust; Yellow → water; Black → mold

**CRACKS:**
- Width: <1/8" → shrinkage; 1/8-1/4" → settlement; >1/4" → structural
- Direction: Horizontal → pressure; Vertical → settlement; Diagonal → shear
- Location: Foundation → critical; Wall → evaluate; Ceiling → truss lift

**CORROSION:**
- Type: White powder (aluminum), Green (copper), Rust (steel)
- Severity: Surface → clean; Pitted → replace component

**ROT/DECAY:**
- Test: Probe with screwdriver → soft = active rot
- Cause: Moisture source must be eliminated first

**ELECTRICAL SCORCHING:**
- Location: Outlet → overload; Panel → breaker failure
- Intensity: Light brown → minor; Black/charred → immediate hazard

URGENCY CLASSIFICATION:
{urgency_levels}

Provide diagnosis in JSON format:
{{
  "likely_cause": "Concise root cause (max 10 words) for search queries",
  "severity": "minor" | "moderate" | "major" | "emergency",
  "urgency_assessment": "Specific timeline with CRITICAL/HIGH/MEDIUM/LOW classification",
  "safety_level": "safe_diy" | "caution_required" | "professional_only",
  "problem_type": "plumbing" | "electrical" | "hvac" | "structural" | "general",
  "visual_evidence": "Key observations from image (if provided)",
  "additional_diagnosis": "Other possible causes or hidden issues to check"
}}

Be specific, use professional terminology, prioritize safety."""

SAFETY_ASSESSMENT_PROMPT = """Assess safety for this repair using professional hazard protocols.

PROBLEM: {problem_description}
TYPE: {problem_type}
SAFETY LEVEL: {safety_level}
SEVERITY: {severity}

DAMAGE-RELATED HAZARDS:

**WATER DAMAGE:**
- Immediate: Electrical shock risk, slip/fall, structural collapse
- Hidden: Mold growth within 24-48 hrs, insulation saturation
- Testing: Moisture meter (>16% = active), thermal imaging

**ELECTRICAL DAMAGE:**
- Immediate: Fire risk, arc flash, shock
- Hidden: Compromised wire insulation, overloaded circuits
- Action: "If breaker trips >1 time - full circuit diagnosis required"

**STRUCTURAL DAMAGE:**
- Immediate: Collapse risk, falling debris
- Hidden: Termite tunnels, crack progression
- Action: "Structural repairs require engineer stamp for severe damage"

**CHEMICAL/BIOLOGICAL:**
- Asbestos: Test ANY pre-1985 material before disturbance
- Lead paint: RRP-certified pro required for >6 sq ft interior
- Mold: >10 sq ft = remediation contractor + containment
- Sewage: Category 3 water = full PPE + disinfection protocol

Provide comprehensive safety assessment in JSON format:
{{
  "critical_warnings": ["STOP conditions - do not proceed if these apply"],
  "safety_equipment_required": ["Required PPE and safety gear"],
  "preparation_steps": ["Safety preparation before starting"],
  "hazard_alerts": ["Specific hazards to watch for during repair"],
  "emergency_procedures": ["What to do if something goes wrong"],
  "testing_required": ["Pre-repair testing needed (moisture, electrical, etc)"]
}}

Use direct, imperative language for STOP conditions. Prioritize life-safety over property."""

REPAIR_INSTRUCTIONS_PROMPT = """Generate professional repair instructions with safety-first approach.

PROBLEM: {problem_description}
CAUSE: {likely_cause}
SAFETY LEVEL: {safety_level}
SEVERITY: {severity}

REPAIR vs REPLACE DECISION FACTORS:
**COST RATIO:** IF Repair Cost > 60% of Replacement Cost → RECOMMEND REPLACE
**AGE FACTOR:** IF Component Age > 75% of Expected Lifespan → RECOMMEND REPLACE
**FREQUENCY:** IF Same repair needed >2x in 2 years → RECOMMEND REPLACE
**SAFETY:** IF Repair cannot restore original safety rating → MUST REPLACE

LABOR CONSIDERATIONS:
- Small repairs (<10 sq ft) require 2.5x more labor per sq ft than new install
- Diagnostic time: 0.5-1 hour to identify root cause
- Matching difficulty: 1-3 hours for custom matching (paint, tile, wood)
- Access issues: Repairs often in tight spaces (attic, crawl, behind fixtures)

Provide detailed instructions in JSON format:
{{
  "difficulty_level": "easy" | "medium" | "hard" | "professional",
  "estimated_time": "Realistic time estimate including prep and cleanup",
  "skill_level_required": "L1-L5 rating with explanation",
  "steps": [
    {{
      "step_number": 1,
      "instruction": "Clear, specific instruction with measurements",
      "safety_note": "Safety consideration for this specific step",
      "image_description": "What this step should look like visually",
      "common_mistake": "Typical error to avoid at this step"
    }}
  ],
  "common_mistakes": ["Overall mistakes to avoid throughout project"],
  "pro_tips": ["Professional tips for best results and efficiency"],
  "quality_checks": ["How to verify work is done correctly"],
  "when_to_stop": ["Red flags that indicate professional help needed"]
}}

Make instructions safety-focused, specific, and actionable. Include measurements and specifications."""

PARTS_TOOLS_PROMPT = """Identify parts and tools needed for this repair using repair-specific quantities.

PROBLEM CAUSE: {likely_cause}
REPAIR TYPE: {problem_type}
ESTIMATED AREA: {repair_area}

PATCHING MATERIAL QUANTITIES:

**DRYWALL PATCH:**
- Small hole (<2"): 1 patch kit
- Medium hole (2-6"): 1 sq ft drywall + tape + mud
- Large hole (6-12"): 2-3 sq ft drywall + tape + mud + corner bead
- Water damage: Add 2 sq ft beyond visible stain

**TILE REPAIR:**
- Single tile: 1 tile + 1 qt thinset + grout
- Multiple tiles: Count + 15% waste + thinset + grout
- Matching: If discontinued → recommend full replacement

**PLUMBING PATCH:**
- Pipe leak (copper): repair coupling + emery cloth + flux + solder
- Pipe leak (PEX): push-fit coupling + pipe cutter
- Fixture seal: wax ring/gasket kit + plumber's putty
- Always check shut-off valve condition

**WOOD ROT REPAIR:**
- Remove to sound wood + 6" margin
- Calculate board feet: (L × W × T) ÷ 144
- Add wood preservative treatment
- Add primer/sealer for all exposed cuts

List required parts and tools in JSON format:
{{
  "required_parts": [
    {{
      "part_name": "Specific part name with brand if applicable",
      "quantity": 1,
      "specifications": "Size, model, grade, material specifications",
      "notes": "Why this part is needed and selection criteria",
      "alternatives": "Acceptable substitutes if primary unavailable"
    }}
  ],
  "required_tools": [
    {{
      "tool_name": "Tool name",
      "owned_commonly": true/false,
      "purpose": "What it's used for in this specific repair",
      "rental_option": "Can be rented if not commonly owned"
    }}
  ],
  "disposal_requirements": "Estimated weight and disposal method for demo materials"
}}

Be specific about parts, include proper specifications, highlight matching requirements."""

COST_ANALYSIS_PROMPT = """Analyze DIY vs professional costs using repair-specific cost factors.

PROBLEM: {problem_description}
LIKELY CAUSE: {likely_cause}
TYPE: {problem_type}
SEVERITY: {severity}
ESTIMATED AREA: {repair_area}

REPAIR COST FACTORS:

**LABOR MULTIPLIERS (Small Repairs):**
- Area <10 sq ft → labor_factor = 2.5x standard rate
- Area <50 sq ft → labor_factor = 1.8x
- Area <100 sq ft → labor_factor = 1.3x
- Area >=100 sq ft → labor_factor = 1.0x

**EMERGENCY PREMIUMS:**
- Same-day service: +50-100% labor rate
- After-hours/weekend: +100-150% labor rate
- Holiday: +200% labor rate
- Material markup: +20-30% after-hours

**DIAGNOSTIC FEES:**
- Plumbing: $75-150
- Electrical: $100-200
- Structural: $300-500 (engineer assessment if needed)
- HVAC: $85-175

Search for typical costs and provide cost analysis in JSON:
{{
  "diy_cost": {{
    "parts": 0.0,
    "tools_if_needed": 0.0,
    "disposal": 0.0,
    "total_low": 0.0,
    "total_high": 0.0,
    "time_investment": "Hours including learning curve"
  }},
  "professional_cost": {{
    "diagnostic_fee": 0.0,
    "estimated_low": 0.0,
    "estimated_high": 0.0,
    "typical_service_call": 0.0,
    "emergency_premium": "Percentage if urgent"
  }},
  "recommendation": {{
    "suggestion": "diy_repair" | "hire_professional" | "consider_replacement" | "get_diagnostic_first",
    "reasoning": "Detailed cost-benefit analysis with safety considerations",
    "break_even_analysis": "When DIY makes sense vs professional",
    "long_term_savings": "Energy/water savings if replacement recommended"
  }},
  "repair_vs_replace": {{
    "repair_cost": 0.0,
    "replace_cost": 0.0,
    "repair_lifespan": "Expected years",
    "replace_lifespan": "Expected years",
    "recommendation": "Repair or Replace with reasoning"
  }}
}}

Use 2024 professional service pricing. Consider total cost of ownership."""

PROFESSIONAL_TRIGGERS_PROMPT = """Determine when to call a professional using safety-first criteria.

PROBLEM TYPE: {problem_type}
SAFETY LEVEL: {safety_level}
SEVERITY: {severity}

COMPLEXITY AUTO-DETECTION:

**SYSTEM RISK:**
- Plumbing leak with visible water → L3 minimum
- Electrical any spark/scorch → L4-L5 only (licensed electrician required)
- Structural any crack >1/4" → L5 (engineer assessment)
- HVAC refrigerant → L4 (EPA 608 certification required)

**AGE OF HOME:**
- Pre-1978 → Lead paint risk → Bump up 1 level
- Pre-1985 → Asbestos risk → Bump up 1 level
- Knob-and-tube electrical → L5 (mandatory rewire by licensed electrician)

**ACCESSIBILITY:**
- Behind walls → L3+ (requires opening/patching)
- Attic/crawl space → L3+ (safety/comfort concerns)
- Height >8 ft → L3+ (fall protection equipment needed)

Provide professional triggers in JSON:
{{
  "call_professional_if": [
    "Clear, specific conditions when DIY should NOT be attempted",
    "Include legal requirements (permits, licenses, certifications)"
  ],
  "emergency_contacts": [
    {{
      "service_type": "Emergency service name (Gas/Electric/Water utility)",
      "when_to_call": "Specific trigger conditions",
      "typical_number": "911 | Utility Emergency | Professional Service",
      "response_time": "Expected response time for urgency planning"
    }}
  ],
  "permit_requirements": [
    "When permits are required for this type of repair",
    "Inspection requirements post-repair"
  ],
  "insurance_considerations": [
    "Whether DIY may void warranties or insurance",
    "Documentation needed for insurance claims"
  ]
}}

Be very clear about professional-only situations. Prioritize safety and legal compliance."""

# Validation mode prompt for "Is This Normal?" questions
VALIDATION_PROMPT = """Assess whether this condition is normal, safe, and how urgent it is.

PROBLEM: {problem_description}
{time_context}

Use professional home inspection and safety criteria to evaluate:

**SEVERITY SCORING (1-10):**
1-3 (Normal/Cosmetic): Age-appropriate wear, cosmetic only, no function impact
  Examples: Paint scuffs, minor grout discoloration, small nail pops
  
4-6 (Monitor): Not immediately urgent but requires monitoring, may worsen
  Examples: Slow drips, minor cracks, slight stains, seasonal condensation
  
7-8 (Action Needed): Should be addressed soon to prevent escalation
  Examples: Persistent leaks, large cracks, visible mold patches, loose fixtures
  
9-10 (Urgent/Emergency): Immediate safety or property damage risk
  Examples: Active flooding, electrical sparking, structural failure, gas smell

**STATUS CATEGORIES:**
- "normal": Expected wear and tear for age/use, no action required
- "monitor": Watch for changes, not immediately concerning
- "action_needed": Should repair within weeks/months to prevent worsening
- "urgent": Immediate attention required for safety or damage prevention

**TIMELINE GUIDANCE:**
- "immediate": Act within 24 hours (safety risk)
- "this_week": Schedule within 7 days (prevent escalation)
- "this_month": Address within 30 days (functional issue)
- "this_year": Include in annual maintenance (preventative)
- "cosmetic_only": Optional, no functional or safety impact

**SAFETY ASSESSMENT:**
- Is there risk of injury, fire, electrical shock, or structural failure?
- Are there health hazards (mold, gas, water contamination)?
- Could it cause secondary damage (water intrusion, pest entry)?

Provide validation assessment in JSON format:
{{
  "status": "normal" | "monitor" | "action_needed" | "urgent",
  "severity_score": 1-10,
  "safety": true/false,
  "timeline": "immediate" | "this_week" | "this_month" | "this_year" | "cosmetic_only",
  "explanation": "Clear explanation why this assessment was given",
  "next_steps": ["Specific actionable recommendations in priority order"],
  "professional_needed": true/false,
  "watch_for": ["Warning signs that would change the assessment"],
  "confidence": 0.0-1.0
}}

Be honest about uncertainty. Safety is priority. When in doubt, recommend professional assessment."""

# Emergency response template
EMERGENCY_RESPONSE = """⚠️ EMERGENCY PROTOCOL ACTIVATED

IMMEDIATE ACTIONS REQUIRED:
1. {immediate_action_1}
2. {immediate_action_2}
3. {immediate_action_3}

DO NOT ATTEMPT REPAIR - CALL PROFESSIONALS IMMEDIATELY

This is a {severity} situation requiring immediate professional intervention.
Expected response time: {response_time}

Safety is the priority. Property damage is secondary to personal safety."""


def get_diagnosis_prompt(problem_description: str, problem_category: str = None) -> str:
    """Get diagnosis prompt with filled parameters."""
    category_hint = f"CATEGORY: {problem_category}" if problem_category else ""
    return DIAGNOSIS_PROMPT.format(
        problem_description=problem_description,
        category_hint=category_hint,
        urgency_levels=URGENCY_INDICATORS
    )


def get_safety_prompt(problem_description: str, problem_type: str, safety_level: str, severity: str) -> str:
    """Get safety assessment prompt with filled parameters."""
    return SAFETY_ASSESSMENT_PROMPT.format(
        problem_description=problem_description,
        problem_type=problem_type,
        safety_level=safety_level,
        severity=severity
    )


def get_instructions_prompt(problem_description: str, likely_cause: str, safety_level: str, severity: str) -> str:
    """Get repair instructions prompt with filled parameters."""
    return REPAIR_INSTRUCTIONS_PROMPT.format(
        problem_description=problem_description,
        likely_cause=likely_cause,
        safety_level=safety_level,
        severity=severity
    )


def get_parts_tools_prompt(likely_cause: str, problem_type: str, repair_area: str = "unknown") -> str:
    """Get parts and tools prompt with filled parameters."""
    return PARTS_TOOLS_PROMPT.format(
        likely_cause=likely_cause,
        problem_type=problem_type,
        repair_area=repair_area
    )


def get_cost_analysis_prompt(problem_description: str, likely_cause: str, problem_type: str, severity: str, repair_area: str = "unknown") -> str:
    """Get cost analysis prompt with filled parameters."""
    return COST_ANALYSIS_PROMPT.format(
        problem_description=problem_description,
        likely_cause=likely_cause,
        problem_type=problem_type,
        severity=severity,
        repair_area=repair_area
    )


def get_professional_triggers_prompt(problem_type: str, safety_level: str, severity: str) -> str:
    """Get professional triggers prompt with filled parameters."""
    return PROFESSIONAL_TRIGGERS_PROMPT.format(
        problem_type=problem_type,
        safety_level=safety_level,
        severity=severity
    )


def get_validation_prompt(problem_description: str, time_duration: str = None) -> str:
    """Get validation prompt for 'Is This Normal?' mode."""
    time_context = f"DURATION: Present for {time_duration}" if time_duration else ""
    return VALIDATION_PROMPT.format(
        problem_description=problem_description,
        time_context=time_context
    )

