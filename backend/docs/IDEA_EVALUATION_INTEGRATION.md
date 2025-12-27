# Idea Generation & Evaluation Service - Integration Guide

## Overview

The Idea Evaluation Service provides multi-alternative decision analysis using weighted decision matrices. It generates 3-5 project concepts and ranks them based on user segment priorities.

## Components Created

### 1. `prompts/idea_generation.py`

Comprehensive prompt library containing:

- **User Segments**: DIY_ENTHUSIAST, HOMEOWNER, CONTRACTOR with distinct weights
- **Evaluation Criteria**: 7 criteria (cost, ROI, achievability, disruption, permit complexity, longevity, aesthetic impact)
- **Ideation Triggers**: 5 concept generation triggers
- **Stage-Gate Framework**: 5-gate project execution framework
- **Prompt Functions**: Helper functions to generate structured prompts

### 2. `services/idea_evaluation_service.py`

Core evaluation service with:

- **Concept Generation**: AI-powered multi-concept ideation
- **Weighted Scoring**: Decision matrix with segment-specific weights
- **Ranking & Recommendation**: Intelligent tiebreaker logic
- **Budget Filtering**: Filter/flag concepts exceeding budget
- **Stage-Gate Customization**: Tailored execution plan per concept
- **User Segment Detection**: Auto-detect from query text

## Integration Examples

### Option A: Enhance Design Ideas Service (RECOMMENDED)

```python
# In design_ideas_service.py

from services.idea_evaluation_service import idea_evaluation_service

async def generate_design_ideas(
    self,
    space_description: str,
    image_bytes: Optional[bytes] = None,
    budget_range: Optional[Dict[str, float]] = None,
    priorities: Optional[List[str]] = None,
    diy_capability: Optional[str] = None,
    timeline: Optional[str] = None,
    use_evaluation_matrix: bool = True  # NEW FLAG
) -> Dict[str, Any]:

    # Existing analysis...
    current_analysis = await self._analyze_current_space(description, image_bytes)

    if use_evaluation_matrix:
        # NEW: Use evaluation service
        user_segment = idea_evaluation_service.detect_user_segment(space_description)

        evaluation_result = await idea_evaluation_service.generate_and_evaluate_concepts(
            space_description=space_description,
            user_segment=user_segment,
            num_concepts=4,
            image_analysis=str(current_analysis),
            budget_constraint=budget_range.get('max') if budget_range else None
        )

        # Merge with existing flow
        return {
            "current_analysis": current_analysis,
            "idea_evaluation": evaluation_result,  # NEW
            "design_options": evaluation_result['project_concepts'],
            "recommended_option": evaluation_result['recommended_concept'],
            # ... rest of existing response
        }
    else:
        # Fall back to existing logic
        options = await self._generate_design_options(...)
        # ... existing code
```

## Performance Notes

- **Target Speed**: <5 seconds total
- **Token Budget**: ~1500-2000 tokens per full cycle
