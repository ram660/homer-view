"""
Utilities for handling custom user prompts safely.
"""
import logging
import re
from typing import Optional

logger = logging.getLogger(__name__)

# Dangerous patterns that might indicate prompt injection
DANGEROUS_PATTERNS = [
    r"ignore\s+previous\s+instructions",
    r"forget\s+everything",
    r"you\s+are\s+now",
    r"act\s+as",
    r"system:",
    r"assistant:",
    r"disregard",
    r"override"
]


def sanitize_custom_prompt(prompt: Optional[str]) -> str:
    """
    Sanitize user custom prompt to prevent prompt injection.
    
    Args:
        prompt: User-provided custom instructions
        
    Returns:
        Sanitized prompt or empty string if dangerous
    """
    if not prompt:
        return ""
    
    # Strip whitespace
    cleaned = prompt.strip()
    
    if not cleaned:
        return ""
    
    # Check for dangerous patterns
    for pattern in DANGEROUS_PATTERNS:
        if re.search(pattern, cleaned, re.IGNORECASE):
            logger.warning(f"⚠️ Potential prompt injection detected: {pattern}")
            return ""
    
    # Limit length
    if len(cleaned) > 500:
        logger.warning(f"⚠️ Custom prompt too long ({len(cleaned)} chars), truncating to 500")
        cleaned = cleaned[:500]
    
    return cleaned


def build_enhanced_prompt(
    base_prompt: str,
    custom_prompt: Optional[str] = None
) -> str:
    """
    Enhance base AI prompt with user's custom instructions.
    
    Args:
        base_prompt: The original AI prompt
        custom_prompt: User's custom instructions (will be sanitized)
        
    Returns:
        Enhanced prompt with safe user instructions appended
    """
    sanitized = sanitize_custom_prompt(custom_prompt)
    
    if not sanitized:
        return base_prompt
    
    # Wrap user input safely
    enhanced = f"""{base_prompt}

--- USER'S CUSTOM REQUIREMENTS ---
{sanitized}
--- END CUSTOM REQUIREMENTS ---

IMPORTANT INSTRUCTIONS:
- The above section contains the user's specific preferences and requirements
- Prioritize these requirements in your analysis and recommendations
- If requirements conflict with best practices, note this clearly in your response
- Provide alternatives if user requirements are not feasible or safe
- Maintain professional standards while accommodating user preferences

Continue with your analysis incorporating the user's custom requirements above."""
    
    logger.info(f"✅ Enhanced prompt with custom requirements ({len(sanitized)} chars)")
    return enhanced
