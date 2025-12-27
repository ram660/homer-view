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
    1. Direct JSON parse (for structured output with response_mime_type="application/json")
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
    
    # Strategy 1: Direct parse (for structured JSON output from Gemini)
    try:
        parsed = json.loads(response_text)
        logger.debug(f"✅ Successfully parsed JSON directly (structured output)")
        return parsed
    except json.JSONDecodeError as e:
        logger.debug(f"Direct JSON parse failed: {e}. Trying alternative extraction methods...")
        pass
    
    # Strategy 2: Extract from markdown JSON code block (greedy match for nested objects)
    json_block_pattern = r'```json\s*([\s\S]*?)\s*```'
    match = re.search(json_block_pattern, response_text, re.IGNORECASE)
    if match:
        try:
            json_content = match.group(1).strip()
            parsed = json.loads(json_content)
            logger.debug(f"✅ Successfully parsed JSON from markdown code block")
            return parsed
        except json.JSONDecodeError as e:
            logger.debug(f"Failed to parse JSON from markdown code block: {e}. Trying to fix common issues...")
            # Try to fix common JSON issues
            try:
                # Remove trailing commas before closing braces/brackets
                fixed_content = re.sub(r',(\s*[}\]])', r'\1', json_content)
                parsed = json.loads(fixed_content)
                logger.debug(f"✅ Successfully parsed JSON after fixing trailing commas")
                return parsed
            except json.JSONDecodeError:
                logger.debug(f"Still failed after fixing trailing commas")
    
    # Strategy 3: Extract from generic code block (greedy match)
    code_block_pattern = r'```\s*([\s\S]*?)\s*```'
    match = re.search(code_block_pattern, response_text)
    if match:
        try:
            json_content = match.group(1).strip()
            return json.loads(json_content)
        except json.JSONDecodeError as e:
            logger.debug(f"Failed to parse from generic code block: {e}")
    
    # Strategy 4: Find the largest valid JSON object in response
    # Try to find opening brace and parse from there
    # Try multiple occurrences in case the first one is in explanatory text
    start_idx = 0
    while True:
        start_idx = response_text.find('{', start_idx)
        if start_idx == -1:
            break
        
        # Try parsing from this opening brace
        brace_count = 0
        last_valid_pos = start_idx
        for i in range(start_idx, len(response_text)):
            if response_text[i] == '{':
                brace_count += 1
            elif response_text[i] == '}':
                brace_count -= 1
                if brace_count == 0:
                    # Found matching closing brace
                    try:
                        candidate = response_text[start_idx:i+1]
                        parsed = json.loads(candidate)
                        logger.debug(f"✅ Successfully parsed JSON object from position {start_idx} to {i+1}")
                        return parsed
                    except json.JSONDecodeError as e:
                        logger.debug(f"Failed to parse JSON from position {start_idx} to {i+1}: {e}")
                        # Try fixing common issues with this candidate
                        try:
                            # Remove trailing commas
                            fixed_candidate = re.sub(r',(\s*[}\]])', r'\1', candidate)
                            parsed = json.loads(fixed_candidate)
                            logger.debug(f"✅ Successfully parsed JSON after fixing trailing commas")
                            return parsed
                        except json.JSONDecodeError:
                            pass
                        break
            
            # Track last position (for truncation handling)
            if brace_count > 0:
                last_valid_pos = i
        
        # If we reached the end of the text with unclosed braces, try completing them
        if brace_count > 0:
            try:
                candidate = response_text[start_idx:last_valid_pos+1]
                
                # Remove any incomplete string at the end (often truncated mid-value)
                # Look for unclosed quotes
                quote_count = candidate.count('"') - candidate.count('\\"')
                if quote_count % 2 == 1:  # Odd number of quotes = unclosed string
                    # Find last quote and truncate there
                    last_quote = candidate.rfind('"')
                    if last_quote > 0:
                        # Check if this quote is escaped
                        if candidate[last_quote-1] != '\\':
                            # Truncate before the unclosed string
                            # Look back to find the colon or comma before it
                            truncate_pos = max(
                                candidate.rfind(':', 0, last_quote),
                                candidate.rfind(',', 0, last_quote)
                            )
                            if truncate_pos > 0:
                                candidate = candidate[:truncate_pos]
                
                # Remove trailing comma if any
                candidate = re.sub(r',\s*$', '', candidate)
                
                # Add missing closing braces
                completed_candidate = candidate + ('}' * brace_count)
                
                # Try to parse
                parsed = json.loads(completed_candidate)
                logger.debug(f"✅ Successfully parsed truncated JSON by adding {brace_count} closing braces")
                return parsed
            except json.JSONDecodeError as e:
                logger.debug(f"Failed to parse truncated JSON even after completing: {e}")
        
        # Move to next potential JSON object
        start_idx += 1
    
    # Strategy 5: Find JSON array
    json_array_pattern = r'\[[^\[\]]*(?:\[[^\[\]]*\][^\[\]]*)*\]'
    match = re.search(json_array_pattern, response_text, re.DOTALL)
    if match:
        try:
            return json.loads(match.group(0))
        except json.JSONDecodeError as e:
            logger.debug(f"Failed to parse JSON array: {e}")
    
    # Log full response for debugging if it's not too long
    if len(response_text) < 2000:
        logger.warning(f"Could not extract JSON from response. Full response: {response_text}")
    else:
        logger.warning(f"Could not extract JSON from response. First 500 chars: {response_text[:500]}")
        logger.warning(f"Last 500 chars: {response_text[-500:]}")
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
