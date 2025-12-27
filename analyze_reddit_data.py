import pandas as pd
import json
from collections import Counter
import re

# Read all CSV files
files = [
    'test-data/home_improvement_data_DIY.csv',
    'test-data/home_improvement_data_HomeImprovement.csv',
    'test-data/home_improvement_data_HomeMaintenance.csv',
    'test-data/home_improvement_data_Plumbing.csv',
    'test-data/home_improvement_data_fixit.csv'
]

all_data = []
for file in files:
    try:
        df = pd.read_csv(file)
        df['source'] = file.split('_')[-1].replace('.csv', '')
        all_data.append(df)
        print(f"✓ Loaded {file}: {len(df)} rows")
    except Exception as e:
        print(f"✗ Error loading {file}: {e}")

# Combine all data
combined_df = pd.concat(all_data, ignore_index=True)
print(f"\n📊 Total conversations: {len(combined_df)}")
print(f"📋 Columns: {list(combined_df.columns)}")

# Show sample data
print("\n🔍 Sample conversations:")
print("="*80)
for i in range(min(5, len(combined_df))):
    row = combined_df.iloc[i]
    print(f"\n{i+1}. From: r/{row.get('source', 'unknown')}")
    if 'title' in combined_df.columns:
        print(f"   Title: {row['title'][:100]}...")
    if 'selftext' in combined_df.columns:
        print(f"   Text: {str(row['selftext'])[:200]}...")
    print("-"*80)

# Analyze topics and pain points
print("\n\n📈 ANALYSIS:")
print("="*80)

# Keywords related to HomerView workflows
workflow_keywords = {
    'Material Calculator': ['how much', 'how many', 'quantity', 'square feet', 'gallons', 'paint', 'tile', 'flooring', 'calculate', 'measure'],
    'Design Studio': ['design', 'style', 'color', 'look like', 'aesthetic', 'modern', 'rustic', 'renovation'],
    'Fix & Repair': ['fix', 'repair', 'broken', 'leak', 'crack', 'damage', 'problem', 'issue', 'help'],
    'Product Comparison': ['which', 'vs', 'better', 'recommend', 'best', 'brand', 'compare'],
    'Cost Estimator': ['cost', 'price', 'budget', 'expensive', 'cheap', 'afford', 'spend', 'worth'],
    'Installation Assessment': ['diy', 'install', 'how to', 'myself', 'professional', 'contractor', 'difficult'],
    'Buyer Report': ['buying', 'purchase', 'house', 'inspection', 'worth it', 'good deal'],
    'Space Filler': ['furniture', 'layout', 'empty', 'fill', 'organize', 'space']
}

# Count workflow matches
workflow_matches = {workflow: 0 for workflow in workflow_keywords}
text_column = 'selftext' if 'selftext' in combined_df.columns else 'body' if 'body' in combined_df.columns else None

if text_column and 'title' in combined_df.columns:
    for idx, row in combined_df.iterrows():
        text = str(row.get('title', '')) + ' ' + str(row.get(text_column, ''))
        text = text.lower()
        
        for workflow, keywords in workflow_keywords.items():
            if any(keyword in text for keyword in keywords):
                workflow_matches[workflow] += 1

    print("\n🎯 Workflow Relevance (number of conversations):")
    for workflow, count in sorted(workflow_matches.items(), key=lambda x: x[1], reverse=True):
        percentage = (count / len(combined_df)) * 100
        print(f"   {workflow:25} {count:5} conversations ({percentage:.1f}%)")

# Extract common pain points
print("\n\n💡 Common Pain Points:")
pain_point_keywords = [
    'confused', 'don\'t know', 'help', 'stuck', 'worried', 'scared', 
    'mistake', 'wrong', 'unsure', 'not sure', 'difficult', 'hard'
]

pain_point_examples = []
if text_column and 'title' in combined_df.columns:
    for idx, row in combined_df.head(100).iterrows():
        text = str(row.get('title', '')) + ' ' + str(row.get(text_column, ''))
        text_lower = text.lower()
        
        if any(keyword in text_lower for keyword in pain_point_keywords):
            pain_point_examples.append({
                'source': row.get('source', 'unknown'),
                'title': row.get('title', 'N/A')[:100],
                'snippet': text[:250]
            })

for i, example in enumerate(pain_point_examples[:10], 1):
    print(f"\n{i}. r/{example['source']}")
    print(f"   {example['title']}")
    print(f"   └─ {example['snippet'][:200]}...")

print("\n\n✅ Analysis complete!")
