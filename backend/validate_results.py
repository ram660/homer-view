"""
Result Validation Script

Validates accuracy and quality of AI-generated results from execution logs.

Usage:
    python validate_results.py --session <session_id>
    python validate_results.py --latest
    python validate_results.py --all
    python validate_results.py --batch <directory>
"""

import argparse
import json
import sys
from pathlib import Path
from typing import Dict, List, Any, Optional
from datetime import datetime

from services.result_validator import ResultValidator, AccuracyReport


def load_execution_log(log_file: Path) -> List[Dict[str, Any]]:
    """Load execution log from JSONL file"""
    events = []
    
    with open(log_file, 'r', encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if line:
                try:
                    events.append(json.loads(line))
                except json.JSONDecodeError as e:
                    print(f"Warning: Skipping invalid JSON line: {e}")
    
    return events


def extract_session_data(events: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Extract session data from execution events"""
    session_data = {
        'session_id': None,
        'style': None,
        'dimensions': {},
        'cost_estimate': {},
        'product_links': {},
        'tutorial_links': []
    }
    
    for event in events:
        event_type = event.get('type')
        data = event.get('data', {})
        
        # Get session ID
        if 'session_id' in event and not session_data['session_id']:
            session_data['session_id'] = event['session_id']
        
        # Get style
        if event_type == 'session_start' and 'style' in data:
            session_data['style'] = data['style']
        
        # Get dimensions from LLM response
        if event_type == 'llm_response':
            response_data = data.get('response', {})
            if isinstance(response_data, str):
                try:
                    response_data = json.loads(response_data)
                except:
                    pass
            
            if isinstance(response_data, dict) and 'dimensions' in response_data:
                session_data['dimensions'] = response_data['dimensions']
        
        # Get cost estimate
        if event_type == 'step' and 'cost_estimate' in data:
            session_data['cost_estimate'] = data['cost_estimate']
        
        # Get product links
        if event_type == 'step' and 'product_links' in data:
            session_data['product_links'] = data['product_links']
        
        # Get tutorial links
        if event_type == 'step' and 'tutorial_links' in data:
            session_data['tutorial_links'] = data['tutorial_links']
    
    return session_data


def validate_session_from_log(log_file: Path, ground_truth: Optional[Dict] = None) -> AccuracyReport:
    """Validate a session from its execution log file"""
    
    print(f"\n📄 Loading: {log_file.name}")
    
    # Load events
    events = load_execution_log(log_file)
    
    if not events:
        print("   ⚠️  No events found in log file")
        return None
    
    # Extract session data
    session_data = extract_session_data(events)
    
    # Validate
    report = ResultValidator.validate_session(
        session_data=session_data,
        execution_log=events,
        ground_truth=ground_truth
    )
    
    return report


def validate_latest():
    """Validate the most recent execution log"""
    logs_dir = Path("execution_logs")
    
    if not logs_dir.exists():
        print("❌ execution_logs directory not found")
        return
    
    log_files = sorted(logs_dir.glob("*.jsonl"), key=lambda p: p.stat().st_mtime, reverse=True)
    
    if not log_files:
        print("❌ No execution log files found")
        return
    
    latest = log_files[0]
    report = validate_session_from_log(latest)
    
    if report:
        ResultValidator.print_report(report)


def validate_session(session_id: str):
    """Validate a specific session by ID"""
    logs_dir = Path("execution_logs")
    
    if not logs_dir.exists():
        print("❌ execution_logs directory not found")
        return
    
    # Find log file matching session ID
    matching = list(logs_dir.glob(f"*{session_id}*.jsonl"))
    
    if not matching:
        print(f"❌ No log file found for session: {session_id}")
        return
    
    if len(matching) > 1:
        print(f"⚠️  Multiple log files match session ID:")
        for f in matching:
            print(f"   • {f.name}")
        print(f"\nUsing: {matching[0].name}")
    
    report = validate_session_from_log(matching[0])
    
    if report:
        ResultValidator.print_report(report)


def validate_all():
    """Validate all execution logs and generate summary"""
    logs_dir = Path("execution_logs")
    
    if not logs_dir.exists():
        print("❌ execution_logs directory not found")
        return
    
    log_files = list(logs_dir.glob("*.jsonl"))
    
    if not log_files:
        print("❌ No execution log files found")
        return
    
    print(f"\n🔍 Validating {len(log_files)} execution logs...")
    
    reports = []
    failed = []
    
    for log_file in log_files:
        try:
            report = validate_session_from_log(log_file)
            if report:
                reports.append(report)
        except Exception as e:
            print(f"   ❌ Failed: {e}")
            failed.append((log_file.name, str(e)))
    
    # Generate summary report
    print("\n" + "="*80)
    print("BATCH VALIDATION SUMMARY")
    print("="*80)
    
    print(f"\n✅ Successfully validated: {len(reports)}/{len(log_files)} sessions")
    if failed:
        print(f"❌ Failed: {len(failed)}")
        for filename, error in failed:
            print(f"   • {filename}: {error}")
    
    if reports:
        # Calculate aggregate statistics
        avg_overall = sum(r.overall_score for r in reports) / len(reports)
        avg_dimension = sum(r.dimension_accuracy.score for r in reports) / len(reports)
        avg_prompt = sum(r.prompt_quality.score for r in reports) / len(reports)
        avg_pricing = sum(r.pricing_accuracy.score for r in reports) / len(reports)
        avg_product = sum(r.product_relevance.score for r in reports) / len(reports)
        avg_flow = sum(r.flow_integrity.score for r in reports) / len(reports)
        
        print(f"\n📊 Average Scores:")
        print(f"   Overall:             {avg_overall:.1%}")
        print(f"   Dimension Accuracy:  {avg_dimension:.1%}")
        print(f"   Prompt Quality:      {avg_prompt:.1%}")
        print(f"   Pricing Accuracy:    {avg_pricing:.1%}")
        print(f"   Product Relevance:   {avg_product:.1%}")
        print(f"   Flow Integrity:      {avg_flow:.1%}")
        
        # Find best and worst sessions
        best = max(reports, key=lambda r: r.overall_score)
        worst = min(reports, key=lambda r: r.overall_score)
        
        print(f"\n🏆 Best Session: {best.session_id} ({best.overall_score:.1%})")
        print(f"⚠️  Worst Session: {worst.session_id} ({worst.overall_score:.1%})")
        
        # Collect all issues
        all_issues = {}
        for report in reports:
            for issue in report.critical_issues:
                all_issues[issue] = all_issues.get(issue, 0) + 1
        
        if all_issues:
            print(f"\n⚠️  Most Common Issues:")
            sorted_issues = sorted(all_issues.items(), key=lambda x: x[1], reverse=True)
            for issue, count in sorted_issues[:5]:
                pct = count / len(reports) * 100
                print(f"   • {issue[:70]}")
                print(f"     ({count} sessions, {pct:.1f}%)")
        
        # Export detailed report
        export_path = Path("validation_report.json")
        export_data = {
            'generated_at': datetime.now().isoformat(),
            'total_sessions': len(reports),
            'average_scores': {
                'overall': avg_overall,
                'dimension_accuracy': avg_dimension,
                'prompt_quality': avg_prompt,
                'pricing_accuracy': avg_pricing,
                'product_relevance': avg_product,
                'flow_integrity': avg_flow
            },
            'best_session': {
                'session_id': best.session_id,
                'score': best.overall_score
            },
            'worst_session': {
                'session_id': worst.session_id,
                'score': worst.overall_score
            },
            'common_issues': [
                {'issue': issue, 'count': count, 'percentage': count/len(reports)*100}
                for issue, count in sorted_issues[:10]
            ]
        }
        
        with open(export_path, 'w', encoding='utf-8') as f:
            json.dump(export_data, f, indent=2)
        
        print(f"\n💾 Detailed report saved to: {export_path}")
    
    print("\n" + "="*80 + "\n")


def validate_with_ground_truth(log_file: Path, ground_truth_file: Path):
    """Validate with known correct values"""
    
    with open(ground_truth_file, 'r', encoding='utf-8') as f:
        ground_truth = json.load(f)
    
    report = validate_session_from_log(log_file, ground_truth=ground_truth)
    
    if report:
        ResultValidator.print_report(report)
        
        # Show ground truth comparison
        if 'dimensions' in ground_truth:
            print("📏 Ground Truth Comparison:")
            gt_dims = ground_truth['dimensions']
            act_dims = report.dimension_accuracy.metadata
            
            for field in ['width_m', 'length_m', 'ceiling_height_m', 'floor_area_m2']:
                if f'{field}_error_pct' in act_dims:
                    error = act_dims[f'{field}_error_pct']
                    accuracy = act_dims[f'{field}_accuracy']
                    print(f"   {field:20s} Error: {error:5.1f}%  Accuracy: {accuracy:5.1f}%")


def main():
    parser = argparse.ArgumentParser(
        description="Validate AI-generated renovation results",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python validate_results.py --latest
  python validate_results.py --session transform_abc123
  python validate_results.py --all
  python validate_results.py --file execution_logs/session_xyz.jsonl
  python validate_results.py --file logs/session.jsonl --ground-truth tests/ground_truth.json
        """
    )
    
    parser.add_argument('--latest', action='store_true', help='Validate most recent log')
    parser.add_argument('--session', type=str, help='Validate specific session ID')
    parser.add_argument('--all', action='store_true', help='Validate all logs and generate summary')
    parser.add_argument('--file', type=Path, help='Validate specific log file')
    parser.add_argument('--ground-truth', type=Path, help='Ground truth JSON file for comparison')
    
    args = parser.parse_args()
    
    if args.latest:
        validate_latest()
    elif args.session:
        validate_session(args.session)
    elif args.all:
        validate_all()
    elif args.file:
        if args.ground_truth:
            validate_with_ground_truth(args.file, args.ground_truth)
        else:
            report = validate_session_from_log(args.file)
            if report:
                ResultValidator.print_report(report)
    else:
        parser.print_help()


if __name__ == '__main__':
    main()
