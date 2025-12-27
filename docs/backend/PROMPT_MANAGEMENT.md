# Prompt Management System

## Overview

The unified prompt configuration system centralizes all AI prompts used across HomeView AI into a single, maintainable source of truth: **`backend/config/prompts_config.py`**.

## Benefits

✅ **Single Source of Truth**: All prompts in one location  
✅ **Easy Maintenance**: Edit once, affect all services  
✅ **Version Control**: Track prompt changes with git  
✅ **Type Safety**: Python dataclasses prevent typos  
✅ **Metadata**: Store model, temperature, max_tokens with prompts  
✅ **Testing**: Easy A/B testing of prompt variations  

---

## Architecture

### Core Components

```python
# 1. PromptTemplate - Base class for all prompts
@dataclass
class PromptTemplate:
    template: str           # The actual prompt text
    description: str        # What this prompt does
    model: str             # Gemini model to use
    temperature: float     # 0.0-1.0 creativity
    max_tokens: int        # Optional token limit
    
    def format(**kwargs) -> str:
        """Format with variables"""

# 2. Category Classes - Organize prompts by agent/service
class IntakeVisionPrompts:
    dimension_extraction = PromptTemplate(...)
    hazard_detection = PromptTemplate(...)
    
class VisualTransformationPrompts:
    transformation_base = PromptTemplate(...)
    image_analysis = PromptTemplate(...)

# 3. PromptsConfig - Main interface
class PromptsConfig:
    def __init__(self):
        self.intake_vision = IntakeVisionPrompts()
        self.visual_transformation = VisualTransformationPrompts()
        # ... other categories
    
    def get_prompt(category, name, **kwargs):
        """Universal getter"""

# 4. Global Singleton
PROMPTS = PromptsConfig()
```

### Prompt Categories

| Category | Purpose | Prompts |
|----------|---------|---------|
| **intake_vision** | Room analysis | dimension_extraction, hazard_detection, condition_assessment |
| **visual_transformation** | Image generation | transformation_base, dimension_lock, camera_position, lighting, image_analysis |
| **compliance** | Building codes | code_search_query, code_validation |
| **cost_estimation** | Pricing | material_calculation, pricing_validation |
| **product_sourcing** | Recommendations | product_search_query, tutorial_recommendations |
| **validation** | Quality checks | dimension_accuracy_check |

---

## Usage Guide

### Basic Usage

```python
from config.prompts_config import PROMPTS

# Get formatted prompt
prompt = PROMPTS.intake_vision.dimension_extraction.format(
    room_type="kitchen",
    project_type="kitchen renovation"
)

# Send to Gemini
response = await gemini_client.generate_content(
    prompt,
    generation_config={
        "temperature": PROMPTS.intake_vision.dimension_extraction.temperature,
        "max_output_tokens": PROMPTS.intake_vision.dimension_extraction.max_tokens
    }
)
```

### Using the Universal Getter

```python
# Alternative: Universal getter method
prompt = PROMPTS.get_prompt(
    category='intake_vision',
    name='dimension_extraction',
    room_type='kitchen',
    project_type='kitchen renovation'
)
```

### Agent Integration Example

**Before** (embedded prompt in agent):
```python
class IntakeVisionAgent:
    async def analyze_dimensions(self, image, room_type):
        # 50+ lines of embedded prompt code
        prompt = f"""
        You are a Precision Measurement Specialist...
        [long prompt text here]
        """
        response = await self.client.generate_content(prompt)
```

**After** (using centralized config):
```python
from config.prompts_config import PROMPTS

class IntakeVisionAgent:
    async def analyze_dimensions(self, image, room_type):
        # Clean, maintainable code
        prompt = PROMPTS.intake_vision.dimension_extraction.format(
            room_type=room_type,
            project_type=self.project_type
        )
        
        config = {
            "temperature": PROMPTS.intake_vision.dimension_extraction.temperature,
        }
        
        response = await self.client.generate_content(prompt, generation_config=config)
```

