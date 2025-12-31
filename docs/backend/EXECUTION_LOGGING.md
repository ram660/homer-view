# Execution Logging & Workflow Analytics Guide

## Overview

HomeView AI includes comprehensive execution logging to capture all customer workflows for analysis, testing, and optimization. This guide covers how to use and analyze execution logs.

---

## What Gets Logged

### Design Studio Transformations

Every transformation request captures:

- **Request Details**: Style, user prompt, project type, image metadata
- **Timing Metrics**: Total duration, image generation time, LLM processing time
- **Image Data**: Input/output sizes, formats
- **AI Usage**: Model calls, token usage, prompts sent
- **Results**: Success/failure, error details
- **User Journey**: Each SSE event streamed to frontend

### ADK Workflows

Complete agent execution traces:

- **Intake Vision Agent**: Dimension extraction, hazard detection
- **Compliance Loop Agent**: Building code searches, validation results
- **Design Studio Agent**: Parallel sub-agent execution, BOM generation
- **Sourcing Agent**: Vendor queries, pricing comparisons

### Logged Events

| Event Type         | Description              | Data Captured                           |
| ------------------ | ------------------------ | --------------------------------------- |
| `session_start`    | Workflow initiated       | Session ID, timestamp                   |
| `llm_prompt`       | Prompt sent to LLM       | Model, prompt text, temperature         |
| `llm_response`     | LLM response received    | Response text, tokens used, duration    |
| `image_generation` | Image generation request | Model, prompt, resolution               |
| `step`             | Workflow step completed  | Step name, details, timing              |
| `error`            | Error occurred           | Error type, message, traceback, context |
| `session_end`      | Workflow completed       | Summary, total events, duration         |

---

## Log File Format

Execution logs are stored as **JSONL** (JSON Lines) in `backend/execution_logs/`:

```
backend/execution_logs/
├── transform_a1b2c3d4e5f6_20251213_143022.jsonl
├── 2a55e4ab-35bc-45bb_20251212_154710.jsonl
└── test_session_20251208_215429.jsonl
```

**File Naming**: `{session_id}_{timestamp}.jsonl`

**Example Event**:

```json
{
  "event_type": "step",
  "timestamp": "2025-12-13T14:30:25.123456",
  "elapsed_seconds": 5.42,
  "data": {
    "step_name": "transformation_complete",
    "details": {
      "total_duration_seconds": 12.5,
      "output_image_size_bytes": 2048576,
      "style": "modern",
      "success": true
    }
  }
}
```

---

## Viewing Execution Logs

### Option 1: View Recent Log

```powershell
cd backend
python view_execution_log.py --latest
```

**Output**:

```
🔍 Execution Log: transform_a1b2c3d4e5f6_20251213_143022.jsonl

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
EVENT TIMELINE
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

[+0.0s] session_start
  session_id: transform_a1b2c3d4e5f6

[+0.1s] step: design_studio_transformation_start
  style: modern
  user_prompt: Add indoor plants

[+2.3s] llm_prompt: Dimension Extraction
  model: gemini-2.5-flash-flash
  prompt_length: 2891

[+5.4s] llm_response: Dimension Extraction
  tokens_used: 1245

[+6.2s] image_generation: room_transformation
  model: imagen-3
  prompt_length: 342

[+12.5s] step: transformation_complete
  duration: 12.5s
  success: true

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

### Option 2: View Specific Session

```powershell
python view_execution_log.py <session_id>
```

### Option 3: List All Sessions

```powershell
python view_execution_log.py --list
```

---

## Workflow Analytics

### Run Analytics Report

```powershell
cd backend
python analyze_workflows.py
```

**Sample Output**:

```
============================================================
🏠 HOMEVIEW AI - WORKFLOW ANALYTICS REPORT
============================================================
Generated: 2025-12-13 14:45:00
Log Directory: execution_logs
============================================================

🎨 Analyzing Design Studio Transformations

============================================================
Total Transformation Requests: 45
✅ Completed: 42
❌ Failed: 3
📊 Completion Rate: 93.3%

