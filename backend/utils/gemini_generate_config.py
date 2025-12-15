"""Helpers for building Google GenAI (google-genai) generation configs.

Centralizes thinking configuration so the app can:
- Enable/disable thinking per request
- Control thinking budget/level
- Keep thought summaries disabled by default
"""

from __future__ import annotations

from typing import Optional

from google.genai import types

from config import settings


def build_generate_config(
    *,
    temperature: float = 0.7,
    max_output_tokens: Optional[int] = None,
    thinking_budget: Optional[int] = None,
    thinking_level: Optional[str] = None,
    include_thought_summaries: Optional[bool] = None,
    top_p: Optional[float] = None,
    top_k: Optional[int] = None,
) -> types.GenerateContentConfig:
    """Build a `GenerateContentConfig` with safe defaults.

    Notes:
    - For Gemini 2.5 models, use `thinking_budget` (0 off, -1 dynamic).
    - For Gemini 3 Pro models, use `thinking_level` ("low"|"high").
    """

    include_thoughts = (
        settings.gemini_include_thought_summaries
        if include_thought_summaries is None
        else include_thought_summaries
    )

    resolved_thinking_budget = thinking_budget
    if not settings.enable_thinking_mode:
        resolved_thinking_budget = 0
        thinking_level = "low"
        include_thoughts = False

    thinking_config: Optional[types.ThinkingConfig] = None

    # Only set ThinkingConfig when any knob is provided or summaries are requested.
    if (
        resolved_thinking_budget is not None
        or thinking_level is not None
        or include_thoughts
    ):
        thinking_config = types.ThinkingConfig(
            thinking_budget=resolved_thinking_budget,
            thinking_level=thinking_level,
            include_thoughts=include_thoughts,
        )

    return types.GenerateContentConfig(
        temperature=temperature,
        max_output_tokens=max_output_tokens,
        top_p=top_p,
        top_k=top_k,
        thinking_config=thinking_config,
    )