### Dynamic Prompt Composition

For complex prompts built from multiple parts:

```python
from config.prompts_config import PROMPTS

# Build transformation prompt from components
dimension_lock = PROMPTS.visual_transformation.dimension_lock_template.format(
    width_m=4.2,
    length_m=3.5,
    ceiling_height_m=2.7,
    area_sqm=14.7
)

camera = PROMPTS.visual_transformation.camera_position_standard.format()

lighting = PROMPTS.visual_transformation.lighting_natural_day.format()

# Combine into final prompt
full_prompt = PROMPTS.visual_transformation.transformation_base.format(
    dimension_lock=dimension_lock,
    camera_position=camera,
    preserve_items="- Existing cabinets\n- Window positions",
    change_items="- Floor to hardwood\n- Walls to white paint",
    style_name="Modern",
    lighting_requirements=lighting
)
```

---

## Prompt Metadata

Each `PromptTemplate` includes:

- **`description`**: What the prompt does (for documentation)
- **`model`**: Recommended Gemini model (`gemini-2.5-flash-flash`, etc.)
- **`temperature`**: Creativity level (0.0-1.0)
  - `0.1-0.2`: Deterministic (dimensions, code compliance)
  - `0.3-0.4`: Balanced (image analysis, cost estimation)
  - `0.5-0.7`: Creative (design generation)
- **`max_tokens`**: Optional output limit

### Temperature Guidelines

| Task Type | Temperature | Examples |
|-----------|-------------|----------|
| **Measurement** | 0.1-0.2 | Dimension extraction, code validation |
| **Analysis** | 0.2-0.3 | Image analysis, hazard detection |
| **Generation** | 0.3-0.4 | Transformation, material selection |
| **Creative** | 0.5-0.7 | Design ideas, style recommendations |

---

## Adding New Prompts

### Step 1: Choose Category

Decide which category the prompt belongs to:
- Existing category? Add to that class
- New functionality? Create new category class

### Step 2: Create PromptTemplate

```python
class MyNewPrompts:
    my_new_prompt = PromptTemplate(
        description="What this prompt does",
        model="gemini-2.5-flash-flash",
        temperature=0.3,
        template="""
Your prompt text here with {variables}.

Use placeholders like {room_type} for dynamic content.
"""
    )
```

### Step 3: Add to PromptsConfig

```python
class PromptsConfig:
    def __init__(self):
        # ... existing categories
        self.my_new_category = MyNewPrompts()
```

### Step 4: Update Documentation

Add to this file's category table and usage examples.

---

## Best Practices

### 1. Variable Naming

Use consistent, descriptive variable names:
```python
# Good
{room_type}, {project_type}, {width_m}, {ceiling_height_m}

# Avoid
{rt}, {type}, {w}, {h}
```

### 2. Prompt Structure

Follow this standard structure for analysis prompts:

```
[ROLE DEFINITION]
You are a [specific expert role]...

[TASK]
**TASK**: [What to do]

[CONTEXT/DATA]
**PROJECT DETAILS**:
{provided_data}

[INSTRUCTIONS]
**PROCESS**:
1. Step one
2. Step two

[OUTPUT FORMAT]
**OUTPUT**: JSON format
```json
{
  ...
}
```
```

### 3. JSON Output Schemas

Always include clear JSON schemas in prompts:
- Use triple backticks for code blocks
- Include type hints (string, number, boolean)
- Provide example values
- Document all fields

### 4. Testing Prompts

After adding/modifying a prompt:

```python
# Test in isolation
from config.prompts_config import PROMPTS

prompt = PROMPTS.my_category.my_prompt.format(
    variable="test value"
)

print(prompt)  # Verify formatting
```

---

## Migrating Existing Code

### Migration Checklist