🎨 Most Popular Styles:
  modern                  18  ( 40.0%)
  rustic                  12  ( 26.7%)
  coastal                  8  ( 17.8%)
  industrial               5  ( 11.1%)
  traditional              2  (  4.4%)

⏱️  Processing Time Statistics:
  Average: 11.2s
  Median:  10.5s
  Min:     6.8s
  Max:     18.3s

📷 Average Image Size: 2.34 MB

⚠️  Error Types:
  image_generation_timeout                      2
  invalid_image_format                         1


🗺️  User Journey Analysis

============================================================
Total User Sessions: 45

⏱️  Session Duration Statistics:
  Average: 45.7s
  Median:  38.2s

📊 Workflow Phases Completed:
  Intake & Analysis                  45
  Design Generation                  42
  Material Specification             38


🤖 AI Model Usage Analysis

============================================================
Total LLM Calls: 135
Total Image Generations: 42
Total Tokens Used: 245,678
Average Tokens/Call: 1,820

📊 Models Used:
  gemini-2.5-flash-flash                  135
  imagen-3                           42

📝 Prompt Types:
  Dimension Extraction                           45
  Hazard Detection                               45
  Condition Assessment                           45


============================================================
💡 KEY INSIGHTS
============================================================
• Most popular style: modern
• Average transformation time: 11.2s
• Transformation success rate: 93.3%
• Total AI model calls: 177
```

---

## Database Persistence

### Persist Logs to Database

```powershell
cd backend
python -c "
from pathlib import Path
from services.execution_metrics_service import get_metrics_service

service = get_metrics_service()
log_dir = Path('execution_logs')

for log_file in log_dir.glob('*.jsonl'):
    result = service.process_execution_log(log_file)
    print(f'Processed {log_file.name}: {result}')
"
```

### Query Database Stats

```python
from services.execution_metrics_service import get_metrics_service
from datetime import datetime, timedelta

service = get_metrics_service()

# Get last 7 days stats
start_date = datetime.utcnow() - timedelta(days=7)
stats = service.get_transformation_stats(start_date=start_date)

print(f"Total Transformations: {stats['total_transformations']}")
print(f"Completion Rate: {stats['completion_rate']:.1f}%")
print(f"Popular Styles: {stats['style_counts']}")
```

---

## Testing with Execution Logs

### Test Workflow Completion

```python
import pytest
from pathlib import Path
import json

def test_transformation_workflow_complete():
    """Verify transformation workflows complete successfully."""

    log_dir = Path("execution_logs")
    recent_logs = sorted(log_dir.glob("transform_*.jsonl"))[-5:]

    for log_file in recent_logs:
        events = []
        with open(log_file, 'r') as f:
            for line in f:
                events.append(json.loads(line))

        # Check for completion event
        assert any(
            e.get("event_type") == "step" and
            "transformation_complete" in e.get("data", {}).get("step_name", "")
            for e in events
        ), f"Transformation did not complete: {log_file.name}"
```

### Test Performance Benchmarks

```python
def test_transformation_performance():
    """Verify transformations meet performance targets."""

    from services.execution_metrics_service import get_metrics_service

    service = get_metrics_service()
    stats = service.get_transformation_stats()

    # Performance targets
    assert stats['average_duration_seconds'] < 15.0, \
        "Average transformation time exceeds 15s"
    assert stats['completion_rate'] > 90.0, \
        "Completion rate below 90%"
```

### Test Error Rates

```python
def test_error_rate_acceptable():
    """Verify error rate is within acceptable limits."""

    from services.execution_metrics_service import get_metrics_service
    from sqlalchemy import func

    service = get_metrics_service()
    db_session = service.Session()

    try:
        # Count errors in last 24 hours
        from datetime import datetime, timedelta
        yesterday = datetime.utcnow() - timedelta(days=1)

        total_workflows = db_session.query(WorkflowMetric).filter(
            WorkflowMetric.started_at >= yesterday
        ).count()

        failed_workflows = db_session.query(WorkflowMetric).filter(
            WorkflowMetric.started_at >= yesterday,
            WorkflowMetric.error_occurred == True
        ).count()

        error_rate = (failed_workflows / total_workflows) * 100 if total_workflows > 0 else 0

        assert error_rate < 10.0, f"Error rate too high: {error_rate:.1f}%"

    finally:
        db_session.close()
