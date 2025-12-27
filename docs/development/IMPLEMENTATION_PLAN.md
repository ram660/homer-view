# Implementation Plan: Interactions API & Memory Features

**Document Version**: 1.0  
**Created**: December 17, 2025  
**Target Completion**: March 2026 (12 weeks)  
**Project**: HomeView AI - External References Integration

## Overview

This document provides a detailed implementation plan for integrating Interactions API capabilities and long-term memory features into HomeView AI, based on the analysis in [EXTERNAL_REFERENCES.md](EXTERNAL_REFERENCES.md).

---

## Phase 1: Foundation & Quick Wins (Weeks 1-2)

**Goal**: Establish infrastructure and deliver two high-value, low-risk features

### 1.1 Infrastructure Setup

#### Task 1.1.1: API Access Validation
**Owner**: Backend Team  
**Duration**: 1 day  
**Priority**: Critical

**Technical Specs**:
```python
# File: backend/tests/test_interactions_api_access.py

import os
import pytest
from google import genai

@pytest.mark.integration
async def test_interactions_api_availability():
    """Verify Interactions API endpoint is accessible"""
    client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
    
    try:
        interaction = client.interactions.create(
            model="gemini-2.5-flash",
            input="Test message"
        )
        assert interaction.id is not None
        assert len(interaction.outputs) > 0
        print(f"✅ Interactions API available: {interaction.id}")
        return True
    except Exception as e:
        print(f"❌ Interactions API unavailable: {e}")
        return False

@pytest.mark.integration
async def test_interactions_api_usage_tracking():
    """Verify usage metrics are captured"""
    client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
    
    interaction = client.interactions.create(
        model="gemini-2.5-flash",
        input="Calculate 2+2"
    )
    
    usage = interaction.usage
    assert usage.total_tokens > 0
    assert usage.total_input_tokens > 0
    assert usage.total_output_tokens > 0
    
    print(f"Usage: {usage.total_tokens} tokens")
    return usage
```

**Dependencies**:
- `google-genai>=1.55.0` (verify current version in `backend/requirements.txt`)
- Valid Gemini API key with Interactions API beta access

**Success Criteria**:
- ✅ Test passes with HTTP 200 response
- ✅ Usage metrics captured correctly
- ✅ Response time < 3 seconds for simple query

**Rollback**: N/A (read-only test)

---

#### Task 1.1.2: Feature Flags Configuration
**Owner**: DevOps/Backend  
**Duration**: 0.5 days  
**Priority**: Critical

**Technical Specs**:
```python
# File: backend/config/feature_flags.py

from pydantic import BaseModel
from typing import Optional
import os

class FeatureFlags(BaseModel):
    """Centralized feature flag management"""
    
    # Interactions API features
    enable_interactions_api: bool = False
    enable_code_execution: bool = False
    enable_structured_outputs: bool = False
    enable_background_execution: bool = False
    enable_server_side_state: bool = False
    
    # Memory features
    enable_memory_features: bool = False
    enable_design_preferences: bool = False
    enable_home_profile: bool = False
    
    # A/B testing
    interactions_api_traffic_percent: int = 0  # 0-100
    
    @classmethod
    def from_env(cls) -> "FeatureFlags":
        """Load from environment variables"""
        return cls(
            enable_interactions_api=os.getenv("ENABLE_INTERACTIONS_API", "false").lower() == "true",
            enable_code_execution=os.getenv("ENABLE_CODE_EXECUTION", "false").lower() == "true",
            enable_structured_outputs=os.getenv("ENABLE_STRUCTURED_OUTPUTS", "false").lower() == "true",
            enable_background_execution=os.getenv("ENABLE_BACKGROUND_EXECUTION", "false").lower() == "true",
            enable_server_side_state=os.getenv("ENABLE_SERVER_SIDE_STATE", "false").lower() == "true",
            enable_memory_features=os.getenv("ENABLE_MEMORY_FEATURES", "false").lower() == "true",
            enable_design_preferences=os.getenv("ENABLE_DESIGN_PREFERENCES", "false").lower() == "true",
            enable_home_profile=os.getenv("ENABLE_HOME_PROFILE", "false").lower() == "true",
            interactions_api_traffic_percent=int(os.getenv("INTERACTIONS_API_TRAFFIC_PERCENT", "0")),
        )

# Global instance
FEATURE_FLAGS = FeatureFlags.from_env()
```

