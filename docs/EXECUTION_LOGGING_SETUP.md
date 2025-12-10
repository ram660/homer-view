# ✅ Execution Logging System - Setup Complete!

## What Was Built

I've implemented a **comprehensive execution logging system** that captures every detail of DIY guide generation from start to finish.

---

## 🎯 What It Captures

### Complete Execution Trace
- ✅ **All LLM Prompts** - Full text of every prompt sent to Gemini
- ✅ **All LLM Responses** - Complete responses with timing
- ✅ **Image Generation** - Prompts, models, results, sizes
- ✅ **API Calls** - External service requests/responses
- ✅ **Processing Phases** - Each phase with timing
- ✅ **Steps & Operations** - Detailed step-by-step execution
- ✅ **Errors & Exceptions** - Full tracebacks with context
- ✅ **Timing Data** - Elapsed time for every event

---

## 📁 Files Created

### Core System (3 files)
1. **`backend/services/execution_logger.py`** - Main logging engine
2. **`backend/view_execution_log.py`** - CLI viewer with color output
3. **`backend/EXECUTION_LOGGING.md`** - Complete documentation

### Integration
4. **`backend/agents/diy_thinking_agent.py`** - Integrated logging into agent
5. **`backend/config.py`** - Added `enable_execution_logging` setting

---

## 🚀 How to Use

### 1. Enable Logging (Already Enabled by Default)

In `.env`:
```bash
ENABLE_EXECUTION_LOGGING=true
```

### 2. Generate a DIY Guide

Just use the app normally! Logs are created automatically.

### 3. View the Logs

```bash
cd backend

# List all execution logs
python view_execution_log.py --list

# View the latest log
python view_execution_log.py --latest

# View a specific session
python view_execution_log.py <session_id>

# View with full prompts/responses
python view_execution_log.py --latest --verbose
```

---

## 📊 Example Output

```
================================================================================
🚀 SESSION START: 3c0af15a-a876-4ba7-8bca-51315f5a90e1
   Time: 2025-12-08T21:44:11
================================================================================

[   0.0s] 🔹 guide_generation_start

================================================================================
[   2.3s] 📍 PHASE 1: MULTI-IMAGE ANALYSIS
================================================================================

[   2.5s] 📤 LLM PROMPT: dimension_extraction
         Model: gemini-2.5-flash, Temp: 0.1
         Length: 1234 chars

[   5.2s] 📥 LLM RESPONSE: dimension_extraction
         Model: gemini-2.5-flash
         Length: 567 chars

[  12.3s] 🎨 IMAGE GEN: transformation
         Model: gemini-2.5-flash-image
         Prompt: Transform this kitchen to modern farmhouse...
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

## 🎁 What You Get

### For Debugging
- See **exact prompts** that were sent
- See **exact responses** received
- Identify where errors occurred
- Trace execution flow step-by-step

### For Optimization
- Find slow operations
- Analyze prompt effectiveness
- Compare different sessions
- Identify bottlenecks

### For Cost Analysis
- Count LLM API calls
- Count image generations
- Estimate costs per session
- Track token usage

### For Development
- Understand system behavior
- Test prompt changes
- Validate integrations
- Debug complex flows

---

## 📂 Log Storage

### Location
```
backend/execution_logs/
```

### File Format
```
{session_id}_{timestamp}.jsonl
```

Example:
```
3c0af15a-a876-4ba7-8bca-51315f5a90e1_20251208_214411.jsonl
```

### Format
JSONL (one JSON object per line) - easy to parse, stream, and analyze

---

## 🔧 Quick Commands

```bash
# List all logs
python view_execution_log.py --list

# View latest
python view_execution_log.py --latest

# View specific session
python view_execution_log.py 3c0af15a-a876-4ba7-8bca-51315f5a90e1

# View with full details
python view_execution_log.py --latest --verbose

# Clean up old logs (30+ days)
find execution_logs/ -name "*.jsonl" -mtime +30 -delete
```

---

## 💡 Use Cases

### 1. Debug Failed Generation
```bash
python view_execution_log.py <failed_session_id> --verbose
# See exact prompt and response that caused the issue
```

### 2. Compare Prompts
```bash
python view_execution_log.py session1 --verbose > s1.txt
python view_execution_log.py session2 --verbose > s2.txt
diff s1.txt s2.txt
```

### 3. Performance Analysis
```python
import json
from pathlib import Path

log = Path("execution_logs/session_id_timestamp.jsonl")
events = [json.loads(line) for line in log.read_text().splitlines()]

# Find slow operations
slow = [e for e in events 
        if e["event_type"] == "operation_complete" 
        and e["data"]["duration_seconds"] > 10]

for op in slow:
    print(f"{op['data']['operation_name']}: {op['data']['duration_seconds']}s")
```

---

## 📖 Documentation

Full documentation: **`backend/EXECUTION_LOGGING.md`**

Covers:
- Complete API reference
- All event types
- Programmatic access
- Best practices
- Troubleshooting

---

## ✅ Status

**Ready to use!** 

The system is:
- ✅ Implemented and integrated
- ✅ Enabled by default
- ✅ Fully documented
- ✅ Ready for production

Just generate a DIY guide and check `backend/execution_logs/` to see the complete trace!

---

## 🎯 Next Steps

1. **Generate a guide** via the UI
2. **Check the logs**: `python view_execution_log.py --latest`
3. **Explore the data**: See prompts, responses, timing
4. **Use for debugging**: When something goes wrong, you have the full trace!

---

**Happy Debugging!** 🎉

