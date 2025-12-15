"""
Utility functions for parsing Gemini API responses.
Handles JSON extraction from markdown code blocks and malformed responses.
"""

import json
import re
import logging
from typing import Optional, Any, Dict

logger = logging.getLogger(__name__)


def extract_json_from_response(response_text: str, fallback_schema: Optional[Dict] = None) -> Optional[Dict[str, Any]]:
    """
    Extract JSON from Gemini response which may be wrapped in markdown.
    
    Tries multiple strategies:
    1. Direct JSON parse
    2. Extract from ```json code block
    3. Extract first JSON object in text
    4. Return fallback schema if provided
    
    Args:
        response_text: Raw text from Gemini API
        fallback_schema: Optional default structure to return if parsing fails
        
    Returns:
        Parsed dictionary or fallback schema or None
    """
    if not response_text or not response_text.strip():
        logger.warning("Empty response text provided")
        return fallback_schema
    
    # Strategy 1: Direct parse
    try:
        return json.loads(response_text)
    except json.JSONDecodeError:
        pass
    
    # Strategy 2: Extract from markdown JSON code block
    json_block_pattern = r'```json\s*(\{.*?\}|\[.*?\])\s*```'
    match = re.search(json_block_pattern, response_text, re.DOTALL | re.IGNORECASE)
    if match:
        try:
            return json.loads(match.group(1))
        except json.JSONDecodeError as e:
            logger.debug(f"Failed to parse JSON from code block: {e}")
    
    # Strategy 3: Extract from generic code block
    code_block_pattern = r'```\s*(\{.*?\}|\[.*?\])\s*```'
    match = re.search(code_block_pattern, response_text, re.DOTALL)
    if match:
        try:
            return json.loads(match.group(1))
        except json.JSONDecodeError as e:
            logger.debug(f"Failed to parse from generic code block: {e}")
    
    # Strategy 4: Find any JSON object in response
    json_object_pattern = r'\{[^{}]*(?:\{[^{}]*\}[^{}]*)*\}'
    match = re.search(json_object_pattern, response_text, re.DOTALL)
    if match:
        try:
            return json.loads(match.group(0))
        except json.JSONDecodeError as e:
            logger.debug(f"Failed to parse extracted JSON object: {e}")
    
    # Strategy 5: Find JSON array
    json_array_pattern = r'\[[^\[\]]*(?:\[[^\[\]]*\][^\[\]]*)*\]'
    match = re.search(json_array_pattern, response_text, re.DOTALL)
    if match:
        try:
            return json.loads(match.group(0))
        except json.JSONDecodeError as e:
            logger.debug(f"Failed to parse JSON array: {e}")
    
    logger.warning(f"Could not extract JSON from response. First 200 chars: {response_text[:200]}")
    return fallback_schema


def validate_and_fix_json(data: Dict[str, Any], expected_schema: Dict[str, type]) -> Dict[str, Any]:
    """
    Validate JSON response against expected schema and fill in missing fields.
    
    Args:
        data: Parsed JSON data
        expected_schema: Dict mapping field names to expected types
        
    Returns:
        Validated and fixed dictionary
    """
    fixed = {}
    
    for field, expected_type in expected_schema.items():
        if field in data:
            # Type coercion if needed
            try:
                if expected_type == float and isinstance(data[field], (int, str)):
                    fixed[field] = float(data[field])
                elif expected_type == int and isinstance(data[field], (float, str)):
                    fixed[field] = int(float(data[field]))
                elif expected_type == bool and isinstance(data[field], str):
                    fixed[field] = data[field].lower() in ('true', 'yes', '1')
                else:
                    fixed[field] = data[field]
            except (ValueError, TypeError) as e:
                logger.warning(f"Could not convert {field} to {expected_type}: {e}")
                fixed[field] = None
        else:
            # Set default for missing field
            fixed[field] = None if expected_type != bool else False
    
    return fixed


def safe_get_nested(data: Dict, path: str, default: Any = None) -> Any:
    """
    Safely get nested dictionary value using dot notation.
    
    Example: safe_get_nested(data, "dimensions.width_ft", 0.0)
    
    Args:
        data: Dictionary to search
        path: Dot-separated path (e.g., "a.b.c")
        default: Value to return if path doesn't exist
        
    Returns:
        Value at path or default
    """
    keys = path.split('.')
    current = data
    
    for key in keys:
        if isinstance(current, dict) and key in current:
            current = current[key]
        else:
            return default
    
    return current