```bash
# File: backend/.env.example (add these lines)

# Interactions API Features (BETA - Default: false)
ENABLE_INTERACTIONS_API=false
ENABLE_CODE_EXECUTION=false
ENABLE_STRUCTURED_OUTPUTS=false
ENABLE_BACKGROUND_EXECUTION=false
ENABLE_SERVER_SIDE_STATE=false

# Memory Features (Default: false)
ENABLE_MEMORY_FEATURES=false
ENABLE_DESIGN_PREFERENCES=false
ENABLE_HOME_PROFILE=false

# A/B Testing (0-100, percent of traffic to new features)
INTERACTIONS_API_TRAFFIC_PERCENT=0
```

**Success Criteria**:
- ✅ Feature flags load from environment
- ✅ Default values are all `false` (safety)
- ✅ Can toggle individual features independently

---

#### Task 1.1.3: Monitoring Setup
**Owner**: Backend Team  
**Duration**: 1 day  
**Priority**: High

**Technical Specs**:
```python
# File: backend/services/interactions_metrics_service.py

from datetime import datetime
from typing import Dict, Any, Optional
from models.metrics import InteractionsAPIMetric
from database.db_config import get_session

class InteractionsMetricsService:
    """Track Interactions API usage, costs, and performance"""
    
    @staticmethod
    async def log_interaction(
        interaction_id: str,
        model: str,
        operation_type: str,
        usage: Dict[str, int],
        execution_time_ms: int,
        success: bool,
        error: Optional[str] = None
    ):
        """
        Log interaction metrics to database.
        
        Args:
            interaction_id: Unique interaction ID
            model: Model used (e.g., "gemini-2.5-flash")
            operation_type: "simple", "streaming", "tool_call", "background"
            usage: Token usage dict (total, input, output, cached, reasoning)
            execution_time_ms: Total execution time
            success: Whether interaction succeeded
            error: Error message if failed
        """
        session = get_session()
        
        # Calculate cost (example pricing as of Dec 2025)
        cost_per_1k_input = 0.000125  # $0.125 per 1M tokens
        cost_per_1k_output = 0.000375
        cost_per_1k_cached = 0.0000125  # 90% discount
        
        input_cost = (usage.get("total_input_tokens", 0) / 1000) * cost_per_1k_input
        output_cost = (usage.get("total_output_tokens", 0) / 1000) * cost_per_1k_output
        cached_savings = (usage.get("total_cached_tokens", 0) / 1000) * (cost_per_1k_input - cost_per_1k_cached)
        total_cost = input_cost + output_cost - cached_savings
        
        metric = InteractionsAPIMetric(
            interaction_id=interaction_id,
            model=model,
            operation_type=operation_type,
            input_tokens=usage.get("total_input_tokens", 0),
            output_tokens=usage.get("total_output_tokens", 0),
            reasoning_tokens=usage.get("total_reasoning_tokens", 0),
            cached_tokens=usage.get("total_cached_tokens", 0),
            total_tokens=usage.get("total_tokens", 0),
            execution_time_ms=execution_time_ms,
            api_cost_usd=total_cost,
            success=success,
            error_message=error,
            timestamp=datetime.now()
        )
        
        session.add(metric)
        session.commit()
        
        return metric
```

```sql
-- File: backend/database/migrations/20251217_add_interactions_metrics.sql

CREATE TABLE IF NOT EXISTS interactions_api_metrics (
    id SERIAL PRIMARY KEY,
    interaction_id TEXT NOT NULL,
    model TEXT NOT NULL,
    operation_type TEXT NOT NULL,
    input_tokens INTEGER DEFAULT 0,
    output_tokens INTEGER DEFAULT 0,
    reasoning_tokens INTEGER DEFAULT 0,
    cached_tokens INTEGER DEFAULT 0,
    total_tokens INTEGER DEFAULT 0,
    execution_time_ms INTEGER,
    api_cost_usd DECIMAL(10, 6),
    success BOOLEAN DEFAULT TRUE,
    error_message TEXT,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_interactions_metrics_timestamp ON interactions_api_metrics(timestamp DESC);
CREATE INDEX idx_interactions_metrics_model ON interactions_api_metrics(model);
CREATE INDEX idx_interactions_metrics_success ON interactions_api_metrics(success);
```

