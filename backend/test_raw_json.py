import json

# Test if the raw Gemini response is valid JSON
with open('raw_gemini_response.json', 'r') as f:
    data = json.load(f)

print("✅ JSON is VALID and parseable!")
print(f"\nKeys: {list(data.keys())}")
print(f"\nProject Type: {data['project_summary']['project_type']}")
print(f"Complexity: {data['project_summary']['complexity_level']}")
print(f"\nMaterials: {len(data['material_takeoff'])} items")
print(f"Budget Cost: {data['cost_estimates']['budget']['material_total']}")
