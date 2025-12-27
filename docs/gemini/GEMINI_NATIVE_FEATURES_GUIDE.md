# Gemini Native Features Configuration Guide

**Purpose:** Step-by-step guide to activate Gemini 2.5 Flash native features in HomeView AI backend.

**Target:** Replace custom memory engineering with Gemini's built-in capabilities.

---

## Feature 1: Context Caching (97% Cost Reduction)

### Overview
- **What:** Cache repeated prompts/content for 97% cost reduction
- **When:** Building codes, product catalogs, user preferences, project context
- **Cost:** $0.03/1M tokens (vs $0.30/1M regular input) = 10x cheaper
- **Storage:** $1.00/1M tokens/hour

### Implementation

#### Step 1: Update `backend/services/context_cache_service.py`

```python
from google import genai
from google.genai import types
import logging

logger = logging.getLogger(__name__)

class ContextCacheService:
    """
    Context Caching Service using Google's Caching API.
    
    Provides 97% cost reduction on repeated API calls by caching:
    - Building codes (Vancouver, BC)
    - Product catalogs (Home Depot, Lowe's)
    - User preferences (style, budget, timeline)
    - Project context (room dimensions, materials, constraints)
    """
    
    def __init__(self, client: genai.Client):
        self.client = client
        self.cache_registry = {}  # Track cache names for cleanup
    
    def create_cache(
        self,
        cache_name: str,
        system_instruction: str,
        contents: list[str],
        ttl_seconds: int = 3600,
        model: str = "gemini-2.5-flash"
    ) -> str:
        """
        Create a cached content for repeated use.
        
        Args:
            cache_name: Unique identifier for this cache
            system_instruction: System prompt for the model
            contents: List of content to cache (building codes, catalogs, etc.)
            ttl_seconds: Time-to-live in seconds (default: 1 hour)
            model: Model to use (default: gemini-2.5-flash)
        
        Returns:
            Cache resource name (use in generate_with_cache)
        """
        try:
            cache = self.client.caches.create(
                model=model,
                config=types.CreateCachedContentConfig(
                    system_instruction=system_instruction,
                    contents=contents,
                    ttl=f"{ttl_seconds}s"
                )
            )
            
            self.cache_registry[cache_name] = cache.name
            logger.info(f"✅ Created cache: {cache_name} (TTL: {ttl_seconds}s)")
            
            return cache.name
            
        except Exception as e:
            logger.error(f"❌ Failed to create cache {cache_name}: {str(e)}")
            raise
    
    def generate_with_cache(
        self,
        cache_name: str,
        prompt: str,
        temperature: float = 0.7,
        max_output_tokens: int = 2048
    ):
        """
        Generate content using cached context (97% cost reduction).
        
        Args:
            cache_name: Name of the cache to use
            prompt: User prompt
            temperature: Sampling temperature
            max_output_tokens: Maximum output tokens
        
        Returns:
            Response from Gemini with cached content
        """
        if cache_name not in self.cache_registry:
            raise ValueError(f"Cache {cache_name} not found. Create it first.")
        
        try:
            response = self.client.models.generate_content(
                model="gemini-2.5-flash",
                contents=prompt,
                config=types.GenerateContentConfig(
                    cached_content=self.cache_registry[cache_name],
                    temperature=temperature,
                    max_output_tokens=max_output_tokens
                )
            )
            
            logger.info(f"✅ Generated with cache: {cache_name}")
            return response
            
        except Exception as e:
            logger.error(f"❌ Failed to generate with cache {cache_name}: {str(e)}")
            raise
    
    def delete_cache(self, cache_name: str):
        """Delete a cache to free up storage."""
        if cache_name in self.cache_registry:
            try:
                self.client.caches.delete(name=self.cache_registry[cache_name])
                del self.cache_registry[cache_name]
                logger.info(f"✅ Deleted cache: {cache_name}")
            except Exception as e:
                logger.error(f"❌ Failed to delete cache {cache_name}: {str(e)}")
                raise
```

#### Step 2: Create Building Code Cache (Startup)