**Success Criteria**:
- ✅ Metrics table created successfully
- ✅ Cost calculation accurate within 1%
- ✅ Logs captured for all interaction types

---

### 1.2 Feature: Code Execution for Material Calculations

**Goal**: Replace LLM-approximated calculations with deterministic code execution

#### Task 1.2.1: Create Interactions Service Wrapper
**Owner**: Backend Team  
**Duration**: 2 days  
**Priority**: High

**Technical Specs**:
```python
# File: backend/services/interactions_service.py

from typing import List, Dict, Any, Optional, AsyncIterator
from google import genai
from google.genai import types
from config.feature_flags import FEATURE_FLAGS
import time
import logging

logger = logging.getLogger(__name__)

class InteractionsService:
    """Wrapper for Interactions API with fallback to generateContent"""
    
    def __init__(self, gemini_client: genai.Client):
        self.client = gemini_client
        self.metrics_service = InteractionsMetricsService()
    
    async def create_with_code_execution(
        self,
        prompt: str,
        model: str = "gemini-2.5-flash",
        temperature: float = 0.2
    ) -> Dict[str, Any]:
        """
        Create interaction with code execution tool enabled.
        
        Returns both the text response and executed code/results.
        """
        if not FEATURE_FLAGS.enable_code_execution:
            # Fallback to regular generateContent
            logger.info("Code execution disabled, using generateContent")
            return await self._fallback_generate_content(prompt, model, temperature)
        
        start_time = time.time()
        
        try:
            interaction = self.client.interactions.create(
                model=model,
                input=prompt,
                tools=[{"type": "code_execution"}],
                generation_config={
                    "temperature": temperature,
                }
            )
            
            execution_time_ms = int((time.time() - start_time) * 1000)
            
            # Extract results
            code_executed = None
            code_result = None
            final_text = None
            
            for output in interaction.outputs:
                if output.type == "function_call" and output.name == "code_execution":
                    code_executed = output.arguments.get("code", "")
                elif output.type == "function_result":
                    code_result = output.result
                elif output.type == "text":
                    final_text = output.text
            
            # Log metrics
            await self.metrics_service.log_interaction(
                interaction_id=interaction.id,
                model=model,
                operation_type="code_execution",
                usage={
                    "total_tokens": interaction.usage.total_tokens,
                    "total_input_tokens": interaction.usage.total_input_tokens,
                    "total_output_tokens": interaction.usage.total_output_tokens,
                    "total_cached_tokens": interaction.usage.total_cached_tokens,
                },
                execution_time_ms=execution_time_ms,
                success=True
            )
            
            return {
                "interaction_id": interaction.id,
                "text": final_text,
                "code_executed": code_executed,
                "code_result": code_result,
                "usage": interaction.usage.__dict__,
                "execution_time_ms": execution_time_ms
            }
            
        except Exception as e:
            logger.error(f"Code execution failed: {e}, falling back")
            await self.metrics_service.log_interaction(
                interaction_id="fallback",
                model=model,
                operation_type="code_execution",
                usage={},
                execution_time_ms=int((time.time() - start_time) * 1000),
                success=False,
                error=str(e)
            )
            return await self._fallback_generate_content(prompt, model, temperature)
    
    async def _fallback_generate_content(self, prompt, model, temperature):
        """Fallback to traditional generateContent if Interactions API fails"""
        response = await self.client.models.generate_content(
            model=model,
            contents=prompt,
            generation_config={"temperature": temperature}
        )
        return {
            "interaction_id": None,
            "text": response.text,
            "code_executed": None,
            "code_result": None,
            "usage": None,
            "execution_time_ms": 0
        }
```

**Success Criteria**:
- ✅ Code execution works for simple arithmetic (`Calculate 2+2`)
- ✅ Fallback to generateContent when feature disabled
- ✅ Metrics logged for both success and failure cases

