# Testing Guide

Comprehensive testing strategy for HomeView AI.

---

## Overview

HomeView AI uses a multi-layered testing approach:

1. **Unit Tests**: Individual functions and classes
2. **Integration Tests**: API endpoints and agent workflows
3. **E2E Tests**: Full user journeys (frontend + backend)
4. **Manual Testing**: Design Studio UI and image quality

---

## Test Stack

- **Backend**: pytest, pytest-asyncio, pytest-mock
- **Frontend**: Vitest, React Testing Library
- **API Testing**: httpx (async client)
- **Image Testing**: PIL/Pillow for validation

---

## Running Tests

### Backend Tests

```powershell
cd backend

# Run all tests
python -m pytest -v

# Run specific test file
python -m pytest tests/test_design_studio_agent.py -v

# Run with coverage
python -m pytest --cov=. --cov-report=html

# Run only fast tests (skip slow integration tests)
python -m pytest -m "not slow" -v
```

### Frontend Tests

```powershell
cd frontend

# Run all tests
npm test

# Run with coverage
npm run test:coverage

# Run in watch mode
npm run test:watch
```

---

## Backend Test Structure

### Directory Layout

```
backend/tests/
├── __init__.py
├── conftest.py              # Shared fixtures
├── test_design_studio_agent.py
├── test_sourcing_agent.py
├── test_compliance_loop_agent.py
├── test_intake_vision_agent.py
├── test_project_manager.py
├── test_image_generation_service.py
├── test_studio_endpoint.py   # API integration tests
└── test_gemini_image_api.py
```

### Fixtures (conftest.py)

```python
import pytest
from pathlib import Path

@pytest.fixture
def test_image():
    """Load test kitchen image"""
    image_path = Path(__file__).parent / "fixtures" / "kitchen.jpg"
    return image_path.read_bytes()

@pytest.fixture
def mock_gemini_client():
    """Mock Gemini API client"""
    from unittest.mock import AsyncMock
    client = AsyncMock()
    client.generate_content.return_value.text = '{"room_type": "kitchen"}'
    return client

@pytest.fixture
def sample_project_state():
    """Sample ProjectState for testing"""
    from models.project_state import ProjectState
    return ProjectState(
        session_id="test_session",
        user_id="test_user",
        user_prompt="Renovate my kitchen"
    )
```

---

## Unit Tests

### Example: Design Studio Agent

```python
# tests/test_design_studio_agent.py
import pytest
from adk_agents.design_studio_agent import DesignStudioAgent

class TestDesignStudioAgent:
    
    @pytest.mark.asyncio
    async def test_parallel_execution(
        self,
        mock_gemini_client,
        sample_project_state,
        test_image
    ):
        """Test that Visualizer and Specifier run in parallel"""
        
        agent = DesignStudioAgent(
            gemini_client=mock_gemini_client,
            image_gen_service=None
        )
        
        import time
        start = time.time()
        
        result = await agent.run(sample_project_state, test_image)
        
        duration = time.time() - start
        
        # Should complete in <10s (parallel)
        # Sequential would take 15-20s
        assert duration < 10
        
        # Verify both sub-agents produced results
        assert "design_artifacts" in result
        assert "bill_of_materials" in result
    
    @pytest.mark.asyncio
    async def test_material_calculations_with_code_exec(
        self,
        mock_gemini_client,
        sample_project_state
    ):
        """Test code execution for material calculations"""
        
        agent = DesignStudioAgent(
            gemini_client=mock_gemini_client,
            image_gen_service=None,
            enable_code_exec=True
        )
        
        # Set dimensions
        sample_project_state.dimensions = {
            "width_m": 4.0,
            "length_m": 3.5,
            "ceiling_height_m": 2.7
        }
        
        materials = await agent._run_specifier(sample_project_state)
        
        # Verify calculations are accurate
        floor_tiles = next(m for m in materials if "floor" in m.name.lower())
        expected_area = 4.0 * 3.5 * 1.1  # 10% waste factor
        assert abs(floor_tiles.quantity - expected_area) < 0.1
```

### Example: Image Generation Service

```python
# tests/test_image_generation_service.py
import pytest
from services.image_generation_service import ImageGenerationService

class TestImageGeneration:
    
    @pytest.mark.asyncio
    async def test_nano_banana_generation(self, test_image):
        """Test Nano Banana image generation"""
        
        service = ImageGenerationService(provider="nano_banana")
        
        result = await service.generate_image(
            prompt="Modern kitchen with white cabinets",
            original_image=test_image,
            creativity=0.7
        )
        
        # Verify result is valid image
        assert result is not None
        assert len(result) > 1000  # At least 1KB
        
        # Verify it's a valid PNG/JPG
        from PIL import Image
        import io
        img = Image.open(io.BytesIO(result))
        assert img.format in ["PNG", "JPEG"]
    
    @pytest.mark.asyncio
    async def test_mask_based_inpainting(self, test_image):
        """Test mask-based editing"""
        
        service = ImageGenerationService(provider="nano_banana")
        
        # Create simple mask (white square in center)
        from PIL import Image
        import io
        mask_img = Image.new("L", (512, 512), 0)
        from PIL import ImageDraw
        draw = ImageDraw.Draw(mask_img)
        draw.rectangle([200, 200, 312, 312], fill=255)
        
        mask_bytes = io.BytesIO()
        mask_img.save(mask_bytes, format="PNG")
        mask_bytes = mask_bytes.getvalue()
        
        result = await service.generate_image(
            prompt="White marble countertop",
            original_image=test_image,
            mask=mask_bytes
        )
        
        assert result is not None
        
        # Verify dimensions match original
        result_img = Image.open(io.BytesIO(result))
        assert result_img.size == (512, 512)
```

