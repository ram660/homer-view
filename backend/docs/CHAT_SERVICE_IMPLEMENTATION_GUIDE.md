# Chat Service Implementation Guide
## Streaming Multi-Modal Conversational AI

**Purpose:** Step-by-step guide to implement production-ready streaming chat with Gemini 2.5

---

## Quick Start: Enable Streaming Text Generation

### Step 1: Add Streaming Method to ChatService

Add this method to `backend/services/chat_service.py`:

```python
async def _generate_text_stream(
    self,
    *,
    prompt: str,
    images: Optional[List[bytes]] = None,
    temperature: float = 0.7,
    max_output_tokens: int = 2048,
) -> AsyncGenerator[str, None]:
    """
    Stream text generation from Gemini with optional multi-modal inputs.
    
    Args:
        prompt: Text prompt
        images: Optional list of image bytes
        temperature: Sampling temperature
        max_output_tokens: Maximum response length
        
    Yields:
        Text chunks as they're generated
    """
    from PIL import Image
    from io import BytesIO
    
    # Build content parts
    content_parts = [prompt]
    
    # Add images if provided (multi-modal)
    if images:
        for img_bytes in images:
            try:
                pil_image = Image.open(BytesIO(img_bytes))
                content_parts.append(pil_image)
            except Exception as e:
                logger.warning(f"Failed to load image: {e}")
    
    # Generate streaming response
    try:
        # Use asyncio.to_thread for sync API (google-genai doesn't have native async yet)
        response_stream = await asyncio.to_thread(
            self.gemini_client.models.generate_content_stream,
            model=settings.gemini_model,
            contents=content_parts,
            config=build_generate_config(
                temperature=temperature,
                max_output_tokens=max_output_tokens,
            ),
        )
        
        # Yield chunks as they arrive
        for chunk in response_stream:
            if hasattr(chunk, 'text') and chunk.text:
                yield chunk.text
                
    except Exception as e:
        logger.error(f"Streaming generation failed: {e}")
        yield f"I encountered an error: {str(e)}"
```

### Step 2: Update `_handle_contextual_response` to Stream

Replace the blocking text generation with streaming:

```python
async def _handle_contextual_response(
    self,
    message: str,
    images: Optional[List[bytes]],
    session: ProjectSession
) -> AsyncGenerator[Dict[str, Any], None]:
    """Generate contextual text response using conversation history with streaming."""
    try:
        from prompt_configs.unified_system_prompt import get_system_prompt_with_context

        # Build context from session history
        context = self._build_context(session)

        # Use unified system prompt with conversation context
        system_prompt = get_system_prompt_with_context(
            conversation_history=context,
            location=settings.default_location
        )

        # Prepare content for Gemini
        full_prompt = f"""{system_prompt}

CURRENT USER MESSAGE: {message}

Respond naturally, using conversation history to understand references like "this product", "that process", etc."""

        # Stream response
        yield {
            "type": "thinking",
            "message": "💭 Thinking..."
        }
        
        accumulated_text = ""
        async for chunk in self._generate_text_stream(
            prompt=full_prompt,
            images=images,
            temperature=0.7,
            max_output_tokens=2048
        ):
            accumulated_text += chunk
            yield {
                "type": "content",
                "content": accumulated_text  # Send accumulated text for smooth display
            }
        
        # Update session with complete response
        if accumulated_text:
            if session.messages and session.messages[-1].role == "assistant":
                session.messages[-1].content = accumulated_text
            else:
                session.add_message("assistant", accumulated_text)

    except Exception as e:
        logger.error(f"Contextual response failed: {str(e)}")
        yield {
            "type": "content",
            "content": "I'm here to help with your home improvement questions. Could you provide more details?"
        }
```

### Step 3: Test Streaming

Run a simple test:

