"""
Prompt Selector Demo / Test Script

Demonstrates the context-aware prompt selection system with real examples
from the curated dataset.
"""

from services.prompt_engine.prompt_selector import select_prompter


def demo_prompt_selection():
    """Demo the prompt selector with real dataset examples."""
    
    print("="*80)
    print("PROMPT SELECTOR DEMONSTRATION")
    print("="*80)
    
    # Test cases from curated dataset
    test_cases = [
        # Plumbing (39% of dataset)
        {
            "question": "How can I fix my leaking faucet without spending too much? I'm a beginner.",
            "expected_category": "plumbing",
            "expected_skill": "beginner",
            "expected_budget": "budget"
        },
        # HVAC (12% of dataset)
        {
            "question": "Help with thermostat wiring - the heat isn't coming on",
            "expected_category": "hvac",
            "expected_skill": "intermediate"
        },
        # Validation mode (163 conversations)
        {
            "question": "Is this water stain on my ceiling normal? Should I worry?",
            "expected_category": "validation",
            "expected_mode": "validation"
        },
        # Urgency detection
        {
            "question": "EMERGENCY: toilet is flooding, need to fix asap!",
            "expected_urgency": "immediate"
        },
        # Budget concern
        {
            "question": "Looking for the cheapest way to replace my kitchen backsplash",
            "expected_budget": "budget",
            "expected_cost_concern": "high"
        },
        # Advanced user
        {
            "question": "Experienced electrician here - need code compliant wiring diagram for kitchen remodel",
            "expected_category": "electrical",
            "expected_skill": "advanced"
        },
        # Landscaping
        {
            "question": "Planning a pollinator garden for next spring - zone 7a",
            "expected_category": "landscaping",
            "expected_urgency": "planning"
        }
    ]
    
    for i, test in enumerate(test_cases, 1):
        print(f"\n{'='*80}")
        print(f"TEST CASE {i}")
        print(f"{'='*80}")
        print(f"Question: {test['question']}")
        print(f"-"*80)
        
        # Select prompter
        prompter, params = select_prompter(test['question'])
        
        print(f"✅ Selected Prompter: {prompter.__class__.__name__}")
        print(f"📊 Parameters:")
        print(f"   - Category: {params.detected_category}")
        print(f"   - Skill Level: {params.skill_level}")
        print(f"   - Budget Tier: {params.budget_tier}")
        print(f"   - Urgency: {params.urgency_level}")
        print(f"   - Cost Concern: {params.cost_concern_level}")
        print(f"   - Validation Mode: {params.validation_mode}")
        print(f"   - Emphasize Safety: {params.emphasize_safety}")
        
        # Validate expectations
        if "expected_category" in test:
            status = "✓" if params.detected_category == test["expected_category"] else "✗"
            print(f"{status} Category Check: Expected '{test['expected_category']}', Got '{params.detected_category}'")
        
        if "expected_skill" in test:
            status = "✓" if params.skill_level == test["expected_skill"] else "✗"
            print(f"{status} Skill Check: Expected '{test['expected_skill']}', Got '{params.skill_level}'")
        
        if "expected_budget" in test:
            status = "✓" if params.budget_tier == test["expected_budget"] else "✗"
            print(f"{status} Budget Check: Expected '{test['expected_budget']}', Got '{params.budget_tier}'")
        
        if "expected_mode" in test and test["expected_mode"] == "validation":
            status = "✓" if params.validation_mode else "✗"
            print(f"{status} Validation Mode Check: Expected True, Got {params.validation_mode}")
        
        # Generate a sample prompt
        print(f"\n📄 Sample Prompt Generation:")
        try:
            template = prompter.build_prompt(
                description=test['question'],
                parameters=params
            )
            print(f"   Subject: {template.subject_definition[:150]}...")
            print(f"   Style: {template.style_modifier[:100]}...")
        except Exception as e:
            print(f"   ⚠️ Error generating prompt: {e}")
    
    print(f"\n{'='*80}")
    print("DEMONSTRATION COMPLETE")
    print(f"{'='*80}\n")


def demo_plumbing_prompter():
    """Demonstrate Plumbing Prompter features."""
    from services.prompt_engine.plumbing_prompter import plumbing_prompter
    from models.prompt_parameters import PromptParameters, SkillLevel, BudgetTier
    
    print("\n" + "="*80)
    print("PLUMBING PROMPTER FEATURES")
    print("="*80)
    
    # 1. Standard installation
    params = PromptParameters(
        skill_level=SkillLevel.BEGINNER,
        budget_tier=BudgetTier.BUDGET
    )
    
    template = plumbing_prompter.build_prompt(
        description="Install kitchen faucet with compression fittings",
        parameters=params,
        connection_type="compression"
    )
    
    print("\n1. STANDARD INSTALLATION (Beginner, Budget)")
    print(f"Subject: {template.subject_definition}")
    print(f"Constraints: {template.geometric_constraint}")
    
    # 2. Leak diagnostic
    template = plumbing_prompter.build_leak_diagnostic_prompt(
        leak_location="under kitchen sink",
        symptoms=["dripping water", "green corrosion on pipes", "water stains on cabinet"]
    )
    
    print("\n2. LEAK DIAGNOSTIC ('Is This Normal?')")
    print(f"Subject: {template.subject_definition[:200]}...")
    
    # 3. Pipe routing
    template = plumbing_prompter.build_pipe_routing_diagram(
        start_point="water heater",
        end_point="master bathroom",
        pipe_run_description="Route through basement joists, up through wall cavity"
    )
    
    print("\n3. PIPE ROUTING DIAGRAM")
    print(f"Subject: {template.subject_definition[:200]}...")


if __name__ == "__main__":
    # Run demonstrations
    demo_prompt_selection()
    demo_plumbing_prompter()
    
    print("\n✨ All demos completed successfully!")