```python
# backend/main.py (add to startup)
from services.context_cache_service import ContextCacheService
from adk_config import get_gemini_client

@app.on_event("startup")
async def startup_event():
    """Initialize caches on startup."""
    client = get_gemini_client()
    cache_service = ContextCacheService(client)
    
    # Cache Vancouver building codes (24 hour TTL)
    building_code_cache = cache_service.create_cache(
        cache_name="vancouver_building_codes",
        system_instruction="""
        You are a building code expert for Vancouver, BC, Canada.
        You have access to the complete Vancouver Building Bylaw 2024,
        BC Building Code, and National Building Code of Canada.
        
        Provide accurate, code-compliant answers with official citations.
        """,
        contents=[
            # Load building codes from file or database
            open("data/vancouver_building_code_2024.txt").read(),
            open("data/bc_building_code.txt").read(),
        ],
        ttl_seconds=86400  # 24 hours
    )
    
    logger.info(f"✅ Building code cache created: {building_code_cache}")
```

#### Step 3: Use Cache in Agents

```python
# backend/adk_agents/compliance_loop_agent.py
from services.context_cache_service import ContextCacheService

class ComplianceLoopAgent:
    def __init__(self, client: genai.Client, cache_service: ContextCacheService):
        self.client = client
        self.cache_service = cache_service
    
    def verify_building_code(self, project_type: str, location: str):
        """Verify building code using cached building codes."""
        prompt = f"""
        What are the building code requirements for {project_type} in {location}?
        
        Include:
        1. Electrical code requirements
        2. Plumbing code requirements
        3. Structural requirements
        4. Permit requirements
        
        Provide official code citations.
        """
        
        # Use cached building codes (97% cheaper)
        response = self.cache_service.generate_with_cache(
            cache_name="vancouver_building_codes",
            prompt=prompt,
            temperature=0.1  # Low temperature for factual answers
        )
        
        return response.text
```

### Testing

```python
# tests/test_context_caching.py
import pytest
from services.context_cache_service import ContextCacheService
from adk_config import get_gemini_client

def test_context_caching():
    """Test context caching reduces costs."""
    client = get_gemini_client()
    cache_service = ContextCacheService(client)
    
    # Create cache
    cache_name = cache_service.create_cache(
        cache_name="test_cache",
        system_instruction="You are a helpful assistant.",
        contents=["This is test content to cache."],
        ttl_seconds=300  # 5 minutes
    )
    
    # Generate with cache
    response = cache_service.generate_with_cache(
        cache_name="test_cache",
        prompt="What is the cached content?"
    )
    
    assert response.text is not None
    assert "test content" in response.text.lower()
    
    # Cleanup
    cache_service.delete_cache("test_cache")
```

---

## Feature 2: Google Search Grounding (Real-Time Data)

### Overview
- **What:** Connect Gemini to real-time web content via Google Search
- **When:** Building codes, product pricing, plant hardiness, material specs
- **Cost:** 500 RPD free, then $35/1,000 grounded prompts
- **Benefits:** Accurate, cited, real-time information

### Implementation

#### Step 1: Update `backend/services/search_grounding_service.py`