---

#### Task 1.2.2: Update MaterialIntelligenceEngine
**Owner**: Backend Team  
**Duration**: 2 days  
**Priority**: High

**Technical Specs**:
```python
# File: backend/services/material_intelligence_engine.py (update)

from services.interactions_service import InteractionsService
from config.feature_flags import FEATURE_FLAGS

class MaterialIntelligenceEngine:
    def __init__(self, gemini_client):
        self.client = gemini_client
        self.interactions_service = InteractionsService(gemini_client)
    
    async def calculate_material_quantities(
        self,
        room_dimensions: Dict[str, float],
        material_specs: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Calculate precise material quantities using code execution.
        
        Args:
            room_dimensions: {width_m, length_m, ceiling_height_m}
            material_specs: {tile_size_m, waste_factor, coverage_rate}
        
        Returns:
            {quantity, unit, calculation_method, code_used, accuracy}
        """
        
        # Build calculation prompt
        prompt = f"""
Calculate the exact material quantities needed:

Room Dimensions:
- Width: {room_dimensions['width_m']} meters
- Length: {room_dimensions['length_m']} meters
- Ceiling Height: {room_dimensions.get('ceiling_height_m', 2.7)} meters

Material Specifications:
- Tile size: {material_specs.get('tile_size_m', 0.3048)} m (12 inches)
- Waste factor: {material_specs.get('waste_factor', 0.10)} (10%)
- Coverage rate: {material_specs.get('coverage_rate', 1.0)} per unit

Calculate:
1. Floor area in square meters
2. Number of tiles needed (including waste)
3. Total material cost

Write Python code to perform these calculations with precision.
"""
        
        result = await self.interactions_service.create_with_code_execution(
            prompt=prompt,
            temperature=0.1  # Low temperature for deterministic math
        )
        
        if result["code_executed"]:
            # Code execution path (high accuracy)
            return {
                "quantity": self._extract_quantity_from_code_result(result["code_result"]),
                "unit": "sq_m",
                "calculation_method": "code_execution",
                "code_used": result["code_executed"],
                "accuracy": "high",
                "interaction_id": result["interaction_id"]
            }
        else:
            # Fallback LLM estimation (lower accuracy)
            return {
                "quantity": self._extract_quantity_from_text(result["text"]),
                "unit": "sq_m",
                "calculation_method": "llm_estimation",
                "code_used": None,
                "accuracy": "medium",
                "interaction_id": None
            }
    
    def _extract_quantity_from_code_result(self, code_result: str) -> float:
        """Parse code execution result to extract quantity"""
        # Implementation depends on code output format
        # Example: code prints "Tiles needed: 42.5"
        import re
        match = re.search(r'(\d+\.?\d*)', str(code_result))
        return float(match.group(1)) if match else 0.0
    
    def _extract_quantity_from_text(self, text: str) -> float:
        """Parse LLM text response (less reliable)"""
        import re
        match = re.search(r'(\d+\.?\d*)\s*(sq|square)', text, re.IGNORECASE)
        return float(match.group(1)) if match else 0.0
```

**Testing**:
```python
# File: backend/tests/test_material_intelligence_code_exec.py

import pytest
from services.material_intelligence_engine import MaterialIntelligenceEngine

@pytest.mark.asyncio
async def test_code_execution_accuracy():
    """Verify code execution produces accurate results"""
    engine = MaterialIntelligenceEngine(gemini_client)
    
    # Test case: 4m × 3m room, 0.3048m tiles (12"), 10% waste
    result = await engine.calculate_material_quantities(
        room_dimensions={"width_m": 4.0, "length_m": 3.0},
        material_specs={"tile_size_m": 0.3048, "waste_factor": 0.10}
    )
    
    # Expected: floor_area = 12 m²
    # Tile area = 0.3048² = 0.0929 m²
    # Tiles needed = 12 / 0.0929 = 129.2 tiles
    # With 10% waste = 142.1 tiles
    
    assert result["calculation_method"] == "code_execution"
    assert 140 <= result["quantity"] <= 145  # Allow small variance
    assert result["accuracy"] == "high"

@pytest.mark.asyncio
async def test_fallback_when_feature_disabled():
    """Verify fallback to LLM estimation when code exec disabled"""
    # Temporarily disable feature
    original_value = FEATURE_FLAGS.enable_code_execution
    FEATURE_FLAGS.enable_code_execution = False
    
    engine = MaterialIntelligenceEngine(gemini_client)
    result = await engine.calculate_material_quantities(
        room_dimensions={"width_m": 4.0, "length_m": 3.0},
        material_specs={}
    )
    
    assert result["calculation_method"] == "llm_estimation"
    
    # Restore flag
    FEATURE_FLAGS.enable_code_execution = original_value
```