```

---

## Customer Behavior Analysis

### Find Popular User Journeys

```python
from collections import Counter
from pathlib import Path
import json

def analyze_user_journeys():
    """Identify common user journey patterns."""

    journeys = []

    for log_file in Path("execution_logs").glob("*.jsonl"):
        path = []
        with open(log_file, 'r') as f:
            for line in f:
                event = json.loads(line)
                if event.get("event_type") == "step":
                    path.append(event["data"].get("step_name"))

        if path:
            journeys.append(" → ".join(path[:5]))  # First 5 steps

    # Find most common paths
    common_paths = Counter(journeys).most_common(10)

    print("Most Common User Journeys:")
    for path, count in common_paths:
        print(f"{count:3d}x  {path}")
```

### Conversion Funnel

```python
def analyze_conversion_funnel():
    """Calculate conversion rates through the workflow."""

    from services.execution_metrics_service import get_metrics_service

    service = get_metrics_service()
    db_session = service.Session()

    try:
        total_started = db_session.query(WorkflowMetric).count()

        completed_transformations = db_session.query(WorkflowMetric).filter(
            WorkflowMetric.completed == True
        ).count()

        # Calculate funnel
        funnel = {
            "Started Transformation": (total_started, 100.0),
            "Completed Transformation": (
                completed_transformations,
                (completed_transformations / total_started * 100) if total_started > 0 else 0
            )
        }

        print("Conversion Funnel:")
        for step, (count, percentage) in funnel.items():
            print(f"  {step:30s} {count:4d} ({percentage:5.1f}%)")

    finally:
        db_session.close()
```

---

## ADK Agent Evaluation

### Overview

HomeView AI uses **Google ADK's evaluation framework** to validate agent behavior with:

- **Trajectory Evaluation**: Verify agents call correct tools in proper order
- **Response Quality**: Measure semantic similarity to expected outputs
- **Rubric-Based Validation**: Custom criteria for tool usage patterns
- **Automated Testing**: Integration with pytest for CI/CD pipelines

### Evaluation Metrics

| Metric                             | Threshold  | Purpose                         |
| ---------------------------------- | ---------- | ------------------------------- |
| `tool_trajectory_avg_score`        | 1.0 (100%) | Exact tool call sequence match  |
| `response_match_score`             | 0.8 (80%)  | ROUGE-1 similarity to reference |
| `final_response_match_v2`          | 0.85       | LLM-judged semantic equivalence |
| `rubric_based_tool_use_quality_v1` | Custom     | Validates tool usage patterns   |

### Running Evaluations

#### Option 1: Web UI

```powershell
cd backend
adk web adk_agents/
```

Navigate to **Eval tab** to:

1. Capture live sessions as test cases
2. Run evaluations with custom metrics
3. Analyze failures with side-by-side comparison
4. View trace view for debugging

#### Option 2: Pytest (CI/CD)

```powershell
cd backend
pytest tests/evaluation/ -v
```

**Example Output**:

```
tests/evaluation/test_agent_evaluation.py::test_simple_modern_transformation PASSED
tests/evaluation/test_agent_evaluation.py::test_dimension_extraction PASSED
tests/evaluation/test_agent_evaluation.py::test_building_code_check PASSED
```

#### Option 3: CLI

```powershell
cd backend
adk eval adk_agents/ tests/evaluation/transformation_agent/simple_modern.test.json --print_detailed_results
```

### Creating Test Cases from Execution Logs

Convert execution logs to ADK test cases:

```python
from pathlib import Path
import json