---

## Integration Tests

### Example: Design Studio Endpoint

```python
# tests/test_studio_endpoint.py
import pytest
from httpx import AsyncClient
from api.main import app

@pytest.mark.asyncio
async def test_transform_endpoint_sse_stream(test_image):
    """Test SSE streaming for transformation endpoint"""
    
    async with AsyncClient(app=app, base_url="http://test") as client:
        files = {"image": ("kitchen.jpg", test_image, "image/jpeg")}
        data = {
            "style": "modern",
            "user_prompt": "Add plants"
        }
        
        async with client.stream(
            "POST",
            "/api/v1/design/transform",
            files=files,
            data=data
        ) as response:
            assert response.status_code == 200
            assert response.headers["content-type"] == "text/event-stream"
            
            events = []
            async for line in response.aiter_lines():
                if line.startswith("data: "):
                    import json
                    event = json.loads(line[6:])
                    events.append(event)
            
            # Verify event sequence
            assert events[0]["type"] == "transformation_start"
            assert any(e["type"] == "progress" for e in events)
            assert events[-1]["type"] == "transformation_complete"
            
            # Verify final result
            final = events[-1]
            assert "transformed_image" in final
            assert final["transformed_image"].startswith("data:image/")

@pytest.mark.asyncio
async def test_studio_endpoint_json(test_image):
    """Test advanced studio endpoint (JSON response)"""
    
    async with AsyncClient(app=app, base_url="http://test") as client:
        files = {
            "original_image": ("room.jpg", test_image, "image/jpeg")
        }
        data = {
            "prompt": "Modern white kitchen",
            "creativity": "0.8"
        }
        
        response = await client.post(
            "/api/v1/design/studio",
            files=files,
            data=data
        )
        
        assert response.status_code == 200
        result = response.json()
        
        assert "image_url" in result
        assert "metadata" in result
        assert result["metadata"]["creativity"] == 0.8
```

---

## Frontend Tests

### Component Tests

```typescript
// frontend/src/pages/__tests__/DesignStudioPage.test.tsx
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import DesignStudioPage from '../DesignStudioPage';

describe('DesignStudioPage', () => {
  it('renders tool selector', () => {
    render(<DesignStudioPage />);
    
    expect(screen.getByText('Generate')).toBeInTheDocument();
    expect(screen.getByText('Paint')).toBeInTheDocument();
    expect(screen.getByText('Erase')).toBeInTheDocument();
    expect(screen.getByText('Compare')).toBeInTheDocument();
  });
  
  it('uploads image and triggers transformation', async () => {
    render(<DesignStudioPage />);
    
    const file = new File(['image'], 'kitchen.jpg', { type: 'image/jpeg' });
    const input = screen.getByLabelText('Upload Image');
    
    fireEvent.change(input, { target: { files: [file] } });
    
    await waitFor(() => {
      expect(screen.getByAltText('Uploaded room')).toBeInTheDocument();
    });
    
    fireEvent.click(screen.getByText('Transform'));
    
    await waitFor(() => {
      expect(screen.getByText('Generating...')).toBeInTheDocument();
    });
  });
  
  it('switches between tool modes', () => {
    render(<DesignStudioPage />);
    
    const paintButton = screen.getByText('Paint');
    fireEvent.click(paintButton);
    
    expect(paintButton).toHaveClass('bg-blue-600'); // Active state
  });
});
```

### API Service Tests

```typescript
// frontend/src/services/__tests__/api.test.ts
import { describe, it, expect, vi } from 'vitest';
import { api } from '../api';

describe('API Service', () => {
  it('streams transformation events', async () => {
    global.fetch = vi.fn(() =>
      Promise.resolve({
        ok: true,
        body: new ReadableStream({
          start(controller) {
            controller.enqueue(
              new TextEncoder().encode('data: {"type":"transformation_start"}\n\n')
            );
            controller.enqueue(
              new TextEncoder().encode('data: {"type":"transformation_complete","transformed_image":"data:image/..."}\n\n')
            );
            controller.close();
          },
        }),
      })
    );
    
    const events = [];
    for await (const event of api.transformRoom(file, 'modern', '')) {
      events.push(event);
    }
    
    expect(events).toHaveLength(2);
    expect(events[0].type).toBe('transformation_start');
    expect(events[1].type).toBe('transformation_complete');
  });
});
```

---

## Test Markers

Use pytest markers to categorize tests:

