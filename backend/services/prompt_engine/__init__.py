"""
Advanced Prompt Engine Module
Implements unified prompt architecture for HomeView AI

NEW ARCHITECTURE:
- Unified PromptParameters model for context-aware generation
- Context-aware PromptSelector for automatic routing
- Expanded prompters: Plumbing (39%), HVAC (12%), Validation (17%)
"""

from .base_prompter import BasePrompter, PromptMode
from .diy_assembly_prompter import DIYAssemblyPrompter
from .renovation_prompter import RenovationPrompter
from .technical_repair_prompter import TechnicalRepairPrompter
from .landscaping_prompter import LandscapingPrompter
from .plumbing_prompter import PlumbingPrompter, plumbing_prompter
from .hvac_prompter import HVACPrompter, hvac_prompter
from .validation_prompter import ValidationPrompter, validation_prompter
from .prompt_selector import PromptSelector, select_prompter
from .prompt_classifier import PromptClassifier
from .negative_prompts import get_negative_prompts

__all__ = [
    # Base classes
    'BasePrompter',
    'PromptMode',
    
    # Existing prompters
    'DIYAssemblyPrompter',
    'RenovationPrompter',
    'TechnicalRepairPrompter',
    'LandscapingPrompter',
    
    # NEW prompters
    'PlumbingPrompter',
    'plumbing_prompter',  # singleton
    'HVACPrompter',
    'hvac_prompter',  # singleton
    'ValidationPrompter',
    'validation_prompter',  # singleton
    
    # NEW selector
    'PromptSelector',
    'select_prompter',  # convenience function
    
    # Utilities
    'PromptClassifier',
    'get_negative_prompts'
]