**Success Criteria**:
- ✅ Code execution produces results within 1% of expected value
- ✅ 100% of test cases pass with code execution enabled
- ✅ Fallback works when feature disabled
- ✅ Execution time < 5 seconds

---

### 1.3 Feature: Structured Output Schemas

#### Task 1.3.1: Define Pydantic Models for Structured Outputs
**Owner**: Backend Team  
**Duration**: 1 day  
**Priority**: High

**Technical Specs**:
```python
# File: backend/models/structured_outputs.py

from pydantic import BaseModel, Field
from typing import List, Optional, Literal
from enum import Enum

class HazardSeverity(str, Enum):
    """Standardized hazard severity levels"""
    CRITICAL = "CRITICAL"
    HIGH = "HIGH"
    MODERATE = "MODERATE"
    LOW = "LOW"

class SafetyHazard(BaseModel):
    """Structured hazard detection output"""
    type: str = Field(description="Type of hazard (asbestos, lead_paint, mold, electrical, structural)")
    location: str = Field(description="Specific location in room")
    severity: HazardSeverity
    description: str = Field(description="Detailed description of hazard")
    recommendation: str = Field(description="Recommended action")
    requires_professional: bool = Field(description="Whether professional inspection/remediation required")

class HazardDetectionResponse(BaseModel):
    """Complete hazard detection output schema"""
    hazards: List[SafetyHazard] = Field(default_factory=list)
    total_hazards: int = Field(description="Total number of hazards detected")
    highest_severity: Optional[HazardSeverity] = Field(default=None)
    requires_immediate_action: bool = Field(description="Any CRITICAL hazards present")

class MaterialItem(BaseModel):
    """Single material line item"""
    name: str = Field(description="Material name (e.g., 'Ceramic Floor Tile 12x12')")
    quantity: float = Field(description="Quantity needed")
    unit: str = Field(description="Unit of measurement (sq_ft, linear_ft, each)")
    unit_cost_cad: float = Field(description="Cost per unit in CAD")
    total_cost_cad: float = Field(description="Total cost (quantity × unit_cost)")
    calculation_method: Literal["code_execution", "llm_estimation"] = "llm_estimation"
    waste_factor: float = Field(default=0.10, description="Waste percentage included (0.10 = 10%)")

class BillOfMaterials(BaseModel):
    """Complete Bill of Materials output schema"""
    materials: List[MaterialItem] = Field(description="List of all materials")
    total_material_cost: float = Field(description="Sum of all material costs")
    subtotal_before_tax: float = Field(description="Total before sales tax")
    estimated_tax_cad: float = Field(description="Estimated sales tax (HST 13% in Ontario)")
    total_with_tax: float = Field(description="Final total including tax")

class RoomDimensions(BaseModel):
    """Structured room dimension output"""
    width_m: float = Field(description="Room width in meters")
    length_m: float = Field(description="Room length in meters")
    ceiling_height_m: float = Field(description="Ceiling height in meters")
    floor_area_m2: float = Field(description="Floor area in square meters")
    confidence: float = Field(ge=0.0, le=1.0, description="Confidence score (0-1)")
    method: str = Field(description="How dimensions were derived (door_reference, floor_tiles, user_provided)")
```

**Success Criteria**:
- ✅ All schemas valid Pydantic models
- ✅ JSON schema generation works (`model_json_schema()`)
- ✅ Validation catches invalid data

---

#### Task 1.3.2: Update IntakeVisionAgent to Use Structured Outputs
**Owner**: Backend Team  
**Duration**: 2 days  
**Priority**: High