def convert_execution_log_to_test_case(log_file: Path) -> dict:
    """Convert execution log to ADK test case format."""

    events = []
    with open(log_file, 'r') as f:
        for line in f:
            events.append(json.loads(line))

    # Extract user prompt
    user_prompt = None
    for e in events:
        if e.get("event_type") == "step":
            details = e.get("data", {}).get("details", {})
            if "user_prompt" in details:
                user_prompt = details["user_prompt"]
                break

    # Extract tool calls
    tool_uses = []
    for e in events:
        if e.get("event_type") == "llm_prompt":
            prompt_name = e.get("data", {}).get("prompt_name")
            if prompt_name:
                tool_uses.append({
                    "name": prompt_name.lower().replace(" ", "_"),
                    "args": {}
                })

    # Create test case
    test_case = {
        "eval_set_id": f"from_log_{log_file.stem}",
        "name": "Test case from execution log",
        "description": f"Generated from {log_file.name}",
        "eval_cases": [
            {
                "eval_id": f"eval_{log_file.stem}",
                "conversation": [
                    {
                        "invocation_id": f"test-{log_file.stem}",
                        "user_content": {
                            "parts": [{"text": user_prompt or "Transform my room"}],
                            "role": "user"
                        },
                        "final_response": {
                            "parts": [{"text": "Transformation completed successfully"}],
                            "role": "model"
                        },
                        "intermediate_data": {
                            "tool_uses": tool_uses,
                            "intermediate_responses": []
                        }
                    }
                ],
                "session_input": {
                    "app_name": "homerview_ai",
                    "user_id": "test_user",
                    "state": {}
                }
            }
        ]
    }

    # Save test case
    output_file = Path(f"tests/evaluation/generated/{log_file.stem}.test.json")
    output_file.parent.mkdir(parents=True, exist_ok=True)

    with open(output_file, 'w') as f:
        json.dump(test_case, f, indent=2)

    print(f"✅ Created test case: {output_file}")
    return test_case

# Convert recent logs
log_dir = Path("execution_logs")
recent_logs = sorted(log_dir.glob("transform_*.jsonl"))[-5:]

for log_file in recent_logs:
    convert_execution_log_to_test_case(log_file)
```

### Test Case Structure

ADK test cases follow this schema:

```json
{
  "eval_set_id": "transformation_modern_kitchen",
  "name": "Modern Kitchen Transformation",
  "description": "Validates modern style transformation workflow",
  "eval_cases": [
    {
      "eval_id": "modern_001",
      "conversation": [
        {
          "invocation_id": "test-001",
          "user_content": {
            "parts": [{ "text": "Transform my kitchen to modern style" }],
            "role": "user"
          },
          "final_response": {
            "parts": [{ "text": "I've transformed your kitchen..." }],
            "role": "model"
          },
          "intermediate_data": {
            "tool_uses": [
              { "name": "extract_dimensions", "args": {} },
              {
                "name": "generate_transformation",
                "args": { "style": "modern" }
              }
            ],
            "intermediate_responses": []
          }
        }
      ],
      "session_input": {
        "app_name": "homerview_ai",
        "user_id": "test_user",
        "state": {}
      }
    }
  ]
}
```

### Evaluation Workflow

```
┌─────────────────────────────────────────────┐
│   1. Capture Live Session (adk web)        │
│      - User interacts with agent           │
│      - Session logged automatically         │
└──────────────────┬──────────────────────────┘
                   │
                   ▼
┌─────────────────────────────────────────────┐
│   2. Convert to Test Case                  │
│      - Navigate to Eval tab                │
│      - Click "Add current session"          │
│      - Edit expected outputs                │
└──────────────────┬──────────────────────────┘
                   │
                   ▼
┌─────────────────────────────────────────────┐
│   3. Run Evaluation                        │
│      - pytest tests/evaluation/            │
│      - Or: adk eval <agent> <test_file>   │
└──────────────────┬──────────────────────────┘
                   │
                   ▼
┌─────────────────────────────────────────────┐
│   4. Analyze Results                       │
│      - View pass/fail in web UI            │
│      - Inspect failures in Trace tab       │
│      - Compare actual vs expected          │
└─────────────────────────────────────────────┘
```

### Custom Rubrics

Define custom validation criteria in `test_config.json`:

```json
{
  "criteria": {
    "rubric_based_tool_use_quality_v1": {
      "enabled": true,
      "rubric": [
        "Dimension extraction must occur before transformation",
        "Safety hazards must be detected if visible in image",
        "Transformation prompt must preserve spatial dimensions",
        "Cost estimation must follow material specification"
      ]
    }
  }
}
```

### CI/CD Integration

Add to GitHub Actions workflow:

```yaml
# .github/workflows/test.yml
- name: Run ADK Agent Evaluations
  run: |
    cd backend
    pytest tests/evaluation/ -v --tb=short
