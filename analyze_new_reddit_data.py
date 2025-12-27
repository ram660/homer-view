import pandas as pd
import json
from collections import Counter, defaultdict
from datetime import datetime

"""
Quick Analysis: New Curated Reddit Data vs Baseline
Compare new 200-conversation dataset with existing 953-conversation baseline
"""

print("="*100)
print("ANALYZING NEW CURATED REDDIT DATA")
print("="*100)

# Load new curated data
new_df = pd.read_csv('curated_200_home_improvement_dataset.csv')
print(f"\n📊 New Dataset: {len(new_df)} conversations")
print(f"Columns: {list(new_df.columns)}")

# Load baseline data for comparison
baseline_files = [
    'test-data/home_improvement_data_DIY.csv',
    'test-data/home_improvement_data_HomeImprovement.csv',
    'test-data/home_improvement_data_HomeMaintenance.csv',
    'test-data/home_improvement_data_Plumbing.csv',
    'test-data/home_improvement_data_fixit.csv'
]

baseline_data = []
for file in baseline_files:
    try:
        df = pd.read_csv(file)
        baseline_data.append(df)
    except:
        pass

baseline_df = pd.concat(baseline_data, ignore_index=True) if baseline_data else pd.DataFrame()
print(f"📊 Baseline Dataset: {len(baseline_df)} conversations")

# Workflow keywords
workflow_keywords = {
    'Material Calculator': ['how much', 'how many', 'quantity', 'square feet', 'gallons', 'paint needed', 'tiles needed'],
    'Design Studio': ['design', 'style', 'color', 'look like', 'aesthetic', 'modern', 'rustic'],
    'Fix & Repair': ['fix', 'repair', 'broken', 'leak', 'crack', 'damage', 'problem', 'issue'],
    'Product Comparison': ['which', 'vs', 'better', 'recommend', 'best', 'brand'],
    'Cost Estimator': ['cost', 'price', 'budget', 'expensive', 'cheap', 'afford'],
    'Installation Assessment': ['diy', 'install', 'how to', 'myself', 'professional', 'contractor'],
    'Buyer Report': ['buying', 'purchase', 'house', 'inspection', 'worth it'],
    'Space Filler': ['furniture', 'layout', 'empty', 'fill', 'organize', 'space']
}

def analyze_workflows(df, label):
    """Analyze workflow relevance"""
    results = {}
    text_col = 'body' if 'body' in df.columns else 'text' if 'text' in df.columns else 'selftext'
    title_col = 'title'
    
    for workflow, keywords in workflow_keywords.items():
        count = 0
        for idx, row in df.iterrows():
            text = str(row.get(title_col, '')) + ' ' + str(row.get(text_col, ''))
            text = text.lower()
            if any(keyword in text for keyword in keywords):
                count += 1
        
        percentage = (count / len(df)) * 100 if len(df) > 0 else 0
        results[workflow] = {'count': count, 'percentage': percentage}
    
    print(f"\n{'='*100}")
    print(f"{label}")
    print(f"{'='*100}")
    
    sorted_results = sorted(results.items(), key=lambda x: x[1]['percentage'], reverse=True)
    for workflow, data in sorted_results:
        priority = '🔴 CRITICAL' if data['percentage'] >= 50 else '🟠 HIGH' if data['percentage'] >= 25 else '🟡 MEDIUM' if data['percentage'] >= 15 else '🟢 STANDARD'
        print(f"{priority} {workflow:30} {data['count']:4} conv ({data['percentage']:5.1f}%)")
    
    return results

# Analyze both datasets
new_results = analyze_workflows(new_df, "NEW CURATED DATA (200 conversations)")
baseline_results = analyze_workflows(baseline_df, "BASELINE DATA (953 conversations)") if len(baseline_df) > 0 else {}

# Comparison
if baseline_results:
    print(f"\n{'='*100}")
    print("COMPARISON: Change from Baseline")
    print(f"{'='*100}")
    
    for workflow in workflow_keywords.keys():
        new_pct = new_results[workflow]['percentage']
        baseline_pct = baseline_results[workflow]['percentage']
        change = new_pct - baseline_pct
        
        change_emoji = '📈' if change > 5 else '📉' if change < -5 else '➡️'
        print(f"{change_emoji} {workflow:30} Baseline: {baseline_pct:5.1f}% → New: {new_pct:5.1f}% (Δ {change:+5.1f}%)")

print(f"\n{'='*100}")
print("RECOMMENDATION")
print(f"{'='*100}")

if baseline_results:
    # Check if top 3 changed
    baseline_top3 = sorted(baseline_results.items(), key=lambda x: x[1]['percentage'], reverse=True)[:3]
    new_top3 = sorted(new_results.items(), key=lambda x: x[1]['percentage'], reverse=True)[:3]
    
    baseline_names = [w[0] for w in baseline_top3]
    new_names = [w[0] for w in new_top3]
    
    if baseline_names == new_names:
        print("\n✅ Top 3 workflows UNCHANGED:")
        for i, (name, data) in enumerate(new_top3, 1):
            print(f"   {i}. {name} ({data['percentage']:.1f}%)")
        print("\n   → No documentation updates needed!")
    else:
        print("\n⚠️ Top 3 workflows CHANGED:")
        print("\nBaseline Top 3:")
        for i, (name, data) in enumerate(baseline_top3, 1):
            print(f"   {i}. {name} ({data['percentage']:.1f}%)")
        print("\nNew Top 3:")
        for i, (name, data) in enumerate(new_top3, 1):
            print(f"   {i}. {name} ({data['percentage']:.1f}%)")
        print("\n   → DOCUMENTATION UPDATES REQUIRED!")

# Sample questions from new dataset
print(f"\n{'='*100}")
print("SAMPLE QUESTIONS FROM NEW CURATED DATA")
print(f"{'='*100}")

for i in range(min(10, len(new_df))):
    title = new_df.iloc[i].get('title', 'N/A')
    print(f"\n{i+1}. {title}")

print("\n✅ Analysis complete!")
