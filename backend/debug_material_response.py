"""
Debug script to examine the raw Gemini response from material calculator
"""
import json
import sys

# Load the test output
with open('test_material_calculator_output.json', 'r') as f:
    data = json.load(f)

print("=" * 80)
print("MATERIAL CALCULATOR RESPONSE ANALYSIS")
print("=" * 80)

# Check material_calculations structure
print("\n📊 MATERIAL_CALCULATIONS STRUCTURE:")
print("-" * 80)
mat_calc = data.get('material_calculations', {})
print(f"Type: {type(mat_calc)}")
print(f"Keys: {list(mat_calc.keys())}")
print()

# Is it a single material or a list?
if 'materials' in mat_calc:
    print("✓ Has 'materials' key (expected structure)")
    print(f"  Number of materials: {len(mat_calc['materials'])}")
elif 'material_name' in mat_calc:
    print("✗ Single material object (WRONG - should have 'materials' list)")
    print(f"  Material name: {mat_calc.get('material_name')}")
else:
    print("✗ Unknown structure")

print("\nFull material_calculations:")
print(json.dumps(mat_calc, indent=2))

# Check shopping_list structure  
print("\n\n🛒 SHOPPING_LIST STRUCTURE:")
print("-" * 80)
shopping = data.get('shopping_list', [])
print(f"Type: {type(shopping)}")
if isinstance(shopping, list):
    print(f"Length: {len(shopping)}")
    if shopping:
        print(f"First item keys: {list(shopping[0].keys()) if isinstance(shopping[0], dict) else 'Not a dict'}")
elif isinstance(shopping, dict):
    print(f"Keys: {list(shopping.keys())}")
    if 'items' in shopping:
        print(f"  Number of items: {len(shopping['items'])}")

print("\nFull shopping_list:")
print(json.dumps(shopping, indent=2))

# Check project_context
print("\n\n🔍 PROJECT_CONTEXT:")
print("-" * 80)
proj_ctx = data.get('project_context', {})
print(f"Project type: {proj_ctx.get('project_type')}")
print(f"Detected: {proj_ctx.get('detected_from_image', 'N/A')[:80]}")
print(f"User intent: {proj_ctx.get('user_intent')}")
print(f"Confidence: {proj_ctx.get('confidence_score', 0):.0%}")

# Check warnings
print("\n\n⚠️  WARNINGS:")
print("-" * 80)
warnings = data.get('warnings')
if warnings:
    for w in warnings:
        print(f"  • {w}")
else:
    print("  None")

print("\n" + "=" * 80)
