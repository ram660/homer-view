import pandas as pd
import json

# Load new curated data
print("Loading new curated Reddit data...")
df = pd.read_csv('curated_200_home_improvement_dataset.csv')

print(f"\nDataset: {len(df)} conversations")
print(f"Columns: {df.columns.tolist()}\n")

# Find text columns
text_cols = [col for col in df.columns if 'text' in col.lower() or 'body' in col.lower() or 'content' in col.lower()]
title_col = 'title' if 'title' in df.columns else None

print(f"Text columns found: {text_cols}")
print(f"Title column: {title_col}\n")

# Sample data
print("="*80)
print("SAMPLE CONVERSATIONS (First 5)")
print("="*80)
for i in range(min(5, len(df))):
    if title_col:
        print(f"\n{i+1}. Title: {df.iloc[i][title_col]}")
    for col in text_cols[:1]:  # Show first text column
        text = str(df.iloc[i][col])[:200]
        print(f"   Text: {text}...")

# Workflow analysis
workflows = {
    'Fix & Repair': ['fix', 'repair', 'broken', 'leak', 'crack', 'damage'],
    'Installation Assessment': ['diy', 'install', 'myself', 'professional', 'contractor'],
    'Product Comparison': ['which', 'vs', 'better', 'recommend', 'best', 'brand'],
    'Material Calculator': ['how much', 'how many', 'quantity', 'gallons', 'paint'],
    'Cost Estimator': ['cost', 'price', 'budget', 'expensive'],
    'Design Studio': ['design', 'style', 'color', 'look like'],
    'Buyer Report': ['buying', 'purchase', 'house', 'inspection'],
    'Space Filler': ['furniture', 'layout', 'empty', 'fill']
}

print("\n" + "="*80)
print("WORKFLOW ANALYSIS")
print("="*80)

results = {}
for workflow, keywords in workflows.items():
    count = 0
    for idx, row in df.iterrows():
        text = ""
        if title_col:
            text += str(row[title_col]).lower() + " "
        for col in text_cols:
            text += str(row[col]).lower() + " "
        
        if any(kw in text for kw in keywords):
            count += 1
    
    pct = (count / len(df)) * 100
    results[workflow] = {'count': count, 'pct': pct}

# Sort and display
sorted_results = sorted(results.items(), key=lambda x: x[1]['pct'], reverse=True)

print(f"\n{'Rank':<6} {'Workflow':<30} {'Count':<8} {'%':<8} {'Priority'}")
print("-"*80)
for i, (workflow, data) in enumerate(sorted_results, 1):
    priority = '🔴 CRITICAL' if data['pct'] >= 50 else '🟠 HIGH' if data['pct'] >= 25 else '🟡 MEDIUM' if data['pct'] >= 15 else '🟢 STANDARD'
    print(f"{i:<6} {workflow:<30} {data['count']:<8} {data['pct']:<7.1f} {priority}")

# Save results
output = {
    'dataset_size': len(df),
    'analysis_date': '2025-12-25',
    'workflow_results': results,
    'top_3': [name for name, _ in sorted_results[:3]]
}

with open('curated_data_analysis.json', 'w') as f:
    json.dump(output, f, indent=2)

print("\n✅ Results saved to: curated_data_analysis.json")
print(f"\nTop 3 Workflows:")
for i, (name, data) in enumerate(sorted_results[:3], 1):
    print(f"{i}. {name} ({data['pct']:.1f}%)")
