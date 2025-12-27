"""
Analyze 1000 curated home improvement conversations to extract insights
for improving HomerView.AI workflows.
"""

import csv
import json
from collections import Counter, defaultdict
import re

def analyze_conversations(csv_path):
    """Main analysis function."""
    
    # Data structures
    categories = Counter()
    patterns = Counter()
    subreddits = Counter()
    workflows_mapping = defaultdict(list)
    keyword_mentions = defaultdict(int)
    question_types = defaultdict(list)
    
    # Keywords to track
    decision_keywords = ['which should', 'should i', 'or should', 'better to', 'what option', 'which one', 'vs', 'versus', 'compare']
    urgency_keywords = ['urgent', 'emergency', 'asap', 'immediately', 'critical', 'dangerous', 'unsafe', 'worried']
    cost_keywords = ['cost', 'budget', 'expensive', 'cheap', 'price', 'afford', '$', 'quote']
    diy_keywords = ['diy', 'myself', 'do it myself', 'without professional', 'novice', 'beginner']
    validation_keywords = ['normal', 'okay', 'safe', 'fine', 'acceptable', 'is this', 'am i']
    
    conversations = []
    
    # Read CSV
    with open(csv_path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            conversations.append(row)
            
            # Track categories
            if row.get('category'):
                categories[row['category']] += 1
            
            # Track patterns
            if row.get('pattern'):
                patterns[row['pattern']] += 1
                
            # Track subreddits
            if row.get('subreddit'):
                subreddits[row['subreddit']] += 1
            
            # Combined text for analysis
            text = f"{row.get('title', '')} {row.get('body', '')}".lower()
            
            # Map to workflows
            workflow = map_to_workflow(row, text)
            workflows_mapping[workflow].append({
                'title': row.get('title', '')[:100],
                'category': row.get('category'),
                'pattern': row.get('pattern')
            })
            
            # Track keywords
            for keyword in decision_keywords:
                if keyword in text:
                    keyword_mentions['decision'] += 1
                    break
                    
            for keyword in urgency_keywords:
                if keyword in text:
                    keyword_mentions['urgency'] += 1
                    break
                    
            for keyword in cost_keywords:
                if keyword in text:
                    keyword_mentions['cost_concern'] += 1
                    break
                    
            for keyword in diy_keywords:
                if keyword in text:
                    keyword_mentions['diy_interest'] += 1
                    break
                    
            for keyword in validation_keywords:
                if keyword in text:
                    keyword_mentions['validation_seeking'] += 1
                    break
            
            # Classify question type
            q_type = classify_question_type(text, row.get('pattern'))
            question_types[q_type].append(row.get('title', '')[:80])
    
    # Generate report
    report = {
        'total_conversations': len(conversations),
        'category_breakdown': dict(categories.most_common()),
        'pattern_breakdown': dict(patterns.most_common()),
        'subreddit_breakdown': dict(subreddits.most_common(15)),
        'workflow_mapping': {k: len(v) for k, v in workflows_mapping.items()},
        'keyword_insights': dict(keyword_mentions),
        'question_type_distribution': {k: len(v) for k, v in question_types.items()},
        'top_examples_by_question_type': {k: v[:5] for k, v in question_types.items()}
    }
    
    return report, workflows_mapping, question_types


def map_to_workflow(row, text):
    """Map conversation to a HomerView.AI workflow."""
    category = row.get('category', '').lower()
    pattern = row.get('pattern', '').lower()
    title = row.get('title', '').lower()
    
    # Decision/comparison questions
    if any(word in text for word in ['vs', 'versus', 'which should', 'which one', 'option a', 'option b']):
        return 'NEW: Design Ideas - Compare Mode'
    
    # Fix & Repair
    if pattern == 'troubleshooting' or 'how to fix' in text or 'repair' in text or 'broken' in text:
        return 'Fix & Repair'
    
    # Material Calculator
    if 'material' in text or 'how much' in text or 'quantity' in text or 'square feet' in text:
        return 'Material Calculator'
    
    # Cost Estimator
    if 'cost' in text or 'budget' in text or 'quote' in text or 'expensive' in text:
        return 'Cost Estimator'
    
    # Product search/recommendations
    if 'recommend' in text or 'best product' in text or 'where to buy' in text:
        return 'Product Search / Fill Space'
    
    # Installation
    if 'install' in text or 'installation difficulty' in text:
        return 'Installation Assessment'
    
    # How-to guides
    if pattern == 'how_to' or 'how do i' in text or 'steps to' in text:
        return 'Fix & Repair (How-To)'
    
    # Design/aesthetic questions
    if 'design' in text or 'aesthetic' in text or 'style' in text or 'look' in text:
        return 'Design Ideas'
    
    # Validation/confidence questions
    if any(word in text for word in ['is this normal', 'is this okay', 'is this safe', 'am i']):
        return 'VALIDATION/ASSESSMENT (Gap?)'
    
    return 'Unclear / Other'


def classify_question_type(text, pattern):
    """Classify the type of question being asked."""
    
    if any(word in text for word in ['which should', 'vs', 'versus', 'better', 'option']):
        return 'Decision / Comparison'
    
    if any(word in text for word in ['urgent', 'emergency', 'how bad', 'severity', 'worry']):
        return 'Urgency / Severity'
    
    if any(word in text for word in ['is this normal', 'is this safe', 'is this okay', 'is it fine']):
        return 'Validation / Reassurance'
    
    if pattern == 'how_to' or 'how do i' in text or 'how to' in text:
        return 'How-To / Instructions'
    
    if any(word in text for word in ['cost', 'price', 'budget', 'afford', 'quote']):
        return 'Cost / Budget'
    
    if any(word in text for word in ['recommend', 'suggestion', 'what product', 'best']):
        return 'Product Recommendation'
    
    if 'diagnose' in text or 'identify' in text or 'what is' in text or 'why is' in text:
        return 'Diagnosis / Identification'
    
    return 'General Advice'


if __name__ == '__main__':
    csv_path = 'curated_1000_conversations.csv'
    
    print("Analyzing 1000 home improvement conversations...")
    print("=" * 60)
    
    report, workflows, questions = analyze_conversations(csv_path)
    
    print(f"\nTOTAL CONVERSATIONS: {report['total_conversations']}\n")
    
    print("CATEGORY BREAKDOWN:")
    for cat, count in sorted(report['category_breakdown'].items(), key=lambda x: x[1], reverse=True)[:10]:
        pct = (count / report['total_conversations']) * 100
        print(f"  {cat:20s}: {count:4d} ({pct:5.1f}%)")
    
    print("\nPATTERN BREAKDOWN:")
    for pat, count in sorted(report['pattern_breakdown'].items(), key=lambda x: x[1], reverse=True):
        pct = (count / report['total_conversations']) * 100
        print(f"  {pat:20s}: {count:4d} ({pct:5.1f}%)")
    
    print("\nTOP SUBREDDITS:")
    for sub, count in sorted(report['subreddit_breakdown'].items(), key=lambda x: x[1], reverse=True):
        pct = (count / report['total_conversations']) * 100
        print(f"  {sub:25s}: {count:4d} ({pct:5.1f}%)")
    
    print("\nWORKFLOW MAPPING:")
    for workflow, count in sorted(report['workflow_mapping'].items(), key=lambda x: x[1], reverse=True):
        pct = (count / report['total_conversations']) * 100
        print(f"  {workflow:45s}: {count:4d} ({pct:5.1f}%)")
    
    print("\nKEYWORD INSIGHTS:")
    total = report['total_conversations']
    for keyword, count in sorted(report['keyword_insights'].items(), key=lambda x: x[1], reverse=True):
        pct = (count / total) * 100
        print(f"  {keyword:20s}: {count:4d} ({pct:5.1f}%)")
    
    print("\nQUESTION TYPE DISTRIBUTION:")
    for q_type, count in sorted(report['question_type_distribution'].items(), key=lambda x: x[1], reverse=True):
        pct = (count / total) * 100
        print(f"  {q_type:30s}: {count:4d} ({pct:5.1f}%)")
    
    print("\n" + "=" * 60)
    print("Analysis complete!\n")
    
    # Save detailed report
    with open('conversation_analysis_report.json', 'w') as f:
        json.dump({
            'summary': report,
            'top_examples_by_question': report['top_examples_by_question_type']
        }, f, indent=2)
    
    print("Detailed report saved to: conversation_analysis_report.json")
