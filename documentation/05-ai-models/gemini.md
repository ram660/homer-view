# Gemini 2.5 Flash Integration

**Model**: Gemini 2.5 Flash (Google)  
**Status**: ✅ In Production  
**Purpose**: Chat, analysis, reasoning, cost estimation

---

## Overview

Gemini 2.5 Flash is our primary AI model for conversational interactions, project analysis, and reasoning tasks.

### Why Gemini 2.5 Flash?

**Strengths**:
- ✅ Fast response times (< 2 seconds)
- ✅ Large context window (1M tokens)
- ✅ Multimodal (text + images)
- ✅ Search grounding capability
- ✅ Cost-effective ($0.075 per 1M input tokens)
- ✅ JSON mode for structured outputs

**Use Cases**:
- Chat conversations
- Project analysis
- Cost estimation
- Material calculations
- Design recommendations
- Building code guidance

---

## Integration Details

### API Configuration

```python
import google.generativeai as genai

# Configure API
genai.configure(api_key=os.getenv('GEMINI_API_KEY'))

# Create model
model = genai.GenerativeModel(
    model_name='gemini-2.5-flash',
    generation_config={
        'temperature': 0.7,        # Balance creativity and consistency
        'top_p': 0.95,             # Nucleus sampling
        'top_k': 40,               # Top-k sampling
        'max_output_tokens': 8192, # Maximum response length
    },
    safety_settings={
        'HARM_CATEGORY_HARASSMENT': 'BLOCK_NONE',
        'HARM_CATEGORY_HATE_SPEECH': 'BLOCK_NONE',
        'HARM_CATEGORY_SEXUALLY_EXPLICIT': 'BLOCK_NONE',
        'HARM_CATEGORY_DANGEROUS_CONTENT': 'BLOCK_NONE',
    }
)
```

---

### System Prompt

```python
SYSTEM_PROMPT = """You are HomeView AI, an expert home improvement advisor.

Your role:
- Help homeowners plan renovation projects
- Provide accurate cost estimates
- Calculate materials needed
- Suggest design ideas
- Explain building codes and permits
- Recommend contractors and products

Your personality:
- Friendly and approachable
- Knowledgeable but not condescending
- Honest about limitations
- Practical and budget-conscious

Guidelines:
- Always ask clarifying questions
- Provide ranges for costs (low-high)
- Recommend getting professional quotes
- Warn about safety issues
- Suggest permits when needed
- Be realistic about DIY vs. professional work

Current date: {current_date}
"""
```

---

### Chat Implementation

```python
async def chat(user_message: str, conversation_history: list) -> str:
    """
    Send message to Gemini and get response
    
    Args:
        user_message: User's message
        conversation_history: Previous messages in conversation
        
    Returns:
        AI response
    """
    # Build conversation context
    messages = [
        {'role': 'user', 'parts': [SYSTEM_PROMPT]},
        {'role': 'model', 'parts': ['I understand. I\'m ready to help with home improvement projects.']},
    ]
    
    # Add conversation history
    for msg in conversation_history:
        messages.append({
            'role': msg['role'],
            'parts': [msg['content']]
        })
    
    # Add current message
    messages.append({
        'role': 'user',
        'parts': [user_message]
    })
    
    # Generate response
    chat = model.start_chat(history=messages[:-1])
    response = chat.send_message(user_message)
    
    return response.text
```

---

### Search Grounding

```python
async def chat_with_search(user_message: str, conversation_history: list) -> str:
    """
    Chat with Google Search grounding for real-time data
    
    Use cases:
    - Product pricing
    - Material availability
    - Contractor information
    - Building codes
    """
    # Enable search grounding
    model_with_search = genai.GenerativeModel(
        model_name='gemini-2.5-flash',
        tools=[genai.Tool(google_search_retrieval=genai.GoogleSearchRetrieval())]
    )
    
    # Generate response with search
    response = model_with_search.generate_content(
        user_message,
        generation_config={'temperature': 0.7}
    )
    
    return response.text
```

---

### Multimodal (Image Analysis)

```python
async def analyze_image(image_path: str, prompt: str) -> str:
    """
    Analyze image with Gemini
    
    Use cases:
    - Identify materials in photos
    - Assess condition
    - Suggest improvements
    - Estimate dimensions
    """
    # Load image
    image = PIL.Image.open(image_path)
    
    # Generate response
    response = model.generate_content([
        prompt,
        image
    ])
    
    return response.text
```

**Example**:
```python
# Analyze kitchen photo
result = await analyze_image(
    'kitchen.jpg',
    """Analyze this kitchen photo:
    1. What materials are used? (cabinets, countertops, flooring)
    2. What's the approximate age/condition?
    3. What improvements would you suggest?
    4. Estimate the room dimensions.
    """
)
```