```python
# Test script: test_streaming.py
import asyncio
from services.chat_service import chat_service
from models.session import ProjectSession

async def test_streaming():
    session = ProjectSession()
    session.add_message("user", "How do I install a ceiling fan?")
    
    print("Testing streaming response...")
    async for event in chat_service._handle_contextual_response(
        message="How do I install a ceiling fan?",
        images=None,
        session=session
    ):
        if event["type"] == "content":
            print(event["content"], end="", flush=True)
    
    print("\n\nDone!")

if __name__ == "__main__":
    asyncio.run(test_streaming())
```

---

## Advanced: Unified Conversational Handler

### Replace Intent Routing with Context-Aware Conversation

Current `process_multimodal_message` uses rigid routing. Replace with:

```python
async def process_multimodal_message(
    self,
    message: str,
    images: Optional[List[bytes]],
    session: ProjectSession
) -> AsyncGenerator[Dict[str, Any], None]:
    """
    Unified conversational handler with context awareness.
    
    Handles all queries through a single conversational interface instead of
    routing to specialized handlers. This enables natural multi-turn conversations.
    """
    try:
        logger.info(f"🤖 Processing multimodal message: {message[:50]}...")

        # Add user message to session
        session.add_message("user", message, images=[f"image_{i}" for i in range(len(images))] if images else None)

        # PRIORITY 1: Detect YouTube tutorial URLs (keep this special case)
        youtube_urls = self._detect_youtube_urls(message)
        if youtube_urls:
            logger.info(f"📺 Detected {len(youtube_urls)} YouTube tutorial(s)")
            async for event in self._handle_youtube_video_analysis(youtube_urls, message):
                yield event
            return

        # PRIORITY 2: Image generation requests
        if self._detect_image_generation_intent(message) and not images:
            logger.info("🎨 Image generation request detected")
            async for event in self._handle_image_generation(message, None, session):
                yield event
            return

        # PRIORITY 3: Unified conversational response (handles everything else)
        yield {
            "type": "thinking",
            "message": "💭 Understanding your question..."
        }

        # Stream conversational response with full context
        async for event in self._handle_contextual_response(message, images, session):
            yield event

    except Exception as e:
        logger.error(f"❌ Error in multimodal processing: {str(e)}", exc_info=True)
        yield {
            "type": "error",
            "error": str(e)
        }
```

**Benefits:**
- Natural conversation flow
- Handles follow-up questions automatically
- No need to re-route based on keywords
- Gemini understands context from conversation history

---

## Enhanced Context Building

### Implement Smart Context with Summarization

```python
def _build_rich_context(
    self,
    session: ProjectSession,
    max_messages: int = 10,
    include_images: bool = True
) -> str:
    """
    Build rich conversation context with smart truncation.

    Args:
        session: Current session
        max_messages: Maximum recent messages to include
        include_images: Whether to note images in context

    Returns:
        Formatted context string
    """
    if not session.messages:
        return "This is the start of a new conversation."

    # Get recent messages
    recent_messages = session.messages[-max_messages:]

    context_lines = ["CONVERSATION HISTORY:"]

    for msg in recent_messages:
        role = "User" if msg.role == "user" else "Assistant"

        # Add image indicator
        if include_images and msg.images:
            img_note = f" [with {len(msg.images)} images]"
        else:
            img_note = ""

        # Truncate very long messages
        content = msg.content
        if len(content) > 500:
            content = content[:497] + "..."

        context_lines.append(f"{role}{img_note}: {content}")

    return "\n".join(context_lines)
```

---

## Testing & Deployment

See full testing guide and deployment checklist in the main review document.

**Quick Test:**
```bash
# Test streaming endpoint
curl -X POST http://localhost:8000/api/v1/chat/stream \
  -F "message=How do I install a ceiling fan?" \
  -F "session_id=test-123"
```

**Expected:** Streaming SSE events with incremental content updates.

---

## Summary

This implementation guide provides:
1. ✅ Streaming text generation method
2. ✅ Updated contextual response handler
3. ✅ Unified conversational architecture
4. ✅ Enhanced context building
5. ✅ Testing procedures

**Next:** Implement these changes in `backend/services/chat_service.py` and test thoroughly.

