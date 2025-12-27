# Result Validation & Accuracy Verification Guide

Complete guide to validating AI-generated results for dimensions, pricing, prompts, products, and overall data quality.

---

## Overview

The **Result Validation Framework** provides comprehensive accuracy verification across all AI-generated outputs:

- **Dimension Extraction**: Verify room measurements are realistic and mathematically consistent
- **Prompt Quality**: Assess AI-generated prompts for specificity, constraints, and clarity
- **Pricing Accuracy**: Validate material costs against market ranges and check math
- **Product Relevance**: Ensure product links and tutorials match the context
- **Flow Integrity**: Verify execution workflow is complete and data propagates correctly

---

## Quick Start

### Validate Latest Session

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
   Generated: 2025-12-13T15:30:00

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

### View Accuracy Dashboard

```powershell
python accuracy_dashboard.py
```

### Export HTML Dashboard

```powershell
python accuracy_dashboard.py --export-html accuracy_dashboard.html
```

Then open `accuracy_dashboard.html` in your browser.

---

## Validation Components

### 1. Dimension Validator

**What It Checks:**
- ✅ Required fields present (width, length, ceiling height, floor area)
- ✅ Values within realistic ranges (2-8m width, 2.4-4m ceiling, etc.)
- ✅ Mathematical consistency (width × length ≈ floor area)
- ✅ Reference object plausibility (doors ~2.1m, counters ~0.9m)
- ✅ Ground truth accuracy (if known dimensions provided)

**Scoring:**
- **1.0 (100%)**: All dimensions valid, within 5% of expected
- **0.8-0.9**: Minor inconsistencies (<15% area difference)
- **0.6-0.7**: Dimensions out of typical ranges but plausible
- **<0.6**: Critical errors (missing fields, impossible values)

**Example:**
```python
from services.result_validator import DimensionValidator

dimensions = {
    'width_m': 4.2,
    'length_m': 3.8,
    'ceiling_height_m': 2.7,
    'floor_area_m2': 16.0
}

result = DimensionValidator.validate(dimensions)

print(f"Score: {result.score:.1%}")
print(f"Valid: {result.is_valid}")
for issue in result.issues:
    print(f"Issue: {issue}")
```

**Ground Truth Comparison:**
```powershell
python validate_results.py --file execution_logs/session_xyz.jsonl --ground-truth tests/ground_truth.json
```

---

### 2. Prompt Quality Validator

**What It Checks:**
- ✅ Prompt length (optimal: 50-500 characters)
- ✅ Style terms present (modern, rustic, coastal, etc.)
- ✅ Dimension preservation constraints ("preserve exact dimensions")
- ✅ Room type mentioned
- ✅ Specific measurements included ("4.2m × 3.8m")
- ✅ Avoids vague terms ("nice", "better", "improve")
- ✅ Contains quality indicators (specific materials, colors, finishes)

**Scoring:**
- **1.0 (100%)**: Highly specific, includes measurements, clear constraints
- **0.8-0.9**: Good specificity, mentions style and room type
- **0.6-0.7**: Basic prompt, missing some context
- **<0.6**: Too vague, missing critical elements

**Example Prompts:**

**❌ Poor (score ~0.5):**
```
Make this kitchen look nicer and more modern
```
Issues: Vague terms, no measurements, no constraints

**✅ Good (score ~0.9):**
```
Transform this 4.2m × 3.8m kitchen to modern style with white shaker cabinets,
quartz countertops, and subway tile backsplash. Preserve exact room dimensions,
window positions, and floor area.
```
Strengths: Specific measurements, clear style, dimension constraints

---

### 3. Pricing Validator

**What It Checks:**
- ✅ Material costs within market ranges (updated regularly)
- ✅ Quantity calculations correct (math checks out)
- ✅ Labor rates reasonable ($30-130/hr CAD depending on trade)
- ✅ Quantities match room dimensions (e.g., flooring ≈ floor area)
- ✅ Required fields present (name, quantity, unit_cost, total_cost)

**Market Price Ranges (CAD):**
| Material | Min | Max | Unit |
|----------|-----|-----|------|
| Ceramic Tile | $2.00 | $8.00 | sq ft |
| Porcelain Tile | $4.00 | $15.00 | sq ft |
| Hardwood Flooring | $5.00 | $20.00 | sq ft |
| Granite Countertop | $40.00 | $100.00 | sq ft |
| Quartz Countertop | $50.00 | $120.00 | sq ft |
| Cabinet (Linear Ft) | $100.00 | $500.00 | linear ft |
| Paint (Gallon) | $30.00 | $80.00 | gallon |

**Scoring:**
- **1.0**: All materials within range, math correct, quantities reasonable
- **0.8-0.9**: Minor warnings (slightly high/low prices but plausible)
- **0.6-0.7**: Some materials outside typical ranges
- **<0.6**: Math errors, unrealistic pricing

