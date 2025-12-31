"""
Negative Prompts Library
Quality control filters to prevent common AI hallucinations
"""

from typing import List


def get_negative_prompts(mode, category: str = "general") -> List[str]:
    """
    Get mode-specific negative prompts to filter unwanted artifacts.
    
    Args:
        mode: Prompt generation mode (PromptMode enum or string)
        category: Specific category for additional filters
        
    Returns:
        List of negative prompt strings
    """
    
    # Convert to string if needed
    if isinstance(mode, str):
        mode_str = mode
    else:
        mode_str = mode.value if hasattr(mode, 'value') else str(mode)
    
    # Universal negative prompts (apply to all modes)
    universal = [
        "blurry", "low resolution", "jpeg artifacts", "poorly rendered",
        "distorted", "warped", "deformed", "malformed",
        "people in image", "human faces", "marketing logos",
        "brand watermarks", "advertisements", "text overlays"
    ]
    
    # Mode-specific negative prompts
    mode_specific = {
        "diy_assembly": [
            "extra screws", "duplicate parts", "floating objects",
            "inconsistent tools", "morphing parts", "changing colors",
            "biological matter", "skin texture", "extra fingers",
            "depth of field blur", "bokeh", "artistic blur"
        ],
        "renovation": [
            "distorted walls", "warped windows", "melting furniture",
            "disappearing corners", "floating objects", "inconsistent lighting",
            "changing room dimensions", "moved furniture", "altered architecture"
        ],
        "technical_repair": [
            "incorrect wiring colors", "missing ground wire", "ghost parts",
            "extra connections", "floating wires", "inconsistent fasteners",
            "wrong tool type", "mismatched components"
        ],
        "landscaping": [
            "impossible plants", "wrong season", "artificial colors",
            "plastic plants", "cartoon style", "non-botanical",
            "floating plants", "unrealistic growth"
        ]
    }
    
    # Category-specific additions (including NEW categories)
    category_specific = {
        "electrical": [
            "missing safety labels", "unmarked voltage", "unclear polarity",
            "exposed connections", "incorrect wire colors"
        ],
        "plumbing": [
            "incorrect pipe materials", "missing seals", "wrong fittings",
            "cartoonish pipes", "unrealistic water flow", "missing shut-offs"
        ],
        "hvac": [
            "incorrect wire colors", "unrealistic airflow", "missing components",
            "wrong duct sizing", "cartoon-style equipment"
        ],
        "validation": [
            "vague annotations", "unclear markers", "missing severity indicators",
            "confusing labels", "overly technical jargon"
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
    negatives.extend(mode_specific.get(mode_str, []))
    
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
