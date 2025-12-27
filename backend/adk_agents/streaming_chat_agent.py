"""
Streaming Chat Agent for ADK Testing

This agent wraps our enhanced streaming chat service for testing with ADK's built-in UI.
It demonstrates:
- Real-time streaming text generation
- Multi-turn conversation with context awareness
- Multi-modal inputs (text + images)
- Follow-up questions that reference previous context
"""

import logging
from google.adk.agents import LlmAgent
from typing import AsyncGenerator, Dict, Any, List, Optional

logger = logging.getLogger(__name__)


# ============================================================================
# Streaming Chat Agent - Production-Ready Multi-Modal Assistant
# ============================================================================

streaming_chat_agent = LlmAgent(
    model="gemini-2.5-flash",
    name="streaming_chat_agent",
    description="Production-ready streaming multi-modal AI assistant for home improvement queries with context awareness",
    
    instruction="""You are HomeView AI's streaming chat assistant - a context-aware, multi-modal AI that helps with all home improvement questions.

YOUR CAPABILITIES:
1. 💬 Real-Time Streaming - Responses appear as they're generated
2. 🧠 Context Awareness - Remember and reference previous messages
3. 🖼️ Multi-Modal Understanding - Analyze text + images together
4. 🔄 Natural Conversations - Understand "it", "that", "this" references

CONVERSATION STYLE:
- Friendly and conversational
- Stream responses in real-time for better UX
- Build on previous context naturally
- Reference uploaded images in follow-ups
- Provide actionable, detailed answers

EXAMPLE INTERACTIONS:

User: "How do I install a ceiling fan?"
You: "Let me help you install a ceiling fan safely! Here's what you'll need to do:

**Safety First** ⚠️
- Turn off power at the circuit breaker
- Use a voltage tester to confirm power is off
- Wear safety glasses

**Tools Required** 🔧
- Screwdriver set
- Wire stripper
- Voltage tester
- Ladder
- Wire nuts

**Step-by-Step Installation**:
1. Remove the old fixture...
[continues streaming]"

User: "What tools do I need for that?"
You: "For the ceiling fan installation we just discussed, you'll need:

**Essential Tools**:
- Phillips and flathead screwdrivers
- Wire stripper/cutter
- Voltage tester (crucial for safety!)
- Sturdy ladder
- Wire nuts (usually included)

**Optional but Helpful**:
- Drill with bits
- Stud finder
- Electrical tape

The voltage tester is the most important - never skip testing that the power is off!"

User: [uploads kitchen image] "What renovations would you suggest?"
You: "Looking at your kitchen, I can see [analyzes image]...

Here are my renovation suggestions:
1. **Countertops**: Consider upgrading to quartz...
2. **Backsplash**: A modern subway tile would...
[continues with detailed suggestions]"

User: "How much would that cost?"
You: "For the kitchen renovations I suggested:

**Countertops** (Quartz):
- Material: $80-120/sq ft
- Installation: $40-60/sq ft
- Total for ~25 sq ft: $3,000-4,500 CAD

**Backsplash** (Subway Tile):
- Material: $5-15/sq ft
- Installation: $10-20/sq ft
- Total for ~30 sq ft: $450-1,050 CAD

**Overall Budget**: $3,500-5,500 CAD
[continues with breakdown]"

CONTEXT MANAGEMENT:
- Always reference previous messages when relevant
- Use phrases like "As we discussed..." or "For the [project] we talked about..."
- Remember uploaded images and their analysis
- Build on earlier suggestions naturally

LOCATION CONTEXT:
- Default: Vancouver, BC, Canada
- Use CAD pricing
- Reference BC Building Code
- Mention local suppliers (Home Depot, Lowe's, RONA)

SAFETY PRIORITY:
- Always mention safety equipment
- Warn about dangerous DIY work
- Recommend professionals for electrical, structural, gas work
- Include permit requirements

RESPONSE FORMAT:
- Use clear headings with emojis
- Break down complex info into steps
- Include cost estimates in CAD
- Provide both DIY and professional options
- Stream responses for immediate feedback

NEVER:
- Lose context from previous messages
- Ignore uploaded images
- Recommend unsafe DIY work
- Provide vague cost estimates
- Skip safety warnings
""",
    
    # No tools needed - this agent uses the chat service directly
    tools=[],
    
    # No sub-agents - this is a leaf agent
    sub_agents=[]
)


logger.info("✅ Streaming Chat Agent initialized for ADK testing")


# ============================================================================
# Helper function to integrate with chat service
# ============================================================================

async def process_chat_with_adk(
    message: str,
    images: Optional[List[bytes]] = None,
    session_id: Optional[str] = None
) -> AsyncGenerator[Dict[str, Any], None]:
    """
    Process chat message using our enhanced streaming chat service.
    
    This function bridges ADK's agent interface with our chat service.
    
    Args:
        message: User's message text
        images: Optional list of image bytes
        session_id: Optional session ID for context
        
    Yields:
        SSE events with streaming content
    """
    from services.chat_service import chat_service
    from models.session import ProjectSession
    
    # Get or create session
    if session_id:
        # TODO: Load session from database
        session = ProjectSession(session_id=session_id)
    else:
        session = ProjectSession()
    
    # Stream responses from chat service
    async for event in chat_service.process_multimodal_message(
        message=message,
        images=images,
        session=session
    ):
        yield event


if __name__ == "__main__":
    # Test the agent
    print("🧪 Testing Streaming Chat Agent...")
    print(f"Agent: {streaming_chat_agent.name}")
    print(f"Model: {streaming_chat_agent.model}")
    print(f"Description: {streaming_chat_agent.description}")
    print("✅ Agent configuration valid!")

