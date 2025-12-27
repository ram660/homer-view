# 🧪 Tests Directory

This directory contains all test files for the HomeView AI backend.

## Directory Structure

```
tests/
├── api/              # API endpoint tests (FastAPI routes)
├── integration/      # Integration tests (multi-service, database)
├── services/         # Service layer tests (business logic)
└── unit/             # Unit tests (isolated functions, utilities)
```

---

## Running Tests

### Run All Tests
```bash
cd backend
pytest tests/
```

### Run Specific Test Category
```bash
# API tests only
pytest tests/api/

# Service tests only
pytest tests/services/

# Integration tests only
pytest tests/integration/

# Unit tests only
pytest tests/unit/
```

### Run Specific Test File
```bash
pytest tests/api/test_comprehensive_endpoint.py
pytest tests/services/test_context_caching.py -v
```

### Run with Coverage
```bash
pytest tests/ --cov=. --cov-report=html
```

---

## Test Categories

### 📡 API Tests (`tests/api/`)
Tests for FastAPI endpoints and HTTP request/response handling.

**Files**:
- `test_comprehensive_endpoint.py` - Comprehensive analysis endpoint
- `test_studio_endpoint.py` - Transform Studio endpoint
- `test_studio_simple.py` - Simple Studio tests
- `test_unified_api.py` - Unified API tests

**What to test**:
- ✅ HTTP status codes
- ✅ Request validation
- ✅ Response schemas
- ✅ Error handling
- ✅ Authentication/authorization

---

### 🔧 Service Tests (`tests/services/`)
Tests for business logic and service layer components.

**Files**:
- `test_context_caching.py` - Context caching (97% cost reduction)
- `test_cost_predictor.py` - Cost prediction service
- `test_material_engine.py` - Material detection engine
- `test_risk_selector.py` - Risk assessment service
- `test_smart_project_plan.py` - Smart project planning
- `test_spatial_optimizer.py` - Spatial analysis optimizer
- `test_tutorial_matcher.py` - Tutorial matching service
- `test_video_service.py` - Video analysis service

**What to test**:
- ✅ Business logic correctness
- ✅ Service integration
- ✅ Data transformations
- ✅ Edge cases
- ✅ Error handling

---

### 🔗 Integration Tests (`tests/integration/`)
Tests for multi-service workflows and database operations.

**Files**:
- `test_gallery.py` - Gallery/creations integration
- `test_migrations.py` - Database migration tests
- `test_new_features.py` - New feature integration tests

**What to test**:
- ✅ Multi-service workflows
- ✅ Database operations
- ✅ External API integrations
- ✅ End-to-end scenarios
- ✅ Data persistence

---

### ⚡ Unit Tests (`tests/unit/`)
Tests for isolated functions and utilities.

**Files**:
- `test_gemini_image_api.py` - Gemini API wrapper
- `test_nano_banana.py` - Nano Banana utility
- `test_structured_output.py` - Structured output parsing
- `test_transformation_response.py` - Transformation response models

**What to test**:
- ✅ Pure functions
- ✅ Utility functions
- ✅ Data models
- ✅ Parsers/formatters
- ✅ Validators

---

## Best Practices

1. **Naming Convention**: `test_<feature>.py`
2. **Test Function Names**: `test_<what_it_does>()`
3. **Use Fixtures**: Share setup code with pytest fixtures
4. **Mock External Services**: Use `unittest.mock` or `pytest-mock`
5. **Test Edge Cases**: Empty inputs, null values, invalid data
6. **Keep Tests Fast**: Mock slow operations (API calls, database)
7. **One Assert Per Test**: Test one thing at a time
8. **Use Descriptive Names**: Test names should explain what they test

---

## Dependencies

Install test dependencies:
```bash
pip install pytest pytest-cov pytest-mock pytest-asyncio
```

---

## CI/CD Integration

Tests are automatically run on:
- ✅ Pull requests
- ✅ Commits to main branch
- ✅ Pre-deployment checks

---

**Last Updated**: 2025-12-18  
**Total Tests**: 19 files