- [ ] 1. Identify all embedded prompts in agent/service
- [ ] 2. Extract to `prompts_config.py` with proper categorization
- [ ] 3. Add metadata (description, model, temperature)
- [ ] 4. Replace embedded strings with `PROMPTS.category.name.format(...)`
- [ ] 5. Test agent behavior unchanged
- [ ] 6. Remove old prompt code
- [ ] 7. Update tests to use centralized prompts

### Example Migration

**File**: `backend/adk_agents/intake_vision_agent.py`

**Before**:
```python
async def _detect_hazards(self, image_bytes):
    prompt = """
    You are a Certified Home Inspector (ASHI standards)...
    [50 lines of embedded prompt]
    """
    response = await self.client.generate_content([prompt, image])
```

**After**:
```python
from config.prompts_config import PROMPTS

async def _detect_hazards(self, image_bytes):
    prompt = PROMPTS.intake_vision.hazard_detection.format(
        project_type=self.project_type
    )
    
    response = await self.client.generate_content(
        [prompt, image],
        generation_config={
            "temperature": PROMPTS.intake_vision.hazard_detection.temperature
        }
    )
```

**Benefits**:
- 3 lines vs 50+ lines
- Prompt reusable across agents
- Temperature centrally managed
- Easy to test different prompt versions

---

## Version Control

### Tracking Changes

All prompt changes are version controlled via git:

```bash
# See prompt history
git log -p backend/config/prompts_config.py

# Compare versions
git diff HEAD~1 backend/config/prompts_config.py

# Revert to previous version
git checkout HEAD~1 backend/config/prompts_config.py
```

### Prompt Versioning Strategy

For major prompt changes, consider versioning:

```python
class IntakeVisionPrompts:
    # Current production version
    dimension_extraction = PromptTemplate(...)
    
    # Experimental version for A/B testing
    dimension_extraction_v2 = PromptTemplate(...)
```

Switch between versions easily:
```python
# Use v2 for testing
prompt_version = "dimension_extraction_v2" if USE_EXPERIMENTAL else "dimension_extraction"
prompt = getattr(PROMPTS.intake_vision, prompt_version).format(...)
```

---

## A/B Testing

Test prompt variations to optimize results:

```python
import random
from config.prompts_config import PROMPTS

# Define variants
variants = {
    "control": PROMPTS.intake_vision.dimension_extraction,
    "variant_a": PROMPTS.intake_vision.dimension_extraction_v2
}

# Random assignment
variant = random.choice(list(variants.keys()))
prompt_template = variants[variant]

# Track which variant was used
log_ab_test(
    session_id=session_id,
    test_name="dimension_extraction",
    variant=variant
)

# Use the prompt
prompt = prompt_template.format(room_type=room_type)
result = await agent.analyze(prompt)

# Record results for analysis
log_ab_result(
    session_id=session_id,
    variant=variant,
    accuracy_score=result.confidence,
    execution_time=duration
)
```

---

## Troubleshooting

### Missing Variable Error

**Error**: `KeyError: 'room_type'`

**Cause**: Template expects `{room_type}` but you didn't provide it.

**Fix**:
```python
# Check template source for required variables
print(PROMPTS.intake_vision.dimension_extraction.template)

# Provide all variables
prompt = PROMPTS.intake_vision.dimension_extraction.format(
    room_type="kitchen",
    project_type="kitchen renovation"  # Don't forget this!
)
```

### Prompt Not Found

**Error**: `AttributeError: 'IntakeVisionPrompts' object has no attribute 'my_prompt'`

**Cause**: Typo or prompt doesn't exist.

**Fix**: Check spelling and available prompts:
```python
from config.prompts_config import PROMPTS

# List all prompts in category
print(dir(PROMPTS.intake_vision))
```

### Temperature Not Applied

**Issue**: Model using default temperature instead of configured.

**Fix**: Explicitly pass temperature:
```python
response = await client.generate_content(
    prompt,
    generation_config={
        "temperature": PROMPTS.category.prompt_name.temperature
    }
)
```

