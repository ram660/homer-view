# Unified Context-Aware Chat Architecture

## Overview

HomeView AI now uses a **unified, context-aware architecture** that maintains conversation continuity and provides intelligent, multimodal responses across all user interactions.

## Key Improvements

### 1. **Unified System Prompt** (`prompt_configs/unified_system_prompt.py`)

**Before**: Each handler had its own isolated prompt, leading to inconsistent personality and capabilities.

**After**: Single source of truth defining:
- Core identity and personality
- Complete capability set
- Response structure standards
- Conversation context handling rules
- Visual content generation guidelines
- Professional recommendation criteria

**Benefits**:
- Consistent assistant personality across all interactions
- Better understanding of multimodal capabilities
- Clear guidelines for when to generate images vs. text
- Standardized safety-first approach

### 2. **Context-Aware Response Generation**

**Before**: Handlers treated each message in isolation, ignoring conversation history.

**After**: All responses use `get_system_prompt_with_context()` which includes:
- Recent conversation history (last 10 messages)
- User's location for local codes/pricing
- Current task being performed
- References to previous products, processes, and preferences

**Benefits**:
- Understands "this product", "that process", "compare with competitors"
- No need for users to repeat information
- Natural conversation flow
- Better follow-up question handling

### 3. **Enhanced Product Comparison**

**Before**: When user said "compare this product with competitors", system asked for more information.

**After**: `_handle_product_comparison()` now:
1. Searches last 5 messages for product URLs
2. Automatically extracts product information
3. Uses `sourcing_agent.multi_url_comparison()` for detailed analysis
4. Provides pricing, reviews, availability, and recommendations

**Example Flow**:
```
User: https://www.homedepot.com/p/Glacier-Bay-Constructor-Faucet...
AI: [Analyzes product, provides installation guide]

User: compare this product with other competitors in pricing
AI: 🔍 Product Comparison
    
    I found 1 product from your conversation...
    [Detailed comparison with alternatives]
```

### 4. **Infographic Generation from Context**

**Before**: System couldn't generate infographics for previously discussed processes.

**After**: `_handle_infographic_generation()` now:
1. Detects infographic requests ("create an infographic", "visualize this")
2. Searches recent assistant messages for process/guide content
3. Extracts steps, safety warnings, tools using Gemini
4. Generates professional infographic using `gemini-2.5-flash-image`

**Example Flow**:
```
User: [Asks about faucet installation]
AI: [Provides detailed step-by-step guide]

User: create an infographic image for this process
AI: 🎨 Creating your infographic...
    [Generates visual step-by-step diagram]
```

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────────┐
│                    Chat Router (FastAPI)                     │
│                  /chat/stream endpoint                       │
└────────────────────────┬────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────┐
│                   ChatService.process_multimodal_message     │
│                                                              │
│  ┌────────────────────────────────────────────────────┐    │
│  │  Unified System Prompt (unified_system_prompt.py)  │    │
│  │  - Core identity & personality                     │    │
│  │  - Conversation history integration                │    │
│  │  - Multimodal capabilities                         │    │
│  └────────────────────────────────────────────────────┘    │
│                                                              │
│  Priority-Based Intent Detection (with context):            │
│  ├─ 1. YouTube Tutorial URLs                                │
│  ├─ 2. Troubleshooting & Repair                             │
│  ├─ 3. Contractor Work Verification                         │
│  ├─ 4. Warranty & Model Lookup                              │
│  ├─ 5. Material Calculations                                │
│  ├─ 6. Building Code Guidance                               │
│  ├─ 7. Before/After Comparisons                             │
│  ├─ 7.5. Infographic Generation (NEW - context-aware)       │
│  ├─ 8. Product Comparison (ENHANCED - uses history)         │
│  ├─ 9. Product URL Analysis                                 │
│  └─ 10. Contextual Response (uses unified prompt)           │
└────────────────────────┬────────────────────────────────────┘
                         │
         ┌───────────────┼───────────────┐
         ▼               ▼               ▼
┌─────────────┐  ┌─────────────┐  ┌──────────────┐
│  Gemini AI  │  │  Sourcing   │  │    Search    │
│   Models    │  │   Agent     │  │  Grounding   │
│             │  │             │  │   Service    │
│ - 2.5-flash │  │ - Product   │  │              │
│ - 2.5-flash │  │   Analysis  │  │ - Real-time  │
│   -image    │  │ - Multi-URL │  │   product    │
│             │  │   Compare   │  │   data       │
└─────────────┘  └─────────────┘  └──────────────┘
```

## Session & Context Management

### Session Structure (`models/session.py`)
```python
class ProjectSession:
    session_id: str
    messages: List[Message]  # Full conversation history
    state: ProjectState      # Project tracking
    guide_data: Dict         # Generated guides
    reference_images: List   # Uploaded images
```

### Context Building (`_build_context()`)
- Extracts last 10 messages from session
- Formats as conversation history
- Includes user and assistant messages
- Preserves chronological order

### Context Usage
All handlers now receive and use session context:
- `_handle_contextual_response(message, images, session)`
- `_handle_product_comparison(message, images, session)`
- `_handle_infographic_generation(message, session)`

## Response Types

### 1. Text Responses
- Uses unified system prompt
- Includes conversation context
- Follows standard structure (Safety → Diagnosis → Steps → Materials → Cost)

### 2. Image Generation
- Infographics for processes
- Before/after transformations
- Room design visualizations
- Safety diagrams

### 3. Structured Data
- Product comparisons with pricing
- Material calculations
- Cost estimates
- Building code requirements

### 4. Interactive Elements
- Recommendation buttons for next steps
- Progressive disclosure
- Follow-up suggestions

## Best Practices

### For Adding New Handlers

1. **Always use unified system prompt**:
```python
from prompt_configs.unified_system_prompt import get_system_prompt_with_context

system_prompt = get_system_prompt_with_context(
    conversation_history=self._build_context(session),
    location=settings.default_location,
    current_task="Your specific task description"
)
```

2. **Check conversation history for context**:
```python
if session and session.messages:
    for msg in session.messages[-5:]:
        if msg.role == "user":
            # Extract relevant information
```

3. **Provide visual aids when appropriate**:
- Step-by-step processes → Infographic
- Product comparisons → Comparison chart
- Room changes → Before/after visualization

4. **Offer next steps**:
```python
yield {
    "type": "recommendation_buttons",
    "title": "What would you like to do next?",
    "buttons": [...]
}
```

## Testing Context Awareness

### Test Case 1: Product Comparison
```
1. User shares product URL
2. AI analyzes product
3. User: "compare with competitors"
4. ✅ AI should find URL from step 1 and compare
```

### Test Case 2: Infographic Generation
```
1. User asks about installation process
2. AI provides detailed steps
3. User: "create an infographic for this"
4. ✅ AI should extract steps from step 2 and generate image
```

### Test Case 3: Follow-up Questions
```
1. User: "How do I install a faucet?"
2. AI: [Detailed guide]
3. User: "What tools do I need?"
4. ✅ AI should reference the faucet installation from step 1
```

## Future Enhancements

1. **Semantic Search**: Use embeddings to find relevant past conversations
2. **Project State Tracking**: Remember materials purchased, steps completed
3. **Multi-Session Memory**: Recall user preferences across sessions
4. **Proactive Suggestions**: Anticipate next steps based on project phase

