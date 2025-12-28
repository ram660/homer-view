# Opik LLM Observability Setup Guide

Complete setup guide for Opik observability in HomerView.AI.

## Quick Start

1. **Set Environment Variable**

   ```bash
   # Add to your .env file:
   OPIK_API_KEY=93Og66r4PvaflGZ1Lh1yWkvE2
   ```

2. **Restart Backend**

   ```bash
   cd backend
   python main.py
   ```

3. **View Traces**
   - Open: https://www.comet.com/
   - Login with your credentials
   - Navigate to workspace: `rambabu-malineni`

## What's Instrumented

### Automatic Tracing (via BaseWorkflowService)

All services inheriting from `BaseWorkflowService` automatically get Opik tracing:

- ✅ Design Ideas Service
- ✅ Fix & Repair Service
- ✅ Cost Estimator Service
- ✅ Product Comparison Service
- ✅ Space Filler Service
- ✅ Installation Assessment Service

### Manual Instrumentation

Services with explicit Opik integration:

- ✅ **ChatService** - All chat/conversational interactions
- ✅ **MaterialCalculatorService** - Material calculations and analysis

### Trace Organization

Traces are organized by project name:

- `homerview-chat-studio` - Chat interactions
- `homerview-material-calculator` - Material calculations
- `homerview-designideasservice` - Design generation
- `homerview-fixrepairservice` - Repair diagnostics
- `homerview-costestimatorservice` - Cost estimations
- etc.

## Viewing Traces

Each trace includes:

- **Input**: Full prompt sent to Gemini
- **Output**: Complete AI response
- **Metadata**: Model, temperature, tokens
- **Performance**: Latency in ms
- **Cost**: Estimated API cost
- **Hierarchy**: Parent-child spans for multi-step workflows

## Troubleshooting

### Opik Not Working?

1. Check API key is set:

   ```python
   import os
   print(os.getenv('OPIK_API_KEY'))
   ```

2. Check OpikService initialization:

   ```bash
   cd backend
   python test_opik_integration.py
   ```

3. Look for initialization logs:
   ```
   ✅ Opik observability enabled
   ✅ Chat service initialized with Opik observability
   ```

### Disable Opik

To temporarily disable without removing code:

```bash
# Remove or comment out OPIK_API_KEY in .env
# OPIK_API_KEY=93Og66r4PvaflGZ1Lh1yWkvE2
```

Services will automatically fallback to working without observability.

## Adding Opik to New Services

### For Services Inheriting from BaseWorkflowService

No action needed! Client wrapping is automatic.

### For Standalone Services

1. **Import Opik**:

   ```python
   from services.opik_service import get_opik_service, track
   ```

2. **Wrap Client in **init****:

   ```python
   def __init__(self):
       base_client = genai.Client(api_key=settings.gemini_api_key)

       opik_service = get_opik_service()
       self.client = opik_service.wrap_genai_client(
           base_client,
           project_name="homerview-yourservice"
       )
   ```

3. **Add @track to Methods** (optional):
   ```python
   @track
   async def your_workflow_method(self, ...):
       ...
   ```

## Benefits

- 🔍 **Debug**: See exact prompts and responses
- ⚡ **Performance**: Track latency and optimize
- 💰 **Cost**: Monitor API spending
- 📊 **Analytics**: Understand usage patterns
- ✅ **Quality**: Evaluate response quality
- 🐛 **Errors**: Catch and fix failures quickly

## Dashboard Features

- Real-time trace monitoring
- Cost tracking and budgeting
- Performance analytics
- Error rate monitoring
- Custom evaluation metrics
- A/B testing support
- Dataset management
- Automated evaluations

## Support

- Documentation: https://www.comet.com/docs/opik/
- API Reference: https://www.comet.com/docs/opik/python-sdk-reference/
- Integrations: https://www.comet.com/docs/opik/integrations/gemini