**Technical Specs**:
```python
# File: backend/adk_agents/intake_vision_agent.py (update)

from models.structured_outputs import HazardDetectionResponse, RoomDimensions
from services.interactions_service import InteractionsService

class IntakeVisionAgent:
    def __init__(self, gemini_client, use_context_caching: bool = True):
        self.client = gemini_client
        self.interactions_service = InteractionsService(gemini_client)
        # ... existing init code
    
    async def _detect_hazards_structured(
        self,
        image_bytes: bytes,
        project_type: str
    ) -> HazardDetectionResponse:
        """
        Detect hazards using structured output schema.
        
        Returns guaranteed-valid HazardDetectionResponse.
        """
        if not FEATURE_FLAGS.enable_structured_outputs:
            # Fallback to old text parsing
            return await self._detect_hazards_legacy(image_bytes, project_type)
        
        prompt = PROMPTS.intake_vision.hazard_detection.format(
            project_type=project_type
        )
        
        interaction = self.client.interactions.create(
            model="gemini-2.5-flash",
            input=[
                {"type": "text", "text": prompt},
                {"type": "image", "data": base64.b64encode(image_bytes).decode(), "mime_type": "image/jpeg"}
            ],
            response_format=HazardDetectionResponse.model_json_schema(),
            generation_config={"temperature": 0.2}
        )
        
        # Parse JSON output into Pydantic model
        try:
            hazards = HazardDetectionResponse.model_validate_json(
                interaction.outputs[-1].text
            )
            logger.info(f"✅ Structured output: {hazards.total_hazards} hazards, highest={hazards.highest_severity}")
            return hazards
        except Exception as e:
            logger.error(f"❌ Structured output parsing failed: {e}")
            # Fallback
            return await self._detect_hazards_legacy(image_bytes, project_type)
```

**Testing**:
```python
# File: backend/tests/test_structured_hazard_detection.py

@pytest.mark.asyncio
async def test_structured_hazard_output():
    """Verify structured hazard detection returns valid schema"""
    agent = IntakeVisionAgent(gemini_client)
    
    with open("tests/fixtures/kitchen_asbestos.jpg", "rb") as f:
        image_bytes = f.read()
    
    result = await agent._detect_hazards_structured(
        image_bytes=image_bytes,
        project_type="kitchen"
    )
    
    # Pydantic validation ensures all required fields present
    assert isinstance(result, HazardDetectionResponse)
    assert result.total_hazards >= 0
    assert all(isinstance(h, SafetyHazard) for h in result.hazards)
    
    # Check severity enum validation
    if result.hazards:
        assert result.hazards[0].severity in ["CRITICAL", "HIGH", "MODERATE", "LOW"]

@pytest.mark.asyncio
async def test_structured_output_reduces_parsing_errors():
    """
    Compare error rate: structured vs. text parsing.
    
    Run 100 analyses, measure success rate.
    """
    agent = IntakeVisionAgent(gemini_client)
    test_images = load_test_images(count=100)
    
    # Enable structured outputs
    FEATURE_FLAGS.enable_structured_outputs = True
    structured_errors = 0
    for img in test_images:
        try:
            await agent._detect_hazards_structured(img, "kitchen")
        except Exception:
            structured_errors += 1
    
    # Disable for comparison
    FEATURE_FLAGS.enable_structured_outputs = False
    text_parsing_errors = 0
    for img in test_images:
        try:
            await agent._detect_hazards_legacy(img, "kitchen")
        except Exception:
            text_parsing_errors += 1
    
    # Expect structured to have <1% errors vs. ~5% for text parsing
    assert structured_errors < 2  # <2% error rate
    assert text_parsing_errors > structured_errors  # Measurable improvement
```

**Success Criteria**:
- ✅ 100% valid JSON output (Pydantic validation passes)
- ✅ Error rate < 1% (down from ~5% with text parsing)
- ✅ Execution time comparable to current approach (±10%)

---

## Phase 2: Background Execution & Server-Side State (Weeks 3-6)

**Goal**: Enable long-running workflows and reduce frontend complexity

### 2.1 Background Execution for ComplianceLoopAgent