---

### JSON Mode (Structured Outputs)

```python
async def get_cost_estimate(project_description: str) -> dict:
    """
    Get structured cost estimate
    
    Returns JSON with:
    - Materials list with costs
    - Labor estimates
    - Total cost range
    - Timeline
    """
    prompt = f"""Analyze this project and provide a cost estimate:

{project_description}

Return a JSON object with this structure:
{{
    "materials": [
        {{"item": "...", "quantity": "...", "cost_low": 0, "cost_high": 0}}
    ],
    "labor": [
        {{"task": "...", "cost_low": 0, "cost_high": 0}}
    ],
    "total_low": 0,
    "total_high": 0,
    "timeline_weeks": 0,
    "notes": ["..."]
}}
"""
    
    response = model.generate_content(
        prompt,
        generation_config={
            'response_mime_type': 'application/json'
        }
    )
    
    return json.loads(response.text)
```

---

## Real-World Examples

### Example 1: Kitchen Renovation Chat

**User**: "I want to renovate my kitchen. Budget is $40K."

**Gemini Response**:
```
Great! Let's plan your kitchen renovation. To give you the best advice, I need to understand your current situation:

1. **Current Kitchen**:
   - Can you share 3-4 photos of your kitchen?
   - What's the approximate size? (e.g., 10x12 feet)
   - What bothers you most about it?

2. **Goals**:
   - What style do you like? (Modern, Traditional, Farmhouse, etc.)
   - Any must-have features? (Island, pantry, new appliances, etc.)
   - Are you open to changing the layout?

3. **Timeline**:
   - When do you want to start?
   - Any deadline?

With a $40K budget, you have good options! We can likely do:
- New cabinets (stock or semi-custom)
- Quartz or granite countertops
- New appliances (mid-range)
- Updated flooring
- Fresh paint and lighting

Let's start with those photos so I can see what we're working with!
```

---

### Example 2: Material Calculation

**User**: "How much tile do I need for a 5x8 bathroom floor?"

**Gemini Response**:
```
For a 5' x 8' bathroom floor:

**Calculation**:
- Floor area: 5 × 8 = 40 sq ft
- Add 15% for waste/cuts: 40 × 1.15 = 46 sq ft
- **Total tile needed: 46 sq ft**

**Tile Quantities by Size**:
- 12x12 tiles: 46 tiles (plus extras)
- 12x24 tiles: 23 tiles (plus extras)
- 6x6 tiles: 184 tiles (plus extras)

**Additional Materials**:
- Thinset mortar: 1-2 bags (50 lb each)
- Grout: 1 bag (25 lb, sanded)
- Tile spacers: 1 bag
- Sealer: 1 quart (if using natural stone)

**Pro Tips**:
- Buy 10% extra tiles for future repairs
- Check if tiles are sold by sq ft or by piece
- Consider tile size - larger tiles = fewer grout lines
- Budget: $3-$15 per sq ft depending on tile quality

**Estimated Cost**:
- Tile: $138-$690 (46 sq ft × $3-$15)
- Materials: $50-$100
- **Total Materials: $188-$790**

Would you like help choosing a tile style or calculating labor costs?
```

---

### Example 3: Cost Estimation with Search

**User**: "How much does it cost to install quartz countertops in a kitchen?"

**Gemini Response** (with search grounding):
```
Based on current market data (December 2024):

**Quartz Countertop Costs**:

**Material Cost**:
- Entry-level: $50-$70 per sq ft
- Mid-range: $70-$100 per sq ft
- Premium: $100-$200+ per sq ft

**Installation Cost**:
- Labor: $30-$50 per sq ft
- Includes: templating, cutting, polishing, installation

**Total Installed Cost**:
- Entry-level: $80-$120 per sq ft
- Mid-range: $100-$150 per sq ft
- Premium: $130-$250+ per sq ft

**Average Kitchen** (35-40 sq ft of countertops):
- Entry-level: $2,800-$4,800
- Mid-range: $3,500-$6,000
- Premium: $4,550-$10,000+

**Additional Costs**:
- Sink cutout: $100-$200
- Cooktop cutout: $150-$300
- Edge profile upgrade: $10-$30 per linear ft
- Backsplash: $40-$100 per sq ft

**Popular Brands** (current pricing):
- Caesarstone: $70-$120 per sq ft
- Cambria: $80-$150 per sq ft
- Silestone: $60-$100 per sq ft
- MSI Q Quartz: $50-$80 per sq ft

**Pro Tips**:
- Get 3 quotes from fabricators
- Ask about remnants for small projects
- Measure carefully - you pay for full slabs
- Installation typically takes 1-2 weeks from template to install

Would you like help calculating the exact amount you need?
```

---

**Next**: See [nano-banana.md](./nano-banana.md) for image generation details

