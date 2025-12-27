"""
Prompt Library - Standardized prompt templates for consistent quality

Provides reusable prompt templates with:
- Few-shot examples
- Chain-of-thought reasoning
- Consistent JSON schema formatting
- Grounding instructions
"""

from typing import Dict, Any, List, Optional


class PromptLibrary:
    """Centralized prompt templates for workflow services"""
    
    @staticmethod
    def cost_estimation(
        project_description: str,
        project_type: str,
        data_year: int = 2024
    ) -> str:
        """
        Standardized cost estimation prompt with grounding instructions.
        
        Returns prompt for researching material costs with verified sources.
        """
        return f"""You are a professional home improvement cost estimator with access to current market data.

PROJECT: {project_description}
PROJECT TYPE: {project_type}
DATA YEAR: {data_year}

TASK: Research ACTUAL material costs from verified sources.

REQUIRED SOURCES TO SEARCH:
1. Home Depot pricing pages and calculators
2. Lowe's project cost estimators  
3. Amazon home improvement prices
4. HomeAdvisor cost guides ({data_year})
5. Angi (formerly Angie's List) pricing data
6. Menards pricing (if available)

CRITICAL REQUIREMENTS:
- Find REAL current prices, not estimates
- Include specific product SKUs/model numbers
- Cite exact source URLs for each price
- Use {data_year} pricing data only
- Include price ranges (low/medium/high) based on quality tiers
- Do NOT use placeholder or generic values

EXAMPLE OUTPUT:
{{
  "primary_materials": [
    {{
      "item": "Sherwin-Williams ProMar 200 Interior Latex Paint",
      "quantity": "2 gallons",
      "unit": "gallon",
      "unit_cost_low": 24.99,
      "unit_cost_high": 34.99,
      "total_cost_low": 49.98,
      "total_cost_high": 69.98,
      "recommended_retailer": "Home Depot",
      "source_url": "https://www.homedepot.com/p/...",
      "sku_or_model": "PRO200-01",
      "notes": "Budget to mid-tier quality"
    }}
  ],
  "secondary_materials": [...],
  "total_material_cost": {{
    "low": 200.00,
    "high": 350.00,
    "currency": "USD"
  }},
  "data_sources": [
    {{
      "source_name": "Home Depot",
      "url": "https://...",
      "date_accessed": "{data_year}"
    }}
  ],
  "confidence_level": "high"
}}

Now research costs for the above project."""
    
    @staticmethod
    def comparison_criteria(
        options: List[Dict[str, Any]],
        comparison_type: str = "design",
        user_preferences: Optional[Dict[str, Any]] = None
    ) -> str:
        """
        Standardized comparison prompt with type-specific criteria.
        
        Used by: Design Ideas Service
        """
        preferences_text = ""
        if user_preferences:
            preferences_text = f"\n\nUSER PREFERENCES:\n"
            for key, value in user_preferences.items():
                preferences_text += f"- {key}: {value}\n"
        
        # Type-specific criteria
        criteria_map = {
            "design": ["aesthetics", "functionality", "cost", "maintenance", "longevity"],
            "material": ["durability", "cost", "maintenance", "appearance", "installation_ease"],
            "method": ["difficulty", "time", "cost", "quality_of_result", "tool_requirements"],
            "tool": ["effectiveness", "ease_of_use", "cost", "versatility", "durability"],
            "product": ["quality", "price", "reviews", "warranty", "availability"]
        }
        
        criteria = criteria_map.get(comparison_type, criteria_map["design"])
        criteria_text = ", ".join(criteria)
        
        options_text = "\n".join([
            f"{i+1}. {opt.get('name', f'Option {i+1}')}: {opt.get('description', 'No description')}"
            for i, opt in enumerate(options)
        ])
        
        return f"""You are an expert home improvement advisor comparing different {comparison_type} options.

COMPARISON TYPE: {comparison_type}
OPTIONS TO COMPARE:
{options_text}
{preferences_text}

Provide a comprehensive comparison scoring each option on these criteria:
{criteria_text}

For EACH option, provide:
1. Scores (1-10) for ALL criteria listed above
2. Brief reasoning for each score
3. Total weighted score
4. Pros and cons list

Then provide:
- Top pick recommendation with detailed reasoning
- Runner-up option
- Decision matrix showing all scores
- Key differentiators between options

IMPORTANT REQUIREMENTS:
- ALL options must have complete scores for ALL criteria
- Scores must be 1-10 (no 0s or placeholders)
- Include specific evidence for scores (measurements, specs, reviews)
- Cite sources where applicable (manufacturer specs, reviews, expert opinions)

FORMAT: Return as valid JSON:
{{
  "scored_options": [
    {{
      "name": "Option name",
      "scores": {{
        "{criteria[0]}": <1-10>,
        "{criteria[1]}": <1-10>,
        ...
      }},
      "total_score": <calculated weighted total>,
      "reasoning": "Brief explanation of scores",
      "pros": ["List of advantages"],
      "cons": ["List of disadvantages"]
    }}
  ],
  "recommendation": {{
    "top_pick": "Name of best option",
    "reasoning": "Detailed explanation why this is best",
    "runner_up": "Name of second best",
    "confidence": "high/medium/low"
  }},
  "decision_matrix": {{
    "criteria_weights": {{...}},
    "comparison_table": {{...}}
  }},
  "key_differentiators": ["Main differences between options"]
}}
"""

    @staticmethod
    def tool_rental_research(
        tool_name: str,
        tool_purpose: str
    ) -> str:
        """
        Research tool purchase and rental options with real pricing.
        """
        return f"""You are a professional home improvement tool expert.

TASK: Find REAL purchase and rental options for this tool:
TOOL: {tool_name}
PURPOSE: {tool_purpose}

REQUIRED SEARCHES:
1. Home Depot Tool Rental - EXACT daily/weekly rates
2. United Rentals - Commercial rental pricing
3. Sunbelt Rentals - Tool rental rates
4. Home Depot - Purchase pricing with SKUs
5. Lowe's - Purchase pricing with model numbers
6. Amazon - Purchase pricing and ratings

CRITICAL REQUIREMENTS:
- Find REAL current prices (2024)
- Include actual SKU/model numbers
- Get real daily and weekly rental rates
- Include deposit requirements for rentals
- Cite source URLs for verification
- Do NOT estimate or use placeholders

EXAMPLE OUTPUT:
{{
  "purchase_options": [
    {{
      "retailer": "Home Depot",
      "product_name": "DEWALT 20V MAX Cordless Drill/Driver Kit",
      "sku": "DCD771C2",
      "price": 129.00,
      "url": "https://www.homedepot.com/p/...",
      "in_stock": true,
      "rating": 4.7,
      "review_count": 12543
    }}
  ],
  "rental_options": [
    {{
      "retailer": "Home Depot Tool Rental",
      "daily_rate": 25.00,
      "weekly_rate": 75.00,
      "monthly_rate": 225.00,
      "deposit": 100.00,
      "url": "https://www.homedepot.com/c/tool_rental",
      "available": true,
      "insurance_required": false
    }}
  ],
  "recommendation": {{
    "buy_vs_rent": "rent",
    "reasoning": "Rental costs $25/day. Purchase costs $129. After 6 uses, buying is cheaper. For one-time use, rent.",
    "estimated_usage": "Rarely needed by typical homeowner",
    "break_even_point": "6 uses"
  }},
  "data_sources": [...]
}}

Now research this tool."""
    
    @staticmethod
    def difficulty_assessment(
        product_description: str,
        product_type: str,
        user_skill_level: Optional[str] = None
    ) -> str:
        """
        Assess installation difficulty with structured reasoning.
        """
        return f"""Assess the installation difficulty for this product using chain-of-thought reasoning:

PRODUCT: {product_description}
PRODUCT TYPE: {product_type}
USER SKILL LEVEL: {user_skill_level or 'Not specified'}

REASONING STEPS:
Step 1: Identify technical complexity (electrical, plumbing, structural work required?)
Step 2: Assess physical challenges (heavy lifting, working in tight spaces, height?)
Step 3: Evaluate tool requirements (basic tools vs specialized equipment?)
Step 4: Consider safety risks (code compliance, hazardous materials, permits?)
Step 5: Compare to user skill level (if provided)
Step 6: Determine overall difficulty rating

EXAMPLE:
Product: Wall-mounted toilet
Step 1: Requires plumbing work and wall structural modifications - HIGH complexity
Step 2: Heavy lifting (toilet weight), precise alignment needed - MODERATE physical
Step 3: Specialized tools (pipe wrench, level, stud finder) - MODERATE tools
Step 4: Building codes apply, water damage risk if improper - HIGH risk
Step 5: User is beginner - MISMATCH (professional recommended)
Step 6: Overall difficulty: HARD (Professional Recommended)

Now assess: {product_description}

Return JSON:
{{
  "overall_difficulty": "Easy/Moderate/Hard/Professional Required",
  "difficulty_score": 1-10,
  "skill_level_required": "Beginner/Intermediate/Advanced/Professional",
  "complexity_factors": ["factor1", "factor2"],
  "simplicity_factors": ["factor1", "factor2"],
  "professional_recommended": true/false,
  "professional_required": true/false,
  "reasoning": "Step-by-step reasoning from above",
  "suitable_for_diy": true/false,
  "diy_conditions": "Conditions under which DIY is suitable"
}}"""
    
    @staticmethod
    def json_schema_prompt(
        task_description: str,
        schema: Dict[str, Any],
        context: Optional[str] = None
    ) -> str:
        """
        Format a JSON schema request with clear instructions.
        
        Args:
            task_description: What to analyze/generate
            schema: JSON schema structure
            context: Optional context information
        """
        import json
        
        context_section = f"\n\nCONTEXT:\n{context}" if context else ""
        
        return f"""{task_description}{context_section}

Provide your response in JSON format following this exact schema:

{json.dumps(schema, indent=2)}

REQUIREMENTS:
- Return ONLY valid JSON
- Include ALL fields from the schema
- Use realistic, specific values
- Do NOT use placeholders like "X" or "TBD"
- Ensure all numbers are actual numbers, not strings"""
    
    @staticmethod
    def validation_check(
        condition_description: str,
        severity_context: Optional[str] = None
    ) -> str:
        """
        "Is This Normal?" validation prompt for Fix & Repair.
        """
        context = f"\nADDITIONAL CONTEXT: {severity_context}" if severity_context else ""
        
        return f"""You are a home inspection expert. Assess if this condition is normal or concerning.

CONDITION: {condition_description}{context}

Analyze using this framework:

Step 1: Normality Assessment
- Is this typical wear and tear?
- Is this within acceptable ranges for the home's age?
- Does this indicate a larger problem?

Step 2: Severity Evaluation
- Rate severity 1-10 (1=cosmetic, 10=structural/safety)
- Consider: safety, structural integrity, immediate vs long-term impact

Step 3: Timeline Determination
- If action needed, what's the urgency?
- Can this wait? For how long?

Step 4: Safety Check
- Any immediate safety hazards?
- Could this cause injury or property damage?

Return JSON:
{{
  "status": "normal" | "monitor" | "action_needed" | "urgent",
  "severity": 1-10,
  "is_safety_concern": true/false,
  "timeline": "immediate" | "this_week" | "this_month" | "this_year" | "cosmetic_only",
  "explanation": "Clear explanation of the assessment",
  "next_steps": ["Step 1", "Step 2", "Step 3"],
  "professional_recommended": true/false,
  "watch_for_signs": ["Sign to monitor 1", "Sign 2"]
}}"""
    
    @staticmethod
    def comparison_criteria(
        comparison_type: str,
        items: List[str]
    ) -> str:
        """
        Generate comparison criteria for different types.
        
        Args:
            comparison_type: "design", "material", "method", "tool", "product"
            items: List of items to compare
        """
        criteria_map = {
            "design": ["visual_impact", "cost_efficiency", "achievability", "roi_estimate", "maintenance"],
            "material": ["durability", "cost_per_unit", "water_resistance", "maintenance", "appearance"],
            "method": ["difficulty", "time_required", "quality_of_result", "tools_needed", "skill_level"],
            "tool": ["price", "versatility", "durability", "ease_of_use", "storage_requirements"],
            "product": ["features", "price", "reviews", "warranty", "availability"]
        }
        
        criteria = criteria_map.get(comparison_type, criteria_map["design"])
        
        return f"""Compare these {comparison_type}s objectively:

ITEMS TO COMPARE:
{chr(10).join(f"{i+1}. {item}" for i, item in enumerate(items))}

COMPARISON CRITERIA FOR {comparison_type.upper()}:
{chr(10).join(f"- {c}" for c in criteria)}

For each item, provide:
1. Score for each criterion (1-10)
2. Objective reasoning for scores
3. Pros and cons
4. Best use case
5. Overall recommendation

Return structured comparison with scores, reasoning, and final recommendation."""


# Export singleton
prompt_library = PromptLibrary()
