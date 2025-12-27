# Validation Plan: Test Before You Build

**Date**: December 17, 2025  
**Purpose**: Measure current pain points before implementing Interactions API features

---

## Week 1: Measure Current State

### Test 1: Material Calculation Accuracy
**Question**: Does the LLM actually hallucinate math?

```python
# File: backend/tests/test_material_accuracy_baseline.py

import pytest
from services.material_intelligence_engine import MaterialIntelligenceEngine

@pytest.mark.asyncio
async def test_material_calculation_accuracy_baseline():
    """
    Baseline accuracy test for current LLM-based calculations.
    
    Run 100 test cases with known ground truth.
    Measure error rate to justify code execution feature.
    """
    engine = MaterialIntelligenceEngine()
    
    test_cases = [
        # (room_dims, expected_tiles, tolerance)
        ({"width_m": 4.0, "length_m": 3.0}, 142.1, 0.05),  # 5% tolerance
        ({"width_m": 5.5, "length_m": 4.2}, 260.8, 0.05),
        # ... 98 more cases
    ]
    
    errors = []
    for dims, expected, tolerance in test_cases:
        result = await engine.calculate_material_quantities(dims, {})
        actual = result["quantity"]
        error_pct = abs(actual - expected) / expected
        
        if error_pct > tolerance:
            errors.append({
                "dims": dims,
                "expected": expected,
                "actual": actual,
                "error_pct": error_pct
            })
    
    error_rate = len(errors) / len(test_cases)
    print(f"\n{'='*60}")
    print(f"BASELINE ACCURACY TEST")
    print(f"{'='*60}")
    print(f"Total test cases: {len(test_cases)}")
    print(f"Errors (>5% deviation): {len(errors)}")
    print(f"Error rate: {error_rate:.1%}")
    print(f"\nDECISION:")
    if error_rate > 0.05:
        print(f"✅ Code execution justified (error rate {error_rate:.1%} > 5%)")
    else:
        print(f"❌ Code execution NOT needed (error rate {error_rate:.1%} < 5%)")
    
    # Store results for future comparison
    with open("baseline_accuracy_results.json", "w") as f:
        json.dump({"error_rate": error_rate, "errors": errors}, f)
```

**Success Criteria**:
- If error rate **> 5%**: Implement code execution (ROI positive)
- If error rate **< 5%**: Current approach is fine (don't over-engineer)

---

### Test 2: JSON Parsing Error Rate
**Question**: How often do structured outputs fail to parse?

```python
# File: backend/tests/test_json_parsing_baseline.py

import pytest
from adk_agents.intake_vision_agent import IntakeVisionAgent
import json

@pytest.mark.asyncio
async def test_json_parsing_error_baseline():
    """
    Measure current JSON parsing failure rate.
    
    Run 100 hazard detections, count parse failures.
    """
    agent = IntakeVisionAgent(gemini_client)
    test_images = load_test_images(count=100)
    
    parse_failures = 0
    parse_successes = 0
    
    for img_bytes in test_images:
        try:
            result = await agent._detect_hazards(img_bytes, "kitchen")
            # Attempt to parse JSON
            json.loads(result["hazards_json"])
            parse_successes += 1
        except json.JSONDecodeError:
            parse_failures += 1
        except Exception as e:
            print(f"Other error: {e}")
    
    failure_rate = parse_failures / (parse_failures + parse_successes)
    
    print(f"\n{'='*60}")
    print(f"JSON PARSING BASELINE")
    print(f"{'='*60}")
    print(f"Total attempts: {parse_failures + parse_successes}")
    print(f"Parse failures: {parse_failures}")
    print(f"Failure rate: {failure_rate:.1%}")
    print(f"\nDECISION:")
    if failure_rate > 0.03:
        print(f"✅ Structured schemas justified (failure rate {failure_rate:.1%} > 3%)")
    else:
        print(f"❌ Structured schemas NOT needed (failure rate {failure_rate:.1%} < 3%)")
```

**Success Criteria**:
- If failure rate **> 3%**: Implement structured schemas
- If failure rate **< 3%**: Current JSON parsing is acceptable

---

### Test 3: Compliance Agent Timeout Rate
**Question**: Do compliance checks actually timeout in production?

```bash
# Query production logs for timeout errors
cd backend
python -c "
from services.execution_metrics_service import ExecutionMetricsService
import pandas as pd

# Get last 1000 compliance agent executions
metrics = ExecutionMetricsService()
executions = metrics.get_agent_metrics('ComplianceLoopAgent', limit=1000)

df = pd.DataFrame(executions)
timeouts = df[df['execution_time_ms'] > 120000]  # 2 minutes

print(f'Total executions: {len(df)}')
print(f'Timeouts (>2min): {len(timeouts)}')
print(f'Timeout rate: {len(timeouts)/len(df):.1%}')

if len(timeouts)/len(df) > 0.10:
    print('✅ Background execution justified (timeout rate >10%)')
else:
    print('❌ Background execution NOT needed (timeout rate <10%)')
"
```

**Success Criteria**:
- If timeout rate **> 10%**: Implement background execution
- If timeout rate **< 10%**: Current approach is fine

---

## Week 2: Decision Framework

### If Tests Show Problems → Implement Fixes (Prioritized)

| Test Result | Priority | Feature | Estimated Effort |
|-------------|----------|---------|------------------|
| Material accuracy < 95% | **P0** | Code execution | 2 days |
| JSON parsing errors > 3% | **P1** | Structured schemas | 1 day |
| Compliance timeouts > 10% | **P2** | Background execution | 5 days |

### If Tests Show No Problems → Focus on Core Value

**Alternative Roadmap**:
1. **Design Studio improvements** (your showcase feature)
   - Better style transfer accuracy
   - More creative controls
   - Faster generation

2. **User-facing features**
   - Save favorite designs
   - Share transformations
   - Mobile-responsive UI

3. **Revenue features**
   - Contractor matching
   - Direct checkout for materials
   - Premium design packs

---

## Validation Metrics

### Before Implementation
- [ ] Material calculation error rate: __%
- [ ] JSON parsing failure rate: __%
- [ ] Compliance timeout rate: __%

### After Implementation (if justified)
- [ ] Material calculation error rate improved to: __%
- [ ] JSON parsing failure rate improved to: __%
- [ ] Compliance timeout rate improved to: __%

### ROI Calculation
```
Cost of implementation: X developer-days
Value delivered: Y% error reduction × Z transactions/month × $W cost per error

ROI = (Value - Cost) / Cost
```

**Example**:
- Code execution: 2 days effort
- Reduces errors from 8% to 1% = 7% improvement
- 1000 transformations/month × 7% × $5 (cost of fixing bad estimate) = $350/month value
- ROI = ($350/month - $1000 one-time) / $1000 = **Breakeven at 3 months**

---

## Recommendation

### ✅ **RUN THESE TESTS FIRST**
Don't implement any Interactions API features until you have data proving they're needed.

### 🚫 **DON'T BUILD**
- Background execution (no evidence of timeouts)
- Long-term memory (premature optimization)
- Server-side state (you already have Firestore)

### 🤔 **MAYBE BUILD** (if tests prove need)
- Code execution (only if error rate > 5%)
- Structured schemas (only if parse failures > 3%)

### 🎯 **FOCUS ON**
- Validating your core value prop (Design Studio)
- Getting more users (marketing/distribution)
- Revenue features (contractor matching, checkout)

---

**Next Steps**:
1. Run validation tests (Week 1)
2. Review results (Week 2)
3. Make data-driven decision to implement or skip
