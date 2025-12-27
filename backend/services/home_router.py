"""LLM-powered routing for HomeView AI.

Turns a user message (+ whether images are attached) into a structured routing
decision so the assistant can handle a broad set of home-improvement and general
questions (plumbing is just one domain).

We keep routing cheap/fast: thinking disabled and low temperature.
"""

from __future__ import annotations

import logging
import asyncio
from dataclasses import dataclass, field
from typing import List, Optional

from config import settings
from utils.gemini_generate_config import build_generate_config
from utils.json_parser import extract_json_from_response

logger = logging.getLogger(__name__)


@dataclass
class RouteDecision:
    domain: str = "general"
    task_type: str = "general_qa"
    safety_risk: str = "low"  # low|medium|high
    wants_image_generation: bool = False
    needs_clarification: bool = False
    clarifying_questions: List[str] = field(default_factory=list)
    thinking_budget: int = 0
    should_use_grounding: bool = False


class HomeRouter:
    """Routes user requests to the right workflow."""

    def __init__(self, gemini_client):
        self.client = gemini_client

    async def route(self, *, message: str, has_images: bool, location: Optional[str] = None) -> RouteDecision:
        # Use a short, strict JSON-only routing prompt. Keep thinking off for speed.
        prompt = self._build_prompt(message=message, has_images=has_images, location=location)

        try:
            response = await asyncio.to_thread(
                self.client.models.generate_content,
                model=settings.gemini_model,
                contents=prompt,
                config=build_generate_config(
                    temperature=0.1,
                    thinking_budget=0,
                    max_output_tokens=512,
                ),
            )

            decision = self._parse_decision(response.text)
            return decision

        except Exception as e:
            logger.warning(f"Router failed, falling back to general_qa: {e}")
            return RouteDecision(domain="general", task_type="general_qa", thinking_budget=settings.gemini_thinking_budget_medium)

    def _build_prompt(self, *, message: str, has_images: bool, location: Optional[str]) -> str:
        location_line = f"Location: {location}" if location else "Location: unknown"

        return f"""You are a routing classifier for a home-improvement assistant.

Return ONLY valid JSON that matches this schema:
{{
  "domain": "plumbing|electrical|hvac|appliance|roofing|structural|drywall_paint|flooring_tile|carpentry|landscaping|pest|smart_home|permits_codes|design|budgeting|general",
  "task_type": "emergency_triage|diagnosis_troubleshooting|how_to_diy|planning_scope|cost_estimate|materials_tools|code_permits|design_visual|maintenance|general_qa",
  "safety_risk": "low|medium|high",
  "wants_image_generation": true|false,
  "needs_clarification": true|false,
  "clarifying_questions": ["..."],
  "thinking_budget": 0|512|1024|4096|-1,
  "should_use_grounding": true|false
}}

ROUTING RULES:
- If user mentions gas smell, sparks, smoke, fire, sewage backup, flooding, collapsing/sagging, or someone is at risk -> task_type=emergency_triage and safety_risk=high.
- Plumbing is only one domain; route broadly across home systems and also general questions.
- If the request is complex (multi-step plan, tradeoffs, code/permit, budgeting) -> thinking_budget should be 1024 or 4096. If simple factual Q -> 0.
- wants_image_generation true only if the user asks to visualize, render, transform, redesign, or "show me" design images.
- needs_clarification true only if you cannot proceed without 1-3 key details.

CONTEXT:
{location_line}
Has images attached: {str(has_images).lower()}

USER MESSAGE:
{message}
"""

    def _parse_decision(self, text: str) -> RouteDecision:
        # Use shared JSON parser utility
        data = extract_json_from_response(text, fallback_schema={
            "domain": "general",
            "task_type": "general_qa",
            "safety_risk": "low",
            "wants_image_generation": False,
            "needs_clarification": False,
            "clarification_question": "",
            "reasoning": ""
        })

        if not data:
            # Fallback to default decision
            return RouteDecision()

        return RouteDecision(
            domain=str(data.get("domain", "general")),
            task_type=str(data.get("task_type", "general_qa")),
            safety_risk=str(data.get("safety_risk", "low")),
            wants_image_generation=bool(data.get("wants_image_generation", False)),
            needs_clarification=bool(data.get("needs_clarification", False)),
            clarifying_questions=list(data.get("clarifying_questions", []))[:3],
            thinking_budget=int(data.get("thinking_budget", 0)),
            should_use_grounding=bool(data.get("should_use_grounding", False)),
        )
