# Result Validation - Quick Reference

## 🚀 Quick Commands

### Validate Latest Transformation
```powershell
cd backend
python validate_results.py --latest
```

### Validate Specific Session
```powershell
python validate_results.py --session transform_abc123
```

### Validate All Sessions (Batch)
```powershell
python validate_results.py --all
```

### View Accuracy Dashboard
```powershell
python accuracy_dashboard.py
```

### Export HTML Dashboard
```powershell
python accuracy_dashboard.py --export-html dashboard.html
Start-Process dashboard.html
```

### Ground Truth Testing
```powershell
python validate_results.py --file execution_logs/session.jsonl --ground-truth tests/ground_truth.json
```

---

## 📊 What Gets Validated

| Component | Checks | Score Impact |
|-----------|--------|--------------|
| **Dimensions** | Realistic ranges, math consistency, ground truth | 25% |
| **Pricing** | Market rates, math, quantity matching | 25% |
| **Prompts** | Specificity, constraints, measurements | 20% |
| **Flow** | Event sequence, timing, data propagation | 20% |
| **Products** | Retailer links, tutorials, relevance | 10% |

---

## 🎯 Score Ranges

- **90-100%** ✅ Excellent - Production-ready
- **75-89%** 👍 Good - Minor improvements
- **60-74%** ⚠️ Fair - Needs review
- **<60%** ❌ Poor - Requires fixes

---

## 🔍 Sample Output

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
```

---

## 🛠️ Common Fixes

### Issue: Low Prompt Quality Score

**Problem:** Prompt missing measurements or constraints

**Fix:**
```python
# In transformation_service.py
prompt = f"Transform {room_type} to {style} style. "
prompt += f"Preserve EXACT dimensions: {width}m × {length}m × {ceiling_height}m"
```

### Issue: Pricing Out of Range

**Problem:** Material costs don't match market rates

**Fix:**
```python
# In result_validator.py
MATERIAL_PRICE_RANGES = {
    'ceramic_tile_sqft': (2.5, 8.0),  # Update with current CAD prices
    ...
}
```

### Issue: Dimension Math Error

**Problem:** width × length ≠ floor_area

**Fix:**
```python
# Ensure consistent calculation
floor_area_m2 = width_m * length_m
```

---

## 📁 Files

| File | Purpose |
|------|---------|
| `services/result_validator.py` | Validation classes |
| `validate_results.py` | CLI validation tool |
| `accuracy_dashboard.py` | Dashboard generator |
| `tests/ground_truth.json` | Test cases |
| `docs/RESULT_VALIDATION.md` | Full documentation |

---

## 🔗 Integration

### With Execution Logging
```powershell
# Logs automatically created during transformations
ls execution_logs/*.jsonl

# Validate any log file
python validate_results.py --file execution_logs/transform_abc123.jsonl
```

### With ADK Evaluation
```python
# Combine ADK evaluation + result validation
eval_results = await AgentEvaluator.evaluate(...)
report = ResultValidator.validate_session(...)

assert eval_results.score >= 0.8
assert report.overall_score >= 0.75
```

### With Frontend (Real-time)
```typescript
for await (const event of api.transformRoom(...)) {
  if (event.type === 'transformation_complete') {
    console.log(`Quality: ${event.validation.overall_score * 100}%`);
  }
}
```

---

## 📈 Next Steps

1. **Run initial validation**: `python validate_results.py --all`
2. **Review dashboard**: `python accuracy_dashboard.py`
3. **Fix top 3 issues**: Address most common problems
4. **Set quality gates**: Reject score <75%
5. **Monitor trends**: Weekly dashboard exports

---

## 📚 Full Documentation

- **[docs/RESULT_VALIDATION.md](docs/RESULT_VALIDATION.md)** - Complete guide
- **[RESULT_VALIDATION_IMPLEMENTATION.md](RESULT_VALIDATION_IMPLEMENTATION.md)** - Implementation summary
- **[docs/EXECUTION_LOGGING.md](docs/EXECUTION_LOGGING.md)** - Execution logging guide

---

**Last Updated**: December 13, 2025
