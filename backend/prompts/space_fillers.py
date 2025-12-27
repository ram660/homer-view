"""
Space Filler Taxonomy and Prompts - Deep Research Integration
"""
from typing import Dict, List, Any

# Space Detection Keywords for Photo Analysis
SPACE_DETECTION_KEYWORDS = {
    "under_stairs": ["staircase", "void", "slope", "enclosure", "spandrel"],
    "awkward_corner": ["corner", "angle", "diagonal", "non-90-deg", "nook"],
    "tight_space": ["narrow", "shallow", "slim", "less_than_24in", "gap"],
    "empty_wall": ["blank", "bare", "no_furniture", "high_ceiling", "vertical_space"],
    "dead_space": ["unused", "wasted", "void", "no_function", "transition"],
    "sloped_ceiling": ["attic", "kneewall", "eaves", "dormer", "angled_ceiling"],
    "behind_door": ["door_swing", "behind_door", "entry_gap"],
    "above_fixture": ["above_fridge", "above_toilet", "above_washer", "vertical_gap"],
    "hallway": ["corridor", "long_narrow", "entryway", "landing"]
}

# User Segments & Weights
USER_SEGMENTS = {
    "DIY_ENTHUSIAST": {
        "priority": ["quick_win", "low_cost", "skill_match", "tool_availability"],
        "max_complexity": "L2",
        "weights": {"cost": 4, "achievability": 5, "aesthetics": 3}
    },
    "HOMEOWNER": {
        "priority": ["roi", "functionality", "timeline", "disruption_tolerance"],
        "max_complexity": "L4",
        "weights": {"cost": 3, "roi": 5, "functionality": 5}
    },
    "CONTRACTOR": {
        "priority": ["profit_margin", "trade_efficiency", "portfolio_value"],
        "max_complexity": "L5",
        "weights": {"roi": 4, "longevity": 5, "timeline": 3}
    }
}

# Concept Generation Matrix
CONCEPT_MATRIX = {
    "under_stairs": {
        "DIY": ["Pull-out drawers", "Pet bed nook", "Open shelving display"],
        "ADVANCED": ["Closet conversion", "Built-in bench with storage", "Wine rack/Cellar"],
        "PRO": ["Powder room", "Wet bar", "Laundry nook", "Cloffice"]
    },
    "awkward_corner": {
        "DIY": ["Floating shelves", "Plant stand cluster", "Coat hooks/rack"],
        "ADVANCED": ["Built-in bench", "Daybed", "Gallery wall"],
        "PRO": ["Walk-in pantry", "Reading nook", "Corner bar/cabinet"]
    },
    "tight_space": {
        "DIY": ["Over-door organizer", "Floating desk", "Mirror with hooks"],
        "ADVANCED": ["Slim console table", "Pegboard wall", "Fold-down table"],
        "PRO": ["Built-in storage niche", "Murphy bed", "Recessed cabinet"]
    },
    "hallway": {
        "DIY": ["Gallery wall", "Wall hooks", "Slim console"],
        "ADVANCED": ["Built-in bench", "Pocket office", "Shallow storage"],
        "PRO": ["Full mudroom system", "Closet addition", "Vertical library"]
    },
    "above_fixture": {
        "DIY": ["Floating shelves", "Baskets", "Tension rod"],
        "ADVANCED": ["Cabinet extension", "Pull-down rack", "Microwave shelf"],
        "PRO": ["Custom cabinetry", "Integrated storage", "Appliance garage"]
    },
    "sloped_ceiling": {
        "DIY": ["Hanging storage", "Low-profile furniture", "Art wall"],
        "ADVANCED": ["Built-in dressers", "Daybed", "Window seat"],
        "PRO": ["Full room conversion", "Dormer addition", "Loft bed"]
    }
}

def get_taxonomy_prompt(description: str, budget: float = None) -> str:
    """Generate prompt for space taxonomy classification."""
    return f"""Analyze this space using the specific 'Fill In Spaces' taxonomy.

USER DESCRIPTION: {description}
BUDGET: {f'${budget}' if budget else 'Not specified'}

Classify the space into ONE of these primary categories:
1. AWKWARD ARCHITECTURAL SPACES (Under-Stairs, Sloped Ceiling, Bay Window, Diagonal Wall)
2. DEAD/UNUTILIZED SPACES (Behind Door, Above Fixture, Hallway, High Ceiling)
3. UNDERUTILIZED ENCLOSED SPACES (Deep Closet, Basement/Crawl)
4. OUTDOOR/EXTERIOR (Side Yard, Under Deck)

Determine the USER SEGMENT based on language/budget:
- DIY_ENTHUSIAST: Keywords "quick", "cheap", "weekend", "I can", budget < $500
- HOMEOWNER: Keywords "value", "function", "long-term", "family", budget $500-$5000
- CONTRACTOR: Keywords "client", "flip", "margin", "subcontract", budget > $5000

Identify INTENT:
- Ideation ("what can i do")
- Estimation ("how much")
- Functional ("storage", "organize")
- Aesthetic ("ugly", "eyesore")

Return JSON:
{{
  "taxonomy_category": "Category Name",
  "subtype": "Specific Subtype (e.g., Under-Stair Crawl Space)",
  "user_segment": "DIY_ENTHUSIAST|HOMEOWNER|CONTRACTOR",
  "intent": "IDEATION|ESTIMATION|FUNCTIONAL|AESTHETIC",
  "dimensions_needed": ["list of critical measurements needed based on subtype"],
  "hazards": ["list of potential hazards e.g., HVAC, load-bearing, moisture"]
}}"""

def get_concept_generation_prompt(
    taxonomy: Dict[str, Any],
    description: str,
    budget: float = None
) -> str:
    """Generate prompt for concept generation matrix."""
    
    subtype = taxonomy.get('subtype', 'General')
    segment = taxonomy.get('user_segment', 'HOMEOWNER')
    category = taxonomy.get('taxonomy_category', '')
    
    # Select relevant matrix ideas
    matrix_ideas = []
    for key, matrix in CONCEPT_MATRIX.items():
        if key.replace('_', ' ') in subtype.lower() or key in category.lower():
            if segment == 'DIY_ENTHUSIAST':
                matrix_ideas.extend(matrix['DIY'])
            elif segment == 'HOMEOWNER':
                matrix_ideas.extend(matrix['DIY'] + matrix['ADVANCED'])
            else:
                matrix_ideas.extend(matrix['ADVANCED'] + matrix['PRO'])
    
    ideas_context = ", ".join(matrix_ideas[:5]) if matrix_ideas else "Standard space fillers"

    return f"""Generate 3 distinct 'Fill In' concepts for this {subtype} space.

USER SEGMENT: {segment} (Prioritize: {USER_SEGMENTS.get(segment, {}).get('priority', [])})
BUDGET: {f'${budget}' if budget else 'Flexible'}
RECOMMENDED IDEAS FROM MATRIX: {ideas_context}

For each concept, provide:
1. Name & Description (Catchy title, functional benefit)
2. Cost Estimate (Range in CAD)
3. Complexity Level (L1-L5)
4. ROI / Value Add (High/Med/Low)
5. Why it fits (Justification for segment)

Return JSON:
{{
  "concepts": [
    {{
      "concept_id": "A",
      "name": "Concept Name",
      "description": "2-sentence pitch",
      "estimated_cost": "$X-Y",
      "complexity": "L1-L5",
      "roi": "High/Med/Low",
      "achievability_score": 4.5,
      "best_for": "{segment} priority",
      "products_needed": ["list of generic product types"]
    }},
    ... (3 concepts)
  ],
  "recommendation": "Concept ID"
}}"""