```

**Best Practices**:

- Run on every PR to main branch
- Fail pipeline if evaluation score drops below threshold
- Archive evaluation results as artifacts

---

## Best Practices

1. **Regular Analysis**: Run `analyze_workflows.py` weekly to track trends
2. **Persist to Database**: Process logs to database for historical analysis
3. **Monitor Error Rates**: Set up alerts if error rate exceeds 10%
4. **Performance Tracking**: Track average transformation time over time
5. **User Segmentation**: Analyze behavior by style preference, project type
6. **A/B Testing**: Compare metrics before/after changes

---

## 9. Result Validation & Accuracy Verification

### Overview

Every execution log can be validated for **accuracy, relevance, and quality** using the Result Validation Framework.

**Validates:**

- ✅ **Dimension Extraction**: Are room measurements realistic and mathematically consistent?
- ✅ **Prompt Quality**: Are AI-generated prompts specific, clear, and constrained?
- ✅ **Pricing Accuracy**: Do material costs match market ranges? Is math correct?
- ✅ **Product Relevance**: Are product links and tutorials relevant?
- ✅ **Flow Integrity**: Is execution complete with proper data propagation?

### Quick Validation

**Validate Latest Session:**

```powershell
cd backend
python validate_results.py --latest
```

**Output:**

```
================================================================================
ACCURACY REPORT - Session transform_abc123
================================================================================

⭐ Overall Score: 87.5%

📊 Component Scores:
   ✅ Dimension Extraction       85.0%
   ✅ Prompt Quality              92.0%
   ✅ Pricing Accuracy            88.0%
   ✅ Product Relevance           75.0%
   ✅ Flow Integrity              97.0%

✅ No critical issues found

💡 Recommendations:
   • Add more product links and DIY tutorials
```

### Accuracy Dashboard

**Text Dashboard:**

```powershell
python accuracy_dashboard.py
```

Shows:

- Overall accuracy: 82.5%
- Component score breakdown
- Score distribution (Excellent/Good/Fair/Poor)
- Top 10 most common issues
- Best/worst sessions
- Trend analysis

**HTML Dashboard:**

```powershell
python accuracy_dashboard.py --export-html dashboard.html
Start-Process dashboard.html
```

Interactive web dashboard with:

- Color-coded score badges
- Sortable tables
- Visual progress bars
- Issue frequency charts

### Batch Validation

**Validate All Sessions:**

```powershell
python validate_results.py --all
```

**Output:**

```
✅ Successfully validated: 37/37 sessions

📊 Average Scores:
   Overall:             82.5%
   Dimension Accuracy:  85.2%
   Prompt Quality:      88.1%
   Pricing Accuracy:    79.3%
   Product Relevance:   71.5%
   Flow Integrity:      94.8%

🏆 Best Session: transform_xyz789 (95.2%)
⚠️  Worst Session: transform_def456 (68.3%)

⚠️  Most Common Issues:
   • Prompt doesn't include specific measurements (32.4%)
   • Flooring quantity doesn't match floor area (21.6%)

💾 Detailed report saved to: validation_report.json
```

### Ground Truth Testing

**Test Against Known Correct Values:**

```powershell
python validate_results.py --file execution_logs/session.jsonl --ground-truth tests/ground_truth.json
```

**Ground Truth File (`tests/ground_truth.json`):**

```json
{
  "dimensions": {
    "width_m": 4.2,
    "length_m": 3.8,
    "ceiling_height_m": 2.7,
    "floor_area_m2": 15.96
  }
}
```

**Output:**

```
📏 Ground Truth Comparison:
   width_m              Error:   3.2%  Accuracy:  96.8%
   length_m             Error:   2.8%  Accuracy:  97.2%
   ceiling_height_m     Error:   5.1%  Accuracy:  94.9%
   floor_area_m2        Error:   4.5%  Accuracy:  95.5%
