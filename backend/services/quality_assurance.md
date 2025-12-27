"""
Quality Assurance: Enhanced prompt strategies without compromising speed

This module demonstrates how to improve output quality through:

1. Enhanced prompts from PromptLibrary (few-shot examples, chain-of-thought)
2. Response validation against expected schemas
3. Self-consistency checks for critical data (run multiple times, vote)
4. Grounding validation (ensure sources are cited)
   """

Quality improvements that DON'T slow down execution:

- ✅ Better prompts (PromptLibrary)
- ✅ Response validation
- ✅ Grounding checks

Quality improvements that MAY slow down (but worth it for critical tasks):

- ⚠️ Self-consistency (run same prompt 3x, vote on results)
- ⚠️ Chain-of-thought reasoning (adds thinking steps)

## Implementation Strategy

For Cost Estimator:

1. Use enhanced grounding prompt from PromptLibrary for materials research
2. Add validation to ensure materials have real prices (not placeholders)
3. For critical pricing, optionally use self-consistency (3 searches, vote)

This maintains speed while IMPROVING quality!
