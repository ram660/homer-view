"""
Idea Generation & Decision Matrix Prompts

Structured prompts for generating multiple project concepts and evaluating
them using weighted decision matrices based on user segments.
"""

from typing import Dict, List

# User Segment Definitions
USER_SEGMENTS = {
    "DIY_ENTHUSIAST": {
        "name": "DIY Enthusiast",
        "complexity_range": "L1-L3",
        "focus": "Quick wins, learning opportunities, budget-conscious",
        "weights": {
            "cost": 4,
            "roi": 2,
            "achievability": 5,
            "disruption": 3,
            "permit_complexity": 4,
            "longevity": 2,
            "aesthetic_impact": 3
        }
    },
    "HOMEOWNER": {
        "name": "Homeowner",
        "complexity_range": "L2-L4",
        "focus": "ROI, durability, balance disruption and value",
        "weights": {
            "cost": 4,
            "roi": 5,
            "achievability": 3,
            "disruption": 4,
            "permit_complexity": 3,
            "longevity": 4,
            "aesthetic_impact": 4
        }
    },
    "CONTRACTOR": {
        "name": "Contractor",
        "complexity_range": "L3-L5",
        "focus": "Profit margin, efficiency, premium options",
        "weights": {
            "cost": 3,
            "roi": 4,
            "achievability": 3,
            "disruption": 2,
            "permit_complexity": 2,
            "longevity": 4,
            "aesthetic_impact": 2
        }
    }
}

# Ideation Triggers
IDEATION_TRIGGERS = {
    "DIRECT_FIX": "Address the most obvious problem (leak, crack, damage)",
    "FUNCTIONAL_UPGRADE": "Improve utility/efficiency (storage, flow, energy)",
    "AESTHETIC_TRANSFORMATION": "Modernize appearance (paint, tile, finish)",
    "PREVENTATIVE_MAINTENANCE": "Stop future issues (waterproofing, sealing)",
    "VALUE_ADD_ADDITION": "Expand capability (add island, built-ins, smart features)"
}

# Evaluation Criteria Definitions
EVALUATION_CRITERIA = {
    "cost": {
        "name": "Cost",
        "definition": "Total material + estimated labor cost",
        "scale": {
            5: "Under $500",
            4: "$500-$1,500",
            3: "$1,500-$3,000",
            2: "$3,000-$5,000",
            1: "Over $5,000"
        }
    },
    "roi": {
        "name": "ROI",
        "definition": "Return on investment (home value + energy savings)",
        "scale": {
            5: "High resale value (>150% ROI)",
            4: "Good return (100-150% ROI)",
            3: "Breaks even (75-100% ROI)",
            2: "Moderate return (50-75% ROI)",
            1: "Lifestyle choice only (<50% ROI)"
        }
    },
    "achievability": {
        "name": "Achievability",
        "definition": "Skill match + tool availability + timeline",
        "scale": {
            5: "Weekend project, basic tools, beginner-friendly",
            4: "1-2 weekends, common tools, intermediate skills",
            3: "3-4 weekends, some specialty tools, advanced DIY",
            2: "Multi-week, professional tools, expert level",
            1: "Months-long, heavy equipment, licensed trade required"
        }
    },
    "disruption": {
        "name": "Disruption",
        "definition": "Impact on daily life (dust, noise, no water/electric)",
        "scale": {
            5: "No disruption to daily routines",
            4: "Minor inconvenience (1-2 days)",
            3: "Moderate disruption (3-7 days)",
            2: "Major disruption (1-2 weeks)",
            1: "Severe disruption (2+ weeks, relocate)"
        }
    },
    "permit_complexity": {
        "name": "Permit Complexity",
        "definition": "Permits, inspections, code compliance",
        "scale": {
            5: "No permit needed",
            4: "Simple online permit (<1 day)",
            3: "Standard permit (1-2 weeks)",
            2: "Complex permit with inspections (3-6 weeks)",
            1: "Zoning/board approval (2-6 months)"
        }
    },
    "longevity": {
        "name": "Longevity",
        "definition": "Expected lifespan of solution",
        "scale": {
            5: "20+ years (permanent solution)",
            4: "10-20 years (long-term)",
            3: "5-10 years (medium-term)",
            2: "2-5 years (short-term)",
            1: "1-2 years (temporary fix)"
        }
    },
    "aesthetic_impact": {
        "name": "Aesthetic Impact",
        "definition": "Visual improvement level",
        "scale": {
            5: "Transformational (magazine-worthy)",
            4: "Significant improvement (modern update)",
            3: "Noticeable improvement (fresh look)",
            2: "Subtle improvement (minor refresh)",
            1: "Functional only (no visual change)"
        }
    }
}

