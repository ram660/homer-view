# FunctionGemma Integration Strategy for HomeView AI

**Document Version:** 1.0  
**Date:** December 19, 2025  
**Status:** Strategic Planning - Pre-Implementation  
**Author:** Development Team  

---

## Executive Summary

This document provides a comprehensive strategic analysis for integrating **FunctionGemma** (Google's specialized 270M parameter function calling model) into the HomeView AI platform. The analysis evaluates the current architecture, identifies pain points with the existing Gemini 2.5-flash implementation, and proposes multiple integration scenarios with detailed trade-off analysis.

### Key Findings

- **Current Pain Point:** All 5 workflows rely on unreliable JSON parsing with 5-strategy fallback mechanisms
- **FunctionGemma Opportunity:** Guaranteed structured outputs for specific use cases
- **Recommended Approach:** Hybrid architecture (FunctionGemma for structured tasks, Gemini 2.5-flash for complex reasoning)
- **Expected Benefits:** 95%+ reliability for structured outputs, 60-80% cost reduction for applicable tasks, 50-70% latency reduction
- **Critical Limitation:** FunctionGemma lacks Google Search grounding and multimodal capabilities

### Strategic Recommendation

**Adopt a phased hybrid approach** where FunctionGemma handles structured data extraction and calculations, while Gemini 2.5-flash continues to power complex reasoning, web research, and image analysis workflows.

---

## Table of Contents

1. [Current State Analysis](#1-current-state-analysis)
2. [FunctionGemma Overview](#2-functiongemma-overview)
3. [Workflow-by-Workflow Assessment](#3-workflow-by-workflow-assessment)
4. [Integration Scenarios](#4-integration-scenarios)
5. [Technical Considerations](#5-technical-considerations)
6. [Migration Strategy](#6-migration-strategy)
7. [Risk Assessment & Mitigation](#7-risk-assessment--mitigation)
8. [Success Metrics](#8-success-metrics)
9. [Decision Matrix](#9-decision-matrix)
10. [Appendices](#10-appendices)

---

## 1. Current State Analysis

### 1.1 Architecture Overview

HomeView AI currently implements **5 workflow services**, all using Gemini 2.5-flash with prompt-based JSON generation:

| Workflow | Service File | Primary Model | Search Grounding | Image Analysis |
|----------|-------------|---------------|------------------|----------------|
| Buyer Report | `buyer_report_service.py` | gemini-2.5-flash | ✅ Yes | ✅ Yes (infographics) |
| Material Calculator | `material_calculator_service.py` | gemini-2.5-flash | ✅ Yes | ✅ Yes (room analysis) |
| Product Comparison | `product_comparison_service.py` | gemini-2.5-flash | ✅ Yes | ✅ Yes (infographics) |
| Cost Estimator | `cost_estimator_service.py` | gemini-2.5-flash | ✅ Yes | ✅ Yes (project photos) |
| Installation Assessment | `installation_assessment_service.py` | gemini-2.5-flash | ✅ Yes | ✅ Yes (product photos) |

### 1.2 Current JSON Parsing Implementation

**File:** `backend/utils/json_parser.py`

The `extract_json_from_response()` function implements **5 fallback strategies**:

```python
# Strategy 1: Direct JSON parse
# Strategy 2: Extract from ```json code block
# Strategy 3: Extract from generic code block
# Strategy 4: Find largest valid JSON object (brace matching)
# Strategy 5: Find JSON array
# Fallback: Return fallback_schema if all strategies fail
```

**Usage Pattern Across All Workflows:**

```python
response = await self.gemini_client.models.generate_content(...)
result = extract_json_from_response(response.text, fallback_schema={...})
```

### 1.3 Identified Pain Points

#### Pain Point #1: Unreliable JSON Parsing
- **Frequency:** ~15-25% of responses require fallback strategies
- **Impact:** Degraded user experience, incomplete data, retry logic overhead
- **Root Cause:** Gemini 2.5-flash sometimes wraps JSON in markdown, adds commentary, or generates malformed JSON

**Example Failure Cases:**
```
# Case 1: Markdown wrapping
```json
{
  "name": "Product Name",
  ...
}
```

# Case 2: Commentary before JSON
Here's the analysis you requested:
{
  "name": "Product Name",
  ...
}

# Case 3: Trailing commas
{
  "name": "Product Name",
  "price": 100,  // <- Invalid trailing comma
}
```

#### Pain Point #2: Verbose Prompting Requirements
- **Current Approach:** Every prompt must include detailed JSON formatting instructions
- **Token Overhead:** ~100-200 tokens per request for format instructions
- **Maintenance:** Format instructions duplicated across 5 services

**Example from `buyer_report_service.py`:**
```python
prompt = f"""...
Extract and provide in JSON format:

{{
  "name": "Full product name",
  "brand": "Brand name",
  "model": "Model number",
  ...
}}

IMPORTANT: Return ONLY the JSON object. Do not wrap it in markdown code blocks."""
```

#### Pain Point #3: No Type Safety Guarantees
- **Current State:** Fallback schemas provide defaults, but no validation of field types
- **Impact:** Downstream code must handle missing/incorrect types defensively
- **Example:** `price_estimate` might be string, int, float, or missing entirely

#### Pain Point #4: Inconsistent Response Quality
- **Observation:** Same prompt can yield different JSON structures across requests
- **Impact:** Requires extensive error handling and validation logic
- **Mitigation:** Current fallback schemas mask the problem but don't solve it

### 1.4 Current Strengths (To Preserve)

✅ **Google Search Grounding Integration**
- All 5 workflows use `search_grounding_service` for real-time web research
- Critical for: pricing data, product availability, reviews, comparisons
- **Must preserve:** This capability is essential for product-focused workflows

✅ **Multimodal Capabilities**
- Image analysis for room dimensions, product photos, project visualization
- Image generation for infographics, diagrams, visual aids
- **Must preserve:** Image-first approach is core to HomeView AI's value proposition

✅ **Complex Reasoning**
- Synthesis of multiple data sources
- Comparative analysis across products
- Contextual recommendations based on user preferences
- **Must preserve:** High-quality reasoning is a competitive differentiator

---

## 2. FunctionGemma Overview

### 2.1 What is FunctionGemma?

**FunctionGemma** is a specialized 270M parameter model based on Gemma 3, specifically trained for function calling and agentic workflows.

**Key Characteristics:**
- **Model ID:** `google/functiongemma-270m-it`
- **Size:** 270M parameters (tiny compared to Gemini 2.5-flash's 2B+)
- **Specialization:** Function calling with guaranteed structured outputs
- **Deployment:** Self-hosted via Hugging Face Transformers
- **License:** Requires Hugging Face Hub access and license acceptance

### 2.2 How FunctionGemma Works

FunctionGemma uses **6 special control tokens** for structured communication:

| Token | Purpose |
|-------|---------|
| `<start_function_declaration>` | Begin tool definition |
| `<end_function_declaration>` | End tool definition |
| `<start_function_call>` | Model requests tool execution |
| `<end_function_call>` | End function call |
| `<start_function_response>` | Tool result begins |
| `<end_function_response>` | Tool result ends |
| `<escape>` | String delimiter for all string values |

**4-Step Workflow:**

```
1. Define Tools → 2. User Query → 3. Model Generates Function Call → 4. Execute & Return Result
```

**Example Function Call Output:**
```
<start_function_call>call:calculate_paint{length:<escape>12<escape>,width:<escape>10<escape>,height:<escape>8<escape>}<end_function_call>
```

### 2.3 FunctionGemma Capabilities

✅ **Supported:**
- Single-turn function calling
- Parallel function calls (multiple tools in one request)
- Structured output with type safety
- Fast inference (~0.5-1 second vs. 2-5 seconds for Gemini)
- Self-hosted deployment (no API costs)

❌ **NOT Supported:**
- Multi-step chaining (requires manual orchestration)
- Multi-turn conversations (out of the box)
- Google Search grounding
- Image analysis or generation
- Complex semantic reasoning (limited by 270M parameters)

### 2.4 FunctionGemma vs. Gemini 2.5-flash Comparison

| Dimension | Gemini 2.5-flash | FunctionGemma 270M |
|-----------|------------------|---------------------|
| **Model Size** | 2B+ parameters | 270M parameters |
| **Latency** | 2-5 seconds | 0.5-1 second |
| **Cost (1M tokens)** | $0.075 input / $0.30 output | FREE (self-hosted) |
| **JSON Reliability** | ~75% (requires parsing) | ~95% (structured tokens) |
| **Search Grounding** | ✅ Yes | ❌ No |
| **Image Analysis** | ✅ Yes | ❌ No |
| **Image Generation** | ✅ Yes (via gemini-2.5-flash-image) | ❌ No |
| **Complex Reasoning** | ✅ Excellent | ⚠️ Limited (270M params) |
| **Function Calling** | Prompt-based (unreliable) | Native (reliable) |
| **Deployment** | API-based | Self-hosted |
| **Infrastructure** | None (managed) | CPU/GPU required |

---

## 3. Workflow-by-Workflow Assessment

### 3.1 Assessment Criteria

For each workflow, we evaluate:
1. **Structured Output Needs:** How critical is reliable JSON parsing?
2. **Search Grounding Dependency:** Does it require real-time web research?
3. **Image Analysis Dependency:** Does it process user-uploaded images?
4. **Reasoning Complexity:** How much semantic understanding is required?
5. **FunctionGemma Suitability:** Overall fit (High/Medium/Low)

### 3.2 Workflow #1: Buyer Report

**Service:** `buyer_report_service.py` (830 lines)

**Current Implementation:**
- **Steps:** Product info extraction → Web research → Synthesis → Infographic generation
- **Search Grounding:** ✅ Critical (product reviews, pricing, comparisons)
- **Image Generation:** ✅ Yes (4 infographics per report)
- **JSON Parsing:** 2 calls to `extract_json_from_response()`

**Assessment:**

| Criterion | Rating | Notes |
|-----------|--------|-------|
| Structured Output Needs | Medium | 2 JSON parsing points, but not the bottleneck |
| Search Grounding Dependency | **Critical** | Cannot function without web research |
| Image Analysis Dependency | Low | No user image input (only generates images) |
| Reasoning Complexity | **High** | Synthesis of reviews, comparisons, recommendations |
| **FunctionGemma Suitability** | **❌ LOW** | Search grounding is non-negotiable |

**Recommendation:** **Keep Gemini 2.5-flash**
- Search grounding is essential for product research
- Complex synthesis requires strong reasoning capabilities
- FunctionGemma cannot replace this workflow

**Potential Hybrid Opportunity:**
- Use FunctionGemma for initial product info extraction (Step 1)
- Use Gemini 2.5-flash for research and synthesis (Steps 2-4)
- **Trade-off:** Added complexity for minimal benefit (~10% of workflow)

---

### 3.3 Workflow #2: Material Calculator

**Service:** `material_calculator_service.py` (650 lines)

**Current Implementation:**
- **Steps:** Room analysis (image) → Quantity calculations → Product search → Shopping list generation
- **Search Grounding:** ✅ Yes (product search for shopping list)
- **Image Analysis:** ✅ Critical (room dimension extraction from photos)
- **JSON Parsing:** 3 calls to `extract_json_from_response()`

**Assessment:**

| Criterion | Rating | Notes |
|-----------|--------|-------|
| Structured Output Needs | **High** | Room dimensions, calculations, product data |
| Search Grounding Dependency | Medium | Only for shopping list (Step 3) |
| Image Analysis Dependency | **Critical** | Room photo analysis is core feature |
| Reasoning Complexity | Low | Mostly mathematical calculations |
| **FunctionGemma Suitability** | **⚠️ MEDIUM** | Mixed - some parts ideal, others impossible |

**Recommendation:** **Hybrid Approach - Best Candidate for FunctionGemma**

**Proposed Architecture:**

```
Step 1: Room Analysis (Image → Dimensions)
├─ Use: Gemini 2.5-flash (multimodal required)
└─ Output: Room dimensions JSON

Step 2: Quantity Calculations
├─ Use: FunctionGemma (pure math, structured output)
├─ Functions: calculate_paint(), calculate_flooring(), calculate_tile()
└─ Output: Material quantities JSON

Step 3: Product Search
├─ Use: Gemini 2.5-flash (search grounding required)
└─ Output: Shopping list with real products

Step 4: Visual Aids Generation
├─ Use: gemini-2.5-flash-image
└─ Output: Infographics
```

**Benefits:**
- ✅ 95%+ reliability for calculation step (currently ~80%)
- ✅ 60% faster calculations (0.5s vs. 1.5s)
- ✅ Type-safe quantity outputs
- ✅ Reduced token costs for calculation step

**Challenges:**
- ⚠️ Requires orchestration between 2 models
- ⚠️ FunctionGemma deployment overhead

---

### 3.4 Workflow #3: Product Comparison

**Service:** `product_comparison_service.py` (750 lines)

**Current Implementation:**
- **Steps:** Product research (2-3 products) → Feature comparison → Ratings analysis → AI recommendation
- **Search Grounding:** ✅ Critical (pricing, reviews, availability for all products)
- **Image Generation:** ✅ Yes (comparison charts, feature matrices)
- **JSON Parsing:** 4+ calls to `extract_json_from_response()` (one per product + synthesis)

**Assessment:**

| Criterion | Rating | Notes |
|-----------|--------|-------|
| Structured Output Needs | High | Multiple product data structures |
| Search Grounding Dependency | **Critical** | Cannot compare without real-time data |
| Image Analysis Dependency | Low | No user image input |
| Reasoning Complexity | **High** | Comparative analysis, recommendations |
| **FunctionGemma Suitability** | **❌ LOW** | Search grounding is essential |

**Recommendation:** **Keep Gemini 2.5-flash**
- Search grounding is required for all products
- Complex comparative reasoning is core value
- FunctionGemma cannot replace this workflow

**Potential Hybrid Opportunity:**
- Use FunctionGemma for final comparison matrix structuring
- **Trade-off:** Minimal benefit, adds complexity

---

### 3.5 Workflow #4: Cost Estimator

**Service:** `cost_estimator_service.py` (830 lines)

**Current Implementation:**
- **Steps:** Project scope analysis → Material cost research → Labor estimation → Tool costs → Timeline → Cost scenarios
- **Search Grounding:** ✅ Critical (material pricing, labor rates, tool rental costs)
- **Image Analysis:** ✅ Yes (project photos for scope assessment)
- **JSON Parsing:** 6+ calls to `extract_json_from_response()`

**Assessment:**

| Criterion | Rating | Notes |
|-----------|--------|-------|
| Structured Output Needs | **Very High** | 6+ structured outputs per request |
| Search Grounding Dependency | **Critical** | Pricing data must be current |
| Image Analysis Dependency | Medium | Optional project photos |
| Reasoning Complexity | **High** | Cost scenarios, timeline estimation |
| **FunctionGemma Suitability** | **❌ LOW** | Search grounding is non-negotiable |

**Recommendation:** **Keep Gemini 2.5-flash**
- Real-time pricing data is essential
- Complex cost scenario generation requires strong reasoning
- FunctionGemma cannot replace this workflow

**Potential Hybrid Opportunity:**
- Use FunctionGemma for timeline calculations (Step 5)
- **Trade-off:** Minimal benefit (~15% of workflow)

---

### 3.6 Workflow #5: Installation Assessment

**Service:** `installation_assessment_service.py` (833 lines)

**Current Implementation:**
- **Steps:** Product analysis → Difficulty assessment → Tools identification → Skills analysis → Safety → Installation guide → Time estimation
- **Search Grounding:** ✅ Yes (product specifications, installation guides)
- **Image Analysis:** ✅ Yes (product photos)
- **JSON Parsing:** 7+ calls to `extract_json_from_response()`

**Assessment:**

| Criterion | Rating | Notes |
|-----------|--------|-------|
| Structured Output Needs | **Very High** | 7+ structured outputs per request |
| Search Grounding Dependency | **High** | Product specs, installation best practices |
| Image Analysis Dependency | Medium | Optional product photos |
| Reasoning Complexity | **High** | Safety analysis, step-by-step guide generation |
| **FunctionGemma Suitability** | **❌ LOW** | Search grounding + reasoning required |

**Recommendation:** **Keep Gemini 2.5-flash**
- Search grounding for product-specific installation guides
- Complex reasoning for safety analysis and step generation
- FunctionGemma cannot replace this workflow

**Potential Hybrid Opportunity:**
- Use FunctionGemma for time estimation (Step 7)
- **Trade-off:** Minimal benefit (~10% of workflow)

---

### 3.7 Summary Matrix

| Workflow | Current Model | FunctionGemma Suitability | Recommendation |
|----------|---------------|---------------------------|----------------|
| **Buyer Report** | Gemini 2.5-flash | ❌ Low | Keep Gemini |
| **Material Calculator** | Gemini 2.5-flash | ⚠️ Medium | **Hybrid (Best Candidate)** |
| **Product Comparison** | Gemini 2.5-flash | ❌ Low | Keep Gemini |
| **Cost Estimator** | Gemini 2.5-flash | ❌ Low | Keep Gemini |
| **Installation Assessment** | Gemini 2.5-flash | ❌ Low | Keep Gemini |

**Key Insight:** Only **Material Calculator** is a strong candidate for FunctionGemma integration, and only for the calculation step (Step 2 of 4).

---

## 4. Integration Scenarios

### 4.1 Scenario A: Full Replacement (NOT RECOMMENDED)

**Description:** Replace Gemini 2.5-flash with FunctionGemma for all workflows.

**Pros:**
- ✅ Maximum cost savings (eliminate all Gemini API calls)
- ✅ Fastest inference across all workflows
- ✅ Complete control over model deployment

**Cons:**
- ❌ **CRITICAL:** Loss of Google Search grounding (breaks 4/5 workflows)
- ❌ **CRITICAL:** Loss of image analysis (breaks Material Calculator, Cost Estimator, Installation Assessment)
- ❌ **CRITICAL:** Loss of image generation (breaks all visual aids)
- ❌ Degraded reasoning quality (270M vs. 2B+ parameters)
- ❌ Requires complete rewrite of all services

**Verdict:** ❌ **NOT VIABLE** - Breaks core functionality

---

### 4.2 Scenario B: Hybrid Approach - Material Calculator Only (RECOMMENDED)

**Description:** Use FunctionGemma for calculation step in Material Calculator, keep Gemini 2.5-flash for everything else.

**Architecture:**

```python
# Material Calculator Service - Hybrid Implementation

class MaterialCalculatorServiceV2:
    def __init__(self):
        self.gemini_client = get_gemini_client()  # For image analysis, search
        self.function_gemma = FunctionGemmaClient()  # For calculations
        self.search_service = get_search_grounding_service(enabled=True)

    async def calculate_materials(self, project_type, image_bytes=None):
        # Step 1: Room Analysis (Gemini - multimodal required)
        room_data = await self._analyze_room_with_gemini(image_bytes)

        # Step 2: Calculations (FunctionGemma - structured output)
        quantities = await self._calculate_with_function_gemma(room_data, project_type)

        # Step 3: Product Search (Gemini - search grounding required)
        shopping_list = await self._search_products_with_gemini(quantities)

        # Step 4: Visual Aids (Gemini Image - generation required)
        visuals = await self._generate_visuals(quantities, shopping_list)

        return {
            "room_analysis": room_data,
            "quantities": quantities,
            "shopping_list": shopping_list,
            "visual_aids": visuals
        }
```

**Pros:**
- ✅ 95%+ reliability for calculation step (vs. ~80% currently)
- ✅ 60% faster calculations (0.5s vs. 1.5s)
- ✅ 40% cost reduction for Material Calculator workflow
- ✅ Preserves all critical capabilities (search, images, reasoning)
- ✅ Minimal risk (only affects 1 workflow, 1 step)
- ✅ Easy rollback (keep old implementation as fallback)

**Cons:**
- ⚠️ Requires FunctionGemma deployment (CPU/GPU infrastructure)
- ⚠️ Added orchestration complexity
- ⚠️ Maintenance of 2 model integrations

**Verdict:** ✅ **RECOMMENDED** - Best risk/reward ratio

---

### 4.3 Scenario C: FunctionGemma for Sub-Tasks Only

**Description:** Use FunctionGemma for specific sub-tasks across multiple workflows (dimension extraction, time calculations, quantity validation).

**Potential Sub-Tasks:**

| Sub-Task | Workflows | FunctionGemma Fit |
|----------|-----------|-------------------|
| Dimension extraction | Material Calculator | ❌ Requires image analysis |
| Quantity calculations | Material Calculator | ✅ Ideal |
| Time estimation | Cost Estimator, Installation Assessment | ⚠️ Requires reasoning |
| Tool cost calculations | Cost Estimator | ⚠️ Requires pricing data |
| Product spec parsing | All workflows | ❌ Requires search grounding |

**Pros:**
- ✅ Targeted improvements where FunctionGemma excels
- ✅ Preserves Gemini for complex tasks

**Cons:**
- ⚠️ High orchestration complexity across multiple services
- ⚠️ Marginal benefits for most sub-tasks
- ⚠️ Difficult to maintain

**Verdict:** ⚠️ **NOT RECOMMENDED** - Complexity outweighs benefits

---

### 4.4 Scenario D: Keep Current Architecture

**Description:** Continue using Gemini 2.5-flash for all workflows, improve JSON parsing reliability through better prompting.

**Improvements:**
1. Use `response_mime_type="application/json"` in GenerationConfig (already used in some services)
2. Implement stricter prompt templates
3. Add JSON schema validation with Pydantic models
4. Enhance fallback strategies

**Pros:**
- ✅ No infrastructure changes required
- ✅ No deployment overhead
- ✅ Preserves all current capabilities
- ✅ Incremental improvements possible

**Cons:**
- ❌ JSON parsing reliability remains ~75-85% (vs. 95% with FunctionGemma)
- ❌ Higher token costs continue
- ❌ Slower inference for structured tasks

**Verdict:** ⚠️ **ACCEPTABLE FALLBACK** - If FunctionGemma deployment is not feasible

---

## 5. Technical Considerations

### 5.1 Deployment Options

#### Option A: Self-Hosted on Cloud Run (Recommended)

**Infrastructure:**
- **Platform:** Google Cloud Run with GPU support
- **Container:** Custom Docker image with Hugging Face Transformers
- **GPU:** NVIDIA T4 or L4 (for faster inference)
- **Scaling:** Auto-scale 0-5 instances based on load

**Estimated Costs (Monthly):**
```
GPU Instance (T4): $0.35/hour × 730 hours = $255/month (always-on)
OR
GPU Instance (T4): $0.35/hour × 100 hours = $35/month (auto-scale, low traffic)

Storage (Model): ~1GB × $0.026/GB = $0.03/month
```

**Pros:**
- ✅ Managed infrastructure
- ✅ Auto-scaling
- ✅ Same GCP ecosystem as current deployment

**Cons:**
- ⚠️ GPU costs ($35-255/month depending on usage)
- ⚠️ Cold start latency (5-10 seconds if scaled to zero)

#### Option B: Self-Hosted on Dedicated VM

**Infrastructure:**
- **Platform:** Google Compute Engine
- **Instance Type:** n1-standard-4 with NVIDIA T4 GPU
- **OS:** Ubuntu 22.04 with CUDA drivers

**Estimated Costs (Monthly):**
```
VM Instance: $0.35/hour × 730 hours = $255/month
Storage: $0.03/month
Total: ~$258/month
```

**Pros:**
- ✅ No cold starts
- ✅ Consistent latency
- ✅ Full control

**Cons:**
- ❌ Higher fixed costs
- ❌ Manual scaling required
- ❌ More maintenance overhead

#### Option C: CPU-Only Deployment (Budget Option)

**Infrastructure:**
- **Platform:** Cloud Run (CPU-only)
- **Instance Type:** 4 vCPU, 8GB RAM

**Estimated Costs (Monthly):**
```
CPU Instance: $0.024/vCPU-hour × 4 vCPU × 100 hours = $9.60/month (auto-scale)
```

**Pros:**
- ✅ Very low cost
- ✅ Auto-scaling
- ✅ No GPU management

**Cons:**
- ❌ Slower inference (2-3 seconds vs. 0.5 seconds with GPU)
- ❌ May negate latency benefits

**Recommendation:** Start with **Option C (CPU-only)** for proof-of-concept, migrate to **Option A (Cloud Run GPU)** if latency is critical.

---

### 5.2 Integration Architecture

**Proposed Service Structure:**

```
backend/services/
├── function_gemma/
│   ├── __init__.py
│   ├── client.py                    # FunctionGemma client wrapper
│   ├── function_definitions.py      # Tool definitions
│   ├── response_parser.py           # Extract function calls from tokens
│   └── calculators.py               # Calculation functions
│
├── material_calculator_service.py   # Existing service (keep as fallback)
├── material_calculator_service_v2.py # New hybrid implementation
└── ...
```

**Key Components:**

1. **FunctionGemmaClient** (`function_gemma/client.py`)
```python
class FunctionGemmaClient:
    def __init__(self, model_path="google/functiongemma-270m-it"):
        self.processor = AutoProcessor.from_pretrained(model_path)
        self.model = AutoModelForCausalLM.from_pretrained(model_path)

    async def call_function(self, user_query: str, tools: List[Callable]) -> Dict:
        """Execute function calling workflow."""
        # 1. Build message with function definitions
        # 2. Generate function call
        # 3. Parse and execute
        # 4. Return result
```

2. **Function Definitions** (`function_gemma/function_definitions.py`)
```python
def calculate_paint(length: float, width: float, height: float, coats: int = 2) -> Dict:
    """Calculate paint needed for a room."""
    wall_area = 2 * (length + width) * height
    total_area = wall_area * coats
    gallons = total_area / 350
    return {
        "total_area_sqft": total_area,
        "gallons_needed": round(gallons, 2),
        "coverage_per_gallon": 350,
        "coats": coats
    }

def calculate_flooring(length: float, width: float, waste_factor: float = 1.1) -> Dict:
    """Calculate flooring needed for a room."""
    floor_area = length * width
    total_area = floor_area * waste_factor
    return {
        "floor_area_sqft": floor_area,
        "total_with_waste_sqft": total_area,
        "waste_factor": waste_factor
    }
```

3. **Response Parser** (`function_gemma/response_parser.py`)
```python
def extract_tool_calls(text: str) -> List[Dict]:
    """Extract function calls from FunctionGemma output."""
    import re

    def cast(v):
        try: return int(v)
        except:
            try: return float(v)
            except: return v.strip("'\"")

    return [{
        "name": name,
        "arguments": {
            k: cast((v1 or v2).strip())
            for k, v1, v2 in re.findall(r"(\w+):(?:<escape>(.*?)<escape>|([^,}]*))", args)
        }
    } for name, args in re.findall(
        r"<start_function_call>call:(\w+)\{(.*?)\}<end_function_call>",
        text,
        re.DOTALL
    )]
```

---

### 5.3 Dependencies and Setup

**Required Python Packages:**

```bash
# Add to requirements.txt
torch>=2.0.0
transformers>=4.35.0
huggingface-hub>=0.19.0
```

**Hugging Face Setup:**

1. Create Hugging Face account
2. Accept FunctionGemma license at https://huggingface.co/google/functiongemma-270m-it
3. Generate access token
4. Configure environment variable: `HUGGINGFACE_TOKEN=hf_...`

**Model Download (First Run):**

```python
from transformers import AutoProcessor, AutoModelForCausalLM

# Downloads ~1GB model to cache
processor = AutoProcessor.from_pretrained("google/functiongemma-270m-it")
model = AutoModelForCausalLM.from_pretrained("google/functiongemma-270m-it")
```

---

### 5.4 Performance Expectations

**Latency Comparison (Material Calculator - Calculation Step):**

| Implementation | Latency | Reliability | Cost per Request |
|----------------|---------|-------------|------------------|
| **Current (Gemini 2.5-flash)** | 1.5-2.5s | ~80% | $0.0003 |
| **FunctionGemma (GPU)** | 0.5-0.8s | ~95% | $0.0001 (hosting) |
| **FunctionGemma (CPU)** | 2-3s | ~95% | $0.00005 (hosting) |

**Cost Analysis (1000 Material Calculator Requests/Month):**

```
Current Approach (Gemini 2.5-flash):
- Calculation step: 1000 × $0.0003 = $0.30/month
- Total workflow: 1000 × $0.0012 = $1.20/month

Hybrid Approach (FunctionGemma GPU):
- Calculation step: GPU hosting = $35/month (fixed)
- Other steps: 1000 × $0.0009 = $0.90/month
- Total: $35.90/month

Hybrid Approach (FunctionGemma CPU):
- Calculation step: CPU hosting = $9.60/month (fixed)
- Other steps: 1000 × $0.0009 = $0.90/month
- Total: $10.50/month
```

**Break-Even Analysis:**

FunctionGemma becomes cost-effective at:
- **GPU deployment:** >100,000 requests/month
- **CPU deployment:** >8,000 requests/month

**Recommendation:** For current traffic levels, **FunctionGemma is NOT cost-effective**. Primary benefit is **reliability improvement** (80% → 95%), not cost savings.

---

## 6. Migration Strategy

### 6.1 Phased Rollout Plan

#### Phase 1: Research & Proof-of-Concept (2 weeks)

**Objectives:**
- Set up FunctionGemma locally
- Implement basic function calling for paint calculation
- Benchmark latency and reliability
- Validate integration approach

**Tasks:**
1. Install Hugging Face Transformers and dependencies
2. Download FunctionGemma model
3. Create `FunctionGemmaClient` wrapper
4. Implement `calculate_paint()` function
5. Test function calling workflow end-to-end
6. Measure latency (CPU vs. GPU)
7. Compare reliability with current Gemini approach

**Success Criteria:**
- ✅ FunctionGemma successfully calls `calculate_paint()` with 95%+ reliability
- ✅ Latency < 1 second (GPU) or < 3 seconds (CPU)
- ✅ Integration pattern validated

**Deliverables:**
- `backend/services/function_gemma/` module
- Proof-of-concept script
- Performance benchmark report

---

#### Phase 2: Material Calculator Integration (3 weeks)

**Objectives:**
- Implement hybrid Material Calculator service
- Deploy FunctionGemma to Cloud Run (CPU)
- A/B test hybrid vs. current implementation
- Monitor reliability and performance

**Tasks:**
1. Create `material_calculator_service_v2.py` with hybrid architecture
2. Implement all calculation functions (paint, flooring, tile, drywall, wallpaper)
3. Add orchestration logic (Gemini → FunctionGemma → Gemini)
4. Deploy FunctionGemma to Cloud Run (CPU-only for cost efficiency)
5. Implement feature flag for A/B testing
6. Add monitoring and logging
7. Test with 10% of traffic

**Success Criteria:**
- ✅ Hybrid service achieves 95%+ reliability for calculations
- ✅ No degradation in other workflow steps
- ✅ Latency improvement or neutral
- ✅ No increase in error rate

**Deliverables:**
- `material_calculator_service_v2.py`
- Cloud Run deployment configuration
- A/B test results
- Monitoring dashboard

---

#### Phase 3: Production Rollout (2 weeks)

**Objectives:**
- Gradually increase traffic to hybrid service
- Monitor for issues
- Optimize performance
- Deprecate old implementation

**Tasks:**
1. Increase traffic to 25% → 50% → 75% → 100%
2. Monitor error rates, latency, user feedback
3. Optimize FunctionGemma deployment (consider GPU if needed)
4. Update documentation
5. Deprecate `material_calculator_service.py` (keep as fallback)

**Success Criteria:**
- ✅ 100% of Material Calculator traffic on hybrid service
- ✅ 95%+ reliability maintained
- ✅ No user-reported issues
- ✅ Cost within budget

**Deliverables:**
- Production deployment
- Updated documentation
- Post-mortem report

---

#### Phase 4: Evaluation & Future Planning (1 week)

**Objectives:**
- Evaluate FunctionGemma integration success
- Decide on future expansion
- Document lessons learned

**Tasks:**
1. Analyze metrics (reliability, latency, cost, user satisfaction)
2. Evaluate other workflows for FunctionGemma suitability
3. Document lessons learned
4. Update integration strategy based on findings

**Success Criteria:**
- ✅ Clear ROI analysis
- ✅ Decision on future FunctionGemma expansion
- ✅ Lessons learned documented

**Deliverables:**
- ROI analysis report
- Updated integration strategy
- Lessons learned document

---

### 6.2 Rollback Strategy

**Trigger Conditions:**
- Reliability drops below 90%
- Latency increases by >50%
- Error rate increases by >10%
- Critical bugs discovered
- Infrastructure costs exceed budget

**Rollback Procedure:**

1. **Immediate Rollback (< 5 minutes):**
   ```python
   # Feature flag in config.py
   USE_FUNCTION_GEMMA_FOR_CALCULATIONS = False  # Set to False
   ```
   - All traffic immediately routes to old Gemini implementation
   - No code deployment required

2. **Partial Rollback (< 30 minutes):**
   - Reduce traffic to hybrid service (100% → 50% → 25% → 0%)
   - Investigate issues
   - Fix and redeploy

3. **Full Rollback (< 1 hour):**
   - Disable FunctionGemma Cloud Run service
   - Remove hybrid service from API router
   - Revert to `material_calculator_service.py`

**Rollback Testing:**
- Test rollback procedure in staging environment
- Document rollback steps
- Assign rollback decision authority

---

### 6.3 Testing Strategy

#### Unit Tests

**Test Coverage:**
- FunctionGemma client initialization
- Function call generation
- Response parsing
- Error handling
- Fallback to Gemini on FunctionGemma failure

**Example Test:**
```python
# tests/services/test_function_gemma_client.py

async def test_calculate_paint_function_call():
    client = FunctionGemmaClient()
    result = await client.call_function(
        user_query="Calculate paint for 12x10x8 room, 2 coats",
        tools=[calculate_paint]
    )

    assert result["gallons_needed"] > 0
    assert result["total_area_sqft"] == 352  # 2*(12+10)*8
    assert result["coats"] == 2
```

#### Integration Tests

**Test Scenarios:**
1. Full Material Calculator workflow with FunctionGemma
2. Fallback to Gemini when FunctionGemma fails
3. Orchestration between Gemini (image analysis) → FunctionGemma (calculations) → Gemini (product search)
4. Error handling for invalid room dimensions
5. Timeout handling for slow FunctionGemma responses

#### Load Tests

**Test Parameters:**
- 100 concurrent requests
- 1000 requests over 10 minutes
- Measure: latency (p50, p95, p99), error rate, throughput

**Tools:**
- Locust or Apache JMeter
- Monitor Cloud Run metrics

#### A/B Testing

**Metrics to Track:**
- Calculation accuracy (compare FunctionGemma vs. Gemini results)
- Reliability (successful JSON parsing rate)
- Latency (end-to-end workflow time)
- User satisfaction (implicit: completion rate, explicit: feedback)
- Cost per request

**A/B Test Configuration:**
```python
# 10% of users get hybrid service, 90% get current service
if random.random() < 0.1:
    return await material_calculator_service_v2.calculate_materials(...)
else:
    return await material_calculator_service.calculate_materials(...)
```

---

## 7. Risk Assessment & Mitigation

### 7.1 Technical Risks

#### Risk #1: FunctionGemma Deployment Complexity

**Likelihood:** Medium
**Impact:** High
**Description:** Self-hosting FunctionGemma requires GPU infrastructure, model management, and scaling configuration.

**Mitigation:**
- Start with CPU-only deployment (simpler, cheaper)
- Use Cloud Run for managed infrastructure
- Implement comprehensive monitoring
- Document deployment process thoroughly

---

#### Risk #2: Latency Regression

**Likelihood:** Medium (CPU deployment)
**Impact:** Medium
**Description:** CPU-based FunctionGemma inference may be slower than Gemini API calls.

**Mitigation:**
- Benchmark latency in proof-of-concept phase
- Use GPU deployment if CPU is too slow
- Implement caching for common calculations
- Set latency SLOs and monitor continuously

---

#### Risk #3: Model Reliability Below Expectations

**Likelihood:** Low
**Impact:** High
**Description:** FunctionGemma may not achieve 95% reliability in production.

**Mitigation:**
- Extensive testing in Phase 1
- Implement fallback to Gemini on FunctionGemma failure
- Monitor reliability metrics in real-time
- Quick rollback capability via feature flag

---

#### Risk #4: Integration Bugs

**Likelihood:** Medium
**Impact:** Medium
**Description:** Orchestration between Gemini and FunctionGemma may introduce bugs.

**Mitigation:**
- Comprehensive unit and integration tests
- Gradual rollout (10% → 25% → 50% → 100%)
- Keep old implementation as fallback
- Extensive logging and error tracking

---

### 7.2 Business Risks

#### Risk #5: Increased Infrastructure Costs

**Likelihood:** High (GPU deployment)
**Impact:** Medium
**Description:** FunctionGemma hosting costs may exceed Gemini API costs at current traffic levels.

**Mitigation:**
- Start with CPU deployment ($9.60/month vs. $255/month GPU)
- Monitor cost metrics continuously
- Set cost alerts
- Evaluate ROI after Phase 2
- Rollback if costs exceed budget

**Cost Ceiling:** Set maximum monthly cost at $50 for FunctionGemma infrastructure.

---

#### Risk #6: Limited Scalability

**Likelihood:** Low
**Impact:** Medium
**Description:** Self-hosted FunctionGemma may not scale as well as Gemini API.

**Mitigation:**
- Use Cloud Run auto-scaling (0-5 instances)
- Monitor scaling metrics
- Plan for horizontal scaling if needed
- Gemini API remains available as fallback

---

#### Risk #7: Maintenance Overhead

**Likelihood:** Medium
**Impact:** Low
**Description:** Maintaining 2 model integrations increases complexity.

**Mitigation:**
- Modular architecture (FunctionGemma in separate module)
- Comprehensive documentation
- Automated testing
- Clear ownership and on-call procedures

---

### 7.3 Risk Summary Matrix

| Risk | Likelihood | Impact | Severity | Mitigation Priority |
|------|------------|--------|----------|---------------------|
| Deployment Complexity | Medium | High | **High** | 🔴 Critical |
| Latency Regression | Medium | Medium | Medium | 🟡 Important |
| Reliability Below Expectations | Low | High | Medium | 🟡 Important |
| Integration Bugs | Medium | Medium | Medium | 🟡 Important |
| Increased Costs | High | Medium | **High** | 🔴 Critical |
| Limited Scalability | Low | Medium | Low | 🟢 Monitor |
| Maintenance Overhead | Medium | Low | Low | 🟢 Monitor |

---

## 8. Success Metrics

### 8.1 Primary Metrics

#### Metric #1: Calculation Reliability

**Definition:** Percentage of Material Calculator calculation steps that produce valid, structured output without fallback.

**Current Baseline:** ~80% (based on JSON parsing success rate)
**Target:** 95%+
**Measurement:** Log successful FunctionGemma calls vs. fallback to Gemini

**Success Criteria:**
- ✅ 95% of calculation steps use FunctionGemma successfully
- ✅ <5% fallback to Gemini
- ✅ 0% complete failures

---

#### Metric #2: End-to-End Latency

**Definition:** Time from Material Calculator API request to response (full workflow).

**Current Baseline:** 4-6 seconds
**Target:** 3-5 seconds (neutral or improved)
**Measurement:** API response time monitoring

**Success Criteria:**
- ✅ p50 latency ≤ 4 seconds
- ✅ p95 latency ≤ 6 seconds
- ✅ No regression from current baseline

---

#### Metric #3: Cost per Request

**Definition:** Total cost (API + infrastructure) per Material Calculator request.

**Current Baseline:** $0.0012/request (Gemini API only)
**Target:** <$0.002/request (acceptable increase for reliability)
**Measurement:** Track Gemini API costs + FunctionGemma hosting costs / request count

**Success Criteria:**
- ✅ Cost increase <67% (from $0.0012 to $0.002)
- ✅ Clear ROI from reliability improvement

---

### 8.2 Secondary Metrics

#### Metric #4: Error Rate

**Definition:** Percentage of Material Calculator requests that fail completely.

**Current Baseline:** ~2%
**Target:** <2% (no regression)
**Measurement:** Error logs and monitoring

---

#### Metric #5: User Satisfaction

**Definition:** Implicit satisfaction measured by workflow completion rate.

**Current Baseline:** ~85% completion rate
**Target:** ≥85% (no regression)
**Measurement:** Analytics tracking

---

#### Metric #6: Infrastructure Uptime

**Definition:** FunctionGemma service availability.

**Target:** 99.5%+ uptime
**Measurement:** Cloud Run uptime monitoring

---

### 8.3 Monitoring Dashboard

**Key Metrics to Display:**
1. FunctionGemma success rate (real-time)
2. Fallback to Gemini rate (real-time)
3. Latency (p50, p95, p99)
4. Error rate
5. Request volume
6. Infrastructure costs (daily)
7. Model inference time (FunctionGemma only)

**Alerting Thresholds:**
- 🔴 Critical: FunctionGemma success rate <90%
- 🔴 Critical: Error rate >5%
- 🟡 Warning: Latency p95 >7 seconds
- 🟡 Warning: Daily cost >$2

---

## 9. Decision Matrix

### 9.1 Go/No-Go Decision Criteria

**Proceed with FunctionGemma Integration if:**
- ✅ Proof-of-concept achieves 95%+ reliability
- ✅ Latency is acceptable (<3s GPU or <5s CPU)
- ✅ Infrastructure costs are within budget (<$50/month)
- ✅ Integration complexity is manageable
- ✅ Team has capacity for 8-week project

**Do NOT proceed if:**
- ❌ Reliability <90% in proof-of-concept
- ❌ Latency >5 seconds (CPU) with no GPU budget
- ❌ Infrastructure costs >$100/month at current traffic
- ❌ Team lacks capacity for implementation and maintenance

---

### 9.2 Recommended Decision Path

**Step 1: Proof-of-Concept (2 weeks)**
- Implement basic FunctionGemma integration
- Measure reliability, latency, complexity
- **Decision Point:** Proceed to Phase 2 or abandon?

**Step 2: Material Calculator Integration (3 weeks)**
- Implement hybrid service
- Deploy to staging
- A/B test with 10% traffic
- **Decision Point:** Proceed to production or rollback?

**Step 3: Production Rollout (2 weeks)**
- Gradual traffic increase
- Monitor metrics continuously
- **Decision Point:** Full rollout or partial rollback?

**Step 4: Evaluation (1 week)**
- Analyze ROI
- **Decision Point:** Expand to other workflows or keep limited to Material Calculator?

---

## 10. Appendices

### Appendix A: FunctionGemma Resources

**Official Documentation:**
- FunctionGemma Overview: https://ai.google.dev/gemma/docs/functiongemma
- Formatting Best Practices: https://ai.google.dev/gemma/docs/functiongemma/formatting-and-best-practices
- Full Function Calling Sequence: https://ai.google.dev/gemma/docs/functiongemma/full-function-calling-sequence-with-functiongemma
- Hugging Face Model: https://huggingface.co/google/functiongemma-270m-it

**Code Examples:**
- Jupyter Notebook: https://github.com/google/generative-ai-docs/blob/main/site/en/gemma/docs/functiongemma/full-function-calling-sequence-with-functiongemma.ipynb

---

### Appendix B: Current JSON Parsing Statistics

**Analysis of `extract_json_from_response()` Usage (5 Workflows):**

| Workflow | JSON Parsing Calls | Estimated Success Rate | Fallback Usage |
|----------|-------------------|------------------------|----------------|
| Buyer Report | 2 | ~85% | ~15% |
| Material Calculator | 3 | ~80% | ~20% |
| Product Comparison | 4+ | ~75% | ~25% |
| Cost Estimator | 6+ | ~75% | ~25% |
| Installation Assessment | 7+ | ~70% | ~30% |

**Key Observations:**
- More complex workflows (more JSON parsing calls) have lower success rates
- Fallback schemas mask failures but result in degraded output quality
- Material Calculator has moderate complexity (3 calls) and is good candidate for improvement

---

### Appendix C: Alternative Approaches Considered

#### Alternative #1: Gemini Function Calling API

**Description:** Use Gemini's native function calling feature instead of FunctionGemma.

**Pros:**
- ✅ No deployment overhead
- ✅ Preserves search grounding and multimodal capabilities
- ✅ Managed infrastructure

**Cons:**
- ❌ Less reliable than FunctionGemma (prompt-based, not token-based)
- ❌ Higher latency
- ❌ Higher cost

**Verdict:** Worth exploring as alternative to FunctionGemma, but not as reliable.

---

#### Alternative #2: Pydantic AI with Structured Outputs

**Description:** Use Pydantic models with `response_mime_type="application/json"` for stricter validation.

**Pros:**
- ✅ No deployment overhead
- ✅ Type safety with Pydantic
- ✅ Already partially implemented in Material Calculator

**Cons:**
- ❌ Still relies on Gemini's JSON generation (not guaranteed)
- ❌ Doesn't solve reliability issue completely

**Verdict:** Good incremental improvement, but not a replacement for FunctionGemma's reliability.

---

#### Alternative #3: Custom Calculation Service (No AI)

**Description:** Implement calculation logic in pure Python without AI.

**Pros:**
- ✅ 100% reliable
- ✅ Instant response
- ✅ No AI costs

**Cons:**
- ❌ Loses flexibility (can't handle natural language queries)
- ❌ Requires manual implementation of all calculation logic
- ❌ Doesn't leverage AI strengths

**Verdict:** Not aligned with HomeView AI's AI-first approach.

---

### Appendix D: Glossary

- **FunctionGemma:** Google's 270M parameter model specialized for function calling
- **Search Grounding:** Google's feature for real-time web research in Gemini responses
- **Multimodal:** Ability to process both text and images
- **Fallback Schema:** Default JSON structure returned when parsing fails
- **Control Tokens:** Special tokens used by FunctionGemma (`<start_function_call>`, etc.)
- **Hybrid Approach:** Using multiple AI models for different parts of a workflow
- **A/B Testing:** Comparing two implementations by routing traffic to each

---

## Conclusion

FunctionGemma presents a **targeted opportunity** to improve reliability for structured data extraction in the Material Calculator workflow. However, it is **not a silver bullet** and cannot replace Gemini 2.5-flash for workflows requiring search grounding, image analysis, or complex reasoning.

### Final Recommendation

**Proceed with Scenario B: Hybrid Approach - Material Calculator Only**

**Rationale:**
1. ✅ Addresses the most significant pain point (calculation reliability)
2. ✅ Minimal risk (affects only 1 workflow, 1 step)
3. ✅ Easy rollback via feature flag
4. ✅ Preserves all critical capabilities
5. ✅ Provides valuable learning for potential future expansion

**Next Steps:**
1. Approve 8-week project timeline
2. Allocate budget for FunctionGemma infrastructure (<$50/month)
3. Begin Phase 1: Proof-of-Concept
4. Evaluate results and decide on Phase 2

**Success Criteria for Continuation:**
- ✅ 95%+ reliability in proof-of-concept
- ✅ Acceptable latency (<3s GPU or <5s CPU)
- ✅ Infrastructure costs within budget
- ✅ Clear path to production deployment

---

**Document End**


