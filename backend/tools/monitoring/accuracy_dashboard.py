"""
Accuracy Dashboard

Interactive dashboard for viewing validation metrics across all sessions.

Usage:
    python accuracy_dashboard.py
    python accuracy_dashboard.py --export-html
"""

import argparse
import json
from pathlib import Path
from typing import List, Dict, Any
from datetime import datetime
from collections import defaultdict

from services.result_validator import ResultValidator, AccuracyReport


def load_all_reports() -> List[AccuracyReport]:
    """Load validation reports from all execution logs"""
    from validate_results import load_execution_log, extract_session_data
    
    logs_dir = Path("execution_logs")
    reports = []
    
    if not logs_dir.exists():
        return reports
    
    for log_file in logs_dir.glob("*.jsonl"):
        try:
            events = load_execution_log(log_file)
            if events:
                session_data = extract_session_data(events)
                report = ResultValidator.validate_session(session_data, events)
                reports.append(report)
        except Exception as e:
            print(f"Warning: Failed to process {log_file.name}: {e}")
    
    return reports


def print_dashboard(reports: List[AccuracyReport]):
    """Print text-based accuracy dashboard"""
    
    if not reports:
        print("❌ No validation reports available")
        return
    
    print("\n" + "="*100)
    print("ACCURACY DASHBOARD".center(100))
    print("="*100)
    
    print(f"\n📊 Summary")
    print(f"   Total Sessions: {len(reports)}")
    print(f"   Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Overall statistics
    avg_overall = sum(r.overall_score for r in reports) / len(reports)
    
    print(f"\n⭐ Overall Accuracy: {avg_overall:.1%}")
    
    # Component breakdown
    print(f"\n📈 Component Scores:")
    
    components = {
        'Dimension Extraction': [r.dimension_accuracy.score for r in reports],
        'Prompt Quality': [r.prompt_quality.score for r in reports],
        'Pricing Accuracy': [r.pricing_accuracy.score for r in reports],
        'Product Relevance': [r.product_relevance.score for r in reports],
        'Flow Integrity': [r.flow_integrity.score for r in reports]
    }
    
    for name, scores in components.items():
        avg = sum(scores) / len(scores)
        min_score = min(scores)
        max_score = max(scores)
        
        # Create bar chart
        bar_length = int(avg * 40)
        bar = '█' * bar_length + '░' * (40 - bar_length)
        
        print(f"   {name:25s} {bar} {avg:.1%}  (min: {min_score:.1%}, max: {max_score:.1%})")
    
    # Distribution by score range
    print(f"\n📊 Score Distribution:")
    
    ranges = {
        'Excellent (90-100%)': 0,
        'Good (75-89%)': 0,
        'Fair (60-74%)': 0,
        'Poor (<60%)': 0
    }
    
    for report in reports:
        score = report.overall_score
        if score >= 0.9:
            ranges['Excellent (90-100%)'] += 1
        elif score >= 0.75:
            ranges['Good (75-89%)'] += 1
        elif score >= 0.6:
            ranges['Fair (60-74%)'] += 1
        else:
            ranges['Poor (<60%)'] += 1
    
    for range_name, count in ranges.items():
        pct = count / len(reports) * 100
        bar_length = int(pct / 2.5)  # Scale to 40 chars max
        bar = '█' * bar_length
        print(f"   {range_name:25s} {bar:40s} {count:3d} ({pct:5.1f}%)")
    
    # Top issues
    print(f"\n⚠️  Most Common Issues:")
    
    all_issues = defaultdict(int)
    for report in reports:
        for issue in report.critical_issues:
            all_issues[issue] += 1
    
    if all_issues:
        sorted_issues = sorted(all_issues.items(), key=lambda x: x[1], reverse=True)
        for idx, (issue, count) in enumerate(sorted_issues[:10], 1):
            pct = count / len(reports) * 100
            print(f"   {idx:2d}. {issue[:75]}")
            print(f"       ({count} sessions, {pct:.1f}%)")
    else:
        print("   ✅ No issues found!")
    
    # Best sessions
    print(f"\n🏆 Top 5 Sessions:")
    
    sorted_reports = sorted(reports, key=lambda r: r.overall_score, reverse=True)
    for idx, report in enumerate(sorted_reports[:5], 1):
        print(f"   {idx}. {report.session_id:30s} {report.overall_score:.1%}")
    
    # Worst sessions
    print(f"\n⚠️  Bottom 5 Sessions:")
    
    for idx, report in enumerate(sorted_reports[-5:][::-1], 1):
        print(f"   {idx}. {report.session_id:30s} {report.overall_score:.1%}")
        if report.critical_issues:
            for issue in report.critical_issues[:2]:
                print(f"      • {issue[:70]}")
    
    # Trends over time (if timestamps available)
    print(f"\n📉 Trend Analysis:")
    
    # Group by date
    by_date = defaultdict(list)
    for report in reports:
        try:
            date = report.timestamp[:10]  # Extract date from ISO timestamp
            by_date[date].append(report.overall_score)
        except:
            pass
    
    if by_date:
        sorted_dates = sorted(by_date.keys())
        print(f"   Date         Avg Score  Sessions")
        print(f"   " + "-"*40)
        for date in sorted_dates:
            scores = by_date[date]
            avg = sum(scores) / len(scores)
            print(f"   {date}   {avg:.1%}       {len(scores):3d}")
    
    print("\n" + "="*100 + "\n")


def export_html_dashboard(reports: List[AccuracyReport], output_path: Path):
    """Export interactive HTML dashboard"""
    
    if not reports:
        print("❌ No validation reports available")
        return
    
    # Calculate statistics
    avg_overall = sum(r.overall_score for r in reports) / len(reports)
    
    component_stats = {
        'dimension': sum(r.dimension_accuracy.score for r in reports) / len(reports),
        'prompt': sum(r.prompt_quality.score for r in reports) / len(reports),
        'pricing': sum(r.pricing_accuracy.score for r in reports) / len(reports),
        'product': sum(r.product_relevance.score for r in reports) / len(reports),
        'flow': sum(r.flow_integrity.score for r in reports) / len(reports)
    }
    
    # Count issues
    all_issues = defaultdict(int)
    for report in reports:
        for issue in report.critical_issues:
            all_issues[issue] += 1
    
    sorted_issues = sorted(all_issues.items(), key=lambda x: x[1], reverse=True)[:10]
    
    # Generate HTML
    html = f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>HomeView AI - Accuracy Dashboard</title>
    <style>
        body {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            max-width: 1400px;
            margin: 0 auto;
            padding: 20px;
            background: #f5f5f5;
        }}
        .header {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 30px;
            border-radius: 10px;
            margin-bottom: 30px;
        }}
        .stats-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 20px;
            margin-bottom: 30px;
        }}
        .stat-card {{
            background: white;
            padding: 25px;
            border-radius: 10px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }}
        .stat-value {{
            font-size: 2.5em;
            font-weight: bold;
            color: #667eea;
        }}
        .stat-label {{
            color: #666;
            margin-top: 5px;
        }}
        .progress-bar {{
            background: #e0e0e0;
            border-radius: 10px;
            height: 30px;
            margin: 10px 0;
            overflow: hidden;
        }}
        .progress-fill {{
            background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
            height: 100%;
            display: flex;
            align-items: center;
            justify-content: center;
            color: white;
            font-weight: bold;
            transition: width 0.5s ease;
        }}
        .section {{
            background: white;
            padding: 30px;
            border-radius: 10px;
            margin-bottom: 30px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }}
        .section h2 {{
            margin-top: 0;
            color: #333;
        }}
        table {{
            width: 100%;
            border-collapse: collapse;
        }}
        th, td {{
            padding: 12px;
            text-align: left;
            border-bottom: 1px solid #ddd;
        }}
        th {{
            background: #667eea;
            color: white;
        }}
        tr:hover {{
            background: #f5f5f5;
        }}
        .score-badge {{
            display: inline-block;
            padding: 5px 15px;
            border-radius: 20px;
            font-weight: bold;
        }}
        .score-excellent {{ background: #4caf50; color: white; }}
        .score-good {{ background: #8bc34a; color: white; }}
        .score-fair {{ background: #ffc107; color: black; }}
        .score-poor {{ background: #f44336; color: white; }}
    </style>
</head>
<body>
    <div class="header">
        <h1>HomeView AI - Accuracy Dashboard</h1>
        <p>Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
        <p>Total Sessions: {len(reports)}</p>
    </div>
    
    <div class="stats-grid">
        <div class="stat-card">
            <div class="stat-value">{avg_overall:.1%}</div>
            <div class="stat-label">Overall Accuracy</div>
        </div>
        <div class="stat-card">
            <div class="stat-value">{len(reports)}</div>
            <div class="stat-label">Sessions Analyzed</div>
        </div>
        <div class="stat-card">
            <div class="stat-value">{len([r for r in reports if r.overall_score >= 0.9])}</div>
            <div class="stat-label">Excellent Sessions (≥90%)</div>
        </div>
        <div class="stat-card">
            <div class="stat-value">{len(all_issues)}</div>
            <div class="stat-label">Unique Issues Found</div>
        </div>
    </div>
    
    <div class="section">
        <h2>Component Scores</h2>
"""
    
    for name, score in component_stats.items():
        pct = score * 100
        html += f"""
        <div style="margin: 20px 0;">
            <strong>{name.replace('_', ' ').title()}</strong>
            <div class="progress-bar">
                <div class="progress-fill" style="width: {pct}%">{score:.1%}</div>
            </div>
        </div>
"""
    
    html += """
    </div>
    
    <div class="section">
        <h2>Most Common Issues</h2>
        <table>
            <thead>
                <tr>
                    <th>Issue</th>
                    <th>Occurrences</th>
                    <th>Percentage</th>
                </tr>
            </thead>
            <tbody>
"""
    
    for issue, count in sorted_issues:
        pct = count / len(reports) * 100
        html += f"""
                <tr>
                    <td>{issue}</td>
                    <td>{count}</td>
                    <td>{pct:.1f}%</td>
                </tr>
"""
    
    html += """
            </tbody>
        </table>
    </div>
    
    <div class="section">
        <h2>Session Details</h2>
        <table>
            <thead>
                <tr>
                    <th>Session ID</th>
                    <th>Overall Score</th>
                    <th>Dimension</th>
                    <th>Prompt</th>
                    <th>Pricing</th>
                    <th>Flow</th>
                </tr>
            </thead>
            <tbody>
"""
    
    sorted_reports = sorted(reports, key=lambda r: r.overall_score, reverse=True)
    
    for report in sorted_reports:
        def score_badge(score):
            if score >= 0.9:
                return f'<span class="score-badge score-excellent">{score:.1%}</span>'
            elif score >= 0.75:
                return f'<span class="score-badge score-good">{score:.1%}</span>'
            elif score >= 0.6:
                return f'<span class="score-badge score-fair">{score:.1%}</span>'
            else:
                return f'<span class="score-badge score-poor">{score:.1%}</span>'
        
        html += f"""
                <tr>
                    <td>{report.session_id}</td>
                    <td>{score_badge(report.overall_score)}</td>
                    <td>{score_badge(report.dimension_accuracy.score)}</td>
                    <td>{score_badge(report.prompt_quality.score)}</td>
                    <td>{score_badge(report.pricing_accuracy.score)}</td>
                    <td>{score_badge(report.flow_integrity.score)}</td>
                </tr>
"""
    
    html += """
            </tbody>
        </table>
    </div>
</body>
</html>
"""
    
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(html)
    
    print(f"✅ HTML dashboard exported to: {output_path}")
    print(f"   Open in browser: file://{output_path.absolute()}")


def main():
    parser = argparse.ArgumentParser(description="Accuracy Dashboard")
    parser.add_argument('--export-html', type=Path, help='Export to HTML file')
    
    args = parser.parse_args()
    
    print("🔍 Loading validation reports...")
    reports = load_all_reports()
    
    if not reports:
        print("❌ No execution logs found. Run some transformations first!")
        return
    
    if args.export_html:
        export_html_dashboard(reports, args.export_html)
    else:
        print_dashboard(reports)


if __name__ == '__main__':
    main()