```

### Real-Time Validation

Validation runs automatically during transformations:

**SSE Response:**

```json
{
  "type": "transformation_complete",
  "transformed_image": "data:image/png;base64,...",
  "validation": {
    "overall_score": 0.87,
    "warnings": ["Prompt doesn't include specific measurements"]
  }
}
```

**Frontend Integration:**

```typescript
for await (const event of api.transformRoom(file, "modern", "Add plants")) {
  if (event.type === "transformation_complete") {
    if (event.validation.overall_score < 0.7) {
      showWarning(`Quality score: ${event.validation.overall_score * 100}%`);
    }
  }
}
```

### Validation Scores Explained

**Overall Score** (weighted average):

- Dimension Accuracy: 25%
- Pricing Accuracy: 25%
- Prompt Quality: 20%
- Flow Integrity: 20%
- Product Relevance: 10%

**Score Ranges:**
| Score | Rating | Action |
|-------|--------|--------|
| 90-100% | Excellent | Production-ready |
| 75-89% | Good | Minor improvements |
| 60-74% | Fair | Needs review |
| <60% | Poor | Requires fixes |

### Common Issues & Fixes

**Issue: "Prompt doesn't include specific measurements"**

**Fix:** Update transformation prompt template:

```python
# backend/services/transformation_service.py
PROMPT = f"Preserve EXACT dimensions: {width}m × {length}m × {ceiling_height}m"
```

**Issue: "Flooring quantity doesn't match floor area"**

**Fix:** Verify material calculations:

```python
floor_area_m2 = width_m * length_m
floor_tiles_sqft = floor_area_m2 * 10.764  # Convert to sq ft
floor_tiles_needed = math.ceil(floor_tiles_sqft * 1.1)  # 10% waste
```

**Issue: "Material price seems too low/high"**

**Fix:** Update price ranges in `result_validator.py`:

```python
MATERIAL_PRICE_RANGES = {
    'ceramic_tile_sqft': (2.5, 8.0),  # Updated CAD pricing
    ...
}
```

### Integration with ADK Evaluation

Combine with ADK agent evaluation for comprehensive testing:

```python
# tests/evaluation/test_agent_evaluation.py
from services.result_validator import ResultValidator

async def test_transformation_accuracy():
    # ADK evaluation: tests agent trajectories
    eval_results = await AgentEvaluator.evaluate(agent_module, eval_dataset_file_path)

    # Result validation: tests output quality
    report = ResultValidator.validate_session(session_data, execution_log)

    # Combined quality gates
    assert eval_results.score >= 0.8  # Agent behavior correct
    assert report.overall_score >= 0.75  # Output quality high
```

### Best Practices

1. **Validate after every transformation**: Catch issues immediately
2. **Set minimum thresholds**: Reject results with score <60%
3. **Review weekly dashboards**: Track accuracy trends
4. **Update ground truth regularly**: Add test cases for new features
5. **Fix top 5 issues first**: Maximum impact with minimum effort
6. **Export HTML dashboards**: Share with stakeholders

### Documentation

For complete validation documentation, see:

- **[docs/RESULT_VALIDATION.md](RESULT_VALIDATION.md)** - Complete validation guide
- **[RESULT_VALIDATION_IMPLEMENTATION.md](../RESULT_VALIDATION_IMPLEMENTATION.md)** - Implementation summary

---

## Troubleshooting

### Missing Logs

If execution logs are not being created:

1. Check `config.py`: `enable_execution_logging = True`
2. Verify `execution_logs/` directory exists
3. Check file permissions

### Large Log Files

To clean up old logs:

```powershell
# Delete logs older than 30 days
$cutoff = (Get-Date).AddDays(-30)
Get-ChildItem execution_logs -Filter *.jsonl |
  Where-Object {$_.LastWriteTime -lt $cutoff} |
  Remove-Item
```

### Database Growth

Monitor database size and archive old metrics:

```sql
-- Archive metrics older than 90 days
DELETE FROM workflow_metrics
WHERE created_at < NOW() - INTERVAL '90 days';
```

---

**Last Updated**: December 13, 2025