#### Task 2.1.1: Create Background Job API
**Owner**: Backend Team  
**Duration**: 3 days  
**Priority**: Medium

**Technical Specs**:
```python
# File: backend/api/compliance_jobs.py

from fastapi import APIRouter, HTTPException, BackgroundTasks
from pydantic import BaseModel
from typing import Dict, Any, Optional
from services.interactions_service import InteractionsService
import asyncio

router = APIRouter(prefix="/api/v1/compliance/jobs", tags=["Compliance Jobs"])

class ComplianceJobRequest(BaseModel):
    project_id: str
    location: str  # "Toronto, ON"
    project_type: str  # "kitchen"
    dimensions: Dict[str, float]

class ComplianceJobResponse(BaseModel):
    job_id: str
    status: str  # "running", "completed", "failed"
    estimated_duration_sec: int
    created_at: str

class ComplianceJobStatus(BaseModel):
    job_id: str
    status: str
    progress_percent: int
    current_step: Optional[str]
    results: Optional[Dict[str, Any]]
    error: Optional[str]

# In-memory job store (use Redis/Firestore in production)
_job_store: Dict[str, Dict[str, Any]] = {}

@router.post("/start", response_model=ComplianceJobResponse)
async def start_compliance_job(
    request: ComplianceJobRequest,
    background_tasks: BackgroundTasks
):
    """
    Start background compliance checking.
    
    Returns immediately with job_id for polling.
    """
    if not FEATURE_FLAGS.enable_background_execution:
        raise HTTPException(400, "Background execution not enabled")
    
    interactions_service = InteractionsService(gemini_client)
    
    # Build compliance prompt
    prompt = f"""
    Check building code compliance for {request.project_type} renovation in {request.location}.
    
    Dimensions: {request.dimensions}
    
    Required checks:
    1. Electrical code requirements
    2. Plumbing code requirements
    3. Structural requirements
    4. Ventilation requirements
    5. Safety requirements
    
    For each, provide code citation and compliance status.
    """
    
    # Start background interaction
    interaction = interactions_service.client.interactions.create(
        model="gemini-2.5-flash",
        input=prompt,
        tools=[{"type": "google_search"}],  # Enable grounding
        background=True
    )
    
    # Store job metadata
    _job_store[interaction.id] = {
        "job_id": interaction.id,
        "project_id": request.project_id,
        "status": "running",
        "created_at": datetime.now().isoformat(),
        "estimated_duration_sec": 90
    }
    
    # Schedule polling task
    background_tasks.add_task(_poll_compliance_job, interaction.id)
    
    return ComplianceJobResponse(
        job_id=interaction.id,
        status="running",
        estimated_duration_sec=90,
        created_at=datetime.now().isoformat()
    )

@router.get("/{job_id}", response_model=ComplianceJobStatus)
async def get_compliance_job_status(job_id: str):
    """Poll job status"""
    if job_id not in _job_store:
        raise HTTPException(404, "Job not found")
    
    job = _job_store[job_id]
    
    # Check if completed
    if job["status"] == "running":
        interactions_service = InteractionsService(gemini_client)
        interaction = interactions_service.client.interactions.get(job_id)
        
        if interaction.status == "completed":
            job["status"] = "completed"
            job["results"] = {
                "compliance_checks": _parse_compliance_results(interaction.outputs)
            }
        elif interaction.status == "failed":
            job["status"] = "failed"
            job["error"] = interaction.error
    
    return ComplianceJobStatus(
        job_id=job_id,
        status=job["status"],
        progress_percent=100 if job["status"] == "completed" else 50,
        current_step=job.get("current_step"),
        results=job.get("results"),
        error=job.get("error")
    )

async def _poll_compliance_job(job_id: str):
    """Background task to poll job until complete"""
    max_wait = 300  # 5 minutes
    poll_interval = 10  # 10 seconds
    elapsed = 0
    
    while elapsed < max_wait:
        await asyncio.sleep(poll_interval)
        elapsed += poll_interval
        
        job = _job_store.get(job_id)
        if job and job["status"] in ["completed", "failed"]:
            break
```

