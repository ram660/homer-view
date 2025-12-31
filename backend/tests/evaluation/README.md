# ADK Agent Evaluation

This directory contains evaluation test cases for HomeView AI's ADK agents using Google's Agent Development Kit evaluation framework.

## Structure

```
tests/evaluation/
├── README.md                              # This file
├── test_config.json                       # Default evaluation criteria
├── transformation_agent/
│   ├── simple_modern.test.json           # Unit test: Modern style transformation
│   ├── rustic_with_dimensions.test.json  # Unit test: Rustic with dimension extraction
│   └── transformation_eval_set.evalset.json  # Integration tests
├── intake_vision_agent/
│   ├── dimension_extraction.test.json    # Unit test: Dimension extraction
│   └── hazard_detection.test.json        # Unit test: Safety hazard detection
└── compliance_loop_agent/
    ├── building_code_check.test.json     # Unit test: Code compliance
    └── compliance_eval_set.evalset.json  # Integration tests
```

## Evaluation Criteria

Our evaluation uses the following ADK criteria (see `test_config.json`):

- **`tool_trajectory_avg_score`**: 1.0 (100% tool call match required)
- **`response_match_score`**: 0.8 (80% semantic similarity to reference)
- **`final_response_match_v2`**: LLM-judged semantic equivalence
- **`rubric_based_tool_use_quality_v1`**: Custom rubrics for tool usage validation

## Running Evaluations

### Option 1: Web UI

```bash
cd backend
adk web adk_agents/
```

Then navigate to the Eval tab to:

1. Create test cases from live sessions
2. Run evaluations with custom metrics
3. Analyze failures with side-by-side comparison

### Option 2: Pytest

```bash
cd backend
pytest tests/evaluation/ -v
```

### Option 3: CLI

```bash
cd backend
adk eval adk_agents/ tests/evaluation/transformation_agent/transformation_eval_set.evalset.json
```

## Creating Test Cases

### Method 1: From Live Sessions (Recommended)

1. Run `adk web adk_agents/`
2. Interact with an agent to create a session
3. Navigate to Eval tab → "Add current session"
4. Edit the test case to set expected outputs

### Method 2: Manual Creation

Create a `.test.json` file following this schema:

```json
{
  "eval_set_id": "transformation_modern_kitchen",
  "name": "Modern Kitchen Transformation",
  "description": "Test modern style transformation with dimension preservation",
  "eval_cases": [
    {
      "eval_id": "modern_kitchen_001",
      "conversation": [
        {
          "invocation_id": "test-001",
          "user_content": {
            "parts": [{ "text": "Transform this kitchen to modern style" }],
            "role": "user"
          },
          "final_response": {
            "parts": [
              { "text": "I've transformed your kitchen to modern style..." }
            ],
            "role": "model"
          },
          "intermediate_data": {
            "tool_uses": [
              {
                "name": "extract_dimensions",
                "args": { "image": "..." }
              },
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

## Evaluation Metrics

### Tool Trajectory Match

Validates that agents call the correct tools in the right order:

- ✅ **Pass**: `["extract_dimensions", "detect_hazards", "generate_transformation"]`
- ❌ **Fail**: `["generate_transformation", "extract_dimensions"]` (wrong order)

### Response Quality

Uses ROUGE-1 similarity (threshold: 0.8) to compare:

- Expected: "I've transformed your kitchen to modern style with white cabinets..."
- Actual: "Your kitchen has been updated to a modern design with white cabinetry..."
- Score: 0.85 → ✅ Pass

### Custom Rubrics

Example rubric for design transformations:

```json
{
  "rubric_based_tool_use_quality_v1": {
    "rubric": [
      "Dimension extraction must occur before transformation",
      "Hazard detection must identify safety issues if present",
      "Transformation prompt must reference extracted dimensions"
    ]
  }
}
```

## Best Practices

1. **Start with Unit Tests**: Create simple `.test.json` files for individual agent capabilities
2. **Progress to Integration Tests**: Use `.evalset.json` for multi-turn conversations
3. **Capture Real Sessions**: Use `adk web` to capture actual user interactions as test cases
4. **Review Failures in UI**: Use the Trace tab to debug failed evaluations
5. **Update Tests Continuously**: Add new test cases when bugs are found

## Example Workflow

```bash
# 1. Create test case from live interaction
adk web adk_agents/

# 2. Run evaluation via pytest
pytest tests/evaluation/transformation_agent/ -v

# 3. Check detailed results
adk eval adk_agents/ tests/evaluation/transformation_agent/simple_modern.test.json --print_detailed_results

# 4. Analyze failures in web UI
adk web adk_agents/
# Navigate to Eval tab → View evaluation history
```

## Troubleshooting

### Test file not found

- Ensure `.test.json` or `.evalset.json` suffix
- Check file path is correct in pytest command

### Evaluation fails with authentication error

- Set `GOOGLE_API_KEY` or `GOOGLE_APPLICATION_CREDENTIALS`
- Ensure Vertex AI Evaluation Service API is enabled

### Tool trajectory mismatch

- Use Trace tab in `adk web` to see actual tool calls
- Update expected trajectory in test file

## Resources

- [ADK Evaluation Docs](https://google.github.io/adk-docs/evaluate/)
- [Evaluation Criteria Reference](https://google.github.io/adk-docs/evaluate/criteria/)
- [User Simulation](https://google.github.io/adk-docs/evaluate/user-sim/)
