# Gemini-Native MVP: Quick Start Guide

**Goal:** Activate Gemini 2.5 Flash native features in 1 week

**Prerequisites:** Read `EXECUTIVE_SUMMARY.md` and `GEMINI_NATIVE_MVP_ANALYSIS.md`

---

## Day 1-2: Fix Context Caching

### What to Change

**File:** `backend/services/context_cache_service.py`

**Current Problem:** Uses in-memory cache (not Google's API)

**Solution:** Replace with Google's Caching API

### Implementation

```python
from google import genai
from google.genai import types

class ContextCacheService:
    def __init__(self, client: genai.Client):
        self.client = client
        self.cache_registry = {}
    
    def create_cache(self, cache_name: str, system_instruction: str, 
                     contents: list[str], ttl_seconds: int = 3600) -> str:
        cache = self.client.caches.create(
            model="gemini-2.5-flash",
            config=types.CreateCachedContentConfig(
                system_instruction=system_instruction,
                contents=contents,
                ttl=f"{ttl_seconds}s"
            )
        )
        self.cache_registry[cache_name] = cache.name
        return cache.name
    
    def generate_with_cache(self, cache_name: str, prompt: str):
        response = self.client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt,
            config=types.GenerateContentConfig(
                cached_content=self.cache_registry[cache_name]
            )
        )
        return response
```

### Testing

```bash
cd backend
python -m pytest tests/test_context_caching.py -v
```

### Expected Result

✅ 97% cost reduction on repeated requests

---

## Day 3-4: Activate Google Search Grounding

### What to Change

**File:** `backend/services/search_grounding_service.py`

**Current Problem:** Returns mock data

**Solution:** Use real Gemini grounding API

### Implementation

```python
from google import genai
from google.genai import types

class SearchGroundingService:
    def __init__(self, client: genai.Client):
        self.client = client
        self.grounding_tool = types.Tool(
            google_search=types.GoogleSearch()
        )
    
    def verify_building_code(self, location: str, project_type: str) -> dict:
        prompt = f"""
        What are the current building code requirements for {project_type} 
        in {location}? Include electrical, plumbing, structural, and permit requirements.
        Provide official code citations and sources.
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
                {"title": chunk.web.title, "url": chunk.web.uri}
                for chunk in (grounding_metadata.grounding_chunks if grounding_metadata else [])
            ]
        }
```

### Testing

```bash
cd backend
python -m pytest tests/test_search_grounding.py -v
```

### Expected Result

✅ Real building codes from Vancouver.ca  
✅ Real product pricing from Home Depot/Lowe's  
✅ Citations with URLs

---

## Day 5-6: Enable Code Execution

### What to Change

**File:** `backend/adk_agents/design_studio_agent.py`

**Current Problem:** Code execution disabled

**Solution:** Enable code execution

### Implementation

```python
from google.genai import types

class DesignStudioAgent:
    def __init__(self, client: genai.Client, enable_code_exec: bool = True):  # Changed to True
        self.client = client
        self.enable_code_exec = enable_code_exec
        
        if self.enable_code_exec:
            self.code_exec_tool = types.Tool(
                code_execution=types.ToolCodeExecution()
            )
    
    def calculate_material_quantities(self, room_length_m: float, 
                                     room_width_m: float, 
                                     ceiling_height_m: float,
                                     material_type: str) -> dict:
        prompt = f"""
        Calculate the exact quantity of {material_type} needed for a room:
        - Length: {room_length_m} meters
        - Width: {room_width_m} meters
        - Ceiling height: {ceiling_height_m} meters
        
        For flooring: Add 10% waste factor, account for doorway (0.9m × 0.05m)
        For paint: 2 coats, 10 m²/liter coverage, subtract 15% for windows/doors
        
        Write Python code to calculate exact quantities step-by-step.
        """
        
        response = self.client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt,
            config=types.GenerateContentConfig(
                tools=[self.code_exec_tool] if self.enable_code_exec else [],
                temperature=0.1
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
            "accuracy": "high" if code_executed else "medium"
        }
```

### Testing

```bash
cd backend
python -m pytest tests/test_code_execution.py -v
```

### Expected Result

✅ Accurate material calculations  
✅ No LLM hallucinations  
✅ Transparent (shows Python code)

---

## Day 7: Integration Testing & Deploy

### Integration Testing

```bash
cd backend

# Run all tests
python -m pytest tests/ -v

# Test end-to-end flow
python -m pytest tests/test_integration.py -v
```

### Deploy to Cloud Run

```bash
cd backend

# Deploy
gcloud run deploy homeview-backend \
  --source . \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated \
  --set-secrets="GEMINI_API_KEY=gemini-api-key:latest" \
  --memory 512Mi \
  --cpu 1 \
  --min-instances 0 \
  --max-instances 10

# Get backend URL
export BACKEND_URL=$(gcloud run services describe homeview-backend \
  --region us-central1 \
  --format="value(status.url)")

echo "Backend deployed to: $BACKEND_URL"

# Test health endpoint
curl $BACKEND_URL/health
```

### Expected Result

✅ All tests pass  
✅ Backend deployed to Cloud Run  
✅ Health endpoint responding  
✅ $0/month cost (within free tier)

---

## Validation Checklist

### Context Caching
- [ ] Cache created successfully
- [ ] Repeated requests use cache
- [ ] Cost reduced by 97%
- [ ] Cache TTL working

### Google Search Grounding
- [ ] Building code lookups return real data
- [ ] Product pricing returns real prices
- [ ] Citations include URLs
- [ ] Sources are official (vancouver.ca, homedepot.ca)

### Code Execution
- [ ] Material calculations accurate
- [ ] Python code visible in response
- [ ] No LLM hallucinations
- [ ] Waste factors applied correctly

### Deployment
- [ ] Backend deployed to Cloud Run
- [ ] Health endpoint responding
- [ ] Secrets configured correctly
- [ ] Firestore connected
- [ ] Cloud Storage connected

### Cost Monitoring
- [ ] Request count < 1,500/day
- [ ] Grounded requests < 500/day
- [ ] Total cost = $0/month
- [ ] Budget alerts configured

---

## Troubleshooting

### "Cache not found"
**Solution:** Ensure cache is created before use. Check `cache_registry`.

### "Grounding not working"
**Solution:** Verify `tools=[Tool(google_search=GoogleSearch())]` is set correctly.

### "Code execution disabled"
**Solution:** Set `enable_code_exec=True` in agent initialization.

### "Rate limit exceeded"
**Solution:** Implement exponential backoff or upgrade to paid tier.

### "Deployment failed"
**Solution:** Check logs: `gcloud run services logs read homeview-backend --limit=50`

---

## Success Metrics

### Week 1
- [ ] 0 errors in production
- [ ] <1,500 RPD (within free tier)
- [ ] <500 grounded requests/day (within free tier)
- [ ] $0/month cost

### Month 1
- [ ] 10-100 users
- [ ] <10,000 requests/month
- [ ] $0/month cost
- [ ] 95%+ uptime

### Month 6
- [ ] 100-1,000 users
- [ ] <100,000 requests/month
- [ ] $0/month cost (still within free tier)
- [ ] 99%+ uptime

---

## Next Steps After Launch

1. **Monitor costs** (ensure free tier compliance)
2. **Gather user feedback** (validate product-market fit)
3. **Optimize performance** (reduce latency)
4. **Add features** (based on user requests)
5. **Scale if needed** (add custom memory in Phase 2)

---

## Resources

- **Analysis:** `docs/GEMINI_NATIVE_MVP_ANALYSIS.md`
- **Implementation Guide:** `docs/GEMINI_NATIVE_FEATURES_GUIDE.md`
- **Deployment Guide:** `docs/PRODUCTION_DEPLOYMENT_GUIDE_REVISED.md`
- **Executive Summary:** `docs/EXECUTIVE_SUMMARY.md`
- **Official Gemini Docs:** https://ai.google.dev/gemini-api/docs

---

## Support

If you encounter issues:
1. Check troubleshooting section above
2. Review official Gemini documentation
3. Check Cloud Run logs
4. Verify secrets are configured correctly

**Remember:** The goal is to launch faster AND build a better application. Gemini-Native MVP achieves both.
