#!/usr/bin/env python3
"""
Execution Log Viewer
View JSONL execution logs in a user-friendly format
Usage: python view_logs.py [filename]
"""

import json
import sys
from pathlib import Path
from datetime import datetime
import argparse

def format_timestamp(ts_str):
    """Format ISO timestamp to readable format"""
    try:
        dt = datetime.fromisoformat(ts_str.replace('Z', '+00:00'))
        return dt.strftime('%Y-%m-%d %H:%M:%S')
    except:
        return ts_str

def format_duration(seconds):
    """Format seconds to human-readable duration"""
    if seconds < 60:
        return f"{seconds:.1f}s"
    elif seconds < 3600:
        mins = seconds / 60
        return f"{mins:.1f}m"
    else:
        hours = seconds / 3600
        return f"{hours:.1f}h"

def view_log(log_file, verbose=False):
    """Parse and display execution log"""
    print(f"\n{'='*80}")
    print(f"[LOG] Execution Log: {log_file.name}")
    print(f"{'='*80}\n")
    
    session_start = None
    event_count = 0
    
    with open(log_file, 'r', encoding='utf-8') as f:
        for line in f:
            try:
                event = json.loads(line.strip())
                event_type = event.get('event_type', 'unknown')
                timestamp = event.get('timestamp', '')
                elapsed = event.get('elapsed_seconds', 0)
                data = event.get('data', {})
                
                event_count += 1
                
                # Session start
                if event_type == 'session_start':
                    session_start = timestamp
                    print(f"[START] SESSION START")
                    print(f"        Time: {format_timestamp(timestamp)}")
                    print(f"        Session ID: {data.get('session_id', 'N/A')}\n")
                
                # Step events
                elif event_type == 'step':
                    step_name = data.get('step_name', 'Unknown')
                    details = data.get('details', {})
                    print(f"[STEP] {step_name}")
                    print(f"       Elapsed: {format_duration(elapsed)}")
                    if verbose and details:
                        for key, value in details.items():
                            print(f"       {key}: {value}")
                    print()
                
                # LLM Prompt
                elif event_type == 'llm_prompt':
                    print(f"[PROMPT] LLM PROMPT")
                    print(f"         Model: {data.get('model', 'N/A')}")
                    print(f"         Prompt Name: {data.get('prompt_name', 'N/A')}")
                    print(f"         Prompt Length: {data.get('prompt_length', 0):,} chars")
                    print(f"         Temperature: {data.get('temperature', 'N/A')}")
                    print(f"         Elapsed: {format_duration(elapsed)}")
                    
                    if verbose and data.get('prompt_text'):
                        prompt = data['prompt_text']
                        print(f"\n         Preview:")
                        print(f"         {prompt[:200]}...")
                    print()
                
                # LLM Response
                elif event_type == 'llm_response':
                    print(f"[RESPONSE] LLM RESPONSE")
                    print(f"           Model: {data.get('model', 'N/A')}")
                    print(f"           Response Length: {data.get('response_length', 0):,} chars")
                    tokens = data.get('tokens_used')
                    if tokens:
                        print(f"           Tokens Used: {tokens:,}")
                    print(f"           Elapsed: {format_duration(elapsed)}")
                    
                    if verbose and data.get('response_text'):
                        response = data['response_text']
                        print(f"\n           Preview:")
                        print(f"           {response[:200]}...")
                    print()
                
                # Other events
                else:
                    print(f"[INFO] {event_type.upper()}")
                    print(f"       Elapsed: {format_duration(elapsed)}")
                    if verbose and data:
                        print(f"       Data: {json.dumps(data, indent=2)[:200]}...")
                    print()
                    
            except json.JSONDecodeError as e:
                print(f"[ERROR] Error parsing line: {e}")
                continue
    
    print(f"{'='*80}")
    print(f"[SUMMARY] {event_count} events")
    if session_start:
        print(f"          Session Started: {format_timestamp(session_start)}")
    print(f"{'='*80}\n")

def list_logs(log_dir):
    """List all available log files"""
    logs = sorted(log_dir.glob('*.jsonl'), key=lambda p: p.stat.st_mtime, reverse=True)
    
    if not logs:
        print("No log files found.")
        return []
    
    print(f"\n[LOGS] Available logs in {log_dir}:\n")
    for i, log in enumerate(logs, 1):
        size = log.stat().st_size
        mtime = datetime.fromtimestamp(log.stat().st_mtime)
        print(f"  {i}. {log.name}")
        print(f"     Size: {size:,} bytes | Modified: {mtime.strftime('%Y-%m-%d %H:%M:%S')}")
    print()
    return logs

def main():
    parser = argparse.ArgumentParser(description='View DIY Guide execution logs')
    parser.add_argument('filename', nargs='?', help='Log file to view (or number from list)')
    parser.add_argument('-v', '--verbose', action='store_true', help='Show detailed output including prompt/response previews')
    parser.add_argument('-d', '--dir', default='execution_logs', help='Logs directory (default: execution_logs)')
    
    args = parser.parse_args()
    
    # Determine log directory
    log_dir = Path(__file__).parent / args.dir
    if not log_dir.exists():
        print(f"[ERROR] Log directory not found: {log_dir}")
        sys.exit(1)
    
    # List logs if no filename provided
    if not args.filename:
        logs = list_logs(log_dir)
        if logs:
            print(f"Usage: python {Path(__file__).name} <filename-or-number> [-v]")
        sys.exit(0)
    
    # Handle numeric selection
    if args.filename.isdigit():
        logs = sorted(log_dir.glob('*.jsonl'), key=lambda p: p.stat().st_mtime, reverse=True)
        idx = int(args.filename) - 1
        if 0 <= idx < len(logs):
            log_file = logs[idx]
        else:
            print(f"[ERROR] Invalid log number: {args.filename}")
            sys.exit(1)
    else:
        log_file = log_dir / args.filename
    
    # Verify file exists
    if not log_file.exists():
        print(f"[ERROR] Log file not found: {log_file}")
        sys.exit(1)
    
    # View the log
    view_log(log_file, verbose=args.verbose)

if __name__ == '__main__':
    main()
