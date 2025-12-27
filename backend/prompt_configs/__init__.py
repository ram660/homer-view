"""
Prompt Configuration module for HomeView AI.

Contains:
- prompts_config.py: Main prompt management system (20+ prompts)
- studio_prompts.py: Studio workflow prompts (virtual staging, unstaging, etc.)

Note: Renamed from 'config/' to 'prompt_configs/' to avoid shadowing config.py module.
"""

from .prompts_config import PROMPTS, PromptsConfig, PromptTemplate
from .studio_prompts import StudioPrompts, StudioPrompt

__all__ = [
    "PROMPTS",
    "PromptsConfig", 
    "PromptTemplate",
    "StudioPrompts",
    "StudioPrompt"
]
