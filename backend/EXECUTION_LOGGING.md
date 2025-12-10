# Execution Logging System

## Overview

The execution logging system captures **complete execution traces** for every DIY guide generation session, including:

- ✅ All prompts sent to LLMs (full text)
- ✅ All LLM responses (full text)
- ✅ Image generation requests and results
- ✅ API calls to external services
- ✅ Processing phases and steps
- ✅ Timing information
- ✅ Errors and exceptions
- ✅ Session state changes

This makes debugging, optimization, and analysis much easier!

---

## Quick Start

### 1. Enable Execution Logging

In your `.env` file:
```bash
ENABLE_EXECUTION_LOGGING=true
```

### 2. Generate a DIY Guide

Just use the app normally. Execution logs are created automatically for each session.

### 3. View the Logs

```bash
# List all execution logs
python view_execution_log.py --list

# View the latest log
python view_execution_log.py --latest

# View a specific session
python view_execution_log.py <session_id>

# View with full details (includes prompt/response text)
python view_execution_log.py --latest --verbose
```

---

## Log Format

Logs are saved in **JSONL format** (one JSON object per line) in the `execution_logs/` directory.

### File Naming
```
execution_logs/{session_id}_{timestamp}.jsonl
```

Example:
```
execution_logs/3c0af15a-a876-4ba7-8bca-51315f5a90e1_20251208_214411.jsonl
```

### Event Structure

Each line is a JSON object with:
```json
{
  "event_type": "llm_prompt",
  "timestamp": "2025-12-08T21:44:11.123456",
  "elapsed_seconds": 12.34,
  "data": {
    "prompt_name": "guide_generation_main",
    "model": "gemini-2.5-flash",
    "temperature": 0.2,
    "prompt_length": 8367,
    "prompt_text": "Act as an expert DIY renovation consultant..."
  }
}
```

---

## Event Types

| Event Type | Description | Key Data Fields |
|------------|-------------|-----------------|
| `session_start` | Session begins | `session_id`, `timestamp` |
| `session_end` | Session ends | `total_events`, `total_time_seconds`, `event_counts` |
| `llm_prompt` | Prompt sent to LLM | `prompt_name`, `model`, `temperature`, `prompt_text` |
| `llm_response` | Response from LLM | `prompt_name`, `model`, `response_text`, `tokens_used` |
| `image_generation` | Image generated | `image_type`, `model`, `prompt`, `result_url`, `result_size_bytes` |
| `api_call` | External API call | `api_name`, `endpoint`, `request_data`, `response_data`, `status_code` |
| `phase_start` | Processing phase begins | `phase_name`, `phase_number`, `description` |
| `step` | Processing step | `step_name`, `details` |
| `operation_start` | Operation begins | `operation_name` |
| `operation_complete` | Operation ends | `operation_name`, `duration_seconds`, `status` |
| `error` | Error occurred | `error_type`, `error_message`, `traceback`, `context` |
| `state_change` | Session state changed | `state_name`, `old_value`, `new_value` |

---

## Viewing Logs

### Command Line Viewer

The `view_execution_log.py` script provides a color-coded, formatted view:

```bash
# List all logs
python view_execution_log.py --list

# View latest
python view_execution_log.py --latest

# View specific session
python view_execution_log.py 3c0af15a-a876-4ba7-8bca-51315f5a90e1

# Verbose mode (shows full prompts/responses)
python view_execution_log.py --latest --verbose
```

### Example Output

```
================================================================================
🚀 SESSION START: 3c0af15a-a876-4ba7-8bca-51315f5a90e1
   Time: 2025-12-08T21:44:11.123456
================================================================================

[   0.0s] 🔹 guide_generation_start

================================================================================
[   2.3s] 📍 PHASE 1: MULTI-IMAGE ANALYSIS
================================================================================
         Scanning images for spatial geometry

[   2.5s] 📤 LLM PROMPT: dimension_extraction
         Model: gemini-2.5-flash, Temp: 0.1
         Length: 1234 chars

[   5.2s] 📥 LLM RESPONSE: dimension_extraction
         Model: gemini-2.5-flash
         Length: 567 chars

[  12.3s] 🎨 IMAGE GEN: transformation
         Model: gemini-2.5-flash-image
         Prompt: Transform this kitchen to modern farmhouse style...
         Size: 660.4 KB

[  45.6s] 📤 LLM PROMPT: guide_generation_main
         Model: gemini-2.5-flash, Temp: 0.2
         Length: 8367 chars

[ 102.5s] 📥 LLM RESPONSE: guide_generation_main
         Model: gemini-2.5-flash
         Length: 26659 chars

================================================================================
🏁 SESSION END
   Total Events: 47
   Total Time: 102.55s
   Event Counts:
      llm_prompt: 3
      llm_response: 3
      image_generation: 8
      phase_start: 6
      step: 15
================================================================================
```

