# 🚀 HomeView AI Modernization Plan

## Vision: Modern Agentic Chat-Based Home Improvement Platform

Transform HomeView AI into a modern, chat-based platform using Google's Agent Development Kit (ADK) with a conversational UI similar to Claude, ChatGPT, and Gemini.

---

## 🎯 Key Changes

### 1. **Unified Agentic System** (Backend)
- ✅ Merge damage detection into DIY guide modes
- ✅ Adopt Google ADK for multi-agent orchestration
- ✅ Implement proper agentic workflows with tool use
- ✅ Streaming responses with thinking process

### 2. **Modern Chat UI** (Frontend)
- ✅ Replace page-based navigation with chat interface
- ✅ Streaming message display with markdown/rich media
- ✅ Image upload within chat
- ✅ Real-time thinking process visualization
- ✅ Interactive components (cost breakdowns, material lists, etc.)

---

## 📋 Current Architecture Analysis

### Current Backend Structure

**3 Separate Agents:**
1. **DetectionAgent** - Damage detection with bounding boxes
2. **AnalysisAgent** - Expert damage analysis
3. **DIYThinkingAgent** - DIY guide generation

**Problems:**
- ❌ Fragmented workflows (damage detection separate from DIY)
- ❌ No unified orchestration
- ❌ Manual agent coordination in API routes
- ❌ Not using ADK best practices

### Current Frontend Structure

**Page-Based Navigation:**
- LandingPage → TransformationPage → DIYGuidePage
- State-based routing with `currentPage`
- Separate flows for each product

**Problems:**
- ❌ Not conversational
- ❌ Requires multiple page transitions
- ❌ No chat history
- ❌ Limited interactivity

---

## 🏗️ New Architecture

### Backend: Google ADK Multi-Agent System

```
RootAgent (HomeImprovementAgent)
├── Tools:
│   ├── image_analysis_tool (vision)
│   ├── damage_detection_tool (merged)
│   ├── cost_estimation_tool
│   ├── product_search_tool
│   ├── youtube_search_tool
│   └── google_search (grounding)
│
├── Sub-Agents:
│   ├── DamageAssessmentAgent (merged detection + analysis)
│   ├── DIYGuideAgent (4 modes: renovation, assembly, repair, landscaping)
│   ├── TransformationAgent (room design)
│   └── ContractorAgent (professional recommendations)
│
└── Orchestration:
    └── LLM-driven dynamic routing based on user intent
```

**Key Features:**
- ✅ Single conversation flow
- ✅ Automatic agent delegation
- ✅ Tool use with proper error handling
- ✅ Bidirectional streaming
- ✅ State management across conversation

### Frontend: Modern Chat Interface

```
ChatInterface
├── MessageList (scrollable history)
│   ├── UserMessage (text + images)
│   ├── AssistantMessage (streaming)
│   │   ├── ThinkingIndicator
│   │   ├── MarkdownContent
│   │   ├── ImageGallery
│   │   ├── InteractiveComponents
│   │   │   ├── CostBreakdown
│   │   │   ├── MaterialList
│   │   │   ├── StepByStepGuide
│   │   │   └── BeforeAfterComparison
│   │   └── ActionButtons
│   └── SystemMessage (status updates)
│
├── InputArea
│   ├── TextInput (multiline)
│   ├── ImageUpload (drag & drop)
│   └── SendButton
│
└── Sidebar (optional)
    ├── ConversationHistory
    └── Settings
```

---

## 🔧 Implementation Plan

### Phase 1: Backend Modernization with ADK

**1.1 Install Google ADK**
```bash
pip install google-adk
```

**1.2 Create Unified Tool System**
- Merge detection + analysis into `damage_assessment_tool`
- Create proper tool definitions with docstrings
- Add error handling and logging

**1.3 Define Agent Hierarchy**
- `HomeImprovementAgent` (root)
- Sub-agents with clear descriptions
- Tool assignments per agent

**1.4 Implement Streaming**
- Bidirectional streaming support
- Thinking process events
- Progress updates

**1.5 Update API Endpoints**
- Single `/api/chat` endpoint
- SSE streaming response
- Session management

### Phase 2: Frontend Modernization

**2.1 New Chat UI Components**
- `ChatContainer.tsx`
- `MessageList.tsx`
- `Message.tsx` (user/assistant/system)
- `InputArea.tsx`
- `ThinkingIndicator.tsx`

**2.2 Streaming Integration**
- EventSource for SSE
- Message accumulation
- Markdown rendering (react-markdown)
- Syntax highlighting (prism)

**2.3 Rich Media Components**
- Image lightbox
- Before/after slider
- Cost breakdown cards
- Material list with links
- Step-by-step accordion

**2.4 State Management**
- Conversation history
- Message streaming state
- Image uploads
- Session persistence

### Phase 3: Integration & Testing

**3.1 End-to-End Testing**
- Chat flow testing
- Agent delegation testing
- Tool execution testing
- Streaming performance

**3.2 UI/UX Polish**
- Loading states
- Error handling
- Responsive design
- Accessibility

---

## 📦 Technology Stack

### Backend
- **Google ADK** - Multi-agent orchestration
- **FastAPI** - API framework
- **Gemini 2.5 Flash** - Primary LLM
- **Gemini 3 Pro Image** - Image generation
- **LiteLLM** - Multi-model support (optional)

### Frontend
- **React 18** - UI framework
- **TypeScript** - Type safety
- **TailwindCSS** - Styling
- **react-markdown** - Markdown rendering
- **EventSource** - SSE streaming
- **zustand** - State management (lightweight)

---

## 🎨 User Experience Flow

**Old Flow:**
1. Upload image → Transform → View result → Get DIY Guide → View guide

**New Flow:**
1. User: "I want to renovate my kitchen" + [uploads images]
2. Agent: [Thinking] Analyzing images... detecting materials...
3. Agent: "I can see your kitchen has oak cabinets and laminate countertops. Would you like me to:
   - Show you design transformations
   - Create a DIY renovation guide
   - Assess any damage
   - Find contractors"
4. User: "Show me modern transformations"
5. Agent: [Generates images] "Here are 3 modern kitchen designs..."
6. User: "I like #2. Give me a DIY guide"
7. Agent: [Streams guide] "Here's your step-by-step guide..."

**Benefits:**
- ✅ Natural conversation
- ✅ Context preserved
- ✅ Fewer clicks
- ✅ More engaging
- ✅ Flexible workflow

---

## 📊 Success Metrics

- ✅ Single conversation handles all use cases
- ✅ <2s response time for text
- ✅ <10s for image generation
- ✅ Smooth streaming (no lag)
- ✅ 90%+ agent delegation accuracy
- ✅ Mobile responsive

---

**Next Steps: Start with Phase 1.1 - Install ADK and create tool definitions**