---

## Performance Optimization

### Context Caching

Use ADK context caching with centralized prompts:

```python
from google.ai.generativelanguage_v1beta import CachedContent
from config.prompts_config import PROMPTS

# Create cached context
base_prompt = PROMPTS.intake_vision.dimension_extraction.format(
    room_type="kitchen",
    project_type="kitchen renovation"
)

cached_content = CachedContent.create(
    model="gemini-2.5-flash-flash",
    contents=[base_prompt, image],
    ttl="3600s"  # 1 hour cache
)

# Reuse cache for multiple queries (97% cost reduction!)
for i in range(100):
    response = await client.generate_content(
        ["additional query"],
        cached_content=cached_content.name
    )
```

### Prompt Compression

For very long prompts, consider:
- Remove unnecessary whitespace
- Use abbreviations consistently
- Extract repeated patterns into variables

---

## API Reference

### PromptTemplate

```python
@dataclass
class PromptTemplate:
    template: str
    description: str
    model: str = "gemini-2.5-flash-flash"
    temperature: float = 0.3
    max_tokens: Optional[int] = None
    
    def format(**kwargs) -> str:
        """Format template with variables"""
```

### PromptsConfig

```python
class PromptsConfig:
    # Categories
    intake_vision: IntakeVisionPrompts
    visual_transformation: VisualTransformationPrompts
    compliance: CompliancePrompts
    cost_estimation: CostEstimationPrompts
    product_sourcing: ProductSourcingPrompts
    validation: ValidationPrompts
    
    def get_prompt(category: str, name: str, **kwargs) -> str:
        """Universal getter for any prompt"""
```

### Global Instance

```python
from config.prompts_config import PROMPTS

# PROMPTS is a singleton instance of PromptsConfig
# Use this throughout the codebase
```

---

## Complete Example

End-to-end example using centralized prompts:

```python
from config.prompts_config import PROMPTS
import google.generativeai as genai

class IntakeVisionAgent:
    def __init__(self, gemini_client):
        self.client = gemini_client
    
    async def analyze_room(self, image_bytes, room_type, project_type):
        """Complete room analysis using centralized prompts"""
        
        results = {}
        
        # 1. Extract dimensions
        dim_prompt = PROMPTS.intake_vision.dimension_extraction.format(
            room_type=room_type,
            project_type=project_type
        )
        
        dim_response = await self.client.generate_content(
            [dim_prompt, image_bytes],
            generation_config={
                "temperature": PROMPTS.intake_vision.dimension_extraction.temperature
            }
        )
        results['dimensions'] = parse_json(dim_response.text)
        
        # 2. Detect hazards
        hazard_prompt = PROMPTS.intake_vision.hazard_detection.format(
            project_type=project_type
        )
        
        hazard_response = await self.client.generate_content(
            [hazard_prompt, image_bytes],
            generation_config={
                "temperature": PROMPTS.intake_vision.hazard_detection.temperature
            }
        )
        results['hazards'] = parse_json(hazard_response.text)
        
        # 3. Assess condition
        condition_prompt = PROMPTS.intake_vision.condition_assessment.format(
            room_type=room_type
        )
        
        condition_response = await self.client.generate_content(
            [condition_prompt, image_bytes],
            generation_config={
                "temperature": PROMPTS.intake_vision.condition_assessment.temperature
            }
        )
        results['condition'] = parse_json(condition_response.text)
        
        return results

# Usage
agent = IntakeVisionAgent(gemini_client)
analysis = await agent.analyze_room(
    image_bytes=room_photo,
    room_type="kitchen",
    project_type="kitchen renovation"
)
```

---

## Resources

- **Source Code**: `backend/config/prompts_config.py`
- **Migration Guide**: See "Migrating Existing Code" section above
- **API Docs**: See "API Reference" section above

---

**Last Updated**: December 13, 2025  
**Version**: 1.0
