"""
Chat Service - Intelligent Project Assistant

Orchestrates multiple AI agents to provide real-time analysis and guidance.
Routes user queries to appropriate specialized agents based on intent.
"""

import logging
import asyncio
from typing import List, Dict, Any, Optional, AsyncGenerator
from datetime import datetime
import base64
from io import BytesIO

from adk_agents.urgency_triage_agent import UrgencyTriageAgent
from adk_agents.intake_vision_agent import IntakeVisionAgent
from adk_config import get_gemini_client
from services.home_router import HomeRouter, RouteDecision
from utils.gemini_generate_config import build_generate_config
from services.enhanced_image_analyzer import enhanced_image_analyzer
from services.image_generation_service import image_generation_service
from services.creation_service import creation_service
from models.project_state import ProjectState, ProjectPhase
from models.session import ProjectSession
from config import settings
from PIL import Image

logger = logging.getLogger(__name__)


class ChatService:
    """Intelligent chat service with multi-agent orchestration."""

    def __init__(self):
        """Initialize chat service with AI agents."""
        # Use the Google GenAI SDK client (google-genai) so we can enable thinking.
        self.gemini_client = get_gemini_client()
        self.router = HomeRouter(self.gemini_client)
        self.urgency_agent = UrgencyTriageAgent(self.gemini_client)
        self.intake_agent = IntakeVisionAgent(self.gemini_client)
        self.image_gen_service = image_generation_service
        logger.info("Chat service initialized with AI agents")

    async def _generate_text(
        self,
        *,
        prompt: str,
        thinking_budget: int = 0,
        temperature: float = 0.6,
        max_output_tokens: int = 2048,
    ) -> str:
        """Generate text via google-genai without blocking the event loop."""

        response = await asyncio.to_thread(
            self.gemini_client.models.generate_content,
            model=settings.gemini_model,
            contents=prompt,
            config=build_generate_config(
                temperature=temperature,
                thinking_budget=thinking_budget,
                max_output_tokens=max_output_tokens,
            ),
        )
        return getattr(response, "text", "") or ""
    
    async def process_message(
        self,
        user_id: str,
        message: str,
        images: Optional[List[bytes]] = None,
        project_id: Optional[str] = None
    ) -> AsyncGenerator[Dict[str, Any], None]:
        """
        Process user message with AI agents and stream responses.
        
        Args:
            user_id: User identifier
            message: User's message text
            images: Optional uploaded images
            project_id: Optional project context
            
        Yields:
            SSE events with analysis results
        """
        try:
            logger.info(f"Processing message from user {user_id}: {message[:50]}...")
            
            # Yield initial acknowledgment
            yield {
                "type": "message_received",
                "timestamp": datetime.utcnow().isoformat()
            }
            
            # Detect intent and route to appropriate agent
            route = await self.router.route(
                message=message,
                has_images=bool(images and len(images) > 0),
                location=settings.default_location,
            )
            
            yield {
                "type": "intent_detected",
                "intent": route.task_type,
                "domain": route.domain,
                "safety_risk": route.safety_risk,
            }
            
            # Route to specialized agents based on intent
            if route.task_type == "emergency_triage" or route.safety_risk == "high":
                async for event in self._handle_urgency(message, images):
                    yield event
            
            elif images and len(images) > 0:
                # Image analysis - damage detection, materials, dimensions
                async for event in self._handle_image_analysis(message, images):
                    yield event
            
            elif route.task_type in {"how_to_diy", "diagnosis_troubleshooting"} and any(
                phrase in message.lower() for phrase in ["can i", "should i", "diy", "myself", "hire", "safe"]
            ):
                async for event in self._handle_feasibility(message):
                    yield event
            
            elif route.task_type in {"cost_estimate", "budgeting", "materials_tools"} or any(
                word in message.lower() for word in ["cost", "price", "budget", "estimate", "materials", "tools"]
            ):
                async for event in self._handle_cost_estimate(message):
                    yield event
            
            else:
                # General Q&A
                async for event in self._handle_general_qa(message, route=route):
                    yield event
            
            yield {
                "type": "processing_complete",
                "timestamp": datetime.utcnow().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error processing message: {str(e)}", exc_info=True)
            yield {
                "type": "error",
                "error": str(e)
            }
    
    async def _handle_urgency(self, message: str, images: Optional[List[bytes]]) -> AsyncGenerator:
        """Handle urgency assessment with UrgencyTriageAgent."""
        yield {
            "type": "analysis_start",
            "analysis_type": "urgency_triage"
        }
        
        try:
            result = await self.urgency_agent.assess_urgency(
                description=message,
                images=images
            )
            
            yield {
                "type": "urgency_assessment",
                "urgency_level": result.get("urgency_level"),
                "safety_category": result.get("safety_category"),
                "reasoning": result.get("reasoning"),
                "immediate_action": result.get("immediate_action"),
                "can_wait_because": result.get("can_wait_because"),
                "red_flags": result.get("red_flags", []),
                "safe_to_diy": result.get("safe_to_diy", False)
            }
            
        except Exception as e:
            logger.error(f"Urgency assessment failed: {str(e)}")
            yield {
                "type": "error",
                "error": f"Urgency assessment failed: {str(e)}"
            }
    
    async def _handle_image_analysis(self, message: str, images: List[bytes]) -> AsyncGenerator:
        """Handle comprehensive image analysis."""
        yield {
            "type": "analysis_start",
            "analysis_type": "image_analysis",
            "num_images": len(images)
        }
        
        try:
            # Use enhanced image analyzer for multi-phase analysis
            analysis = await enhanced_image_analyzer.analyze_comprehensive(
                images=images,
                project_type="general",  # Could be inferred from message
                transformation_prompt=message
            )
            
            # Yield damage assessment
            if analysis.damage_assessment and analysis.damage_assessment.damage_items:
                yield {
                    "type": "damage_assessment",
                    "damages": [
                        {
                            "category": item.category,
                            "severity": item.severity,
                            "location": item.location,
                            "description": item.description,
                            "repair_urgency": item.repair_urgency,
                            "confidence": item.confidence_score
                        }
                        for item in analysis.damage_assessment.damage_items
                    ]
                }
            
            # Yield material analysis
            if analysis.material_analysis:
                yield {
                    "type": "material_analysis",
                    "materials": {
                        "flooring": analysis.material_analysis.flooring_type,
                        "walls": analysis.material_analysis.wall_material,
                        "colors": analysis.material_analysis.color_palette
                    }
                }
            
            # Yield safety hazards
            if analysis.safety_hazards and analysis.safety_hazards.hazards:
                yield {
                    "type": "safety_hazards",
                    "hazards": [
                        {
                            "type": hazard.hazard_type,
                            "severity": hazard.severity_level,
                            "description": hazard.description,
                            "requires_professional": hazard.requires_professional_remediation
                        }
                        for hazard in analysis.safety_hazards.hazards
                    ]
                }
            
            # Yield cost pre-estimation
            if analysis.cost_pre_estimation:
                yield {
                    "type": "cost_estimate",
                    "estimate": {
                        "total_range_cad": analysis.cost_pre_estimation.total_cost_range_cad,
                        "labor_percentage": analysis.cost_pre_estimation.labor_percentage,
                        "materials_percentage": analysis.cost_pre_estimation.materials_percentage
                    }
                }
            
        except Exception as e:
            logger.error(f"Image analysis failed: {str(e)}")
            yield {
                "type": "error",
                "error": f"Image analysis failed: {str(e)}"
            }
    
    async def _handle_feasibility(self, message: str) -> AsyncGenerator:
        """Handle DIY feasibility assessment."""
        yield {
            "type": "analysis_start",
            "analysis_type": "diy_feasibility"
        }

        prompt = f"""You are a home improvement expert helping assess DIY feasibility.

User question:
{message}

Return a concise assessment with:
- A 1-10 difficulty score
- A safety risk level (low/medium/high)
- What a homeowner can safely DIY vs what requires a licensed pro
- The top 3 missing details you need (if any)

Be conservative on: electrical panels, gas, structural, asbestos/mold remediation, roof work at height.
"""

        try:
            text = await self._generate_text(
                prompt=prompt,
                thinking_budget=settings.gemini_thinking_budget_medium,
                temperature=0.3,
                max_output_tokens=1024,
            )
            yield {"type": "assistant_response", "message": text}
        except Exception as e:
            logger.error(f"DIY feasibility failed: {str(e)}")
            yield {"type": "error", "error": f"DIY feasibility failed: {str(e)}"}
    
    async def _handle_cost_estimate(self, message: str) -> AsyncGenerator:
        """Handle cost estimation request."""
        yield {
            "type": "analysis_start",
            "analysis_type": "cost_estimate"
        }

        prompt = f"""You are a home improvement estimator for {settings.default_location}.

User request:
{message}

Provide a practical estimate in CAD.
Include:
- Assumptions (size, access, finish level)
- DIY materials range and pro-installed range
- Labor drivers and what increases cost
- A short shopping list (materials + tools) if DIY
- When permits or licensed trades are typically required

Be explicit that exact pricing depends on scope and site conditions.
"""

        try:
            text = await self._generate_text(
                prompt=prompt,
                thinking_budget=settings.gemini_thinking_budget_medium,
                temperature=0.4,
                max_output_tokens=1400,
            )
            yield {"type": "assistant_response", "message": text}
        except Exception as e:
            logger.error(f"Cost estimate failed: {str(e)}")
            yield {"type": "error", "error": f"Cost estimate failed: {str(e)}"}
    
    async def _handle_general_qa(self, message: str, route: Optional[RouteDecision] = None) -> AsyncGenerator:
        """Handle general Q&A with Gemini."""
        yield {
            "type": "analysis_start",
            "analysis_type": "general_qa"
        }
        
        try:
            thinking_budget = route.thinking_budget if route else settings.gemini_thinking_budget_medium
            # Heuristic fallback if router chose 0 but user asks for a plan.
            if thinking_budget == 0 and any(k in message.lower() for k in ["step", "plan", "compare", "pros and cons", "estimate"]):
                thinking_budget = settings.gemini_thinking_budget_medium

            prompt = f"""You are HomeView AI: a practical home-improvement and general Q&A assistant.

When the question is home-related, answer with:
- Safety first (call out hazards)
- Diagnosis/why (brief)
- Actionable steps
- Materials/tools if relevant
- When to call a pro
- Cost ranges in CAD (when appropriate)

When it's a general question unrelated to homes, answer normally.

User: {message}
"""

            text = await self._generate_text(
                prompt=prompt,
                thinking_budget=thinking_budget,
                temperature=0.6,
                max_output_tokens=1600,
            )
            
            yield {
                "type": "assistant_response",
                "message": text
            }
            
        except Exception as e:
            logger.error(f"General Q&A failed: {str(e)}")
            yield {
                "type": "error",
                "error": f"Failed to generate response: {str(e)}"
            }
    
    def _detect_intent(self, message: str, images: Optional[List[bytes]]) -> str:
        """Detect user intent from message."""
        message_lower = message.lower()

        # Intent keywords
        if any(word in message_lower for word in ["urgent", "emergency", "immediate", "asap", "now"]):
            return "urgency_assessment"

        if images and len(images) > 0:
            return "image_analysis"

        if any(word in message_lower for word in ["can i", "should i", "diy", "hire", "myself"]):
            return "diy_feasibility"

        if any(word in message_lower for word in ["cost", "price", "budget", "expensive", "cheap"]):
            return "cost_estimate"

        return "general_qa"

    async def process_multimodal_message(
        self,
        message: str,
        images: Optional[List[bytes]],
        session: ProjectSession
    ) -> AsyncGenerator[Dict[str, Any], None]:
        """
        Process multimodal message with text and image generation support.

        Detects intent and generates appropriate responses:
        - Text responses for Q&A, analysis, guidance
        - Image generation for design, transformation, visualization requests
        - Mixed responses when appropriate

        Args:
            message: User's message text
            images: Optional uploaded images
            session: Current session for context

        Yields:
            SSE events with thinking, content, and image data
        """
        try:
            logger.info(f"🤖 Processing multimodal message: {message[:50]}...")

            route = await self.router.route(
                message=message,
                has_images=bool(images and len(images) > 0),
                location=settings.default_location,
            )

            # If we can't proceed, ask for missing details early.
            if route.needs_clarification and route.clarifying_questions:
                questions = "\n".join([f"- {q}" for q in route.clarifying_questions[:3]])
                yield {"type": "content", "content": f"Before I recommend anything, I need:\n{questions}"}
                return

            # Safety always comes first.
            if route.task_type == "emergency_triage" or route.safety_risk == "high":
                async for event in self._handle_urgency(message, images):
                    yield event

            # Detect if user wants image generation
            wants_image = route.wants_image_generation

            # Yield thinking indicator
            if wants_image:
                yield {
                    "type": "thinking",
                    "message": "🎨 Analyzing your request and preparing to generate images..."
                }
            else:
                yield {
                    "type": "thinking",
                    "message": "🤔 Analyzing your request..."
                }

            # If images provided, analyze them first
            if images and len(images) > 0:
                yield {
                    "type": "thinking",
                    "message": f"📸 Analyzing {len(images)} image(s)..."
                }

                # Perform image analysis
                async for event in self._handle_image_analysis(message, images):
                    if event.get("type") == "assistant_response":
                        yield {
                            "type": "content",
                            "content": event.get("message", "")
                        }
                    else:
                        yield event

            # Generate images if requested
            if wants_image:
                yield {
                    "type": "thinking",
                    "message": "🎨 Generating images based on your description..."
                }

                async for event in self._handle_image_generation(message, images, session):
                    yield event

            # Generate text response
            if not wants_image or images:
                # Provide text guidance along with images
                yield {
                    "type": "thinking",
                    "message": "✍️ Preparing detailed response..."
                }

                async for event in self._handle_contextual_response(message, images, session):
                    yield event

        except Exception as e:
            logger.error(f"❌ Error in multimodal processing: {str(e)}", exc_info=True)
            yield {
                "type": "error",
                "error": str(e)
            }

    def _detect_image_generation_intent(self, message: str) -> bool:
        """Deprecated: kept for backwards compatibility."""
        message_lower = message.lower()
        image_keywords = [
            "show me",
            "visualize",
            "design",
            "transform",
            "generate image",
            "create image",
            "what would it look like",
            "render",
            "mockup",
            "before and after",
            "redesign",
            "makeover",
            "renovation idea",
        ]
        return any(keyword in message_lower for keyword in image_keywords)

    async def _handle_image_generation(
        self,
        message: str,
        reference_images: Optional[List[bytes]],
        session: ProjectSession
    ) -> AsyncGenerator[Dict[str, Any], None]:
        """Handle image generation requests."""
        try:
            # Use first reference image if available
            reference_image = reference_images[0] if reference_images else None

            # Generate transformation
            result = await self.image_gen_service.generate_transformation(
                transformation_prompt=message,
                original_image=reference_image,
                mode=None  # Auto-detect mode
            )

            # Yield generated images
            if result.get("image_urls"):
                for img_url in result["image_urls"]:
                    yield {
                        "type": "image",
                        "url": img_url,
                        "caption": result.get("thought_summary", "Generated transformation")
                    }

                # Save to gallery
                try:
                    creation_service.create_creation(
                        session_id=session.session_id,
                        creation_type="generated_image",
                        title=message[:100] if len(message) <= 100 else message[:97] + "...",
                        description=result.get("thought_summary", ""),
                        generated_image_url=result["image_urls"][0],
                        thumbnail_url=result["image_urls"][0],
                        project_type=session.project_type,
                        tags=["ai-generated", "transformation"]
                    )
                    logger.info(f"💾 Saved creation to gallery for session {session.session_id}")
                except Exception as save_error:
                    logger.error(f"Failed to save creation: {str(save_error)}")

                # Add text summary
                summary = result.get("thought_summary", "")
                if summary:
                    yield {
                        "type": "content",
                        "content": f"\n\n**Generated Design:**\n{summary}"
                    }

        except Exception as e:
            logger.error(f"Image generation failed: {str(e)}")
            yield {
                "type": "content",
                "content": f"⚠️ I encountered an issue generating images: {str(e)}\n\nLet me provide text guidance instead."
            }

    async def _handle_contextual_response(
        self,
        message: str,
        images: Optional[List[bytes]],
        session: ProjectSession
    ) -> AsyncGenerator[Dict[str, Any], None]:
        """Generate contextual text response using conversation history."""
        try:
            # Build context from session history
            context = self._build_context(session)

            # Prepare content for Gemini
            content_parts = [
                f"""You are HomeView AI, a helpful home improvement assistant.

Conversation context:
{context}

User's current message: {message}

Provide a helpful, detailed response. If discussing renovations or repairs:
- Give specific, actionable advice
- Mention safety considerations
- Provide cost estimates when relevant
- Suggest whether DIY or professional help is needed

Keep responses conversational and friendly."""
            ]

            # Add images if provided
            if images:
                for img_bytes in images:
                    pil_image = Image.open(BytesIO(img_bytes))
                    content_parts.append(pil_image)

                    # Route again using conversation context (cheap) to set thinking budget.
                    route = await self.router.route(
                        message=message,
                        has_images=bool(images and len(images) > 0),
                        location=settings.default_location,
                    )

                    thinking_budget = route.thinking_budget
                    if thinking_budget == 0:
                        thinking_budget = settings.gemini_thinking_budget_medium

                    prompt = f"""You are HomeView AI: an end-to-end home improvement assistant.

        Conversation context:
        {context}

        Current user message:
        {message}

        Deliver the best possible help for the domain "{route.domain}".

        RESPONSE FORMAT:
        1) Safety & red flags (if any)
        2) Quick diagnosis / likely causes (brief)
        3) What to do next (numbered steps)
        4) Materials/tools (if DIY)
        5) Cost range in CAD for {settings.default_location} (if applicable)
        6) When to call a licensed pro / permits

        If the user asked a general, non-home question, answer normally.
        """

                # If images are provided, we can't pass them to google-genai unless we build parts;
                # use a textual response here and rely on the separate image analysis pipeline.
                text = await self._generate_text(
                    prompt=prompt,
                    thinking_budget=thinking_budget,
                    temperature=0.6,
                    max_output_tokens=1800,
                )

                yield {"type": "content", "content": text}

        except Exception as e:
            logger.error(f"Contextual response failed: {str(e)}")
            yield {
                "type": "content",
                "content": "I'm here to help with your home improvement questions. Could you provide more details?"
            }

    def _build_context(self, session: ProjectSession, max_messages: int = 10) -> str:
        """Build conversation context from session history."""
        if not session.messages:
            return "This is the start of a new conversation."

        # Get recent messages (excluding the current user message which is last)
        # We want to include more context for better multi-turn conversations
        recent_messages = session.messages[-(max_messages + 1):-1] if len(session.messages) > 1 else []

        if not recent_messages:
            return "This is the start of a new conversation."

        context_lines = ["Previous conversation:"]
        for msg in recent_messages:
            role = "User" if msg.role == "user" else "Assistant"
            # Don't truncate - we need full context for multi-turn conversations
            context_lines.append(f"{role}: {msg.content}")

        return "\n".join(context_lines)

    def _detect_intent(self, message: str, images: Optional[List[bytes]]) -> str:
        """Deprecated keyword intent detector (kept for legacy paths)."""
        message_lower = message.lower()
        if any(word in message_lower for word in ["urgent", "emergency", "immediate", "asap", "now"]):
            return "urgency_assessment"
        if images and len(images) > 0:
            return "image_analysis"
        if any(word in message_lower for word in ["can i", "should i", "diy", "hire", "myself"]):
            return "diy_feasibility"
        if any(word in message_lower for word in ["cost", "price", "budget", "expensive", "cheap"]):
            return "cost_estimate"
        return "general_qa"


# Global service instance
chat_service = ChatService()