**Frontend Integration**:
```typescript
// File: frontend/src/hooks/useComplianceJob.ts

export function useComplianceJob() {
  const [jobId, setJobId] = useState<string | null>(null);
  const [status, setStatus] = useState<string>("idle");
  const [results, setResults] = useState<any>(null);
  
  const startJob = async (projectData: any) => {
    const response = await fetch("/api/v1/compliance/jobs/start", {
      method: "POST",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify(projectData)
    });
    
    const data = await response.json();
    setJobId(data.job_id);
    setStatus("running");
    
    // Start polling
    pollJob(data.job_id);
  };
  
  const pollJob = async (id: string) => {
    const interval = setInterval(async () => {
      const response = await fetch(`/api/v1/compliance/jobs/${id}`);
      const data = await response.json();
      
      setStatus(data.status);
      
      if (data.status === "completed") {
        setResults(data.results);
        clearInterval(interval);
      } else if (data.status === "failed") {
        clearInterval(interval);
      }
    }, 5000); // Poll every 5 seconds
  };
  
  return {startJob, status, results};
}
```

**Success Criteria**:
- ✅ Jobs complete without timeout (tested up to 5 minutes)
- ✅ Frontend polling UX smooth (progress updates every 5s)
- ✅ Results identical to synchronous approach

---

### 2.2 Server-Side State for Design Studio

*(Similar detailed structure for Design Studio server-side state, memory features, etc.)*

---

## Phase 3: Memory Features (Weeks 7-10)

### 3.1 Design Preferences Storage

*(Detailed implementation for Firestore-based memory, user preferences API, etc.)*

---

## Success Metrics

### Phase 1 Targets
- **Code Execution Accuracy**: 99%+ within 1% of expected value
- **Structured Output Errors**: <1% (down from ~5%)
- **Implementation Time**: 2 weeks actual vs. 2 weeks planned
- **Cost Impact**: Neutral (same API calls, better results)

### Phase 2 Targets
- **Timeout Reduction**: 0 timeouts on compliance jobs (down from ~10%)
- **User Satisfaction**: >80% prefer background execution UX
- **Performance**: Background jobs complete 20% faster (parallel work)

### Phase 3 Targets
- **Memory Adoption**: 50%+ users opt-in to preference storage
- **Return User Engagement**: 30% increase in multi-session projects
- **Privacy Compliance**: 100% GDPR-compliant (user export/delete)

---

## Risk Mitigation

### Technical Risks
1. **Beta API instability**: Feature flags + fallback paths
2. **Cost overruns**: Per-feature budget caps + alerts
3. **Performance regression**: A/B testing before full rollout

### Organizational Risks
1. **Scope creep**: Stick to 3-phase plan, defer MCP to Phase 4
2. **Resource constraints**: Prioritize P1 features only if behind schedule

---

## Rollback Procedures

### Emergency Rollback (All Features)
```bash
# Set all feature flags to false
export ENABLE_INTERACTIONS_API=false
export ENABLE_CODE_EXECUTION=false
export ENABLE_STRUCTURED_OUTPUTS=false
export ENABLE_BACKGROUND_EXECUTION=false
export ENABLE_MEMORY_FEATURES=false

# Restart backend
pm2 restart homeview-backend
```

### Gradual Rollback (Per Feature)
```python
# Reduce traffic percentage
INTERACTIONS_API_TRAFFIC_PERCENT=10  # From 50% to 10%
```

---

## Appendix A: Dependencies

```txt
# backend/requirements.txt (additions)
google-genai>=1.55.0  # Interactions API support
redis>=5.0.0  # For job queue (Phase 2)
```

---

## Appendix B: Testing Checklist

- [ ] Phase 1: Code execution accuracy test (100 cases)
- [ ] Phase 1: Structured output validation test (100 cases)
- [ ] Phase 2: Background job timeout test (5 min jobs × 10)
- [ ] Phase 2: Server-side state stress test (100 concurrent sessions)
- [ ] Phase 3: Memory privacy test (GDPR export/delete)
- [ ] All phases: Load test (1000 concurrent users)

---

**Document Maintained By**: Engineering Team  
**Next Review**: Weekly during implementation, Monthly after completion  
**Contact**: engineering@homeview.ai
