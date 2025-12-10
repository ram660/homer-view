#!/usr/bin/env python
"""
Execution Log Viewer - Analyze and display execution traces

Usage:
    python view_execution_log.py <session_id>
    python view_execution_log.py --latest
    python view_execution_log.py --list
"""
import json
import sys
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Any


def load_log(log_file: Path) -> List[Dict[str, Any]]:
    """Load JSONL log file."""
    events = []
    with open(log_file, "r", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                events.append(json.loads(line))
    return events


def format_timestamp(iso_str: str) -> str:
    """Format ISO timestamp for display."""
    dt = datetime.fromisoformat(iso_str)
    return dt.strftime("%H:%M:%S")


def print_event(event: Dict[str, Any], verbose: bool = False):
    """Print a single event."""
    event_type = event["event_type"]
    timestamp = format_timestamp(event["timestamp"])
    elapsed = event["elapsed_seconds"]
    data = event["data"]
    
    # Color codes
    BLUE = "\033[94m"
    GREEN = "\033[92m"
    YELLOW = "\033[93m"
    RED = "\033[91m"
    RESET = "\033[0m"
    BOLD = "\033[1m"
    
    if event_type == "llm_prompt":
        print(f"{BLUE}[{elapsed:>6.1f}s]{RESET} {BOLD}📤 LLM PROMPT{RESET}: {data['prompt_name']}")
        print(f"         Model: {data['model']}, Temp: {data.get('temperature', 'N/A')}")
        print(f"         Length: {data['prompt_length']} chars")
        if verbose:
            print(f"         Text: {data['prompt_text'][:200]}...")
    
    elif event_type == "llm_response":
        print(f"{GREEN}[{elapsed:>6.1f}s]{RESET} {BOLD}📥 LLM RESPONSE{RESET}: {data['prompt_name']}")
        print(f"         Model: {data['model']}")
        print(f"         Length: {data['response_length']} chars")
        if verbose and 'response_text' in data:
            print(f"         Text: {data['response_text'][:200]}...")
    
    elif event_type == "image_generation":
        print(f"{YELLOW}[{elapsed:>6.1f}s]{RESET} {BOLD}🎨 IMAGE GEN{RESET}: {data['image_type']}")
        print(f"         Model: {data['model']}")
        print(f"         Prompt: {data['prompt'][:100]}...")
        if data.get('result_size_bytes'):
            size_kb = data['result_size_bytes'] / 1024
            print(f"         Size: {size_kb:.1f} KB")
    
    elif event_type == "phase_start":
        print(f"\n{BOLD}{'='*80}{RESET}")
        print(f"{BLUE}[{elapsed:>6.1f}s]{RESET} {BOLD}📍 PHASE {data['phase_number']}: {data['phase_name']}{RESET}")
        print(f"{BOLD}{'='*80}{RESET}")
        print(f"         {data['description']}")
    
    elif event_type == "step":
        print(f"{BLUE}[{elapsed:>6.1f}s]{RESET} 🔹 {data['step_name']}")
        if verbose and data.get('details'):
            for key, value in data['details'].items():
                print(f"         {key}: {value}")
    
    elif event_type == "error":
        print(f"{RED}[{elapsed:>6.1f}s]{RESET} {BOLD}❌ ERROR{RESET}: {data['error_type']}")
        print(f"         {data['error_message']}")
        if verbose and data.get('traceback'):
            print(f"         Traceback:\n{data['traceback']}")
    
    elif event_type == "operation_start":
        print(f"{BLUE}[{elapsed:>6.1f}s]{RESET} ▶️  {data['operation_name']}")
    
    elif event_type == "operation_complete":
        status_icon = "✅" if data['status'] == 'success' else "❌"
        print(f"{GREEN}[{elapsed:>6.1f}s]{RESET} {status_icon} {data['operation_name']} ({data['duration_seconds']}s)")
    
    elif event_type == "api_call":
        print(f"{YELLOW}[{elapsed:>6.1f}s]{RESET} 🌐 API: {data['api_name']} - {data['endpoint']}")
        if data.get('status_code'):
            print(f"         Status: {data['status_code']}")
        if data.get('error'):
            print(f"         Error: {data['error']}")
    
    elif event_type == "session_start":
        print(f"{BOLD}{'='*80}{RESET}")
        print(f"{GREEN}🚀 SESSION START{RESET}: {data['session_id']}")
        print(f"   Time: {data['timestamp']}")
        print(f"{BOLD}{'='*80}{RESET}\n")
    
    elif event_type == "session_end":
        print(f"\n{BOLD}{'='*80}{RESET}")
        print(f"{GREEN}🏁 SESSION END{RESET}")
        print(f"   Total Events: {data['total_events']}")
        print(f"   Total Time: {data['total_time_seconds']}s")
        print(f"   Event Counts:")
        for event_type, count in data['event_counts'].items():
            print(f"      {event_type}: {count}")
        print(f"{BOLD}{'='*80}{RESET}")


def list_logs():
    """List all available execution logs."""
    log_dir = Path("execution_logs")
    if not log_dir.exists():
        print("No execution logs found.")
        return
    
    logs = sorted(log_dir.glob("*.jsonl"), key=lambda p: p.stat().st_mtime, reverse=True)
    
    if not logs:
        print("No execution logs found.")
        return
    
    print(f"\n{'='*80}")
    print("Available Execution Logs:")
    print(f"{'='*80}\n")
    
    for i, log_file in enumerate(logs, 1):
        # Parse filename: session_id_timestamp.jsonl
        parts = log_file.stem.split("_")
        session_id = "_".join(parts[:-2]) if len(parts) > 2 else parts[0]
        
        # Get file stats
        stat = log_file.stat()
        size_kb = stat.st_size / 1024
        mtime = datetime.fromtimestamp(stat.st_mtime)
        
        print(f"{i}. {log_file.name}")
        print(f"   Session: {session_id}")
        print(f"   Modified: {mtime.strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"   Size: {size_kb:.1f} KB")
        print()


def view_log(log_file: Path, verbose: bool = False):
    """View execution log."""
    print(f"\nViewing: {log_file.name}\n")
    
    events = load_log(log_file)
    
    for event in events:
        print_event(event, verbose=verbose)


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    
    arg = sys.argv[1]
    verbose = "--verbose" in sys.argv or "-v" in sys.argv
    
    log_dir = Path("execution_logs")
    
    if arg == "--list":
        list_logs()
    
    elif arg == "--latest":
        if not log_dir.exists():
            print("No execution logs found.")
            sys.exit(1)
        
        logs = sorted(log_dir.glob("*.jsonl"), key=lambda p: p.stat().st_mtime, reverse=True)
        if not logs:
            print("No execution logs found.")
            sys.exit(1)
        
        view_log(logs[0], verbose=verbose)
    
    else:
        # Treat as session_id
        session_id = arg
        matching_logs = list(log_dir.glob(f"{session_id}_*.jsonl"))
        
        if not matching_logs:
            print(f"No logs found for session: {session_id}")
            print("\nAvailable logs:")
            list_logs()
            sys.exit(1)
        
        # Use most recent if multiple
        log_file = sorted(matching_logs, key=lambda p: p.stat().st_mtime, reverse=True)[0]
        view_log(log_file, verbose=verbose)


if __name__ == "__main__":
    main()