```python
from google import genai
from google.genai import types
import logging

logger = logging.getLogger(__name__)

class SearchGroundingService:
    """
    Google Search Grounding Service.
    
    Provides real-time web data for:
    - Building code lookups
    - Product pricing (Home Depot, Lowe's)
    - Plant hardiness zones
    - Material specifications
    """
    
    def __init__(self, client: genai.Client):
        self.client = client
        self.grounding_tool = types.Tool(
            google_search=types.GoogleSearch()
        )
    
    def verify_building_code(
        self,
        location: str,
        project_type: str
    ) -> dict:
        """
        Verify building code using real-time Google Search.
        
        Args:
            location: Location (e.g., "Vancouver, BC")
            project_type: Type of project (e.g., "kitchen renovation")
        
        Returns:
            {
                "answer": str,
                "search_queries": list[str],
                "sources": list[dict],
                "grounding_supports": list[dict]
            }
        """
        prompt = f"""
        What are the current building code requirements for {project_type} 
        in {location}?
        
        Include:
        1. Electrical code requirements
        2. Plumbing code requirements
        3. Structural requirements
        4. Permit requirements
        
        Provide official code citations and sources.
        """
        
        response = self.client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt,
            config=types.GenerateContentConfig(
                tools=[self.grounding_tool],
                temperature=0.1  # Low temperature for factual answers
            )
        )
        
        # Extract grounding metadata
        grounding_metadata = response.candidates[0].grounding_metadata
        
        return {
            "answer": response.text,
            "search_queries": grounding_metadata.web_search_queries if grounding_metadata else [],
            "sources": [
                {
                    "title": chunk.web.title,
                    "url": chunk.web.uri
                }
                for chunk in (grounding_metadata.grounding_chunks if grounding_metadata else [])
            ],
            "grounding_supports": grounding_metadata.grounding_supports if grounding_metadata else []
        }

    def get_product_pricing(
        self,
        product_name: str,
        location: str = "Vancouver, BC"
    ) -> dict:
        """Get real-time product pricing from Home Depot, Lowe's."""
        prompt = f"""
        What is the current price for {product_name} at Home Depot or Lowe's
        in {location}?

        Include:
        1. Product name and SKU
        2. Current price (CAD)
        3. Store availability
        4. Product link

        Provide multiple options if available.
        """

        response = self.client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt,
            config=types.GenerateContentConfig(
                tools=[self.grounding_tool],
                temperature=0.1
            )
        )

        grounding_metadata = response.candidates[0].grounding_metadata

        return {
            "answer": response.text,
            "sources": [
                {
                    "title": chunk.web.title,
                    "url": chunk.web.uri
                }
                for chunk in (grounding_metadata.grounding_chunks if grounding_metadata else [])
            ]
        }
```

#### Step 2: Update `backend/adk_agents/tools.py`

```python
# backend/adk_agents/tools.py
from services.search_grounding_service import SearchGroundingService

def cost_estimation_tool(
    project_description: str,
    materials: List[Dict[str, Any]],
    location: str = "Vancouver, BC"
) -> Dict[str, Any]:
    """
    Estimate costs for a home improvement project using real-time pricing.
    """
    try:
        logger.info(f"💰 Cost Estimation Tool: {project_description}")

        # Initialize grounding service
        from adk_config import get_gemini_client
        client = get_gemini_client()
        grounding_service = SearchGroundingService(client)

        # Get real-time pricing for each material
        material_costs = []
        for material in materials:
            pricing = grounding_service.get_product_pricing(
                product_name=material.get('name', material.get('material', 'Unknown')),
                location=location
            )
            material_costs.append({
                "material": material.get('name'),
                "pricing_info": pricing["answer"],
                "sources": pricing["sources"]
            })

        return {
            "status": "success",
            "materials": material_costs,
            "location": location
        }

    except Exception as e:
        logger.error(f"❌ Cost estimation failed: {str(e)}")
        return {"status": "error", "error_message": str(e)}
```

### Testing

```python
# tests/test_search_grounding.py
import pytest
from services.search_grounding_service import SearchGroundingService
from adk_config import get_gemini_client

def test_building_code_grounding():
    """Test building code lookup with grounding."""
    client = get_gemini_client()
    grounding_service = SearchGroundingService(client)

    result = grounding_service.verify_building_code(
        location="Vancouver, BC",
        project_type="kitchen renovation"
    )

    assert result["answer"] is not None
    assert len(result["sources"]) > 0
    assert any("vancouver" in source["url"].lower() for source in result["sources"])

def test_product_pricing_grounding():
    """Test product pricing lookup with grounding."""
    client = get_gemini_client()
    grounding_service = SearchGroundingService(client)

    result = grounding_service.get_product_pricing(
        product_name="luxury vinyl plank flooring",
        location="Vancouver, BC"
    )

    assert result["answer"] is not None
    assert len(result["sources"]) > 0
    assert any("homedepot" in source["url"].lower() or "lowes" in source["url"].lower()
               for source in result["sources"])
```

---

## Feature 3: Code Execution (Accurate Calculations)

### Overview
- **What:** Gemini generates and executes Python code for calculations
- **When:** Material quantities, cost estimations, room measurements
- **Cost:** Free (billed as output tokens)
- **Benefits:** Deterministic, accurate, transparent

### Implementation

#### Step 1: Enable Code Execution in `backend/adk_agents/design_studio_agent.py`