# Concept Generation Prompt
CONCEPT_GENERATION_PROMPT = """Generate {num_concepts} distinct project concepts for this space/issue.

SPACE/ISSUE ANALYSIS:
{space_description}
{image_analysis}

USER SEGMENT: {user_segment}
- Complexity range: {complexity_range}
- Focus areas: {focus_areas}

IDEATION TRIGGERS (use to create diversity):
1. DIRECT FIX: Address the most obvious problem
2. FUNCTIONAL UPGRADE: Improve utility/efficiency
3. AESTHETIC TRANSFORMATION: Modernize appearance
4. PREVENTATIVE MAINTENANCE: Stop future issues
5. VALUE-ADD ADDITION: Expand capability

REQUIREMENTS:
- Each concept must be DISTINCTLY DIFFERENT (vary by scope, cost, timeline, approach)
- Include at least one "budget" option and one "premium" option
- All concepts must address the SAME underlying problem (consistent scope)
- Complexity levels should fit within {complexity_range}

For each concept, provide in JSON format:
{{
  "concept_id": "A|B|C|D|E",
  "concept_name": "Short descriptive name (3-5 words)",
  "description": "1-2 sentence description of approach",
  "ideation_trigger": "Which trigger inspired this concept",
  "complexity_level": "L1|L2|L3|L4|L5",
  "estimated_cost_range": "$X-Y",
  "estimated_timeline": "Realistic timeline with units",
  "permit_required": true/false,
  "key_differentiator": "What makes this concept unique vs others"
}}

Generate concepts with clear trade-offs between cost, quality, speed, and complexity."""

# Scoring Evaluation Prompt
SCORING_EVALUATION_PROMPT = """Score this project concept using the evaluation criteria.

CONCEPT:
{concept_json}

EVALUATION CRITERIA (1-5 scale):

**COST (Total material + labor)**
5 = Under $500
4 = $500-$1,500
3 = $1,500-$3,000
2 = $3,000-$5,000
1 = Over $5,000

**ROI (Return on investment)**
5 = High resale value (>150% ROI)
4 = Good return (100-150% ROI)
3 = Breaks even (75-100% ROI)
2 = Moderate return (50-75% ROI)
1 = Lifestyle choice only (<50% ROI)

**ACHIEVABILITY (Skill + tools + timeline)**
5 = Weekend project, basic tools, beginner-friendly
4 = 1-2 weekends, common tools, intermediate skills
3 = 3-4 weekends, some specialty tools, advanced DIY
2 = Multi-week, professional tools, expert level
1 = Months-long, heavy equipment, licensed trade

**DISRUPTION (Impact on daily life)**
5 = No disruption to daily routines
4 = Minor inconvenience (1-2 days)
3 = Moderate disruption (3-7 days)
2 = Major disruption (1-2 weeks)
1 = Severe disruption (2+ weeks)

**PERMIT COMPLEXITY**
5 = No permit needed
4 = Simple online permit (<1 day)
3 = Standard permit (1-2 weeks)
2 = Complex permit with inspections (3-6 weeks)
1 = Zoning/board approval (2-6 months)

**LONGEVITY (Expected lifespan)**
5 = 20+ years (permanent solution)
4 = 10-20 years (long-term)
3 = 5-10 years (medium-term)
2 = 2-5 years (short-term)
1 = 1-2 years (temporary fix)

**AESTHETIC IMPACT (Visual improvement)**
5 = Transformational (magazine-worthy)
4 = Significant improvement (modern update)
3 = Noticeable improvement (fresh look)
2 = Subtle improvement (minor refresh)
1 = Functional only (no visual change)

Provide scores in JSON format:
{{
  "cost": 1-5,
  "roi": 1-5,
  "achievability": 1-5,
  "disruption": 1-5,
  "permit_complexity": 1-5,
  "longevity": 1-5,
  "aesthetic_impact": 1-5,
  "scoring_notes": "Brief explanation of key scores"
}}

Be realistic and specific in your scoring."""

# Pros/Cons Analysis Prompt
PROS_CONS_PROMPT = """Identify the key pros and cons of this project concept.

CONCEPT:
{concept_json}

SCORES:
{scores_json}

Focus on:
- What makes this concept appealing?
- What are the trade-offs?
- Who is this best suited for?
- What could go wrong?

Provide in JSON format:
{{
  "pros": ["3-5 specific advantages"],
  "cons": ["3-5 specific drawbacks"],
  "recommended_for": "Specific user profile (e.g., 'DIY Enthusiast seeking quick win')",
  "warning_flags": ["Optional: Any major red flags or risks"]
}}

Be honest about both strengths and weaknesses."""