---

## Programmatic Access

### Python API

```python
from services.execution_logger import get_execution_logger

# Get logger for a session
exec_logger = get_execution_logger(session_id)

# Log a prompt
exec_logger.log_prompt(
    prompt_name="my_prompt",
    prompt_text="What is the meaning of life?",
    model="gemini-2.5-flash",
    temperature=0.7
)

# Log a response
exec_logger.log_llm_response(
    prompt_name="my_prompt",
    response_text="42",
    model="gemini-2.5-flash",
    tokens_used=150
)

# Log image generation
exec_logger.log_image_generation(
    image_type="transformation",
    prompt="Modern kitchen design",
    model="gemini-2.5-flash-image",
    result_url="https://...",
    result_size_bytes=676840
)

# Log a processing step
exec_logger.log_step("extracting_dimensions", {
    "width": 3.5,
    "height": 2.8,
    "confidence": 0.85
})

# Log an error
exec_logger.log_error(
    error_type="ValidationError",
    error_message="Invalid dimensions",
    traceback="...",
    context={"width": -1}
)

# Context manager for operations
with exec_logger.log_operation("generate_guide", project_type="kitchen"):
    # Your code here
    pass

# Get summary
summary = exec_logger.get_summary()
print(summary)

# Close logger when done
from services.execution_logger import close_execution_logger
close_execution_logger(session_id)
```

---

## Use Cases

### 1. Debugging Failed Generations
```bash
# Find the session that failed
python view_execution_log.py --list

# View it with full details
python view_execution_log.py <session_id> --verbose

# Look for error events and see the exact prompt/response
```

### 2. Optimizing Prompts
```bash
# Compare prompts across sessions
python view_execution_log.py session1 --verbose > session1.txt
python view_execution_log.py session2 --verbose > session2.txt
diff session1.txt session2.txt
```

### 3. Performance Analysis
```python
import json
from pathlib import Path

# Load log
log_file = Path("execution_logs/session_id_timestamp.jsonl")
events = [json.loads(line) for line in log_file.read_text().splitlines()]

# Find slow operations
slow_ops = [
    e for e in events 
    if e["event_type"] == "operation_complete" 
    and e["data"]["duration_seconds"] > 10
]

for op in slow_ops:
    print(f"{op['data']['operation_name']}: {op['data']['duration_seconds']}s")
```

### 4. Cost Analysis
```python
# Count LLM calls and estimate costs
llm_calls = [e for e in events if e["event_type"] == "llm_response"]
image_gens = [e for e in events if e["event_type"] == "image_generation"]

print(f"LLM calls: {len(llm_calls)}")
print(f"Images generated: {len(image_gens)}")
```

---

## Configuration

### Environment Variables

```bash
# Enable/disable execution logging
ENABLE_EXECUTION_LOGGING=true

# Log directory (default: execution_logs/)
# EXECUTION_LOG_DIR=my_logs/
```

### In Code

```python
from config import settings

# Check if enabled
if settings.enable_execution_logging:
    print("Execution logging is enabled")
```

---

## Storage & Cleanup

### Log Files

- Location: `backend/execution_logs/`
- Format: JSONL (one JSON per line)
- Size: Typically 50-500 KB per session
- Retention: Manual cleanup (no auto-deletion)

### Cleanup Script

```bash
# Delete logs older than 30 days
find execution_logs/ -name "*.jsonl" -mtime +30 -delete

# Delete all logs
rm -rf execution_logs/*.jsonl
```

---

## Best Practices

1. **Enable in Development**: Always enable for local development
2. **Selective in Production**: Enable for debugging, disable for high-traffic
3. **Regular Cleanup**: Delete old logs to save disk space
4. **Use Verbose Sparingly**: Full prompts/responses can be very large
5. **Analyze Patterns**: Look for common errors or slow operations

---

## Troubleshooting

### Logs Not Being Created

1. Check `ENABLE_EXECUTION_LOGGING=true` in `.env`
2. Verify `execution_logs/` directory exists and is writable
3. Check backend console for errors

### Viewer Not Working

```bash
# Make sure you're in the backend directory
cd backend

# Run with Python
python view_execution_log.py --list
```

### Large Log Files

- Use `--verbose` only when needed
- Clean up old logs regularly
- Consider disabling in production

---

## Future Enhancements

- [ ] Web UI for viewing logs
- [ ] Automatic cost calculation
- [ ] Performance metrics dashboard
- [ ] Log aggregation across sessions
- [ ] Export to CSV/Excel
- [ ] Integration with monitoring tools (Sentry, DataDog)

---

**Status**: ✅ **Ready to Use!**

Start generating DIY guides and check `execution_logs/` to see the complete execution trace!