```python
# tests/test_design_studio_agent.py

@pytest.mark.slow
@pytest.mark.asyncio
async def test_full_transformation_workflow():
    """This test takes 30+ seconds"""
    pass

@pytest.mark.integration
@pytest.mark.asyncio
async def test_api_endpoint_integration():
    """Tests API endpoint with real database"""
    pass

@pytest.mark.unit
def test_dimension_parsing():
    """Fast unit test"""
    pass
```

Run specific markers:
```powershell
# Run only unit tests
python -m pytest -m unit

# Skip slow tests
python -m pytest -m "not slow"
```

---

## Manual Testing Checklist

### Design Studio Workflow

- [ ] **Image Upload**
  - [ ] Upload PNG image
  - [ ] Upload JPG image
  - [ ] Try uploading >10MB file (should error)
  - [ ] Try uploading PDF (should error)

- [ ] **Generate Mode**
  - [ ] Select each style (modern, rustic, coastal, etc.)
  - [ ] Add custom prompt
  - [ ] Verify dimensions preserved in output
  - [ ] Check cost estimate accuracy
  - [ ] Verify product/tutorial links work

- [ ] **Paint Mode**
  - [ ] Draw mask on canvas
  - [ ] Adjust brush size
  - [ ] Clear mask
  - [ ] Generate with mask
  - [ ] Verify only masked area changes

- [ ] **Erase Mode**
  - [ ] Draw eraser mask
  - [ ] Verify objects removed cleanly

- [ ] **Compare Mode**
  - [ ] Drag slider left/right
  - [ ] Verify images stay aligned

### ADK Workflow

- [ ] **Full Renovation Flow**
  - [ ] Start new project
  - [ ] Upload kitchen photo
  - [ ] Verify IntakeVisionAgent extracts dimensions
  - [ ] Check ComplianceLoopAgent finds building codes
  - [ ] Review DesignStudioAgent transformations
  - [ ] Verify SourcingAgent pricing

- [ ] **HITL Approval**
  - [ ] Trigger purchase >$100
  - [ ] Approve request
  - [ ] Verify order placed

---

## Performance Testing

### Load Testing

Use Locust to simulate concurrent users:

```python
# tests/locustfile.py
from locust import HttpUser, task, between

class DesignStudioUser(HttpUser):
    wait_time = between(1, 3)
    
    @task
    def transform_image(self):
        with open("test_kitchen.jpg", "rb") as f:
            files = {"image": f}
            data = {"style": "modern", "user_prompt": ""}
            
            self.client.post(
                "/api/v1/design/transform",
                files=files,
                data=data,
                stream=True
            )
```

Run load test:
```powershell
locust -f tests/locustfile.py --host http://localhost:8000
```

### Benchmarks

Track key metrics:

| Operation | Target | Current |
|-----------|--------|---------|
| Image upload | <500ms | 320ms |
| Spatial analysis | <3s | 2.1s |
| Image generation | <8s | 6.5s |
| Full transformation | <15s | 12s |
| API latency (p95) | <200ms | 145ms |

---

## CI/CD Testing

### GitHub Actions Workflow

```yaml
# .github/workflows/test.yml
name: Test Suite

on: [push, pull_request]

jobs:
  backend-tests:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - uses: actions/setup-python@v4
        with:
          python-version: '3.11'
      - name: Install dependencies
        run: |
          cd backend
          pip install -r requirements.txt
      - name: Run tests
        run: |
          cd backend
          pytest --cov=. --cov-report=xml
      - name: Upload coverage
        uses: codecov/codecov-action@v3
  
  frontend-tests:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - uses: actions/setup-node@v3
        with:
          node-version: '18'
      - name: Install dependencies
        run: |
          cd frontend
          npm install
      - name: Run tests
        run: |
          cd frontend
          npm test
```

---

## Test Coverage Goals

- **Backend**: 80% overall, 90% for critical paths (agents, API)
- **Frontend**: 70% overall, 85% for core components

View coverage:
```powershell
# Backend
python -m pytest --cov=. --cov-report=html
start htmlcov/index.html

# Frontend
npm run test:coverage
start coverage/index.html
```

---

## Debugging Tests

### Backend

```powershell
# Run with verbose output
python -m pytest -vv -s

# Run single test with breakpoint
python -m pytest tests/test_design_studio_agent.py::TestDesignStudioAgent::test_parallel_execution -vv -s

# Use pdb debugger
import pdb; pdb.set_trace()
```

### Frontend

```typescript
// Add console.log in tests
it('renders correctly', () => {
  const { debug } = render(<DesignStudioPage />);
  debug(); // Prints DOM
});
```

---

## Best Practices

1. **Test behavior, not implementation**: Don't test internal methods
2. **Use fixtures liberally**: Reuse test data across tests
3. **Mock external services**: Don't hit real APIs in tests
4. **Keep tests fast**: Unit tests should run in <1s each
5. **Test error cases**: Verify failure handling
6. **Use descriptive names**: `test_transform_preserves_dimensions_when_style_applied`

---

**Last Updated**: December 13, 2025
