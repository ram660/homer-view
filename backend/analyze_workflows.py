"""
Workflow Analytics - Analyze customer behavior from execution logs

Provides insights into:
- Popular transformation styles
- Conversion rates (start → completion)
- Average processing times
- Error patterns
- User journey analysis
"""

import json
import sys
from pathlib import Path
from datetime import datetime
from collections import Counter, defaultdict
from typing import Dict, List, Any
import statistics


class WorkflowAnalyzer:
    """Analyze execution logs to understand customer behavior."""
    
    def __init__(self, log_dir: str = "execution_logs"):
        self.log_dir = Path(log_dir)
        self.sessions = {}
        self.load_logs()
    
    def load_logs(self):
        """Load all execution log files."""
        print(f"📂 Loading logs from {self.log_dir}...")
        
        for log_file in self.log_dir.glob("*.jsonl"):
            session_id = log_file.stem.split("_")[0]
            
            events = []
            with open(log_file, 'r', encoding='utf-8') as f:
                for line in f:
                    try:
                        events.append(json.loads(line.strip()))
                    except json.JSONDecodeError:
                        continue
            
            if events:
                self.sessions[session_id] = {
                    "file": log_file.name,
                    "events": events,
                    "start_time": events[0].get("timestamp"),
                    "end_time": events[-1].get("timestamp")
                }
        
        print(f"✅ Loaded {len(self.sessions)} sessions\n")
    
    def analyze_transformation_workflows(self) -> Dict[str, Any]:
        """Analyze Design Studio transformation workflows."""
        print("🎨 Analyzing Design Studio Transformations\n")
        print("=" * 60)
        
        stats = {
            "total_transformations": 0,
            "completed_transformations": 0,
            "failed_transformations": 0,
            "style_counts": Counter(),
            "processing_times": [],
            "image_sizes": [],
            "error_types": Counter()
        }
        
        for session_id, session_data in self.sessions.items():
            events = session_data["events"]
            
            # Check if this is a transformation workflow
            is_transformation = any(
                e.get("event_type") == "step" and 
                "design_studio_transformation_start" in e.get("data", {}).get("step_name", "")
                for e in events
            )
            
            if not is_transformation:
                continue
            
            stats["total_transformations"] += 1
            
            # Extract style
            for e in events:
                if e.get("event_type") == "step":
                    step_data = e.get("data", {}).get("details", {})
                    if "style" in step_data:
                        stats["style_counts"][step_data["style"]] += 1
                        break
            
            # Check completion status
            completed = any(
                e.get("event_type") == "step" and 
                "transformation_workflow_complete" in e.get("data", {}).get("step_name", "")
                for e in events
            )
            
            if completed:
                stats["completed_transformations"] += 1
                
                # Extract processing time
                for e in events:
                    if e.get("event_type") == "step" and \
                       e.get("data", {}).get("step_name") == "transformation_complete":
                        duration = e.get("data", {}).get("details", {}).get("total_duration_seconds")
                        if duration:
                            stats["processing_times"].append(duration)
            else:
                stats["failed_transformations"] += 1
                
                # Extract error type
                for e in events:
                    if e.get("event_type") == "error":
                        stats["error_types"][e.get("data", {}).get("error_type", "unknown")] += 1
            
            # Extract image sizes
            for e in events:
                if e.get("event_type") == "step" and \
                   e.get("data", {}).get("step_name") == "image_uploaded":
                    size_bytes = e.get("data", {}).get("details", {}).get("size_bytes")
                    if size_bytes:
                        stats["image_sizes"].append(size_bytes)
        
        # Print results
        print(f"Total Transformation Requests: {stats['total_transformations']}")
        print(f"✅ Completed: {stats['completed_transformations']}")
        print(f"❌ Failed: {stats['failed_transformations']}")
        
        if stats['total_transformations'] > 0:
            completion_rate = (stats['completed_transformations'] / stats['total_transformations']) * 100
            print(f"📊 Completion Rate: {completion_rate:.1f}%\n")
        
        # Style popularity
        if stats['style_counts']:
            print("🎨 Most Popular Styles:")
            for style, count in stats['style_counts'].most_common(5):
                percentage = (count / stats['total_transformations']) * 100
                print(f"  {style:20s} {count:3d} ({percentage:5.1f}%)")
            print()
        
        # Processing time stats
        if stats['processing_times']:
            print("⏱️  Processing Time Statistics:")
            print(f"  Average: {statistics.mean(stats['processing_times']):.2f}s")
            print(f"  Median:  {statistics.median(stats['processing_times']):.2f}s")
            print(f"  Min:     {min(stats['processing_times']):.2f}s")
            print(f"  Max:     {max(stats['processing_times']):.2f}s")
            print()
        
        # Image size stats
        if stats['image_sizes']:
            avg_size_mb = statistics.mean(stats['image_sizes']) / (1024 * 1024)
            print(f"📷 Average Image Size: {avg_size_mb:.2f} MB\n")
        
        # Error analysis
        if stats['error_types']:
            print("⚠️  Error Types:")
            for error_type, count in stats['error_types'].most_common():
                print(f"  {error_type:40s} {count:3d}")
            print()
        
        return stats
    
    def analyze_user_journeys(self) -> Dict[str, Any]:
        """Analyze complete user journeys through the platform."""
        print("🗺️  User Journey Analysis\n")
        print("=" * 60)
        
        journey_stats = {
            "total_sessions": len(self.sessions),
            "session_durations": [],
            "phases_completed": Counter(),
            "common_paths": []
        }
        
        for session_id, session_data in self.sessions.items():
            events = session_data["events"]
            
            # Calculate session duration
            if len(events) >= 2:
                start = events[0].get("elapsed_seconds", 0)
                end = events[-1].get("elapsed_seconds", 0)
                duration = end - start
                journey_stats["session_durations"].append(duration)
            
            # Track phases
            for e in events:
                if e.get("event_type") == "phase_start":
                    phase_name = e.get("data", {}).get("phase_name")
                    if phase_name:
                        journey_stats["phases_completed"][phase_name] += 1
        
        # Print results
        print(f"Total User Sessions: {journey_stats['total_sessions']}")
        
        if journey_stats['session_durations']:
            print(f"\n⏱️  Session Duration Statistics:")
            print(f"  Average: {statistics.mean(journey_stats['session_durations']):.2f}s")
            print(f"  Median:  {statistics.median(journey_stats['session_durations']):.2f}s")
            print()
        
        if journey_stats['phases_completed']:
            print("📊 Workflow Phases Completed:")
            for phase, count in journey_stats['phases_completed'].most_common():
                print(f"  {phase:30s} {count:3d}")
            print()
        
        return journey_stats
    
    def analyze_ai_usage(self) -> Dict[str, Any]:
        """Analyze AI model usage patterns."""
        print("🤖 AI Model Usage Analysis\n")
        print("=" * 60)
        
        ai_stats = {
            "llm_calls": 0,
            "image_generations": 0,
            "models_used": Counter(),
            "prompt_types": Counter(),
            "total_tokens": 0,
            "avg_response_time": []
        }
        
        for session_id, session_data in self.sessions.items():
            events = session_data["events"]
            
            for e in events:
                event_type = e.get("event_type")
                
                if event_type == "llm_prompt":
                    ai_stats["llm_calls"] += 1
                    data = e.get("data", {})
                    ai_stats["models_used"][data.get("model", "unknown")] += 1
                    ai_stats["prompt_types"][data.get("prompt_name", "unknown")] += 1
                
                elif event_type == "llm_response":
                    data = e.get("data", {})
                    tokens = data.get("tokens_used")
                    if tokens:
                        ai_stats["total_tokens"] += tokens
                
                elif event_type == "image_generation":
                    ai_stats["image_generations"] += 1
                    data = e.get("data", {})
                    ai_stats["models_used"][data.get("model", "unknown")] += 1
        
        # Print results
        print(f"Total LLM Calls: {ai_stats['llm_calls']}")
        print(f"Total Image Generations: {ai_stats['image_generations']}")
        
        if ai_stats['total_tokens'] > 0:
            print(f"Total Tokens Used: {ai_stats['total_tokens']:,}")
            print(f"Average Tokens/Call: {ai_stats['total_tokens'] // max(ai_stats['llm_calls'], 1):,}")
        
        print("\n📊 Models Used:")
        for model, count in ai_stats['models_used'].most_common():
            print(f"  {model:30s} {count:3d}")
        
        print("\n📝 Prompt Types:")
        for prompt_type, count in ai_stats['prompt_types'].most_common(10):
            print(f"  {prompt_type:40s} {count:3d}")
        
        print()
        return ai_stats
    
    def generate_report(self, output_file: str = None):
        """Generate comprehensive analytics report."""
        print("\n" + "=" * 60)
        print("🏠 HOMEVIEW AI - WORKFLOW ANALYTICS REPORT")
        print("=" * 60)
        print(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"Log Directory: {self.log_dir}")
        print("=" * 60 + "\n")
        
        transformation_stats = self.analyze_transformation_workflows()
        print("\n")
        
        journey_stats = self.analyze_user_journeys()
        print("\n")
        
        ai_stats = self.analyze_ai_usage()
        print("\n")
        
        # Summary insights
        print("=" * 60)
        print("💡 KEY INSIGHTS")
        print("=" * 60)
        
        if transformation_stats['style_counts']:
            top_style = transformation_stats['style_counts'].most_common(1)[0][0]
            print(f"• Most popular style: {top_style}")
        
        if transformation_stats['processing_times']:
            avg_time = statistics.mean(transformation_stats['processing_times'])
            print(f"• Average transformation time: {avg_time:.1f}s")
        
        if transformation_stats['total_transformations'] > 0:
            completion_rate = (transformation_stats['completed_transformations'] / 
                             transformation_stats['total_transformations']) * 100
            print(f"• Transformation success rate: {completion_rate:.1f}%")
        
        print(f"• Total AI model calls: {ai_stats['llm_calls'] + ai_stats['image_generations']}")
        print()


def main():
    """Run workflow analysis."""
    analyzer = WorkflowAnalyzer()
    analyzer.generate_report()


if __name__ == "__main__":
    main()