```python
# backend/adk_agents/design_studio_agent.py
from google.genai import types
import logging

logger = logging.getLogger(__name__)

class DesignStudioAgent:
    """
    Design Studio Agent with Code Execution enabled.

    Uses code execution for:
    - Material quantity calculations
    - Cost estimations
    - Room measurements
    - Waste factor calculations
    """

    def __init__(self, client: genai.Client, enable_code_exec: bool = True):
        self.client = client
        self.enable_code_exec = enable_code_exec

        if self.enable_code_exec:
            self.code_exec_tool = types.Tool(
                code_execution=types.ToolCodeExecution()
            )
            logger.info("✅ Code execution enabled")
        else:
            self.code_exec_tool = None
            logger.warning("⚠️ Code execution disabled")

    def calculate_material_quantities(
        self,
        room_length_m: float,
        room_width_m: float,
        ceiling_height_m: float,
        material_type: str
    ) -> dict:
        """
        Calculate material quantities with code execution (accurate).

        Args:
            room_length_m: Room length in meters
            room_width_m: Room width in meters
            ceiling_height_m: Ceiling height in meters
            material_type: Type of material (flooring, paint, tiles, etc.)

        Returns:
            {
                "answer": str,
                "code": str,
                "result": str,
                "quantity": float,
                "unit": str,
                "calculation_method": "code_execution",
                "accuracy": "high"
            }
        """
        prompt = f"""
        Calculate the exact quantity of {material_type} needed for a room:
        - Length: {room_length_m} meters
        - Width: {room_width_m} meters
        - Ceiling height: {ceiling_height_m} meters

        For flooring:
        - Add 10% waste factor
        - Account for standard doorway (0.9m × 0.05m)

        For paint:
        - 2 coats
        - Coverage: 10 m²/liter
        - Account for windows and doors (subtract 15% of wall area)

        For tiles:
        - Add 10% waste factor
        - Standard tile size: 0.3m × 0.3m

        Write Python code to calculate the exact quantities.
        Show all calculations step-by-step.
        """

        tools = [self.code_exec_tool] if self.enable_code_exec else []

        response = self.client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt,
            config=types.GenerateContentConfig(
                tools=tools,
                temperature=0.1  # Low temperature for deterministic calculations
            )
        )

        # Extract code and results
        code_executed = None
        code_result = None

        for part in response.candidates[0].content.parts:
            if part.executable_code:
                code_executed = part.executable_code.code
            if part.code_execution_result:
                code_result = part.code_execution_result.output

        return {
            "answer": response.text,
            "code": code_executed,
            "result": code_result,
            "calculation_method": "code_execution" if code_executed else "llm_estimation",
            "accuracy": "high" if code_executed else "medium"
        }
```

### Testing

```python
# tests/test_code_execution.py
import pytest
from adk_agents.design_studio_agent import DesignStudioAgent
from adk_config import get_gemini_client

def test_flooring_calculation():
    """Test flooring calculation with code execution."""
    client = get_gemini_client()
    agent = DesignStudioAgent(client, enable_code_exec=True)

    result = agent.calculate_material_quantities(
        room_length_m=4.5,
        room_width_m=3.2,
        ceiling_height_m=2.4,
        material_type="luxury vinyl plank flooring"
    )

    assert result["calculation_method"] == "code_execution"
    assert result["accuracy"] == "high"
    assert result["code"] is not None
    assert result["result"] is not None

    # Verify calculation is reasonable
    # Room area = 4.5 * 3.2 = 14.4 m²
    # With 10% waste = 15.84 m²
    assert "14.4" in result["result"] or "15.84" in result["result"]

def test_paint_calculation():
    """Test paint calculation with code execution."""
    client = get_gemini_client()
    agent = DesignStudioAgent(client, enable_code_exec=True)

    result = agent.calculate_material_quantities(
        room_length_m=4.5,
        room_width_m=3.2,
        ceiling_height_m=2.4,
        material_type="paint"
    )

    assert result["calculation_method"] == "code_execution"
    assert result["code"] is not None
```

---

## Feature 4: Inline Citations (User Trust)

### Overview
- **What:** Display sources inline with grounded responses
- **When:** Building codes, product pricing, any grounded content
- **Benefits:** User trust, transparency, verifiability