**Example:**
```python
from services.result_validator import PricingValidator

cost_estimate = {
    'materials': [
        {
            'name': 'Ceramic Floor Tile (12x12)',
            'quantity': 45.0,
            'unit': 'sq ft',
            'unit_cost_cad': 3.50,
            'total_cost_cad': 157.50
        }
    ],
    'estimated_labor_hours': 16,
    'estimated_labor_cost': 960
}

result = PricingValidator.validate(cost_estimate, dimensions={'floor_area_m2': 15.0})
```

---

### 4. Product Relevance Validator

**What It Checks:**
- ✅ Retailer links provided (Home Depot, Lowe's, Amazon)
- ✅ URLs are valid (start with http/https)
- ✅ Search terms match style and room type
- ✅ Tutorial links present with titles
- ✅ At least 2 DIY tutorials

**Scoring:**
- **1.0**: All 3 retailer links + 2+ tutorials
- **0.7-0.9**: Most links present, relevant search terms
- **0.5-0.6**: Some links missing or generic
- **<0.5**: No valid links

---

### 5. Flow Integrity Validator

**What It Checks:**
- ✅ Required events logged (session_start, llm_prompt, llm_response, image_generation, session_end)
- ✅ Single session ID throughout
- ✅ Timestamps in chronological order
- ✅ No errors in execution log
- ✅ Dimensions extracted and used in prompts
- ✅ Execution time reasonable (<60s)

**Scoring:**
- **1.0**: Complete workflow, no errors, proper data flow
- **0.8-0.9**: All events present, minor timing issues
- **0.6-0.7**: Missing optional events
- **<0.6**: Errors in execution, missing critical events

---

## Usage Examples

### Validate Specific Session

```powershell
python validate_results.py --session transform_abc123
```

### Validate All Sessions (Batch)

```powershell
python validate_results.py --all
```

**Output:**
```
================================================================================
BATCH VALIDATION SUMMARY
================================================================================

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
   • Prompt doesn't include specific measurements
     (12 sessions, 32.4%)
   • Flooring quantity 52.3 sq ft doesn't match floor area 75.6 sq ft
     (8 sessions, 21.6%)
```

### With Ground Truth

```powershell
python validate_results.py --file execution_logs/session.jsonl --ground-truth tests/ground_truth.json
```

**Ground Truth File Format:**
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

---

## Real-Time Validation

Validation runs automatically during transformations. Check the SSE response:

```json
{
  "type": "transformation_complete",
  "transformed_image": "data:image/png;base64,...",
  "validation": {
    "overall_score": 0.87,
    "warnings": [
      "Prompt doesn't include specific measurements"
    ]
  }
}
```

**Frontend Integration:**
```typescript
for await (const event of api.transformRoom(file, 'modern', 'Add plants')) {
  if (event.type === 'transformation_complete') {
    if (event.validation.overall_score < 0.7) {
      showWarning(`Quality score: ${event.validation.overall_score * 100}%`);
    }
  }
}
```

---

## Accuracy Dashboard

### Text Dashboard

```powershell
python accuracy_dashboard.py
```

**Output:**
```
====================================================================================================
                                        ACCURACY DASHBOARD
====================================================================================================

📊 Summary
   Total Sessions: 37
   Generated: 2025-12-13 15:30:00

⭐ Overall Accuracy: 82.5%

📈 Component Scores:
   Dimension Extraction      ████████████████████████████████████░░░░ 85.2%  (min: 72.0%, max: 98.5%)
   Prompt Quality            ████████████████████████████████████████ 88.1%  (min: 65.0%, max: 97.0%)
   Pricing Accuracy          ████████████████████████████████░░░░░░░░ 79.3%  (min: 58.0%, max: 92.0%)
   Product Relevance         ████████████████████████████░░░░░░░░░░░░ 71.5%  (min: 45.0%, max: 95.0%)
   Flow Integrity            ████████████████████████████████████████ 94.8%  (min: 88.0%, max: 100.0%)

📊 Score Distribution:
   Excellent (90-100%)       ███████░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░   8 ( 21.6%)
   Good (75-89%)             ████████████████████████░░░░░░░░░░░░░░░  22 ( 59.5%)
   Fair (60-74%)             ████░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░   5 ( 13.5%)
   Poor (<60%)               ██░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░   2 (  5.4%)
```

### HTML Dashboard

```powershell
python accuracy_dashboard.py --export-html dashboard.html
```

Opens interactive HTML dashboard with:
- **Component Scores**: Visual progress bars
- **Issue Breakdown**: Sortable table of common issues
- **Session Details**: Complete scores for all sessions
- **Color-coded badges**: Green (excellent), Yellow (fair), Red (poor)

---

## Interpreting Scores

### Overall Score

**Weighted average:**
- Dimension Accuracy: 25%
- Prompt Quality: 20%
- Pricing Accuracy: 25%
- Product Relevance: 10%
- Flow Integrity: 20%

### Score Ranges

| Score | Rating | Action |
|-------|--------|--------|
| 90-100% | Excellent | Production-ready, no action needed |
| 75-89% | Good | Minor improvements possible |
| 60-74% | Fair | Review issues, consider tweaks |
| <60% | Poor | Requires investigation and fixes |

---

## Common Issues & Fixes

### Issue: "Prompt doesn't include specific measurements"

**Why it happens:**
Dimension extraction succeeded but prompt generation didn't incorporate them.

**Fix:**
Check `TRANSFORMATION_PROMPT_TEMPLATE` in `transformation_service.py`:
```python
PROMPT = f"""
Transform this {room_type} to {style} style.

STRICT REQUIREMENTS:
1. Preserve EXACT dimensions: {width}m × {length}m × {ceiling_height}m
...
"""
```

### Issue: "Flooring quantity doesn't match floor area"

**Why it happens:**
Material calculation didn't account for room dimensions properly.

**Fix:**
Verify code execution in `DesignStudioAgent`:
```python
floor_area_m2 = width_m * length_m
floor_tiles_needed = math.ceil(floor_area_m2 * 1.1)  # 10% waste
```

### Issue: "Material price seems too low/high"

**Why it happens:**
Pricing data outdated or regional variance.

**Fix:**
Update `MATERIAL_PRICE_RANGES` in `result_validator.py` with current market data.

---

## Integration with Testing

### Pytest Integration

```python
# tests/test_validation.py
import pytest
from services.result_validator import DimensionValidator

def test_dimension_validation():
    dimensions = {
        'width_m': 4.2,
        'length_m': 3.8,
        'ceiling_height_m': 2.7,
        'floor_area_m2': 16.0
    }
    
    result = DimensionValidator.validate(dimensions)
    
    assert result.is_valid
    assert result.score >= 0.8
    assert len(result.issues) == 0
```

### ADK Evaluation Integration

```python
# tests/evaluation/test_agent_evaluation.py
from services.result_validator import ResultValidator

async def test_transformation_accuracy():
    # Run ADK evaluation
    eval_results = await AgentEvaluator.evaluate(agent_module, eval_dataset_file_path)
    
    # Also run validation
    for test_case in test_cases:
        report = ResultValidator.validate_session(test_case.session_data, test_case.execution_log)
        
        # Assert quality thresholds
        assert report.overall_score >= 0.75
        assert report.dimension_accuracy.score >= 0.80
```

---

## Best Practices

1. **Run validation after every transformation**: Catch issues immediately
2. **Set minimum thresholds**: Reject results with score <60%
3. **Track trends over time**: Monitor if accuracy improves/degrades
4. **Update ground truth regularly**: Add new test cases as features evolve
5. **Review common issues weekly**: Prioritize fixes for top 5 issues
6. **Export HTML dashboards for stakeholders**: Share progress with team

---

## API Reference

### ResultValidator.validate_session()

```python
report = ResultValidator.validate_session(
    session_data={
        'session_id': 'transform_abc123',
        'style': 'modern',
        'dimensions': {...},
        'cost_estimate': {...},
        'product_links': {...},
        'tutorial_links': [...]
    },
    execution_log=[...],  # List of events
    ground_truth=None     # Optional known correct values
)

# Access results
print(f"Overall: {report.overall_score:.1%}")
print(f"Dimension: {report.dimension_accuracy.score:.1%}")
print(f"Issues: {report.critical_issues}")
print(f"Recommendations: {report.recommendations}")
```

### Individual Validators

```python
from services.result_validator import (
    DimensionValidator,
    PromptQualityValidator,
    PricingValidator,
    ProductRelevanceValidator,
    FlowIntegrityValidator
)

# Validate dimensions
dim_result = DimensionValidator.validate(dimensions, ground_truth=known_dims)

# Validate prompt
prompt_result = PromptQualityValidator.validate(prompt, context={'style': 'modern'})

# Validate pricing
price_result = PricingValidator.validate(cost_estimate, dimensions=dims)

# Validate products
product_result = ProductRelevanceValidator.validate(products, context={'style': 'modern'})

# Validate flow
flow_result = FlowIntegrityValidator.validate(execution_log)
```

---

## Troubleshooting

### "No execution logs found"

```powershell
# Check if logs directory exists
ls execution_logs/

# Run a transformation first
python -m pytest tests/test_studio_endpoint.py
```

### "Validation fails but results look good"

- Review `MATERIAL_PRICE_RANGES` - may need regional updates
- Check `DIMENSION_RANGES` - adjust for your market
- Lower thresholds in `validate_session()` if needed

### "HTML dashboard won't open"

```powershell
# Check file path
python accuracy_dashboard.py --export-html C:\path\to\dashboard.html

# Open manually
Start-Process "C:\path\to\dashboard.html"
```

---

## Next Steps

1. **Run initial validation**: `python validate_results.py --all`
2. **Review accuracy dashboard**: `python accuracy_dashboard.py`
3. **Fix top 3 issues**: Address most common problems
4. **Set quality gates**: Reject transformations with score <75%
5. **Add ground truth tests**: Create test cases for each room type
6. **Monitor trends**: Run weekly dashboards to track improvements

---

**Last Updated**: December 13, 2025  
**Version**: 1.0
