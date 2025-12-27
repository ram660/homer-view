"""
Deep Research Product Comparison Prompts

Based on research: "PRODUCT COMPARISON & FEASIBILITY IN HOME IMAGES"
Implements:
1. Feasibility Scoring Algorithm (4 Pillars)
2. Battle Card Comparison Format
3. Decision Paralysis Reduction (Constraint-based constraints)
"""

FEASIBILITY_ANALYSIS_PROMPT = """Analyze product feasibility for this specific home space based on the provided image and 4-pillar framework.

PRODUCT: {product_name}
PRODUCT DETAILS: {product_details}
SPACE DESCRIPTION: {space_description}
USER CONSTRAINTS: {user_constraints}

FEASIBILITY SCORING ALGORITHM:

1. SPATIAL (Max 30pts):
- Fits in space? (30)
- Access clearance OK? (25)
- Weight supported? (20)
- Traffic flow maintained? (15)

2. TECHNICAL (Max 25pts):
- User skill match? (25)
- Tools available/common? (25)
- Substrate prep minimal? (20)
- No permit needed? (20)

3. FINANCIAL (Max 30pts):
- Within budget? (30)
- Hidden costs low? (25)
- No pro hire needed? (25)

4. TEMPORAL (Max 30pts):
- In stock? (30)
- Install time acceptable? (25)
- Drying time short? (25)

Calculate scores for each pillar and provide a detailed breakdown in JSON:
{{
  "feasibility_score": 0-100,
  "feasibility_breakdown": {{
    "spatial": 0-100,
    "technical": 0-100,
    "financial": 0-100,
    "temporal": 0-100
  }},
  "analysis": {{
    "spatial_notes": "Why it fits/doesn't fit",
    "technical_notes": "Skill/tools required",
    "financial_notes": "Hidden costs or budget fit",
    "temporal_notes": "Timeline risks"
  }},
  "pros": ["Pro 1", "Pro 2"],
  "cons": ["Con 1", "Con 2"],
  "exit_strategy": "Exit strategy if user regrets choice (e.g. 'return within 90 days', 'peel off')"
}}
"""

COMPARISON_BATTLE_CARD_PROMPT = """Create a "Battle Card" comparison for these products to reduce decision paralysis.

PRODUCTS:
{products_summary}

COMPARISON CONTEXT:
- Criteria: {comparison_criteria}
- Space: {space_description}

Generate a structured comparison in JSON:
{{
  "battle_card": {{
    "headers": ["Feature", "Product A", "Product B", "Product C (if applicable)"],
    "rows": [
      {{"feature": "Material", "values": ["Value A", "Value B", "Value C"]}},
      {{"feature": "Cost/sq ft", "values": ["$X.XX", "$Y.YY", "$Z.ZZ"]}},
      {{"feature": "Install Time", "values": ["X hrs", "Y hrs", "Z hrs"]}},
      {{"feature": "DIY Level", "values": ["L1", "L3", "L5"]}},
      {{"feature": "Durability", "values": ["10 yrs", "25 yrs", "Lifetime"]}},
      {{"feature": "Feasibility", "values": ["✅ High", "⚠️ Low", "❌ Pro Only"]}}
    ]
  }},
  "key_differentiators": [
    "A vs B: Save $500 but lose 10 years life",
    "B vs C: C is refinishable, B is not"
  ],
  "recommendation": {{
    "selected_product": "Product Name",
    "justification": "Why this is the best choice based on constraints",
    "tiebreaker_logic": "Why it won over runner-up",
    "upgrade_path": "When to choose the more expensive option"
  }},
  "decision_support": {{
    "next_steps": ["Order sample", "Measure area"],
    "regret_minimization": "Reassurance message about reversibility/resale"
  }}
}}
"""

def get_feasibility_prompt(product_name, product_details, space_description, user_constraints):
    return FEASIBILITY_ANALYSIS_PROMPT.format(
        product_name=product_name,
        product_details=product_details,
        space_description=space_description,
        user_constraints=user_constraints
    )

def get_battle_card_prompt(products_summary, comparison_criteria, space_description="General Home Improvement"):
    return COMPARISON_BATTLE_CARD_PROMPT.format(
        products_summary=products_summary,
        comparison_criteria=comparison_criteria,
        space_description=space_description
    )
