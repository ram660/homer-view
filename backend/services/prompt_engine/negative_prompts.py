"""
Negative Prompts Library
Quality control filters to prevent common AI hallucinations
"""

from typing import List, Dict
from models.prompt_models import PromptMode


def get_negative_prompts(mode: PromptMode, category: str = "general") -> List[str]:
    """
    Get mode-specific negative prompts to filter unwanted artifacts.
    
    Args:
        mode: Prompt generation mode
        category: Specific category for additional filters
        
    Returns:
        List of negative prompt strings
    """
    
    # Universal negative prompts (apply to all modes)
    universal = [
        "blurry", "low resolution", "jpeg artifacts", "poorly rendered",
        "distorted", "warped", "deformed", "malformed"
    ]
    
    # Mode-specific negative prompts
    mode_specific = {
        PromptMode.DIY_ASSEMBLY: [
            "extra screws", "duplicate parts", "floating objects",
            "inconsistent tools", "morphing parts", "changing colors",
            "biological matter", "skin texture" , "extra fingers",
            "depth of field blur", "bokeh", "artistic blur"
        ],
        PromptMode.RENOVATION: [
            "distorted walls", "warped windows", "melting furniture",
            "disappearing corners", "floating objects", "inconsistent lighting",
            "changing room dimensions", "moved furniture", "altered architecture"
        ],
        PromptMode.TECHNICAL_REPAIR: [
            "incorrect wiring colors", "missing ground wire", "ghost parts",
            "extra connections", "floating wires", "inconsistent fasteners",
            "wrong tool type", "mismatched components"
        ],
        PromptMode.LANDSCAPING: [
            "impossible plants", "wrong season", "artificial colors",
            "plastic plants", "cartoon style", "non-botanical",
            "floating plants", "unrealistic growth"
        ]
    }
    
    # Category-specific additions
    category_specific = {
        "electrical": [
            "missing safety labels", "unmarked voltage", "unclear polarity",
            "exposed connections"
        ],
        "plumbing": [
            "incorrect pipe materials", "missing seals", "wrong fittings"
        ],
        "furniture": [
            "unstable joints", "missing hardware", "incomplete assembly"
        ],
        "painting": [
            "drips", "uneven coverage", "brush strokes", "dust particles"
        ]
    }
    
    # Compile final list
    negatives = universal.copy()
    negatives.extend(mode_specific.get(mode, []))
    
    if category in category_specific:
        negatives.extend(category_specific[category])
    
    return negatives


def get_safety_critical_negatives() -> List[str]:
    """
    Get negative prompts for safety-critical visualizations.
    These are mandatory for high-risk categories.
    
    Returns:
        List of critical negative prompts
    """
    return [
        "missing safety equipment", "no protective gear",
        "unsafe practices", "incorrect procedure",
        "missing warnings", "unlabeled hazards",
        "amateur setup", "unprofessional safety"
    ]


def get_technical_accuracy_negatives() -> List[str]:
    """
    Get negative prompts to ensure technical correctness.
    
    Returns:
        List of technical negative prompts
    """
    return [
        "generic parts", "placeholder components",
        "approximate dimensions", "unspecified materials",
        "unclear measurements", "ambiguous labels",
        "artistic interpretation", "stylized technical"
    ]