### Implementation

```python
# backend/utils/citation_formatter.py
def add_inline_citations(response) -> str:
    """
    Add inline citations to grounded response.

    Args:
        response: Gemini response with grounding metadata

    Returns:
        Text with inline citations like "Spain won Euro 2024[1][2]"
    """
    text = response.text
    supports = response.candidates[0].grounding_metadata.grounding_supports
    chunks = response.candidates[0].grounding_metadata.grounding_chunks

    # Sort supports by end_index in descending order
    sorted_supports = sorted(supports, key=lambda s: s.segment.end_index, reverse=True)

    for support in sorted_supports:
        end_index = support.segment.end_index
        if support.grounding_chunk_indices:
            # Create citation string like [1](link1)[2](link2)
            citation_links = []
            for i in support.grounding_chunk_indices:
                if i < len(chunks):
                    uri = chunks[i].web.uri
                    citation_links.append(f"[{i + 1}]({uri})")

            citation_string = ", ".join(citation_links)
            text = text[:end_index] + citation_string + text[end_index:]

    return text

# Usage in API router
from utils.citation_formatter import add_inline_citations

@router.post("/chat")
async def chat(request: ChatRequest):
    # ... get grounded response ...

    # Add inline citations
    response_with_citations = add_inline_citations(response)

    return {"message": response_with_citations}
```

---

## Summary: Implementation Checklist

### Day 1-2: Context Caching
- [ ] Update `backend/services/context_cache_service.py`
- [ ] Create building code cache on startup
- [ ] Update `ComplianceLoopAgent` to use cache
- [ ] Test cache creation and usage
- [ ] Measure cost savings

### Day 3-4: Google Search Grounding
- [ ] Update `backend/services/search_grounding_service.py`
- [ ] Update `cost_estimation_tool` to use real pricing
- [ ] Test building code lookups
- [ ] Test product pricing lookups
- [ ] Add inline citations to UI

### Day 5-6: Code Execution
- [ ] Enable code execution in `DesignStudioAgent`
- [ ] Test material quantity calculations
- [ ] Test paint calculations
- [ ] Validate accuracy vs LLM-only approach
- [ ] Add code display to UI (optional)

### Day 7: Integration Testing
- [ ] End-to-end testing of all features
- [ ] Performance testing (latency, throughput)
- [ ] Cost analysis (verify free tier usage)
- [ ] Update API documentation
- [ ] Deploy to staging

---

## Cost Monitoring

```python
# backend/utils/cost_monitor.py
import logging

logger = logging.getLogger(__name__)

class CostMonitor:
    """Monitor Gemini API usage and costs."""

    def __init__(self):
        self.request_count = 0
        self.grounded_request_count = 0
        self.cached_request_count = 0

    def log_request(self, request_type: str):
        """Log API request for cost monitoring."""
        self.request_count += 1

        if request_type == "grounded":
            self.grounded_request_count += 1
        elif request_type == "cached":
            self.cached_request_count += 1

        logger.info(f"📊 Total requests: {self.request_count}, "
                   f"Grounded: {self.grounded_request_count}, "
                   f"Cached: {self.cached_request_count}")

    def get_daily_summary(self) -> dict:
        """Get daily usage summary."""
        return {
            "total_requests": self.request_count,
            "grounded_requests": self.grounded_request_count,
            "cached_requests": self.cached_request_count,
            "within_free_tier": self.request_count < 1500  # 1,500 RPD limit
        }
```

---

## Troubleshooting

### Issue: "Cache not found"
**Solution:** Ensure cache is created before use. Check `cache_registry`.

### Issue: "Grounding not working"
**Solution:** Verify `tools=[Tool(google_search=GoogleSearch())]` is set correctly.

### Issue: "Code execution disabled"
**Solution:** Set `enable_code_exec=True` in agent initialization.

### Issue: "Rate limit exceeded"
**Solution:** Implement exponential backoff or upgrade to paid tier.

---

## Next Steps

1. **Implement features** (Days 1-7)
2. **Monitor costs** (ensure free tier compliance)
3. **Gather user feedback** (validate product-market fit)
4. **Scale if needed** (add custom memory in Phase 2)
```