# Stage-Gate Framework Template
STAGE_GATE_TEMPLATE = {
    "FEASIBILITY_CHECK": {
        "gate_name": "Feasibility Check",
        "typical_duration": "1-2 days",
        "tasks": [
            "Verify measurements on-site",
            "Check for hidden hazards (moisture, mold, structural)",
            "Confirm material availability",
            "Validate permit requirements"
        ],
        "go_criteria": "Measurements confirmed, no hidden hazards, materials available",
        "common_contingencies": {
            "asbestos_found": "Stop, test, professional remediation required",
            "moisture_detected": "Address water source before proceeding",
            "materials_unavailable": "Identify substitutes or adjust timeline"
        }
    },
    "PROCUREMENT": {
        "gate_name": "Planning & Procurement",
        "typical_duration": "3-5 days",
        "tasks": [
            "Purchase materials with waste factors",
            "Obtain permits if required",
            "Rent/acquire tools",
            "Schedule delivery and work time"
        ],
        "go_criteria": "All materials on-site, permits approved, tools ready",
        "common_contingencies": {
            "material_backordered": "Find substitutes or delay start",
            "permit_delayed": "Use waiting time for prep work",
            "budget_exceeded": "Value-engineer or phase the project"
        }
    },
    "PREPARATION": {
        "gate_name": "Preparation",
        "typical_duration": "0.5-1 day",
        "tasks": [
            "Site prep and protection",
            "Tool setup and safety gear",
            "Demo work (if needed)",
            "Surface preparation"
        ],
        "go_criteria": "Clean, safe workspace ready for install",
        "common_contingencies": {
            "unexpected_damage": "Assess extent, get additional materials",
            "access_issues": "Adjust approach or get additional help"
        }
    },
    "EXECUTION": {
        "gate_name": "Execution",
        "typical_duration": "Varies by project",
        "tasks": [
            "Follow installation sequence",
            "Quality checks at each step",
            "Adjust for fit and finish",
            "Document progress"
        ],
        "go_criteria": "Quality checkpoints passed, no major issues",
        "common_contingencies": {
            "skill_gap": "Pause, consult pro or training resources",
            "material_defect": "Return/exchange, adjust timeline",
            "weather_delay": "Protect work, adjust schedule"
        }
    },
    "TESTING_CLOSEOUT": {
        "gate_name": "Testing & Closeout",
        "typical_duration": "0.5-1 day",
        "tasks": [
            "System tests (plumbing, electrical, etc)",
            "Final inspection (if required)",
            "Touch-ups and cleanup",
            "Warranty registration"
        ],
        "go_criteria": "All tests passed, inspection approved, clean site",
        "common_contingencies": {
            "inspection_failed": "Correct deficiencies, re-inspect",
            "performance_issue": "Troubleshoot and adjust"
        }
    }
}


def get_concept_generation_prompt(
    space_description: str,
    user_segment: str,
    num_concepts: int = 3,
    image_analysis: str = None
) -> str:
    """Get concept generation prompt with filled parameters."""
    segment = USER_SEGMENTS.get(user_segment, USER_SEGMENTS["HOMEOWNER"])
    
    return CONCEPT_GENERATION_PROMPT.format(
        num_concepts=num_concepts,
        space_description=space_description,
        image_analysis=f"\nIMAGE ANALYSIS:\n{image_analysis}" if image_analysis else "",
        user_segment=segment["name"],
        complexity_range=segment["complexity_range"],
        focus_areas=segment["focus"]
    )


def get_scoring_prompt(concept_json: str) -> str:
    """Get scoring evaluation prompt with concept details."""
    return SCORING_EVALUATION_PROMPT.format(concept_json=concept_json)


def get_pros_cons_prompt(concept_json: str, scores_json: str) -> str:
    """Get pros/cons analysis prompt."""
    return PROS_CONS_PROMPT.format(
        concept_json=concept_json,
        scores_json=scores_json
    )


def get_segment_weights(user_segment: str) -> Dict[str, int]:
    """Get evaluation criteria weights for user segment."""
    segment = USER_SEGMENTS.get(user_segment, USER_SEGMENTS["HOMEOWNER"])
    return segment["weights"]


def get_stage_gates() -> Dict:
    """Get stage-gate framework template."""
    return STAGE_GATE_TEMPLATE
