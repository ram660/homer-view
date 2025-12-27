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
    max_output_tokens: Optional[int] = 32768,  # Increased to 32K to prevent JSON truncation (was 4096)
    thinking_budget: Optional[int] = None,
    thinking_level: Optional[str] = None,
    include_thought_summaries: Optional[bool] = None,
    top_p: Optional[float] = None,
    top_k: Optional[int] = None,
) -> types.GenerateContentConfig:
    """Build a `GenerateContentConfig` with safe defaults.

    Notes:
    - For Gemini 2.5 models: ThinkingConfig is NOT supported, parameters are ignored
    - For Gemini 3 Pro models: use `thinking_level` ("low"|"high")
    - Currently using Gemini 2.5 Flash, so thinking config is disabled
    """

    # IMPORTANT: ThinkingConfig is only supported by Gemini 3 Pro models
    # Gemini 2.5 Flash does NOT support ThinkingConfig
    # For now, we're using Gemini 2.5 Flash, so we skip thinking config entirely

    # Build config without thinking_config to avoid API errors
    return types.GenerateContentConfig(
        temperature=temperature,
        max_output_tokens=max_output_tokens,
        top_p=top_p,
        top_k=top_k,
        # thinking_config is NOT included - not supported by Gemini 2.5 Flash
    )
